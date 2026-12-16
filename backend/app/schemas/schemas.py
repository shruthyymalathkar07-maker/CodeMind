from pydantic import BaseModel

class LoginIn(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    is_admin: bool
    model_config = {"from_attributes": True}

class UserCreate(BaseModel):
    username: str
    password: str
    is_admin: bool = False

class RepoConnect(BaseModel):
    url: str

class RepoOut(BaseModel):
    id: int
    full_name: str
    branch: str
    index_status: str
    model_config = {"from_attributes": True}

class ChatIn(BaseModel):
    repo_id: int
    question: str
    history: list[dict] = []

class SearchIn(BaseModel):
    repo_id: int
    query: str

class SetupIn(BaseModel):
    username: str
    password: str
    secret_code: str

class CodeIn(BaseModel):
    secret_code: str

class OwnerUpdateIn(BaseModel):
    secret_code: str
    new_username: str | None = None
    new_password: str | None = None
