import os
import logging
import numpy as np
from typing import Optional

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "shibing624/text2vec-base-chinese")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "768"))

_model = None
_model_loading = False


def _get_model():
    global _model, _model_loading
    if _model is not None:
        return _model
    if _model_loading:
        return None
    _model_loading = True
    try:
        from sentence_transformers import SentenceTransformer
        logger.info(f"Loading embedding model: {MODEL_NAME}")
        _model = SentenceTransformer(MODEL_NAME)
        logger.info(f"Model loaded. Dimension: {_model.get_sentence_embedding_dimension()}")
    except Exception as e:
        logger.error(f"Failed to load embedding model: {e}")
        _model = None
    finally:
        _model_loading = False
    return _model


def encode_texts(texts: list[str], batch_size: int = 32, show_progress: bool = False) -> Optional[np.ndarray]:
    model = _get_model()
    if model is None:
        logger.warning("Embedding model not available, returning None")
        return None
    try:
        cleaned = [t.strip() if t and t.strip() else "空文本" for t in texts]
        embeddings = model.encode(
            cleaned,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            normalize_embeddings=True,
        )
        return embeddings.astype(np.float32)
    except Exception as e:
        logger.error(f"Encoding failed: {e}")
        return None


def encode_query(text: str) -> Optional[np.ndarray]:
    model = _get_model()
    if model is None:
        return None
    try:
        embedding = model.encode(
            [text.strip()],
            normalize_embeddings=True,
        )
        return embedding[0].astype(np.float32)
    except Exception as e:
        logger.error(f"Query encoding failed: {e}")
        return None


def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    if vec_a is None or vec_b is None:
        return 0.0
    vec_a_norm = vec_a / (np.linalg.norm(vec_a) + 1e-8)
    vec_b_norm = vec_b / (np.linalg.norm(vec_b) + 1e-8)
    return float(np.dot(vec_a_norm, vec_b_norm))


def batch_cosine_similarity(query_vec: np.ndarray, doc_vecs: np.ndarray) -> np.ndarray:
    if query_vec is None or doc_vecs is None:
        return np.array([])
    scores = np.dot(doc_vecs, query_vec)
    return scores


def get_embedding_dim() -> int:
    model = _get_model()
    if model is not None:
        try:
            return model.get_sentence_embedding_dimension()
        except Exception:
            pass
    return EMBEDDING_DIM
