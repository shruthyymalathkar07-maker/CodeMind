# CodeMind
AI-powered codebase intelligence for company staff.

## Run (Docker)
    cp .env.example .env      # add GITHUB_TOKEN, SECRET_KEY, etc.
    docker compose up --build
Open http://localhost:5173 — first visit: open Login → **Create account** to set the owner username, password and secret code. API docs: http://localhost:8000/docs

## Run (without Docker)
    docker compose up postgres qdrant -d
    cd backend && pip install -r requirements.txt && cp ../.env.example .env   # add DATABASE_URL=postgresql+psycopg2://codemind:codemind@localhost:5432/codemind
    uvicorn main:app --reload
    cd frontend && npm install && npm run dev

## Flow
Welcome video (Skip) → logo animation → Login (staff only) → Repository → Explorer / Chat / Search / Dashboard

## Staff accounts (no public sign-up)
The owner logs in, then uses `POST /api/admin/users` (http://localhost:8000/docs → Authorize) to create employee logins.

## What is done vs. yours to do
Done: UI, JWT auth, staff management, GitHub tree/file fetch, dashboard stats, all frontend↔backend wiring.
Yours: put keys in `.env`, then fill the RAG modules (ingestion → parsing → chunking → embeddings → retrieval → llm → workflows).
Only `backend/app/rag/pipeline.py` needs to return the shapes documented there; the frontend already renders them.

## RAG pipeline (how it works)
Connect a repo -> background indexing: `ingestion` (GitHub files) -> `parsing` (Python ast + Tree-sitter) -> `chunking` ->
`embeddings` (Sentence Transformers) -> Qdrant (vectors) + BM25 (keywords). A question runs a LangGraph flow:
`retrieve` (hybrid search + cross-encoder rerank) -> `expand` (find callers) -> `answer` (Gemini/Ollama, with citations).
Set `GEMINI_API_KEY` (free key from aistudio.google.com) in `backend/.env`. If the model name is rejected, run
`python list_gemini_models.py` and put a listed name in `GEMINI_MODEL`.

## Deploy on Render (free demo)
1. Push this repo to GitHub. 2. Create a free Qdrant Cloud cluster (cloud.qdrant.io) and copy its URL + API key.
3. Render dashboard -> New -> Blueprint -> pick this repo (it reads `render.yaml`) and fill the secret values:
   `GITHUB_TOKEN`, `GEMINI_API_KEY`, `QDRANT_URL`, `QDRANT_API_KEY`; leave `CORS_ORIGINS` / `VITE_API_URL` for step 4.
4. After the first deploy: set the API's `CORS_ORIGINS` to the website URL (no trailing slash), set the website's
   `VITE_API_URL` to `https://<api-host>/api`, then redeploy the website.
5. Open the website and create the owner account immediately (the first visitor becomes the owner).
Free-tier notes: services sleep after 15 idle minutes (about 1 minute to wake) and the free Postgres expires after 30 days.
