"""LangGraph workflow:  rewrite (chat memory) -> retrieve -> expand (callers) -> answer (cited)."""
import re
from typing import TypedDict
from app.llm import client as llm
from app.rag import repo_map
from app.retrieval import bm25, hybrid

class State(TypedDict, total=False):
    repo_id: int
    repo_name: str
    question: str
    history: list
    standalone: str
    overview: bool
    chunks: list
    answer: str

OVERVIEW = re.compile(r"\b(architecture|overview|structure|organi[sz]ed|tech stack|folder|director(y|ies)|high.level|main components|"
                      r"what (does|is) (this|the) (project|repo|repository|app|application|codebase)|explain (this|the) (project|repo|repository|app|application|codebase)|how is .{0,30} built)\b", re.I)
CITE = re.compile(r"([\w@./\-]+\.\w+):(\d+)(?:\s*[-–]\s*(\d+))?")

def rewrite(s: State):
    """Chat memory: turn a follow-up like 'explain that more' into a standalone question."""
    hist = s.get("history") or []
    if not hist:
        return {"standalone": s["question"]}
    convo = "\n".join(f"{h.get('role', 'user')}: {str(h.get('text', ''))[:600]}" for h in hist[-6:])
    prompt = ("Rewrite the user's last question as ONE standalone question about the codebase, using the conversation for context. "
              f"Output only the question.\n\nConversation:\n{convo}\n\nLast question: {s['question']}")
    try:
        lines = [l for l in llm.generate(prompt).strip().splitlines() if l.strip()]
        return {"standalone": lines[0].strip() if lines else s["question"]}
    except Exception:
        return {"standalone": s["question"]}

def _file_chunks(repo_id: int, question: str, limit: int = 8) -> list[dict]:
    """Fast-path when the user asks about a specific file path (e.g. 'Explain the file foo.py')."""
    paths = [m.group(1) for m in re.finditer(r"([\w@./\-]+\.\w+)", question)]
    if not paths:
        return []
    all_chunks = bm25.load_chunks(repo_id)
    matched = [c for c in all_chunks if any(c["file"] == p or c["file"].endswith("/" + p) for p in paths)]
    if not matched:
        return []
    matched.sort(key=lambda c: (c["file"], c["start_line"]))
    return [{**c, "score": 1.0} for c in matched[:limit]]

def retrieve(s: State):
    q = s["standalone"]
    ov = bool(OVERVIEW.search(q))
    direct = _file_chunks(s["repo_id"], q)
    if direct:
        return {"overview": ov, "chunks": direct}
    return {"overview": ov, "chunks": hybrid.hybrid_search(s["repo_id"], q, k=8 if ov else 6)}

def expand(s: State):
    """Dependency questions: also pull in code that CALLS the functions we found."""
    chunks = s["chunks"]
    names = {c["symbol"].split(".")[-1] for c in chunks[:3] if c["kind"] in ("function", "method", "component")}
    if not names:
        return {}
    have = {(c["file"], c["start_line"]) for c in chunks}
    extra = [{**c, "score": 0.0, "via": "caller"} for c in bm25.load_chunks(s["repo_id"])
             if (c["file"], c["start_line"]) not in have and names & set(c.get("calls", []))][:3]
    return {"chunks": chunks + extra}

PROMPT = """You are CodeMind, an assistant that explains a GitHub repository to developers.
Answer the question using ONLY the material below. Be clear and concise (short paragraphs or bullets; use markdown).
When you mention code, cite it exactly as [path:start-end] using the path and line numbers from the section headers.
If the material does not contain the answer, say what is missing instead of guessing.

Repository: {repo}
{history_block}Question: {question}
{map_block}
Code sections:
{context}
"""

def answer(s: State):
    ctx = "\n".join(f"### {c['file']}:{c['start_line']}-{c['end_line']}  ({c['symbol']})\n```\n{c['text'][:1500]}\n```" for c in s["chunks"])
    hist = s.get("history") or []
    history_block = ("Conversation so far:\n" + "\n".join(f"{h.get('role')}: {str(h.get('text', ''))[:500]}" for h in hist[-4:]) + "\n\n") if hist else ""
    map_block = ("\nRepository map (use for the big picture):\n" + repo_map.load_map(s["repo_id"]) + "\n") if s.get("overview") else ""
    prompt = PROMPT.format(repo=s["repo_name"], question=s["question"], context=ctx, history_block=history_block, map_block=map_block)
    return {"answer": llm.generate(prompt)}

def used_chunks(answer_text: str, chunks: list[dict]) -> list[dict]:
    """Keep only the sections the answer actually cited."""
    cited = [(m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))) for m in CITE.finditer(answer_text)]
    used = [c for c in chunks if any((c["file"] == p or c["file"].endswith("/" + p) or p.endswith("/" + c["file"]))
                                     and a <= c["end_line"] and b >= c["start_line"] for p, a, b in cited)]
    if not used:
        used = [c for c in chunks if c["file"] in answer_text or c["file"].rsplit("/", 1)[-1] in answer_text]
    return used or chunks[:3]

_graph = None

def _build():
    from langgraph.graph import END, StateGraph
    g = StateGraph(State)
    for name, fn in (("rewrite", rewrite), ("retrieve", retrieve), ("expand", expand), ("answer", answer)):
        g.add_node(name, fn)
    g.set_entry_point("rewrite")
    g.add_edge("rewrite", "retrieve")
    g.add_edge("retrieve", "expand")
    g.add_edge("expand", "answer")
    g.add_edge("answer", END)
    return g.compile()

def run(repo, question: str, history: list | None = None) -> dict:
    global _graph
    if _graph is None:
        _graph = _build()
    out = _graph.invoke({"repo_id": repo.id, "repo_name": repo.full_name, "question": question, "history": history or []})
    used = used_chunks(out["answer"], out["chunks"])
    files = sorted({c["file"] for c in used})
    note = " Used the repository map for the big picture." if out.get("overview") else ""
    return {
        "answer": out["answer"],
        "explanation": f"Based on {len(used)} code section(s) in {len(files)} file(s): " + ", ".join(files[:6]) + "." + note,
        "citations": [{"file": c["file"], "start_line": c["start_line"], "end_line": c["end_line"], "snippet": c["text"][:700]} for c in used],
    }
