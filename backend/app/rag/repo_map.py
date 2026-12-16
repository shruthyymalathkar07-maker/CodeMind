"""Repo map: a compact overview (README + every file with its functions) so big-picture questions work."""
from app.database.session import SessionLocal
from app.models import RepoData

MAX_CHARS = 14000

def build_map(files: list[dict], symbols_by_file: dict[str, list[dict]]) -> str:
    readme = next((f for f in files if f["path"].lower().rsplit("/", 1)[-1].startswith("readme")), None)
    out = []
    if readme:
        out.append("README (excerpt):\n" + readme["content"][:1500].strip() + "\n")
    out.append("FILES AND THEIR FUNCTIONS/COMPONENTS:")
    total = sum(len(x) for x in out)
    paths = sorted(f["path"] for f in files)
    for i, p in enumerate(paths):
        syms = [s for s in symbols_by_file.get(p, []) if s["kind"] != "method"][:8]
        line = p + (" - " + ", ".join(f"{s['name']} ({s['kind']})" for s in syms) if syms else "")
        if total + len(line) > MAX_CHARS:
            out.append(f"... and {len(paths) - i} more files")
            break
        out.append(line)
        total += len(line) + 1
    return "\n".join(out)

def save_map(repo_id: int, text: str):
    with SessionLocal() as db:
        row = db.get(RepoData, repo_id)
        if not row:
            row = RepoData(repo_id=repo_id)
            db.add(row)
        row.map_text = text
        db.commit()

def load_map(repo_id: int) -> str:
    with SessionLocal() as db:
        row = db.get(RepoData, repo_id)
        return (row.map_text or "") if row else ""
