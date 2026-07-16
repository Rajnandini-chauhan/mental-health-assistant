# Companion — Mental Health Assistant (RAG chatbot)

A supportive chat assistant with conversation memory, emotion detection, a
retrieval-augmented knowledge base, and resource recommendations. No
authentication, no Docker — just a FastAPI backend and a React frontend you
can run locally.

```
mental-health-assistant/
├── backend/                 FastAPI app
│   ├── main.py               API routes
│   ├── rag.py                TF-IDF retrieval over the knowledge base
│   ├── emotion.py            emotion + crisis detection (lexicon-based)
│   ├── memory.py             conversation memory (SQLite-backed)
│   ├── responder.py          response generation (template + optional Claude)
│   ├── knowledge_base/       markdown source docs for RAG
│   ├── requirements.txt
│   └── .env.example
└── frontend/                 React (Vite) app
    ├── src/
    │   ├── App.jsx
    │   ├── components/        Header (emotion orb), Sidebar, ChatPanel, MessageBubble
    │   └── styles/
    └── package.json
```

## How it works

- **RAG**: `backend/knowledge_base/*.md` holds short articles on anxiety,
  depression, stress, sleep, and general coping. Each `##` section becomes a
  retrievable chunk. `rag.py` builds a TF-IDF index over these chunks (fully
  offline, no model download needed) and retrieves the most relevant ones for
  each message.
- **Emotion detection**: `emotion.py` uses lexicon matching to classify the
  message into one of: anxious, sad, angry, stressed, tired, hopeful, neutral
  — plus a separate, conservative **crisis** check that always short-circuits
  to crisis resources (988, Crisis Text Line, findahelpline.com) rather than
  a normal reply.
- **Conversation memory**: each session's messages are stored in a local
  SQLite file (`backend/conversations.db`, created automatically) and the
  last few turns are fed back in as context.
- **Response generation**: works out of the box with zero API keys, using a
  template generator that still weaves in the RAG-retrieved content. If you
  set `ANTHROPIC_API_KEY` (see below), it upgrades automatically to real
  Claude-generated responses grounded in the same retrieved context — no
  code changes needed.

## Running it

### 1. Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp .env.example .env   # optionally add your ANTHROPIC_API_KEY inside
uvicorn main:app --reload --port 8000
```

The API is now at `http://localhost:8000`. Try `GET /api/health`.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://localhost:5173`). The Vite dev
server proxies `/api/*` to `http://localhost:8000`, so both need to be
running.

### 3. (Optional) Enable real LLM-generated responses

Get an API key from the Anthropic Console, then either:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

or add it to `backend/.env` and load it (e.g. `python-dotenv`, already in
requirements — add `from dotenv import load_dotenv; load_dotenv()` near the
top of `main.py` if you want `.env` to be picked up automatically). Restart
the backend. Responses will now come from Claude, grounded in the same
retrieved knowledge base chunks, and `generated_by` in the API response will
say `"claude"` instead of `"template"`.

## Extending this into something more "production"

This project deliberately skips auth and Docker per your request, but here's
the natural next-step path if you want to push it further for a portfolio:

- **Better retrieval**: swap the TF-IDF vectorizer in `rag.py` for a real
  sentence-embedding model (e.g. `sentence-transformers/all-MiniLM-L6-v2`)
  and a proper vector store (Chroma, FAISS, or pgvector) — the rest of the
  RAG pipeline (`search()` interface) stays the same.
- **Better emotion detection**: replace the lexicon in `emotion.py` with a
  fine-tuned classifier (e.g. a small DistilBERT fine-tuned on GoEmotions).
- **Deployment**: containerize with Docker, add a Postgres database instead
  of SQLite, and put the frontend behind a CDN (Vercel/Netlify) with the API
  on a small VPS or Render/Fly.io.
- **Auth**: add session-based auth (e.g. JWT + a users table) so
  conversations are tied to real accounts instead of anonymous session IDs.

## Safety notes

This is a portfolio/demo project. It is **not** a substitute for professional
mental health care, and the crisis-detection logic is a simple keyword
matcher — good enough to demonstrate the pattern, not something to rely on
for real safety-critical use without significant hardening and review by
people with relevant clinical and safety expertise.
