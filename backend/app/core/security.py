from datetime import datetime, timedelta, timezone
import bcrypt, jwt
from app.core.config import settings

def hash_password(p: str) -> str:
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()

def verify_password(p: str, h: str) -> bool:
    return bcrypt.checkpw(p.encode(), h.encode())

def create_token(sub: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": sub, "exp": exp}, settings.SECRET_KEY, algorithm="HS256")

def decode_token(t: str) -> str | None:
    try:
        return jwt.decode(t, settings.SECRET_KEY, algorithms=["HS256"]).get("sub")
    except jwt.PyJWTError:
        return None
