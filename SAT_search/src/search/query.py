"""TF-IDF search over the generated question dataset with topic filters."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "questions.json"

FIELD_WEIGHTS = {
    "body": 1.0,
    "summary": 1.2,
    "principles": 1.1,
    "approach": 1.0,
    "tips": 0.8,
    "topics": 2.0,
    "skills": 2.0,
    "tags": 1.5,
    "subject": 1.3,
}

TOKEN_PATTERN = re.compile(r"[^0-9a-zA-Z가-힣]+")
WEIGHT_SCALE = 3  # increases resolution when repeating tokens


def _load_records() -> List[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _tokenize(text: str) -> List[str]:
    cleaned = TOKEN_PATTERN.sub(" ", text).lower().strip()
    return [token for token in cleaned.split() if token]


def _record_tokens(record: dict) -> List[str]:
    tokens: List[str] = []

    def extend(text: str, weight: float):
        if not text:
            return
        base = _tokenize(text)
        if not base:
            return
        repeats = max(1, int(round(weight * WEIGHT_SCALE)))
        for token in base:
            tokens.extend([token] * repeats)

    for field, weight in FIELD_WEIGHTS.items():
        value = record.get(field)
        if not value:
            continue
        if isinstance(value, str):
            extend(value, weight)
        elif isinstance(value, Sequence) and not isinstance(value, str):
            for item in value:
                extend(str(item), weight)
    # fall back to id/exam/booklet if tokens still empty
    if not tokens:
        extend(str(record.get("id", "")), 1.0)
        extend(str(record.get("exam", "")), 1.0)
        extend(str(record.get("booklet", "")), 1.0)
    return tokens


@lru_cache(maxsize=1)
def _load_engine():
    records = _load_records()
    if not records:
        return None
    token_sequences = [_record_tokens(record) for record in records]
    vectorizer = TfidfVectorizer(
        tokenizer=lambda x: x,
        preprocessor=lambda x: x,
        token_pattern=None,
        lowercase=False,
    )
    matrix = vectorizer.fit_transform(token_sequences)
    return records, vectorizer, matrix


def _filter_by_topics(records: List[dict], indices: List[int], topics: List[str]) -> List[int]:
    if not topics:
        return indices
    lowered = {topic.lower() for topic in topics}
    filtered = []
    for idx in indices:
        record_topics = records[idx].get("topics") or []
        if any(str(topic).lower() in lowered for topic in record_topics):
            filtered.append(idx)
    return filtered


def search(query: str, topk: int = 5, topics_filter: List[str] | None = None) -> List[Tuple[float, dict]]:
    query = (query or "").strip()
    engine = _load_engine()
    if engine is None or (not query and not topics_filter):
        return []
    records, vectorizer, matrix = engine
    if query:
        query_tokens = _tokenize(query) or query.lower().split()
        query_sequence = []
        repeats = max(1, int(round(WEIGHT_SCALE)))
        for token in query_tokens:
            query_sequence.extend([token] * repeats)
        query_vec = vectorizer.transform([query_sequence])
        scores = linear_kernel(query_vec, matrix).ravel()
    else:
        scores = np.ones(matrix.shape[0])

    ranked_indices = scores.argsort()[::-1]
    ranked_indices = _filter_by_topics(records, ranked_indices.tolist(), topics_filter or [])
    results: List[Tuple[float, dict]] = []
    for idx in ranked_indices[:topk]:
        score = float(scores[idx])
        if score <= 0:
            continue
        results.append((round(score, 4), records[idx]))
    return results


if __name__ == "__main__":
    for score, rec in search("조건부 확률", topk=3):
        print(score, rec["id"], rec.get("subject"))
