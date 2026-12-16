"""Qdrant: one collection per repository. Local mode (folder on disk) unless QDRANT_URL is set."""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from app.core.config import settings
from app.embeddings import embedder

_client = None
KEYS = ("file", "start_line", "end_line", "symbol", "kind", "calls", "text")

def client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY or None) if settings.QDRANT_URL else QdrantClient(path=settings.QDRANT_PATH)
    return _client

def _name(repo_id: int) -> str:
    return f"repo_{repo_id}"

def upsert(repo_id: int, chunks: list[dict], vectors: list[list[float]]):
    c, name = client(), _name(repo_id)
    if c.collection_exists(name):
        c.delete_collection(name)
    c.create_collection(name, vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE))
    points = [PointStruct(id=i, vector=v, payload={k: ch[k] for k in KEYS}) for i, (ch, v) in enumerate(zip(chunks, vectors))]
    for i in range(0, len(points), 128):
        c.upsert(collection_name=name, points=points[i:i + 128])

def vector_search(repo_id: int, query: str, k: int = 20) -> list[dict]:
    c, name = client(), _name(repo_id)
    if not c.collection_exists(name):
        return []
    vec = embedder.embed_query(query)
    res = c.query_points(collection_name=name, query=vec, limit=k, with_payload=True).points
    return [{**p.payload, "score": float(p.score)} for p in res]

def has_index(repo_id: int) -> bool:
    from app.retrieval import bm25
    return client().collection_exists(_name(repo_id)) and bool(bm25.load_chunks(repo_id))
