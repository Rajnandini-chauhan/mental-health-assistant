"""
Lightweight, fully-offline emotion and crisis detection.

Uses lexicon/pattern matching rather than a downloaded model so the project
runs with zero external dependencies beyond scikit-learn. This is a
reasonable approach for a portfolio project; in production you'd likely
swap this for a fine-tuned classifier (see README for notes on upgrading).

Crisis detection is intentionally conservative (prefers false positives over
false negatives) since missing a real crisis signal is far more costly than
an unnecessary check-in.
"""
from __future__ import annotations

import re

EMOTION_LEXICON: dict[str, list[str]] = {
    "anxious": [
        "anxious", "anxiety", "worried", "worry", "panic", "nervous", "on edge",
        "overwhelmed", "racing thoughts", "can't relax", "restless", "dread",
    ],
    "sad": [
        "sad", "depressed", "depression", "down", "hopeless", "empty", "numb",
        "crying", "cry", "lonely", "alone", "worthless", "miserable", "low",
    ],
    "angry": [
        "angry", "furious", "frustrated", "irritated", "mad", "resentful",
        "annoyed", "rage",
    ],
    "stressed": [
        "stressed", "stress", "burnt out", "burned out", "burnout", "exhausted",
        "overworked", "pressure", "deadline", "too much", "can't keep up",
    ],
    "tired": [
        "tired", "exhausted", "can't sleep", "insomnia", "no energy", "drained",
        "fatigued",
    ],
    "hopeful": [
        "better", "hopeful", "grateful", "proud", "excited", "looking forward",
        "improving", "good day", "happy",
    ],
}

# Conservative crisis phrase list. Detection is used only to route the user
# toward crisis resources immediately — never to withhold help or to
# diagnose. If detected, the chat response short-circuits to a stabilizing,
# resource-first message.
CRISIS_PATTERNS: list[str] = [
    r"\bkill myself\b",
    r"\bend my life\b",
    r"\bsuicid\w*\b",
    r"\bwant to die\b",
    r"\bdon'?t want to (be alive|live)\b",
    r"\bself[- ]?harm\b",
    r"\bhurt(ing)? myself\b",
    r"\bno reason to live\b",
    r"\bcan'?t go on\b",
    r"\bbetter off (dead|without me)\b",
]

_crisis_re = re.compile("|".join(CRISIS_PATTERNS), re.IGNORECASE)


def detect_crisis(text: str) -> bool:
    return bool(_crisis_re.search(text))


def detect_emotion(text: str) -> dict:
    """Returns the top detected emotion plus a full score breakdown."""
    lowered = text.lower()
    scores: dict[str, int] = {emotion: 0 for emotion in EMOTION_LEXICON}

    for emotion, phrases in EMOTION_LEXICON.items():
        for phrase in phrases:
            if phrase in lowered:
                scores[emotion] += 1

    top_emotion = max(scores, key=scores.get)
    if scores[top_emotion] == 0:
        top_emotion = "neutral"

    return {"emotion": top_emotion, "scores": scores}
