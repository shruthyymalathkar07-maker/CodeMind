from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.security import decode_token
from app.database.session import get_db
from app.models import User, Repository

bearer = HTTPBearer(auto_error=False)

def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)) -> User:
    username = decode_token(cred.credentials) if cred else None
    user = db.query(User).filter_by(username=username).first() if username else None
    if not user or not user.is_active:
        raise HTTPException(401, "Not authenticated")
    return user

def admin_user(user: User = Depends(current_user)) -> User:
    if not user.is_admin:
        raise HTTPException(403, "Admin only")
    return user

def get_repo(repo_id: int, db: Session = Depends(get_db), _: User = Depends(current_user)) -> Repository:
    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(404, "Repository not found")
    return repo
