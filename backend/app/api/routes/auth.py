import time
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.api.deps import current_user
from app.core.security import create_token, hash_password, verify_password
from app.database.session import get_db
from app.models import User
from app.schemas.schemas import CodeIn, LoginIn, OwnerUpdateIn, SetupIn, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])
FAILS: dict[str, list[float]] = defaultdict(list)   # simple in-memory brute-force guard

def _owner(db: Session) -> User | None:
    return db.query(User).filter(User.is_admin.is_(True)).order_by(User.id).first()

def _token_response(user: User):
    return {"access_token": create_token(user.username), "token_type": "bearer", "user": UserOut.model_validate(user)}

def _check_code(request: Request, db: Session, code: str) -> User:
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    FAILS[ip] = [t for t in FAILS[ip] if now - t < 900]
    if len(FAILS[ip]) >= 5:
        raise HTTPException(429, "Too many attempts. Try again in a few minutes.")
    owner = _owner(db)
    if not owner or not owner.secret_code_hash or not verify_password(code, owner.secret_code_hash):
        FAILS[ip].append(now)
        raise HTTPException(403, "Invalid secret code")
    return owner

@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=body.username).first()
    if not user or not user.is_active or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid username or password")
    return _token_response(user)

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user

@router.get("/setup-status")
def setup_status(db: Session = Depends(get_db)):
    return {"owner_exists": _owner(db) is not None}

@router.post("/setup")
def setup(body: SetupIn, db: Session = Depends(get_db)):
    """First-time company setup. Works exactly once; afterwards it is closed."""
    if _owner(db):
        raise HTTPException(403, "Account already created")
    if len(body.username.strip()) < 3 or len(body.password) < 6 or len(body.secret_code) < 4:
        raise HTTPException(400, "Username min 3, password min 6, secret code min 4 characters")
    u = User(username=body.username.strip(), password_hash=hash_password(body.password),
             is_admin=True, secret_code_hash=hash_password(body.secret_code))
    db.add(u)
    if u.username != "demo" and not db.query(User).filter_by(username="demo").first():
        db.add(User(username="demo", password_hash=hash_password("demo123"), is_admin=False))
    db.commit(); db.refresh(u)
    return _token_response(u)

@router.post("/owner/verify")
def verify_code(body: CodeIn, request: Request, db: Session = Depends(get_db)):
    _check_code(request, db, body.secret_code)
    return {"ok": True}

@router.post("/owner/update")
def owner_update(body: OwnerUpdateIn, request: Request, db: Session = Depends(get_db)):
    owner = _check_code(request, db, body.secret_code)
    if body.new_username and body.new_username.strip() != owner.username:
        name = body.new_username.strip()
        if len(name) < 3:
            raise HTTPException(400, "Username min 3 characters")
        if db.query(User).filter_by(username=name).first():
            raise HTTPException(409, "Username already taken")
        owner.username = name
    if body.new_password:
        if len(body.new_password) < 6:
            raise HTTPException(400, "Password min 6 characters")
        owner.password_hash = hash_password(body.new_password)
    db.commit()
    return {"ok": True, "username": owner.username}
