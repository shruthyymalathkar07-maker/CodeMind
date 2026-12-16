from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    DATABASE_URL: str = "postgresql+psycopg2://codemind:codemind@localhost:5432/codemind"
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    CORS_ORIGINS: str = "http://localhost:5173"
    GITHUB_TOKEN: str = ""
    # --- LLM ---
    LLM_PROVIDER: str = "gemini"            # gemini | ollama
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-flash-latest"   # run `python list_gemini_models.py` to see yours
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5-coder:7b"
    # --- retrieval ---
    EMBEDDING_PROVIDER: str = "local"        # local (Sentence Transformers) | gemini (API - for small servers)
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    RERANK_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    USE_RERANKER: bool = True
    QDRANT_URL: str = ""                    # empty = built-in local mode (no server needed)
    QDRANT_API_KEY: str = ""                # needed for Qdrant Cloud
    QDRANT_PATH: str = "./qdrant_data"
    DATA_DIR: str = "./data"

settings = Settings()
