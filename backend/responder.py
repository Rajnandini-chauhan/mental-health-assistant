"""
Response generation.

Three layers, in order:
1. Crisis check — if triggered, always short-circuits to stabilizing,
   resource-first content. Never skipped, never overridden by the LLM path.
2. RAG retrieval — pulls relevant knowledge base chunks for the message.
3. Generation — either:
   a) Claude API (if ANTHROPIC_API_KEY is set in the environment), grounded
      in the retrieved chunks and recent conversation history, or
   b) a fully offline template-based fallback that still uses the retrieved
      knowledge, so the app works with zero API keys configured.

Nothing here diagnoses the user or claims to replace professional care —
by design, templates and the LLM system prompt both stay in a supportive,
non-diagnostic register.
"""
from __future__ import annotations

import os

from emotion import detect_crisis, detect_emotion
from rag import knowledge_base

CRISIS_RESPONSE = {
    "response": (
        "It sounds like things feel really heavy right now, and I'm glad you said something. "
        "I'm not able to provide crisis support myself, but real help is available right now:\n\n"
        "• **US: 988** — call or text the Suicide & Crisis Lifeline, 24/7\n"
        "• **US: Text HOME to 741741** — Crisis Text Line\n"
        "• **International:** https://findahelpline.com lists hotlines by country\n\n"
        "If you're in immediate danger, please contact local emergency services. "
        "You don't have to go through this alone — is there someone nearby you trust who could stay with you right now?"
    ),
    "emotion": "crisis",
    "sources": [],
    "resources": [
        {"name": "988 Suicide & Crisis Lifeline (US)", "contact": "Call or text 988"},
        {"name": "Crisis Text Line (US)", "contact": "Text HOME to 741741"},
        {"name": "Find a Helpline (International)", "contact": "https://findahelpline.com"},
    ],
    "emotion_scores": None,
    "generated_by": "crisis_protocol",
}

RESOURCE_MAP = {
    "anxious": [{"name": "Anxiety and Depression Association of America", "contact": "https://adaa.org"}],
    "sad": [{"name": "National Alliance on Mental Illness (NAMI) Helpline", "contact": "1-800-950-6264"}],
    "stressed": [{"name": "MindTools stress management guides", "contact": "https://mindtools.com"}],
    "tired": [{"name": "Sleep Foundation", "contact": "https://sleepfoundation.org"}],
    "angry": [{"name": "NAMI Helpline", "contact": "1-800-950-6264"}],
    "hopeful": [],
    "neutral": [],
}

EMPATHETIC_OPENERS = {
    "anxious": "That sounds really stressful to be carrying around.",
    "sad": "I'm sorry you're feeling this way — that sounds heavy.",
    "angry": "That sounds genuinely frustrating.",
    "stressed": "It sounds like you've got a lot on your plate right now.",
    "tired": "Running on empty like that is really hard.",
    "hopeful": "That's good to hear.",
    "neutral": "Thanks for sharing that.",
}

FOLLOW_UPS = {
    "anxious": "What does the worry feel like it's centered on right now?",
    "sad": "How long has it been feeling this way?",
    "angry": "What happened that brought this on?",
    "stressed": "What's the biggest thing on your plate right now?",
    "tired": "Has anything been getting in the way of rest lately?",
    "hopeful": "What's been helping?",
    "neutral": "What's on your mind?",
}


def _template_response(message: str, emotion: str, chunks: list[dict]) -> str:
    opener = EMPATHETIC_OPENERS.get(emotion, EMPATHETIC_OPENERS["neutral"])
    parts = [opener]

    if chunks:
        top = chunks[0]
        parts.append(f"Something that sometimes helps with this — {top['heading'].lower()}: {top['text']}")

    parts.append(FOLLOW_UPS.get(emotion, FOLLOW_UPS["neutral"]))
    return " ".join(parts)


def _llm_response(message: str, emotion: str, chunks: list[dict], history: list[dict]) -> str | None:
    """Attempts a Claude-generated response grounded in retrieved chunks.
    Returns None (caller falls back to template) if no API key is configured
    or the call fails for any reason.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)

        context_block = "\n\n".join(f"[{c['heading']}] {c['text']}" for c in chunks) or "No specific matching resource found."

        system_prompt = (
            "You are a warm, supportive mental health companion chatbot. You are NOT a therapist "
            "and must not diagnose conditions or claim to replace professional care. Keep responses "
            "to 2-4 sentences: validate the feeling, optionally weave in ONE relevant idea from the "
            "provided context in your own words, and end with a gentle, open follow-up question. "
            "Never be clinical or lecture-y. If the user's message suggests they are in crisis, do not "
            "respond normally — that is handled separately.\n\n"
            f"Relevant knowledge base context:\n{context_block}"
        )

        conversation = []
        for turn in history[-6:]:
            role = "user" if turn["role"] == "user" else "assistant"
            conversation.append({"role": role, "content": turn["content"]})
        conversation.append({"role": "user", "content": message})

        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            system=system_prompt,
            messages=conversation,
        )
        return "".join(block.text for block in resp.content if block.type == "text").strip()
    except Exception:
        return None


def generate_reply(message: str, history: list[dict]) -> dict:
    if detect_crisis(message):
        return CRISIS_RESPONSE

    emotion_info = detect_emotion(message)
    emotion = emotion_info["emotion"]
    chunks = knowledge_base.search(message, top_k=2)

    reply_text = _llm_response(message, emotion, chunks, history)
    used_llm = reply_text is not None
    if not used_llm:
        reply_text = _template_response(message, emotion, chunks)

    return {
        "response": reply_text,
        "emotion": emotion,
        "emotion_scores": emotion_info["scores"],
        "sources": [{"heading": c["heading"], "topic": c["topic"], "score": c["score"]} for c in chunks],
        "resources": RESOURCE_MAP.get(emotion, []),
        "generated_by": "claude" if used_llm else "template",
    }
