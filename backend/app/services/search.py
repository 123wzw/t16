import logging
from app.db.neo4j_client import Neo4jClient
from app.db.es_client import ESClient
from app.db.vector_client import VectorSearchClient
from app.services.nlp import extract_keywords

logger = logging.getLogger(__name__)

GRAPH_WEIGHT = 0.35
ES_WEIGHT = 0.25
VECTOR_WEIGHT = 0.40


class SearchService:
    def __init__(self):
        self.neo4j = Neo4jClient()
        self.es = ESClient()
        self.vector = VectorSearchClient()

    def search(self, query: str, doc_type: str | None = None) -> dict:
        keywords = extract_keywords(query)
        logger.info(f"Extracted keywords: {keywords}")

        graph_results = self._graph_search(keywords)
        es_results = self._es_search(query, doc_type)
        vector_results = self._vector_search(query, doc_type)

        merged = self._merge_results(graph_results, es_results, vector_results)

        return {
            "query": query,
            "keywords": keywords,
            "total": len(merged),
            "results": merged,
        }

    def _graph_search(self, keywords: list[str]) -> list[dict]:
        if not keywords:
            return []
        try:
            results = self.neo4j.multi_hop_search(keywords, max_hops=2)
            logger.info(f"Graph search returned {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Graph search error: {e}", exc_info=True)
            return []

    def _es_search(self, query: str, doc_type: str | None = None) -> list[dict]:
        try:
            results = self.es.fulltext_search(query, doc_type=doc_type)
            logger.info(f"ES search returned {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"ES search error: {e}", exc_info=True)
            return []

    def _vector_search(self, query: str, doc_type: str | None = None) -> list[dict]:
        try:
            results = self.vector.search(query, top_k=20, doc_type=doc_type)
            logger.info(f"Vector search returned {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Vector search error: {e}", exc_info=True)
            return []

    def _merge_results(
        self,
        graph_results: list[dict],
        es_results: list[dict],
        vector_results: list[dict],
    ) -> list[dict]:
        merged_map: dict[str, dict] = {}

        for item in graph_results:
            law_id = item.get("id")
            if not law_id:
                continue
            merged_map[law_id] = {
                "id": law_id,
                "type": "law",
                "name": item.get("name", ""),
                "article_number": item.get("article_number", ""),
                "title": item.get("title", ""),
                "content": item.get("content", ""),
                "graph_score": float(item.get("graph_score", 0.0)),
                "es_score": 0.0,
                "vector_score": 0.0,
                "cases": item.get("cases", []),
                "interpretations": item.get("interpretations", []),
                "highlights": {},
                "sources": {"graph": True, "es": False, "vector": False},
            }

        for item in es_results:
            item_id = item.get("id")
            item_type = item.get("type")
            es_score = float(item.get("es_score", 0.0))

            if item_type == "law" and item_id in merged_map:
                merged_map[item_id]["es_score"] = es_score
                merged_map[item_id]["sources"]["es"] = True
                merged_map[item_id]["highlights"] = item.get("highlights", {})
            else:
                key = f"{item_type}_{item_id}"
                merged_map[key] = {
                    "id": item_id,
                    "type": item_type,
                    "name": item.get("name", ""),
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "summary": item.get("summary", ""),
                    "article_number": item.get("article_number", ""),
                    "category": item.get("category", ""),
                    "court": item.get("court", ""),
                    "date": item.get("date", ""),
                    "keywords": item.get("keywords", []),
                    "graph_score": 0.0,
                    "es_score": es_score,
                    "vector_score": 0.0,
                    "highlights": item.get("highlights", {}),
                    "sources": {"graph": False, "es": True, "vector": False},
                }

        for item in vector_results:
            item_id = item.get("id")
            item_type = item.get("type")
            vec_score = float(item.get("vector_score", 0.0))

            found = False
            for key, existing in merged_map.items():
                if existing["id"] == item_id and existing["type"] == item_type:
                    existing["vector_score"] = vec_score
                    existing["sources"]["vector"] = True
                    found = True
                    break

            if not found:
                key = f"vec_{item_type}_{item_id}"
                merged_map[key] = {
                    "id": item_id,
                    "type": item_type,
                    "name": item.get("name", ""),
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "summary": item.get("summary", ""),
                    "article_number": item.get("article_number", ""),
                    "category": item.get("category", ""),
                    "court": item.get("court", ""),
                    "date": item.get("date", ""),
                    "keywords": item.get("keywords", []),
                    "law_ids": item.get("law_ids", []),
                    "graph_score": 0.0,
                    "es_score": 0.0,
                    "vector_score": vec_score,
                    "highlights": {},
                    "sources": {"graph": False, "es": False, "vector": True},
                }

        max_g = max((r["graph_score"] for r in graph_results), default=1.0) or 1.0
        max_e = max((r["es_score"] for r in es_results), default=1.0) or 1.0
        max_v = max((r["vector_score"] for r in vector_results), default=1.0) or 1.0

        for item in merged_map.values():
            g = item.get("graph_score", 0.0)
            e = item.get("es_score", 0.0)
            v = item.get("vector_score", 0.0)

            norm_g = g / max_g if max_g > 0 else 0.0
            norm_e = e / max_e if max_e > 0 else 0.0
            norm_v = v / max_v if max_v > 0 else 0.0

            item["similarity_score"] = round(
                GRAPH_WEIGHT * norm_g + ES_WEIGHT * norm_e + VECTOR_WEIGHT * norm_v, 4
            )
            item["score_breakdown"] = {
                "graph": round(GRAPH_WEIGHT * norm_g, 4),
                "es": round(ES_WEIGHT * norm_e, 4),
                "vector": round(VECTOR_WEIGHT * norm_v, 4),
            }
            item["source"] = self._compute_source_label(item["sources"])

        results = sorted(
            merged_map.values(), key=lambda x: x["similarity_score"], reverse=True
        )
        return results

    def _compute_source_label(self, sources: dict) -> str:
        parts = []
        if sources.get("graph"):
            parts.append("图谱")
        if sources.get("es"):
            parts.append("全文")
        if sources.get("vector"):
            parts.append("语义")
        return "+".join(parts) if parts else "未知"

    def get_law_detail(self, law_id: str) -> dict | None:
        try:
            return self.neo4j.get_law_detail(law_id)
        except Exception as e:
            logger.error(f"Failed to get law detail {law_id}: {e}", exc_info=True)
            return None
