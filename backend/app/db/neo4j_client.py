import os
import logging
from neo4j import GraphDatabase, basic_auth
from neo4j.exceptions import Neo4jError
from app.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

logger = logging.getLogger(__name__)

QUERY_TIMEOUT_MS = 5000


class Neo4jClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._driver = GraphDatabase.driver(
                NEO4J_URI,
                auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD),
                connection_acquisition_timeout=5.0,
                max_connection_lifetime=30 * 60,
            )
        return cls._instance

    @property
    def driver(self):
        return self._driver

    def close(self):
        if self._driver:
            self._driver.close()

    def multi_hop_search(self, keywords: list[str], max_hops: int = 2) -> list[dict]:
        if not keywords:
            return []

        query = """
        CALL {
          MATCH (k:Keyword)
          WHERE k.value IN $keywords
          MATCH (l:LawArticle)-[:HAS_KEYWORD]->(k)
          WITH l, count(DISTINCT k) AS keyword_hits
          ORDER BY keyword_hits DESC
          LIMIT 30
          RETURN l, keyword_hits, 0 AS hop_distance

          UNION ALL

          MATCH (k:Keyword)
          WHERE k.value IN $keywords
          MATCH (direct:LawArticle)-[:HAS_KEYWORD]->(k)
          WITH DISTINCT direct, count(DISTINCT k) AS direct_hits
          ORDER BY direct_hits DESC
          LIMIT 20
          MATCH (direct)-[r:RELATED_TO]-(related:LawArticle)
          WITH related, direct_hits * r.weight * 0.6 AS score, 1 AS hop_distance
          ORDER BY score DESC
          LIMIT 40
          RETURN related AS l, score AS keyword_hits, hop_distance

          UNION ALL

          MATCH (k:Keyword)
          WHERE k.value IN $keywords
          MATCH (direct:LawArticle)-[:HAS_KEYWORD]->(k)
          WITH DISTINCT direct, count(DISTINCT k) AS direct_hits
          ORDER BY direct_hits DESC
          LIMIT 15
          MATCH path = (direct)-[:RELATED_TO*1..2]-(related:LawArticle)
          WHERE length(path) >= 2
          WITH related, direct_hits * 0.35 / length(path) AS score, length(path) AS hop_distance
          ORDER BY score DESC
          LIMIT 25
          RETURN related AS l, score AS keyword_hits, hop_distance
        }
        WITH l, max(keyword_hits) AS graph_score
        ORDER BY graph_score DESC
        LIMIT 20

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:APPLIES_LAW]-(c:Case)
          RETURN collect(DISTINCT {
            id: c.id, name: c.name, court: c.court,
            date: c.date, summary: c.summary
          }) AS cases
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:INTERPRETS]-(i:Interpretation)
          RETURN collect(DISTINCT {
            id: i.id, name: i.name,
            article_number: i.article_number, content: i.content
          }) AS interpretations
        }

        RETURN l.id AS id,
               l.name AS name,
               l.article_number AS article_number,
               l.title AS title,
               l.content AS content,
               graph_score,
               cases,
               interpretations
        ORDER BY graph_score DESC
        """

        try:
            with self.driver.session(
                default_access_mode="READ",
                fetch_size=50,
            ) as session:
                result = session.run(
                    query,
                    keywords=keywords,
                    timeout=QUERY_TIMEOUT_MS,
                )
                return [record.data() for record in result]
        except Neo4jError as e:
            logger.warning(f"Neo4j query failed, falling back to simple search: {e}")
            return self._simple_keyword_search(keywords)
        except Exception as e:
            logger.error(f"Unexpected Neo4j error: {e}")
            return []

    def _simple_keyword_search(self, keywords: list[str]) -> list[dict]:
        query = """
        MATCH (k:Keyword)
        WHERE k.value IN $keywords
        MATCH (l:LawArticle)-[:HAS_KEYWORD]->(k)
        WITH l, count(DISTINCT k) AS keyword_hits
        ORDER BY keyword_hits DESC
        LIMIT 15

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:APPLIES_LAW]-(c:Case)
          RETURN collect(DISTINCT {id: c.id, name: c.name, court: c.court, date: c.date, summary: c.summary}) AS cases
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:INTERPRETS]-(i:Interpretation)
          RETURN collect(DISTINCT {id: i.id, name: i.name, article_number: i.article_number, content: i.content}) AS interpretations
        }

        RETURN l.id AS id, l.name AS name, l.article_number AS article_number,
               l.title AS title, l.content AS content,
               keyword_hits AS graph_score, cases, interpretations
        ORDER BY graph_score DESC
        """
        try:
            with self.driver.session(default_access_mode="READ") as session:
                result = session.run(query, keywords=keywords, timeout=2000)
                return [record.data() for record in result]
        except Exception as e:
            logger.error(f"Simple search also failed: {e}")
            return []

    def get_law_detail(self, law_id: str) -> dict | None:
        query = """
        MATCH (l:LawArticle {id: $law_id})

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:APPLIES_LAW]-(c:Case)
          RETURN collect(DISTINCT {id: c.id, name: c.name, court: c.court, date: c.date, summary: c.summary}) AS cases
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)<-[:INTERPRETS]-(i:Interpretation)
          RETURN collect(DISTINCT {id: i.id, name: i.name, article_number: i.article_number, content: i.content}) AS interpretations
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)-[:HAS_KEYWORD]->(k:Keyword)
          RETURN collect(DISTINCT k.value) AS keywords
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)-[:BELONGS_TO]->(cat:Category)
          RETURN cat.name AS category
        }

        CALL {
          WITH l
          OPTIONAL MATCH (l)-[r:RELATED_TO]-(rl:LawArticle)
          WITH rl, r.weight AS weight
          ORDER BY weight DESC
          LIMIT 8
          RETURN collect({id: rl.id, title: rl.title, article_number: rl.article_number}) AS related_laws
        }

        RETURN l.id AS id, l.name AS name, l.article_number AS article_number,
               l.title AS title, l.content AS content,
               cases, interpretations, keywords, category, related_laws
        """
        try:
            with self.driver.session(default_access_mode="READ") as session:
                result = session.run(query, law_id=law_id, timeout=3000)
                record = result.single()
                return record.data() if record else None
        except Exception as e:
            logger.error(f"Failed to get law detail: {e}")
            return None
