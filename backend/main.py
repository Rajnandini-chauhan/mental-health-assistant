"""
Mental Health Assistant — FastAPI backend.

Endpoints:
  POST   /api/chat                  -> send a message, get a reply
  GET    /api/sessions/{id}/history -> full conversation history
  DELETE /api/sessions/{id}         -> clear a session
  GET    /api/health                -> health check

Run:
  uvicorn main:app --reload --port 8000

No authentication — sessions are plain client-generated UUIDs. This is a
portfolio project, not a production deployment; do not use as-is for
anything storing real sensitive user data at scale.
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import memory
from responder import generate_reply

app = FastAPI(title="Mental Health Assistant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend's origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    response: str
    emotion: str
    emotion_scores: dict | None = None
    sources: list[dict]
    resources: list[dict]
    generated_by: str


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    history = memory.get_history(req.session_id)
    result = generate_reply(message, history)

    memory.add_message(req.session_id, "user", message)
    memory.add_message(req.session_id, "assistant", result["response"], emotion=result["emotion"])

    return result


@app.get("/api/sessions/{session_id}/history")
def get_history(session_id: str):
    return {"session_id": session_id, "messages": memory.get_history(session_id, limit=1000)}


@app.delete("/api/sessions/{session_id}")
def clear_session(session_id: str):
    memory.clear_session(session_id)
    return {"status": "cleared", "session_id": session_id}
