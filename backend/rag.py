"""
Retrieval-Augmented Generation (RAG) module.

Loads the local knowledge base (markdown files), splits each into section-level
chunks, and builds a TF-IDF index for semantic-ish retrieval that runs fully
offline (no external model downloads required).

To upgrade to real embeddings later, swap `TfidfVectorizer` for a sentence
embedding model (e.g. `sentence-transformers`) and cosine-similarity search
stays exactly the same — only `_vectorize` changes.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

KB_DIR = Path(__file__).parent / "knowledge_base"


@dataclass
class Chunk:
    doc: str          # source filename, e.g. "anxiety.md"
    topic: str        # e.g. "Anxiety"
    heading: str       # section heading, e.g. "Box breathing"
    text: str          # section body text


def _split_into_chunks(path: Path) -> list[Chunk]:
    raw = path.read_text(encoding="utf-8")
    topic_match = re.match(r"#\s+(.*)", raw)
    topic = topic_match.group(1).strip() if topic_match else path.stem

    sections = re.split(r"\n##\s+", raw)
    chunks: list[Chunk] = []
    for section in sections[1:]:  # skip the H1 title block
        lines = section.split("\n", 1)
        heading = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        if body:
            chunks.append(Chunk(doc=path.name, topic=topic, heading=heading, text=body))
    return chunks


class KnowledgeBase:
    def __init__(self, kb_dir: Path = KB_DIR):
        self.chunks: list[Chunk] = []
        for md_file in sorted(kb_dir.glob("*.md")):
            self.chunks.extend(_split_into_chunks(md_file))

        corpus = [f"{c.topic} {c.heading}. {c.text}" for c in self.chunks]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 3, min_score: float = 0.05) -> list[dict]:
        if not query.strip():
            return []
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.matrix).flatten()
        top_idx = np.argsort(scores)[::-1][:top_k]

        results = []
        for i in top_idx:
            if scores[i] < min_score:
                continue
            c = self.chunks[i]
            results.append(
                {
                    "topic": c.topic,
                    "heading": c.heading,
                    "text": c.text,
                    "score": round(float(scores[i]), 3),
                    "source": c.doc,
                }
            )
        return results


# Singleton loaded once at import time
knowledge_base = KnowledgeBase()
