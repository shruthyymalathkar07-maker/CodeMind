"""Step 4 - Embeddings. EMBEDDING_PROVIDER=local uses Sentence Transformers; =gemini calls the Gemini API
(use that on small servers that can't hold a PyTorch model)."""
import time
import httpx
from app.core.config import settings

_model = None
_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents"

def _local(texts: list[str]) -> list[list[float]]:
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model.encode(texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False).tolist()

def _gemini(texts: list[str], task: str) -> list[list[float]]:
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing (needed for EMBEDDING_PROVIDER=gemini).")
    model, out = settings.GEMINI_EMBEDDING_MODEL, []
    for i in range(0, len(texts), 20):
        body = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": t[:1500]}]}, "taskType": task} for t in texts[i:i + 20]]}
        for attempt in range(6):          # free tier: back off and retry when rate-limited
            r = httpx.post(_URL.format(model=model), json=body, headers={"x-goog-api-key": settings.GEMINI_API_KEY}, timeout=60)
            if r.status_code in (429, 500, 503):
                time.sleep(min(5 * 2 ** attempt, 60))
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"Gemini embeddings error {r.status_code}: {r.text[:200]}")
            break
        else:
            raise RuntimeError("Gemini embeddings are rate-limited right now - try again in a minute.")
        out.extend(e["values"] for e in r.json()["embeddings"])
        if len(texts) > 20:
            time.sleep(0.5)
    return out

def embed(texts: list[str]) -> list[list[float]]:
    return _gemini(texts, "RETRIEVAL_DOCUMENT") if settings.EMBEDDING_PROVIDER == "gemini" else _local(texts)

def embed_query(text: str) -> list[float]:
    return _gemini([text], "RETRIEVAL_QUERY")[0] if settings.EMBEDDING_PROVIDER == "gemini" else _local([text])[0]
