"""질의문을 받아 TF-IDF 코사인 유사도로 상위 문항을 반환합니다.
문장 임베딩/FAISS로 고도화하려면 src/index/build_embeddings.py를 추가하세요.
"""
import pickle, re, math
from pathlib import Path
from collections import Counter

INDEX_PKL = Path("data/index/tfidf.pkl")
META_PKL  = Path("data/index/meta.pkl")

def tokenize(s: str):
    s = re.sub(r"[^0-9A-Za-z가-힣 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s.split()

def vectorize(q_tokens, idf):
    tf = Counter(q_tokens)
    total = len(q_tokens) or 1
    return {t:(tf[t]/total)*idf.get(t,0.0) for t in tf}

def cosine(a: dict, b: dict):
    if not a or not b: return 0.0
    inter = set(a.keys()) & set(b.keys())
    num = sum(a[t]*b[t] for t in inter)
    na = math.sqrt(sum(v*v for v in a.values()))
    nb = math.sqrt(sum(v*v for v in b.values()))
    if na*nb == 0: return 0.0
    return num/(na*nb)

def search(query: str, topk=5):
    idx = pickle.load(INDEX_PKL.open("rb"))
    metas = pickle.load(META_PKL.open("rb"))
    qv = vectorize(tokenize(query), idx["idf"])
    scores = []
    for i, vec in enumerate(idx["vectors"]):
        s = cosine(qv, vec)
        scores.append((s, metas[i]))
    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[:topk]

if __name__ == "__main__":
    print(search("조건부확률 베이즈 정리"))
