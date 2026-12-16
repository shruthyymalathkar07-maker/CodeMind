from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import admin_user
from app.core.security import hash_password
from app.database.session import get_db
from app.models import User
from app.schemas.schemas import UserCreate, UserOut

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(admin_user)])

@router.post("/users", response_model=UserOut)
def create_user(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter_by(username=body.username).first():
        raise HTTPException(409, "Username already exists")
    u = User(username=body.username, password_hash=hash_password(body.password), is_admin=False)
    db.add(u); db.commit(); db.refresh(u)
    return u

@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()

@router.delete("/users/{user_id}")
def deactivate(user_id: int, db: Session = Depends(get_db)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "Not found")
    u.is_active = False; db.commit()
    return {"ok": True}
