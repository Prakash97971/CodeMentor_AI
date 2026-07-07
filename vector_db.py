# vector_db.py
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("VECTOR_DB_DATA_DIR", str(BASE_DIR / "data")))
DATA_PATH = Path(os.getenv("VECTOR_DB_DATA_PATH", str(DATA_DIR / "editorials.json")))
CACHE_PATH = Path(os.getenv("VECTOR_DB_CACHE_PATH", str(DATA_DIR / "editorial_embeddings.npy")))
META_PATH = Path(os.getenv("VECTOR_DB_META_PATH", str(DATA_DIR / "editorial_embeddings.meta.json")))

MODEL_NAME = os.getenv("VECTOR_DB_MODEL_NAME", "BAAI/bge-small-en-v1.5")
MAX_EDITORIALS = int(os.getenv("VECTOR_DB_MAX_EDITORIALS", "1500"))
MAX_EDITORIAL_CHARS = int(os.getenv("VECTOR_DB_MAX_EDITORIAL_CHARS", "500"))
BATCH_SIZE = int(os.getenv("VECTOR_DB_BATCH_SIZE", "32"))


def _safe_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


@lru_cache(maxsize=1)
def _get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


def _load_editorials() -> Dict[str, Dict[str, Any]]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Editorial dataset not found: {DATA_PATH}")
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Invalid editorial dataset format: expected object at {DATA_PATH}")
    return data


def _build_documents(editorials: Dict[str, Dict[str, Any]]) -> Tuple[List[str], List[str]]:
    documents: List[str] = []
    problem_ids: List[str] = []

    for i, (pid, value) in enumerate(editorials.items()):
        if i >= MAX_EDITORIALS:
            break

        if not isinstance(value, dict):
            continue

        title = _safe_text(value.get("name") or value.get("title") or f"Problem {pid}")
        editorial = _safe_text(value.get("editorial") or value.get("body") or value.get("text"))
        snippet = editorial[:MAX_EDITORIAL_CHARS] if editorial else ""

        text = f"{title}\n{snippet}".strip()
        if not text:
            continue

        documents.append(text)
        problem_ids.append(str(pid))

    return documents, problem_ids


def _load_cache_metadata() -> Dict[str, Any]:
    if not META_PATH.exists():
        return {}
    try:
        with open(META_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _cache_is_valid(expected_documents: int) -> bool:
    if not CACHE_PATH.exists() or not META_PATH.exists():
        return False

    meta = _load_cache_metadata()
    if not meta:
        return False

    try:
        if meta.get("model_name") != MODEL_NAME:
            return False
        if int(meta.get("max_editorials", -1)) != MAX_EDITORIALS:
            return False
        if int(meta.get("max_editorial_chars", -1)) != MAX_EDITORIAL_CHARS:
            return False
        if int(meta.get("document_count", -1)) != expected_documents:
            return False
        if float(meta.get("data_mtime", -1)) != float(DATA_PATH.stat().st_mtime):
            return False
    except Exception:
        return False

    return True


def _save_cache_metadata(document_count: int) -> None:
    META_PATH.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        "model_name": MODEL_NAME,
        "max_editorials": MAX_EDITORIALS,
        "max_editorial_chars": MAX_EDITORIAL_CHARS,
        "document_count": document_count,
        "data_mtime": float(DATA_PATH.stat().st_mtime),
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


@lru_cache(maxsize=1)
def _build_index() -> Tuple[Dict[str, Dict[str, Any]], List[str], List[str], np.ndarray]:
    editorials = _load_editorials()
    documents, problem_ids = _build_documents(editorials)

    if not documents:
        raise ValueError("No editorial documents were loaded.")

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if _cache_is_valid(len(documents)):
        embeddings = np.load(CACHE_PATH, allow_pickle=False)
    else:
        embedding_model = _get_embedding_model()
        embeddings = embedding_model.encode(
            documents,
            batch_size=BATCH_SIZE,
            show_progress_bar=True,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        np.save(CACHE_PATH, embeddings)
        _save_cache_metadata(len(documents))

    if len(problem_ids) != len(documents) or len(embeddings) != len(documents):
        raise ValueError("Editorial index is inconsistent.")

    return editorials, documents, problem_ids, embeddings


def retrieve_similar(query: str, top_k: int = 3) -> List[Dict[str, object]]:
    """
    Return the most similar editorials for a query.
    """
    query = _safe_text(query)
    if not query:
        return []

    editorials, _, problem_ids, embeddings = _build_index()
    embedding_model = _get_embedding_model()

    query_embedding = embedding_model.encode(
        query,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    scores = embeddings @ query_embedding
    top_indices = np.argsort(scores)[::-1][: max(1, int(top_k))]

    results: List[Dict[str, object]] = []
    for idx in top_indices:
        pid = problem_ids[int(idx)]
        value = editorials.get(pid, {})
        if not isinstance(value, dict):
            value = {}

        title = _safe_text(value.get("name") or value.get("title") or f"Problem {pid}")
        editorial = _safe_text(value.get("editorial") or value.get("body") or value.get("text"))

        results.append(
            {
                "problem_id": pid,
                "title": title,
                "editorial": editorial,
                "score": round(float(scores[int(idx)]), 4),
            }
        )

    return results


if __name__ == "__main__":
    query = "Find shortest path in an undirected graph."
    result = retrieve_similar(query, top_k=3)

    for item in result:
        print("=" * 80)
        print(item["title"])
        print(item["score"])