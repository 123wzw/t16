import os
import json
import logging
import numpy as np
from typing import Optional

from app.services.embedding_service import encode_query, get_embedding_dim

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
INDEX_DIR = os.path.join(DATA_DIR, "faiss")

FAISS_INDEX_PATH = os.path.join(INDEX_DIR, "legal_vectors.index")
METADATA_PATH = os.path.join(INDEX_DIR, "metadata.json")


class VectorSearchClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._index = None
            cls._instance._metadata = None
            cls._instance._loaded = False
        return cls._instance

    def _ensure_loaded(self):
        if self._loaded:
            return self._index is not None

        if not os.path.exists(FAISS_INDEX_PATH) or not os.path.exists(METADATA_PATH):
            logger.warning("FAISS index or metadata not found. Run build_faiss_index.py first.")
            self._loaded = True
            return False

        try:
            import faiss
            logger.info("Loading FAISS index...")
            self._index = faiss.read_index(FAISS_INDEX_PATH)
            logger.info(f"FAISS index loaded: {self._index.ntotal} vectors")

            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)
            logger.info(f"Metadata loaded: {len(self._metadata)} records")

            self._loaded = True
            return True
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            self._loaded = True
            return False

    def search(self, query: str, top_k: int = 20, doc_type: Optional[str] = None) -> list[dict]:
        if not self._ensure_loaded():
            logger.warning("FAISS index not available, skipping vector search")
            return []

        query_vec = encode_query(query)
        if query_vec is None:
            logger.warning("Query embedding failed, skipping vector search")
            return []

        try:
            import faiss
            search_k = min(top_k * 3, self._index.ntotal)
            scores, indices = self._index.search(
                query_vec.reshape(1, -1).astype(np.float32), search_k
            )

            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0 or idx >= len(self._metadata):
                    continue

                meta = self._metadata[idx]
                if doc_type and meta.get("type") != doc_type:
                    continue

                result = dict(meta)
                result["vector_score"] = float(score)
                result["source"] = "vector"
                results.append(result)

                if len(results) >= top_k:
                    break

            logger.info(f"Vector search returned {len(results)} results for query: {query[:30]}...")
            return results

        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []

    def get_vector_score(self, query: str, doc_id: str) -> Optional[float]:
        if not self._ensure_loaded():
            return None

        query_vec = encode_query(query)
        if query_vec is None:
            return None

        try:
            idx = None
            for i, meta in enumerate(self._metadata):
                if meta.get("id") == doc_id:
                    idx = i
                    break

            if idx is None:
                return None

            doc_vec = self._index.reconstruct(idx)
            score = float(np.dot(query_vec, doc_vec))
            return score
        except Exception as e:
            logger.error(f"Failed to get vector score for {doc_id}: {e}")
            return None

    @property
    def total_vectors(self) -> int:
        if self._ensure_loaded() and self._index is not None:
            return self._index.ntotal
        return 0
