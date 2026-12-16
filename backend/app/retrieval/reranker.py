"""Cross-encoder reranker: reads (question, code) pairs together and re-sorts by true relevance."""
from app.core.config import settings

_model, _failed = None, False

def rerank(query: str, chunks: list[dict]) -> list[dict]:
    global _model, _failed
    if not settings.USE_RERANKER or _failed or len(chunks) < 2:
        return chunks
    try:
        if _model is None:
            from sentence_transformers import CrossEncoder
            _model = CrossEncoder(settings.RERANK_MODEL)
        scores = _model.predict([(query, c["text"][:1200]) for c in chunks])
        ranked = sorted(zip(chunks, scores), key=lambda x: -float(x[1]))
        return [{**c, "score": float(s)} for c, s in ranked]
    except Exception:
        _failed = True          # reranking is optional; fall back to the fused order
        return chunks
