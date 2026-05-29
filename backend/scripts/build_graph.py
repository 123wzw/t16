import json
import os
from neo4j import GraphDatabase


NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "legalpassword")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


class LegalGraphBuilder:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def _load_json(self, filename):
        filepath = os.path.join(DATA_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def create_constraints(self):
        with self.driver.session() as session:
            session.run(
                "CREATE CONSTRAINT law_id IF NOT EXISTS FOR (l:LawArticle) REQUIRE l.id IS UNIQUE"
            )
            session.run(
                "CREATE CONSTRAINT case_id IF NOT EXISTS FOR (c:Case) REQUIRE c.id IS UNIQUE"
            )
            session.run(
                "CREATE CONSTRAINT interp_id IF NOT EXISTS FOR (i:Interpretation) REQUIRE i.id IS UNIQUE"
            )
            session.run(
                "CREATE CONSTRAINT keyword_val IF NOT EXISTS FOR (k:Keyword) REQUIRE k.value IS UNIQUE"
            )
            session.run(
                "CREATE CONSTRAINT category_val IF NOT EXISTS FOR (cat:Category) REQUIRE cat.name IS UNIQUE"
            )

    def import_laws(self):
        laws = self._load_json("laws.json")
        with self.driver.session() as session:
            for law in laws:
                session.run(
                    """
                    MERGE (l:LawArticle {id: $id})
                    SET l.name = $name,
                        l.article_number = $article_number,
                        l.title = $title,
                        l.content = $content
                    MERGE (cat:Category {name: $category})
                    MERGE (l)-[:BELONGS_TO]->(cat)
                    """,
                    id=law["id"],
                    name=law["name"],
                    article_number=law["article_number"],
                    title=law["title"],
                    content=law["content"],
                    category=law["category"],
                )
                for kw in law.get("keywords", []):
                    session.run(
                        """
                        MATCH (l:LawArticle {id: $law_id})
                        MERGE (k:Keyword {value: $keyword})
                        MERGE (l)-[:HAS_KEYWORD]->(k)
                        """,
                        law_id=law["id"],
                        keyword=kw,
                    )

    def import_cases(self):
        cases = self._load_json("cases.json")
        with self.driver.session() as session:
            for case in cases:
                session.run(
                    """
                    MERGE (c:Case {id: $id})
                    SET c.name = $name,
                        c.court = $court,
                        c.date = $date,
                        c.summary = $summary
                    """,
                    id=case["id"],
                    name=case["name"],
                    court=case["court"],
                    date=case["date"],
                    summary=case["summary"],
                )
                for law_id in case.get("law_ids", []):
                    session.run(
                        """
                        MATCH (c:Case {id: $case_id})
                        MATCH (l:LawArticle {id: $law_id})
                        MERGE (c)-[:APPLIES_LAW]->(l)
                        """,
                        case_id=case["id"],
                        law_id=law_id,
                    )
                for kw in case.get("keywords", []):
                    session.run(
                        """
                        MATCH (c:Case {id: $case_id})
                        MERGE (k:Keyword {value: $keyword})
                        MERGE (c)-[:HAS_KEYWORD]->(k)
                        """,
                        case_id=case["id"],
                        keyword=kw,
                    )

    def import_interpretations(self):
        interps = self._load_json("interpretations.json")
        with self.driver.session() as session:
            for interp in interps:
                session.run(
                    """
                    MERGE (i:Interpretation {id: $id})
                    SET i.name = $name,
                        i.article_number = $article_number,
                        i.content = $content
                    """,
                    id=interp["id"],
                    name=interp["name"],
                    article_number=interp["article_number"],
                    content=interp["content"],
                )
                for law_id in interp.get("law_ids", []):
                    session.run(
                        """
                        MATCH (i:Interpretation {id: $interp_id})
                        MATCH (l:LawArticle {id: $law_id})
                        MERGE (i)-[:INTERPRETS]->(l)
                        """,
                        interp_id=interp["id"],
                        law_id=law_id,
                    )
                for kw in interp.get("keywords", []):
                    session.run(
                        """
                        MATCH (i:Interpretation {id: $interp_id})
                        MERGE (k:Keyword {value: $keyword})
                        MERGE (i)-[:HAS_KEYWORD]->(k)
                        """,
                        interp_id=interp["id"],
                        keyword=kw,
                    )

    def create_law_relations(self):
        with self.driver.session() as session:
            session.run(
                """
                MATCH (l1:LawArticle)-[:HAS_KEYWORD]->(k:Keyword)<-[:HAS_KEYWORD]-(l2:LawArticle)
                WHERE l1.id < l2.id
                WITH l1, l2, count(k) AS shared_keywords
                WHERE shared_keywords >= 1
                MERGE (l1)-[r:RELATED_TO]-(l2)
                SET r.weight = shared_keywords
                """
            )

    def build(self):
        print("Creating constraints...")
        self.create_constraints()
        print("Importing law articles...")
        self.import_laws()
        print("Importing cases...")
        self.import_cases()
        print("Importing interpretations...")
        self.import_interpretations()
        print("Creating law-to-law relations...")
        self.create_law_relations()
        print("Graph build complete!")


if __name__ == "__main__":
    builder = LegalGraphBuilder(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    try:
        builder.build()
    finally:
        builder.close()
