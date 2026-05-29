import json
import os
import sys
import logging
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
INDEX_DIR = os.path.join(DATA_DIR, "faiss")

LAWS_PATH = os.path.join(DATA_DIR, "laws.json")
CASES_PATH = os.path.join(DATA_DIR, "cases.json")
INTERPS_PATH = os.path.join(DATA_DIR, "interpretations.json")

METADATA_PATH = os.path.join(INDEX_DIR, "metadata.json")
FAISS_INDEX_PATH = os.path.join(INDEX_DIR, "legal_vectors.index")
VECTORS_PATH = os.path.join(INDEX_DIR, "vectors.npy")


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _build_text_for_law(law):
    parts = [law.get("title", ""), law.get("content", "")]
    if law.get("keywords"):
        parts.append(" ".join(law["keywords"]))
    return " ".join(p for p in parts if p)


def _build_text_for_case(case):
    parts = [case.get("name", ""), case.get("summary", "")]
    if case.get("keywords"):
        parts.append(" ".join(case["keywords"]))
    return " ".join(p for p in parts if p)


def _build_text_for_interp(interp):
    parts = [interp.get("name", ""), interp.get("content", "")]
    if interp.get("keywords"):
        parts.append(" ".join(interp["keywords"]))
    return " ".join(p for p in parts if p)


def build():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from app.services.embedding_service import encode_texts, get_embedding_dim

    os.makedirs(INDEX_DIR, exist_ok=True)

    metadata = []
    texts = []

    laws = _load_json(LAWS_PATH)
    for law in laws:
        texts.append(_build_text_for_law(law))
        metadata.append({
            "id": law["id"],
            "type": "law",
            "name": law.get("name", ""),
            "title": law.get("title", ""),
            "article_number": law.get("article_number", ""),
            "content": law.get("content", ""),
            "category": law.get("category", ""),
            "keywords": law.get("keywords", []),
        })

    cases = _load_json(CASES_PATH)
    for case in cases:
        texts.append(_build_text_for_case(case))
        metadata.append({
            "id": case["id"],
            "type": "case",
            "name": case.get("name", ""),
            "summary": case.get("summary", ""),
            "court": case.get("court", ""),
            "date": case.get("date", ""),
            "keywords": case.get("keywords", []),
            "law_ids": case.get("law_ids", []),
        })

    interps = _load_json(INTERPS_PATH)
    for interp in interps:
        texts.append(_build_text_for_interp(interp))
        metadata.append({
            "id": interp["id"],
            "type": "interpretation",
            "name": interp.get("name", ""),
            "content": interp.get("content", ""),
            "article_number": interp.get("article_number", ""),
            "keywords": interp.get("keywords", []),
            "law_ids": interp.get("law_ids", []),
        })

    logger.info(f"Encoding {len(texts)} documents...")
    vectors = encode_texts(texts, batch_size=16, show_progress=True)

    if vectors is None:
        logger.error("Failed to encode documents. Exiting.")
        return

    dim = get_embedding_dim()
    logger.info(f"Vector dimension: {dim}, shape: {vectors.shape}")

    import faiss

    index = faiss.IndexFlatIP(dim)
    index.add(vectors)
    logger.info(f"FAISS index built with {index.ntotal} vectors")

    faiss.write_index(index, FAISS_INDEX_PATH)
    logger.info(f"FAISS index saved to {FAISS_INDEX_PATH}")

    np.save(VECTORS_PATH, vectors)
    logger.info(f"Raw vectors saved to {VECTORS_PATH}")

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    logger.info(f"Metadata saved to {METADATA_PATH}")

    test_query = "邻居打人造成轻伤"
    query_vec = encode_texts([test_query])
    if query_vec is not None:
        scores, indices = index.search(query_vec, 5)
        logger.info(f"\nTest search for: '{test_query}'")
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(metadata):
                m = metadata[idx]
                logger.info(f"  Top {i+1}: [{m['type']}] {m.get('title') or m.get('name', '')} (score={score:.4f})")

    logger.info("Build complete!")


if __name__ == "__main__":
    build()
