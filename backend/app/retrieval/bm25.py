"""BM25 keyword search - great for exact identifiers like verify_password or LoginForm."""
import json, re
from rank_bm25 import BM25Okapi
from app.database.session import SessionLocal
from app.models import RepoData

_cache: dict[int, tuple] = {}

def tokenize(text: str) -> list[str]:
    toks = []
    for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", text):
        toks.append(w.lower())
        parts = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", w.replace("_", " "))
        if len(parts) > 1:                              # verifyPassword / verify_password -> verify, password too
            toks.extend(p.lower() for p in parts)
    return toks

def save_chunks(repo_id: int, chunks: list[dict]):
    with SessionLocal() as db:
        row = db.get(RepoData, repo_id)
        if not row:
            row = RepoData(repo_id=repo_id)
            db.add(row)
        row.chunks_json = json.dumps(chunks)
        db.commit()
    _cache.pop(repo_id, None)

def load_chunks(repo_id: int) -> list[dict]:
    return _index(repo_id)[0]

def _index(repo_id: int):
    if repo_id not in _cache:
        with SessionLocal() as db:
            row = db.get(RepoData, repo_id)
            chunks = json.loads(row.chunks_json) if row and row.chunks_json else []
        bm = BM25Okapi([tokenize(f"{c['file']} {c['symbol']} {c['text']}") for c in chunks]) if chunks else None
        _cache[repo_id] = (chunks, bm)
    return _cache[repo_id]

def keyword_search(repo_id: int, query: str, k: int = 20) -> list[dict]:
    chunks, bm = _index(repo_id)
    if not chunks:
        return []
    scores = bm.get_scores(tokenize(query))
    top = sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]
    return [{**chunks[i], "score": float(scores[i])} for i in top if scores[i] > 0]
