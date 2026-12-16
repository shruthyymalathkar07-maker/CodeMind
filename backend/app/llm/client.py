"""LLM via LangChain: Gemini (free key) or Ollama (local). Switch with LLM_PROVIDER in .env."""
from fastapi import HTTPException
from app.core.config import settings

def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p if isinstance(p, str) else p.get("text", "") for p in content if isinstance(p, (str, dict)))
    return str(content)

def generate(prompt: str) -> str:
    provider = settings.LLM_PROVIDER.lower()
    try:
        if provider == "ollama":
            from langchain_ollama import ChatOllama
            llm = ChatOllama(model=settings.OLLAMA_MODEL, base_url=settings.OLLAMA_URL, temperature=0.2)
        else:
            if not settings.GEMINI_API_KEY:
                raise HTTPException(400, "GEMINI_API_KEY is missing in backend/.env (then restart the backend).")
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0.2,
                timeout=30,
                max_retries=1,
            )
        return _text(llm.invoke(prompt).content)
    except HTTPException:
        raise
    except ImportError as e:
        raise HTTPException(500, f"Missing package ({e}). Run: pip install -r requirements.txt")
    except Exception as e:
        msg = str(e)
        if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
            raise HTTPException(429, "Free-tier limit reached. Wait a minute and ask again.")
        if "timeout" in msg.lower() or "timed out" in msg.lower():
            raise HTTPException(504, "LLM request timed out. Please try again.")
        if "404" in msg or "not found" in msg.lower():
            raise HTTPException(502, f"Model '{settings.GEMINI_MODEL}' not found. Run `python list_gemini_models.py` and set GEMINI_MODEL in .env.")
        raise HTTPException(502, f"LLM error: {msg[:300]}")
