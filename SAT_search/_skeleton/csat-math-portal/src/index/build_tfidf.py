"""마크다운 슬라이스들(content/slices/)을 읽어 간단 TF-IDF 인덱스를 만듭니다.
scikit-learn 미설치 환경에서도 동작하도록 토큰-빈도 기반 fallback 포함.
"""
import os, re, json, pickle, math
from pathlib import Path
from collections import Counter, defaultdict

SLICES_DIR = Path("content/slices")
INDEX_PKL = Path("data/index/tfidf.pkl")
META_PKL = Path("data/index/meta.pkl")

def read_docs():
    docs = []
    for p in SLICES_DIR.glob("*.md"):
        text = p.read_text(encoding="utf-8")
        # front matter(JSON) 추출
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        meta = {}
        body = text
        if m:
            meta_json, body = m.group(1), m.group(2)
            try:
                meta = json.loads(meta_json)
            except Exception:
                meta = {}
        docs.append((p.name, meta, body))
    return docs

def tokenize(s: str):
    s = re.sub(r"[^0-9A-Za-z가-힣 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s.split()

def build_tfidf(docs):
    N = len(docs)
    df = Counter()
    tokenized = []
    for _, meta, body in docs:
        text = " ".join([body] + [" ".join(meta.get(k, [])) if isinstance(meta.get(k, []), list) else str(meta.get(k, "")) for k in ("topics","skills","tags","subject")])
        tokens = tokenize(text)
        tokenized.append(tokens)
        df.update(set(tokens))
    idf = {t: math.log((N+1)/(df[t]+1)) + 1 for t in df}
    vectors = []
    for tokens in tokenized:
        tf = Counter(tokens)
        vec = {t: (tf[t]/len(tokens))*idf.get(t,0.0) for t in tf}
        vectors.append(vec)
    vocab = {t:i for i,t in enumerate(df.keys())}
    return vocab, idf, vectors

def save(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(obj, f)

def main():
    docs = read_docs()
    vocab, idf, vectors = build_tfidf(docs)
    save({"vocab":vocab, "idf":idf, "vectors":vectors}, INDEX_PKL)
    save([{ "name": name, "meta": meta } for name, meta, _ in docs], META_PKL)
    print(f"Built index for {len(docs)} docs.")

if __name__ == "__main__":
    main()
