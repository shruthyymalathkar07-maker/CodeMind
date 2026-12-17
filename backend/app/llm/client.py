"""LLM via LangChain: Gemini (free key) or Ollama (local). Switch with LLM_PROVIDER in .env."""
import time
from fastapi import HTTPException
from app.core.config import settings

GEMINI_FALLBACKS = ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-flash-lite")

def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p if isinstance(p, str) else p.get("text", "") for p in content if isinstance(p, (str, dict)))
    return str(content)

def _is_retryable_or_missing(msg: str) -> bool:
    low = msg.lower()
    return any(tok in low for tok in ("503", "unavailable", "overloaded", "429", "resource_exhausted", "404", "not found"))

def _invoke_gemini(prompt: str) -> str:
    if not settings.GEMINI_API_KEY:
        raise HTTPException(400, "GEMINI_API_KEY is missing in backend/.env (then restart the backend).")
    from langchain_google_genai import ChatGoogleGenerativeAI
    candidates = list(dict.fromkeys([settings.GEMINI_MODEL, *GEMINI_FALLBACKS]))
    last_exc = None
    for idx, model_name in enumerate(candidates):
        try:
            llm = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0.2,
                timeout=30,
                max_retries=2,
            )
            return _text(llm.invoke(prompt).content)
        except Exception as e:
            last_exc = e
            if idx < len(candidates) - 1 and _is_retryable_or_missing(str(e)):
                time.sleep(1)
                continue
            raise
    raise last_exc

def generate(prompt: str) -> str:
    provider = settings.LLM_PROVIDER.lower()
    try:
        if provider == "ollama":
            from langchain_ollama import ChatOllama
            llm = ChatOllama(model=settings.OLLAMA_MODEL, base_url=settings.OLLAMA_URL, temperature=0.2)
            return _text(llm.invoke(prompt).content)
        return _invoke_gemini(prompt)
    except HTTPException:
        raise
    except ImportError as e:
        raise HTTPException(500, f"Missing package ({e}). Run: pip install -r requirements.txt")
    except Exception as e:
        msg = str(e)
        low = msg.lower()
        if "429" in msg or "resource_exhausted" in low:
            raise HTTPException(429, "Free-tier limit reached. Wait a minute and ask again.")
        if "503" in msg or "unavailable" in low or "overloaded" in low:
            raise HTTPException(503, "AI model is temporarily busy due to high demand. Please try again in a few seconds.")
        if "timeout" in low or "timed out" in low:
            raise HTTPException(504, "LLM request timed out. Please try again.")
        if "404" in msg or "not found" in low:
            raise HTTPException(502, f"Model '{settings.GEMINI_MODEL}' not found. Run `python list_gemini_models.py` and set GEMINI_MODEL in .env.")
        raise HTTPException(502, f"LLM error: {msg[:300]}")
