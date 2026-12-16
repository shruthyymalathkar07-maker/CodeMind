from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from app.database.session import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    secret_code_hash = Column(String(128), nullable=True)  # only set for the owner
    created_at = Column(DateTime, default=datetime.utcnow)

class Repository(Base):
    __tablename__ = "repositories"
    id = Column(Integer, primary_key=True)
    full_name = Column(String(200), nullable=False)      # owner/repo
    branch = Column(String(100), default="main")
    index_status = Column(String(30), default="not_indexed")  # not_indexed | indexing | ready
    connected_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

class RepoData(Base):
    """Search data kept in the database (not local files) so it survives restarts on hosts with temporary disks."""
    __tablename__ = "repo_data"
    repo_id = Column(Integer, primary_key=True)
    chunks_json = Column(Text)
    map_text = Column(Text)
