"""Simple KB retrieval from kb_documents / kb_versions.

Retrieves the most relevant sections from the latest version of each KB
document for a given query (proposal draft / mandate). Returns tuples of
(section_text, source_ref, score) with source_ref like 'KB-01 §2'.

No external dependencies; pure keyword scoring.
"""
from __future__ import annotations

import re
from typing import Iterable

_STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was",
    "were", "have", "has", "had", "not", "but", "you", "your", "our",
    "can", "will", "must", "should", "may", "into", "out", "on", "in",
    "of", "to", "a", "an", "is", "it", "be", "as", "by", "or", "at",
    "if", "so", "do", "does", "did", "we", "they", "their", "them",
}


def _tokenize(text: str) -> list[str]:
    return [w.lower() for w in re.findall(r"[A-Za-z0-9_]+", text) if w.lower() not in _STOPWORDS and len(w) > 2]


def _split_sections(markdown: str) -> list[tuple[str, str]]:
    """Split a KB markdown file into (heading, body) sections."""
    lines = markdown.splitlines()
    sections: list[tuple[str, str]] = []
    cur_heading = "(intro)"
    cur_body: list[str] = []
    for ln in lines:
        if re.match(r"^\s*#{1,3}\s+", ln):
            if cur_body:
                sections.append((cur_heading, "\n".join(cur_body).strip()))
            cur_heading = re.sub(r"^\s*#+\s*", "", ln).strip()
            cur_body = []
        else:
            cur_body.append(ln)
    if cur_body:
        sections.append((cur_heading, "\n".join(cur_body).strip()))
    return [(h, b) for h, b in sections if b]


def _score(query_tokens: set[str], text: str) -> float:
    tokens = _tokenize(text)
    if not tokens:
        return 0.0
    hits = sum(1 for t in tokens if t in query_tokens)
    # normalize by length so long sections don't dominate blindly
    return hits / (len(tokens) ** 0.5)


def retrieve(conn, query: str, top_k: int = 5) -> list[tuple[str, str, float]]:
    """Return top-k KB sections matching query.

    Each tuple: (section_text, source_ref, score).
    source_ref is like 'KB-01 §Section heading'.
    """
    q_tokens = set(_tokenize(query))
    if not q_tokens:
        return []

    rows = conn.execute(
        "SELECT d.title, v.content "
        "FROM kb_documents d JOIN kb_versions v ON v.document_id = d.id "
        "WHERE v.version = (SELECT MAX(version) FROM kb_versions WHERE document_id=d.id)"
    ).fetchall()

    scored: list[tuple[str, str, float]] = []
    for row in rows:
        title = row["title"]
        content = row["content"]
        for heading, body in _split_sections(content):
            text = f"{heading}\n{body}".strip()
            sc = _score(q_tokens, text)
            if sc > 0:
                source_ref = f"{title} §{heading}" if heading != "(intro)" else title
                scored.append((text, source_ref, sc))

    scored.sort(key=lambda x: x[2], reverse=True)
    return scored[:top_k]
