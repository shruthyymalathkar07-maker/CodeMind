"""Checks every piece of the RAG pipeline on THIS machine. Run inside the backend folder:  python check_setup.py"""
import os, shutil, tempfile, time

def check(name, fn, hint=""):
    t = time.time()
    try:
        detail = fn()
        print(f"[PASS] {name}" + (f" - {detail}" if detail else "") + f"  ({time.time() - t:.1f}s)")
        return True
    except Exception as e:
        print(f"[FAIL] {name}: {str(e)[:200]}" + (f"\n       Fix: {hint}" if hint else ""))
        return False

from app.core.config import settings

def settings_ok():
    miss = [n for n, v in (("GITHUB_TOKEN", settings.GITHUB_TOKEN), ("GEMINI_API_KEY", settings.GEMINI_API_KEY)) if not v]
    if len(settings.SECRET_KEY) < 32:
        miss.append("SECRET_KEY (too short)")
    if miss and settings.LLM_PROVIDER == "gemini":
        raise RuntimeError("missing/weak in backend/.env: " + ", ".join(miss))
    return f"LLM_PROVIDER={settings.LLM_PROVIDER}, model={settings.GEMINI_MODEL if settings.LLM_PROVIDER == 'gemini' else settings.OLLAMA_MODEL}"

def packages():
    import importlib
    bad = []
    for m in ("qdrant_client", "rank_bm25", "sentence_transformers", "tree_sitter", "tree_sitter_javascript", "tree_sitter_typescript", "langgraph", "langchain_google_genai", "langchain_ollama"):
        try:
            importlib.import_module(m)
        except Exception:
            bad.append(m)
    if bad:
        raise RuntimeError("not installed: " + ", ".join(bad))

def github():
    from app.services import github_service as gh
    br = gh.default_branch("octocat/Hello-World")
    return f"reached GitHub, branch={br}, files={len(gh.list_files('octocat/Hello-World', br))}"

def parser():
    from app.parsing.ast_parser import parse_file
    s = parse_file("a.jsx", "export default function App(){ return foo(); }\nconst B = () => bar();")
    if len(s) != 2:
        raise RuntimeError(f"expected 2 symbols, got {s}")
    return "Tree-sitter found " + ", ".join(x["name"] for x in s)

def embedding():
    from app.embeddings.embedder import embed
    v = embed(["login function"])
    return f"vector size {len(v[0])}"

def reranker():
    from sentence_transformers import CrossEncoder
    m = CrossEncoder(settings.RERANK_MODEL)
    return f"scored {len(m.predict([('login', 'def login(): pass')]))} pair"

def qdrant():
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams
    d = tempfile.mkdtemp()
    try:
        c = QdrantClient(path=d)
        c.create_collection("t", vectors_config=VectorParams(size=3, distance=Distance.COSINE))
        c.upsert("t", points=[PointStruct(id=1, vector=[1, 0, 0], payload={"a": 1})])
        r = c.query_points("t", query=[1, 0, 0], limit=1).points
        c.close()
        if not r:
            raise RuntimeError("no result")
    finally:
        shutil.rmtree(d, ignore_errors=True)

def gemini():
    from app.llm.client import generate
    return "reply: " + generate("Reply with the single word: ok").strip()[:40]

results = [
    check("Settings in .env", settings_ok, "edit backend/.env, then restart"),
    check("Python packages", packages, "pip install -r requirements.txt"),
    check("GitHub token / network", github, "check GITHUB_TOKEN in backend/.env"),
    check("Tree-sitter parser", parser, "pip install tree-sitter tree-sitter-javascript tree-sitter-typescript"),
    check("Embedding model (first run downloads ~90 MB)", embedding, "check internet, then run again"),
    check("Reranker model (first run downloads ~90 MB)", reranker, "optional: set USE_RERANKER=false in .env"),
    check("Qdrant local database", qdrant, "pip install qdrant-client"),
    check("Gemini / LLM call", gemini, "check GEMINI_API_KEY; if 'model not found' run python list_gemini_models.py"),
]
print(f"\n{sum(results)}/{len(results)} checks passed.")
