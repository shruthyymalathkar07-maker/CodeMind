"""Hybrid search: vector (meaning) + BM25 (exact words), merged with Reciprocal Rank Fusion, then reranked."""
from app.retrieval import bm25, reranker, vector_store

def hybrid_search(repo_id: int, query: str, k: int = 8, pool: int = 20) -> list[dict]:
    scores, items = {}, {}
    try:
        vec_hits = vector_store.vector_search(repo_id, query, pool)
    except Exception:
        vec_hits = []          # fall back to BM25 if embedding API or Qdrant is slow/rate-limited
    for results in (vec_hits, bm25.keyword_search(repo_id, query, pool)):
        for rank, c in enumerate(results):
            key = (c["file"], c["start_line"])
            items.setdefault(key, c)
            scores[key] = scores.get(key, 0) + 1 / (60 + rank + 1)
    fused = [{**items[key], "score": s} for key, s in sorted(scores.items(), key=lambda x: -x[1])][:pool]
    return reranker.rerank(query, fused)[:k]
