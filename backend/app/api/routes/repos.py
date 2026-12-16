from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.api.deps import current_user, get_repo
from app.database.session import get_db
from app.models import Repository, User
from app.schemas.schemas import RepoConnect, RepoOut
from app.rag import indexer
from app.services import github_service as gh

router = APIRouter(prefix="/repos", tags=["repos"])

@router.post("/connect", response_model=RepoOut)
def connect(body: RepoConnect, background: BackgroundTasks, db: Session = Depends(get_db), user: User = Depends(current_user)):
    full = gh.parse_repo(body.url)
    branch = gh.default_branch(full)   # also validates access
    repo = db.query(Repository).filter_by(full_name=full).first()
    if not repo:
        repo = Repository(full_name=full, branch=branch, connected_by=user.id)
        db.add(repo)
    repo.branch = branch
    start = repo.index_status != "indexing"
    if start:
        repo.index_status = "indexing"
    db.commit(); db.refresh(repo)
    if start:   # index in the background so the page responds immediately
        background.add_task(indexer.index_repository, repo.id, repo.full_name, repo.branch)
    return repo

@router.get("", response_model=list[RepoOut])
def list_repos(db: Session = Depends(get_db), _: User = Depends(current_user)):
    return db.query(Repository).order_by(Repository.id.desc()).all()

@router.get("/current", response_model=RepoOut | None)
def current(db: Session = Depends(get_db), _: User = Depends(current_user)):
    return db.query(Repository).order_by(Repository.id.desc()).first()

@router.get("/{repo_id}/tree")
def tree(repo: Repository = Depends(get_repo)):
    return {"files": gh.list_files(repo.full_name, repo.branch)}

@router.get("/{repo_id}/file")
def file(path: str, repo: Repository = Depends(get_repo)):
    return {"path": path, "content": gh.read_file(repo.full_name, repo.branch, path)}

@router.get("/{repo_id}/index-status")
def index_status(repo: Repository = Depends(get_repo)):
    m = indexer.read_meta(repo.id)
    return {"status": repo.index_status, "stage": m.get("stage", ""), "files": m.get("files", 0), "chunks": m.get("chunks", 0), "error": m.get("error", "")}

@router.post("/{repo_id}/index", response_model=RepoOut)
def reindex(background: BackgroundTasks, db: Session = Depends(get_db), repo: Repository = Depends(get_repo)):
    if repo.index_status != "indexing":
        repo.index_status = "indexing"; db.commit(); db.refresh(repo)
        background.add_task(indexer.index_repository, repo.id, repo.full_name, repo.branch)
    return repo
