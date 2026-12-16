"""Runs the whole indexing pipeline in the background:  GitHub -> parse -> chunk -> embed -> Qdrant + BM25."""
import json, os, traceback
from app.core.config import settings
from app.database.session import SessionLocal
from app.models import Repository

def _meta_path(repo_id: int) -> str:
    d = os.path.join(settings.DATA_DIR, "index")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"repo_{repo_id}_meta.json")

def read_meta(repo_id: int) -> dict:
    p = _meta_path(repo_id)
    return json.load(open(p)) if os.path.exists(p) else {}

def _meta(repo_id: int, **kw):
    m = read_meta(repo_id)
    m.update(kw)
    json.dump(m, open(_meta_path(repo_id), "w"))

def _status(repo_id: int, status: str):
    with SessionLocal() as db:
        r = db.get(Repository, repo_id)
        if r:
            r.index_status = status
            db.commit()

def index_repository(repo_id: int, full_name: str, branch: str):
    try:
        from app.chunking.chunker import chunk_file
        from app.embeddings.embedder import embed
        from app.ingestion.loader import load_repository
        from app.parsing.ast_parser import parse_file
        from app.rag import repo_map
        from app.retrieval import bm25, vector_store
        _meta(repo_id, stage="Downloading files from GitHub", files=0, chunks=0, error="")
        files = load_repository(full_name, branch)
        _meta(repo_id, stage="Parsing and chunking code", files=len(files))
        chunks, symbols_by_file = [], {}
        for f in files:
            syms = parse_file(f["path"], f["content"])
            symbols_by_file[f["path"]] = syms
            chunks.extend(chunk_file(f["path"], f["content"], syms))
        if not chunks:
            raise RuntimeError("No readable source files were found in this repository.")
        _meta(repo_id, stage="Creating embeddings (first run downloads a model, please wait)", chunks=len(chunks))
        vectors = embed([f"{c['file']}\n{c['symbol']}\n{c['text']}"[:2000] for c in chunks])
        _meta(repo_id, stage="Saving the search index")
        vector_store.upsert(repo_id, chunks, vectors)
        bm25.save_chunks(repo_id, chunks)
        repo_map.save_map(repo_id, repo_map.build_map(files, symbols_by_file))
        _meta(repo_id, stage="Done")
        _status(repo_id, "ready")
    except Exception as e:
        traceback.print_exc()
        _meta(repo_id, stage="Failed", error=str(e)[:300])
        _status(repo_id, "failed")
