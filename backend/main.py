import time
from contextlib import asynccontextmanager
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import admin, auth, chat, dashboard, repos
from app.core.config import settings
from app.core.security import hash_password
from app.database.session import Base, SessionLocal, engine
from app.models import Repository, User

@asynccontextmanager
async def lifespan(_: FastAPI):
    for _i in range(30):   # wait for the database to accept connections
        try:
            Base.metadata.create_all(engine)
            break
        except Exception:
            time.sleep(2)
    else:
        raise RuntimeError("Could not connect to the database - check DATABASE_URL")
    with SessionLocal() as db:   # a restart can interrupt indexing; mark those so they can be re-run
        db.query(Repository).filter(Repository.index_status == "indexing").update({"index_status": "failed"})
        if not db.query(User).filter_by(username="demo").first():
            db.add(User(username="demo", password_hash=hash_password("demo123"), is_admin=False))
        db.commit()
    yield   # no default admin: the first company person creates the owner account in the UI

app = FastAPI(title="CodeMind API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[o.strip().rstrip("/") for o in settings.CORS_ORIGINS.split(",") if o.strip()], allow_methods=["*"], allow_headers=["*"])
api = APIRouter(prefix="/api")
for r in (auth, admin, repos, chat, dashboard):
    api.include_router(r.router)
app.include_router(api)

@app.get("/health")
def health():
    return {"status": "ok"}
