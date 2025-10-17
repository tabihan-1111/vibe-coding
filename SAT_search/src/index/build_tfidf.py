"""Build a field-weighted TF-IDF index from Markdown slices."""
from __future__ import annotations

import argparse
import json
import math
import pickle
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

SLICES_DIR = Path("content/slices")
INDEX_PKL = Path("data/index/tfidf.pkl")
META_PKL = Path("data/index/meta.pkl")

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
HEADER_MAP = {
    "개요": "summary",
    "요약": "summary",
    "기본": "principles",
    "원리": "principles",
    "풀이": "approach",
    "접근": "approach",
    "학습": "tips",
    "팁": "tips",
}


@dataclass
class SliceDocument:
    name: str
    meta: Dict
    body: str
    sections: Dict[str, str]


def tokenize(text: str) -> List[str]:
    cleaned = TOKEN_PATTERN.sub(" ", text).lower().strip()
    return [token for token in cleaned.split() if token]


def _extract_sections(body: str) -> Dict[str, str]:
    sections = {"body": body, "summary": "", "principles": "", "approach": "", "tips": ""}
    current_key = None
    buffer: List[str] = []

    def flush():
        nonlocal current_key, buffer
        if current_key:
            sections[current_key] = "\n".join(buffer).strip()
        buffer = []

    for line in body.splitlines():
        heading_match = re.match(r"^##\s*(.+)$", line.strip())
        if heading_match:
            flush()
            title = heading_match.group(1)
            mapped = None
            for keyword, key in HEADER_MAP.items():
                if keyword in title:
                    mapped = key
                    break
            current_key = mapped
            continue
        buffer.append(line)
    flush()
    return sections


def parse_slice(path: Path) -> SliceDocument:
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not match:
        raise ValueError(f"{path} is missing a JSON front matter block.")
    front_raw, body = match.groups()
    meta = json.loads(front_raw)
    sections = _extract_sections(body)
    return SliceDocument(name=path.name, meta=meta, body=body, sections=sections)


def load_documents(slices_dir: Path) -> List[SliceDocument]:
    docs = []
    for path in sorted(slices_dir.glob("*.md")):
        docs.append(parse_slice(path))
    return docs


def extract_weighted_tokens(doc: SliceDocument) -> Dict[str, float]:
    weights: Dict[str, float] = {}

    def add_tokens(text: str, weight: float) -> None:
        if not text:
            return
        for token in tokenize(text):
            weights[token] = weights.get(token, 0.0) + weight

    for field, weight in FIELD_WEIGHTS.items():
        if field == "body":
            add_tokens(doc.body, weight)
        elif field in doc.sections:
            add_tokens(doc.sections[field], weight)
        else:
            value = doc.meta.get(field)
            if isinstance(value, str):
                add_tokens(value, weight)
            elif isinstance(value, Iterable):
                for item in value:
                    add_tokens(str(item), weight)
    return weights


def build_index(docs: List[SliceDocument]) -> Tuple[Dict[str, int], Dict[str, float], List[Dict[int, float]]]:
    doc_tokens: List[Dict[str, float]] = []
    df: Dict[str, int] = {}

    for doc in docs:
        weights = extract_weighted_tokens(doc)
        doc_tokens.append(weights)
        for token in weights.keys():
            df[token] = df.get(token, 0) + 1

    vocab = {token: idx for idx, token in enumerate(sorted(df))}
    idf = {token: math.log((len(docs) + 1) / (df[token] + 1)) + 1.0 for token in vocab}

    vectors: List[Dict[int, float]] = []
    for weights in doc_tokens:
        total_weight = sum(weights.values()) or 1.0
        vector: Dict[int, float] = {}
        for token, tf_weight in weights.items():
            index = vocab[token]
            tf = tf_weight / total_weight
            vector[index] = tf * idf[token]
        vectors.append(vector)

    return vocab, idf, vectors


def save_pickle(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        pickle.dump(obj, handle)


def save_index(vocab, idf, vectors, docs: List[SliceDocument]) -> None:
    save_pickle({"vocab": vocab, "idf": idf, "vectors": vectors}, INDEX_PKL)
    meta_payload = [{"name": doc.name, "meta": doc.meta} for doc in docs]
    save_pickle(meta_payload, META_PKL)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a weighted TF-IDF index from Markdown slices.")
    parser.add_argument("--slices-dir", type=Path, default=SLICES_DIR, help="Directory containing Markdown slices.")
    parser.add_argument("--index-out", type=Path, default=INDEX_PKL, help="Output path for TF-IDF pickle.")
    parser.add_argument("--meta-out", type=Path, default=META_PKL, help="Output path for metadata pickle.")
    args = parser.parse_args()

    docs = load_documents(args.slices_dir)
    vocab, idf, vectors = build_index(docs)
    save_pickle({"vocab": vocab, "idf": idf, "vectors": vectors}, args.index_out)
    meta_payload = [{"name": doc.name, "meta": doc.meta} for doc in docs]
    save_pickle(meta_payload, args.meta_out)
    print(f"Built TF-IDF index for {len(docs)} document(s).")


if __name__ == "__main__":
    main()
