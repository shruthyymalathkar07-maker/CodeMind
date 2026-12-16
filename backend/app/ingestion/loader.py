"""Step 1 - Ingestion: download a repo's source files from GitHub, skipping junk."""
from concurrent.futures import ThreadPoolExecutor
from app.services import github_service as gh

SKIP_DIRS = {"node_modules", ".git", "dist", "build", "__pycache__", "venv", ".venv", ".next", "coverage", "vendor", ".idea", ".vscode"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock", "composer.lock"}
TEXT_EXT = {".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".java", ".go", ".rs", ".c", ".cpp", ".h", ".cs", ".rb", ".php",
            ".html", ".css", ".scss", ".json", ".md", ".yml", ".yaml", ".sql", ".sh", ".kt", ".swift", ".vue", ".toml", ".env.example"}
MAX_FILE_BYTES, MAX_FILES = 150_000, 600

def _wanted(f: dict) -> bool:
    parts = f["path"].split("/")
    name = parts[-1]
    if any(p in SKIP_DIRS for p in parts[:-1]) or name in SKIP_FILES or name.endswith((".min.js", ".min.css")):
        return False
    ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in TEXT_EXT and name not in {"Dockerfile", "Makefile"}:
        return False
    return f.get("size", 0) <= MAX_FILE_BYTES

def load_repository(full_name: str, branch: str) -> list[dict]:
    files = [f for f in gh.list_files(full_name, branch) if _wanted(f)][:MAX_FILES]
    def fetch(f):
        try:
            return {"path": f["path"], "content": gh.read_file(full_name, branch, f["path"])}
        except Exception:
            return None
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(fetch, files))
    return [o for o in out if o and o["content"].strip()]
