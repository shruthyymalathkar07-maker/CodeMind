from collections import Counter
from fastapi import APIRouter, Depends
from app.api.deps import get_repo
from app.models import Repository
from app.services import github_service as gh

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
LANG = {".py":"Python",".js":"JavaScript",".jsx":"JavaScript",".ts":"TypeScript",".tsx":"TypeScript",".java":"Java",".go":"Go",".rs":"Rust",
        ".c":"C",".cpp":"C++",".cs":"C#",".rb":"Ruby",".php":"PHP",".html":"HTML",".css":"CSS",".json":"JSON",".md":"Markdown",".sql":"SQL"}

@router.get("/{repo_id}")
def dashboard(repo: Repository = Depends(get_repo)):
    files = gh.list_files(repo.full_name, repo.branch)
    langs = Counter(LANG.get("." + f["path"].rsplit(".", 1)[-1].lower(), "Other") for f in files if "." in f["path"])
    total = sum(langs.values()) or 1
    dirs = Counter(f["path"].split("/")[0] for f in files if "/" in f["path"])
    folders = {f["path"].rsplit("/", 1)[0] for f in files if "/" in f["path"]}
    return {
        "total_files": len(files), "total_folders": len(folders), "index_status": repo.index_status,
        "languages": [{"name": k, "percent": round(v * 100 / total, 1)} for k, v in langs.most_common(6)],
        "top_dirs": [{"name": k, "files": v} for k, v in dirs.most_common(6)] or [{"name": "(root)", "files": len(files)}],
    }
