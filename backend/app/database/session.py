from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

def _db_url(u: str) -> str:
    for old in ("postgres://", "postgresql://"):          # hosts like Render hand out these; SQLAlchemy needs a driver name
        if u.startswith(old):
            return "postgresql+psycopg2://" + u[len(old):]
    return u

engine = create_engine(_db_url(settings.DATABASE_URL), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
