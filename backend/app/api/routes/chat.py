from fastapi import APIRouter, Depends
from app.api.deps import get_repo, current_user
from app.models import Repository, User
from app.rag import pipeline
from app.schemas.schemas import ChatIn, SearchIn
from app.database.session import get_db
from sqlalchemy.orm import Session
from fastapi import HTTPException

router = APIRouter(tags=["chat"])

def _repo(db: Session, repo_id: int) -> Repository:
    r = db.get(Repository, repo_id)
    if not r:
        raise HTTPException(404, "Repository not found")
    return r

@router.post("/chat")
def chat(body: ChatIn, db: Session = Depends(get_db), _: User = Depends(current_user)):
    return pipeline.answer_question(_repo(db, body.repo_id), body.question, body.history)

@router.post("/search")
def search(body: SearchIn, db: Session = Depends(get_db), _: User = Depends(current_user)):
    return {"results": pipeline.search_code(_repo(db, body.repo_id), body.query)}
