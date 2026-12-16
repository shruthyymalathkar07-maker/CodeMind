"""Run:  python list_gemini_models.py   -> prints the model names your key can use. Put one in .env as GEMINI_MODEL=..."""
import httpx
from app.core.config import settings

r = httpx.get("https://generativelanguage.googleapis.com/v1beta/models",
              params={"key": settings.GEMINI_API_KEY, "pageSize": 200}, timeout=30)
r.raise_for_status()
for m in r.json().get("models", []):
    if "generateContent" in m.get("supportedGenerationMethods", []):
        print(m["name"].replace("models/", ""))
