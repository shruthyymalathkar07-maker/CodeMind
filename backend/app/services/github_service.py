"""GitHub API access. Add GITHUB_TOKEN in .env (needed for private repos / higher rate limits)."""
import re
import httpx
from fastapi import HTTPException
from app.core.config import settings

API = "https://api.github.com"
CODE_EXT = {".py",".js",".jsx",".ts",".tsx",".java",".go",".rs",".c",".cpp",".h",".cs",".rb",".php",".html",".css",".json",".yml",".yaml",".md",".sql",".sh",".kt",".swift"}

def _headers():
    h = {"Accept": "application/vnd.github+json"}
    if settings.GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return h

def _get(path: str, **kw):
    try:
        r = httpx.get(f"{API}{path}", headers={**_headers(), **kw.pop("headers", {})}, timeout=30, **kw)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"GitHub unreachable: {e}")
    if r.status_code == 404:
        raise HTTPException(404, "Repository/file not found (or token lacks access)")
    if r.status_code in (401, 403):
        raise HTTPException(502, "GitHub rejected the request (check GITHUB_TOKEN / rate limit)")
    r.raise_for_status()
    return r

def parse_repo(url: str) -> str:
    m = re.search(r"(?:github\.com[/:])?([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", url.strip())
    if not m:
        raise HTTPException(400, "Use a GitHub URL or 'owner/repo'")
    return f"{m.group(1)}/{m.group(2)}"

def default_branch(full_name: str) -> str:
    return _get(f"/repos/{full_name}").json().get("default_branch", "main")

def list_files(full_name: str, branch: str) -> list[dict]:
    data = _get(f"/repos/{full_name}/git/trees/{branch}", params={"recursive": "1"}).json()
    return [{"path": t["path"], "size": t.get("size", 0)} for t in data.get("tree", []) if t["type"] == "blob"]

def read_file(full_name: str, branch: str, path: str) -> str:
    r = _get(f"/repos/{full_name}/contents/{path}", params={"ref": branch}, headers={"Accept": "application/vnd.github.raw+json"})
    return r.text
