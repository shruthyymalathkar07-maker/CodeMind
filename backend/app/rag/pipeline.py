"""RAG entry point used by the chat and search routes."""
from fastapi import HTTPException

MISSING = "The search index for this repository is missing (the server may have restarted). Open the Repository page and click Re-index."

def answer_question(repo, question: str, history: list | None = None) -> dict:
    if repo.index_status != "ready":
        return {"answer": f"This repository isn't indexed yet (status: {repo.index_status}). Open the Repository page and wait until it says ready.",
                "explanation": "", "citations": []}
    try:
        from app.retrieval import vector_store
        from app.workflows import qa_graph
    except ImportError as e:
        raise HTTPException(500, f"Missing package ({e}). Run: pip install -r requirements.txt")
    if not vector_store.has_index(repo.id):
        return {"answer": MISSING, "explanation": "", "citations": []}
    return qa_graph.run(repo, question, history or [])

def search_code(repo, query: str) -> list[dict]:
    if repo.index_status != "ready":
        raise HTTPException(409, "Repository is not indexed yet. Wait until it shows ready on the Repository page.")
    try:
        from app.retrieval import hybrid, vector_store
    except ImportError as e:
        raise HTTPException(500, f"Missing package ({e}). Run: pip install -r requirements.txt")
    if not vector_store.has_index(repo.id):
        raise HTTPException(409, MISSING)
    return [{"file": h["file"], "start_line": h["start_line"], "end_line": h["end_line"],
             "score": round(h["score"], 3), "snippet": h["text"][:900]} for h in hybrid.hybrid_search(repo.id, query, k=8)]
