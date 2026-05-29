from elasticsearch import Elasticsearch
from app.config import ES_HOST


class ESClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._es = Elasticsearch(ES_HOST)
        return cls._instance

    @property
    def es(self):
        return self._es

    def fulltext_search(
        self,
        query: str,
        doc_type: str | None = None,
        size: int = 20,
    ) -> list[dict]:
        must = []
        if doc_type:
            must.append({"term": {"type": doc_type}})

        should = [
            {"match": {"title": {"query": query, "boost": 3.0}}},
            {"match": {"name": {"query": query, "boost": 2.0}}},
            {"match": {"content": {"query": query, "boost": 1.5}}},
            {"match": {"summary": {"query": query, "boost": 1.5}}},
            {"match": {"keywords": {"query": query, "boost": 2.5}}},
        ]

        body = {
            "size": size,
            "query": {
                "bool": {
                    "must": must if must else [{"match_all": {}}],
                    "should": should,
                    "minimum_should_match": 1,
                }
            },
            "highlight": {
                "fields": {
                    "title": {},
                    "content": {"fragment_size": 200, "number_of_fragments": 3},
                    "summary": {"fragment_size": 200, "number_of_fragments": 3},
                    "name": {},
                }
            },
        }

        resp = self.es.search(index="legal_search", body=body)
        results = []
        for hit in resp["hits"]["hits"]:
            source = hit["_source"]
            source["es_score"] = hit["_score"]
            source["highlights"] = hit.get("highlight", {})
            results.append(source)
        return results
