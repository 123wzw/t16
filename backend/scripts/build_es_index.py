import json
import os
from elasticsearch import Elasticsearch, helpers


ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

INDEX_NAME = "legal_search"


def _load_json(filename):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def create_index(es: Elasticsearch):
    if es.indices.exists(index=INDEX_NAME):
        es.indices.delete(index=INDEX_NAME)

    mapping = {
        "settings": {
            "number_of_shards": 1,
            "number_of_replicas": 0,
            "analysis": {
                "analyzer": {
                    "ik_smart_analyzer": {
                        "type": "custom",
                        "tokenizer": "ik_smart",
                    },
                    "ik_max_word_analyzer": {
                        "type": "custom",
                        "tokenizer": "ik_max_word",
                    },
                }
            },
        },
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "type": {"type": "keyword"},
                "name": {
                    "type": "text",
                    "analyzer": "ik_max_word",
                    "search_analyzer": "ik_smart",
                },
                "title": {
                    "type": "text",
                    "analyzer": "ik_max_word",
                    "search_analyzer": "ik_smart",
                },
                "content": {
                    "type": "text",
                    "analyzer": "ik_max_word",
                    "search_analyzer": "ik_smart",
                },
                "summary": {
                    "type": "text",
                    "analyzer": "ik_max_word",
                    "search_analyzer": "ik_smart",
                },
                "category": {"type": "keyword"},
                "article_number": {"type": "keyword"},
                "court": {"type": "keyword"},
                "date": {"type": "date", "format": "yyyy-MM-dd||epoch_millis"},
                "keywords": {"type": "keyword"},
                "law_ids": {"type": "keyword"},
            }
        },
    }
    es.indices.create(index=INDEX_NAME, body=mapping)
    print(f"Index '{INDEX_NAME}' created.")


def index_laws(es: Elasticsearch):
    laws = _load_json("laws.json")
    actions = []
    for law in laws:
        doc = {
            "_index": INDEX_NAME,
            "_id": law["id"],
            "_source": {
                "id": law["id"],
                "type": "law",
                "name": law["name"],
                "title": law["title"],
                "content": law["content"],
                "category": law["category"],
                "article_number": law["article_number"],
                "keywords": law.get("keywords", []),
            },
        }
        actions.append(doc)
    helpers.bulk(es, actions)
    print(f"Indexed {len(actions)} law articles.")


def index_cases(es: Elasticsearch):
    cases = _load_json("cases.json")
    actions = []
    for case in cases:
        doc = {
            "_index": INDEX_NAME,
            "_id": case["id"],
            "_source": {
                "id": case["id"],
                "type": "case",
                "name": case["name"],
                "summary": case["summary"],
                "court": case["court"],
                "date": case["date"],
                "keywords": case.get("keywords", []),
                "law_ids": case.get("law_ids", []),
            },
        }
        actions.append(doc)
    helpers.bulk(es, actions)
    print(f"Indexed {len(actions)} cases.")


def index_interpretations(es: Elasticsearch):
    interps = _load_json("interpretations.json")
    actions = []
    for interp in interps:
        doc = {
            "_index": INDEX_NAME,
            "_id": interp["id"],
            "_source": {
                "id": interp["id"],
                "type": "interpretation",
                "name": interp["name"],
                "content": interp["content"],
                "article_number": interp["article_number"],
                "keywords": interp.get("keywords", []),
                "law_ids": interp.get("law_ids", []),
            },
        }
        actions.append(doc)
    helpers.bulk(es, actions)
    print(f"Indexed {len(actions)} interpretations.")


def build():
    es = Elasticsearch(ES_HOST)
    print("Creating Elasticsearch index...")
    create_index(es)
    print("Indexing law articles...")
    index_laws(es)
    print("Indexing cases...")
    index_cases(es)
    print("Indexing interpretations...")
    index_interpretations(es)
    es.indices.refresh(index=INDEX_NAME)
    count = es.count(index=INDEX_NAME)["count"]
    print(f"Build complete! Total documents: {count}")


if __name__ == "__main__":
    build()
