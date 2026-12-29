"""Seed resources/knowledge_base/*.md into kb_documents / kb_versions (idempotent)."""
import re
from pathlib import Path
from app.config import settings
from app.database import get_db, init_db

KB_DIR = settings.KNOWLEDGE_BASE_DIR


def _extract_provenance(text: str) -> str:
    """Pull version/status lines from the top of the KB markdown if present."""
    lines = text.splitlines()[:15]
    keep = []
    for ln in lines:
        s = ln.strip()
        if re.match(r"^\*\*Version:\*\*|^\*\*Status:\*\*|^\*\*Variant:\*\*|^\*\*Date:\*\*", s):
            keep.append(s.strip("* "))
    return "; ".join(keep) if keep else "KB file"


def seed():
    init_db()
    conn = get_db()
    added, skipped = 0, 0
    for path in sorted(KB_DIR.glob("*.md")):
        title = path.stem
        existing = conn.execute(
            "SELECT id FROM kb_documents WHERE title=?", (title,)
        ).fetchone()
        if existing:
            skipped += 1
            continue
        content = path.read_text(encoding="utf-8")
        prov = _extract_provenance(content)
        cur = conn.execute(
            "INSERT INTO kb_documents (title, provenance, created_at) VALUES (?,?,datetime('now'))",
            (title, prov),
        )
        doc_id = cur.lastrowid
        conn.execute(
            "INSERT INTO kb_versions (document_id, version, content, note, created_at) "
            "VALUES (?,?,?,?,datetime('now'))",
            (doc_id, 1, content, "seeded from kb_archive/v2 - DeepSeek"),
        )
        added += 1
    conn.commit()
    conn.close()
    print(f"KB seed complete: {added} added, {skipped} skipped (already present).")


if __name__ == "__main__":
    seed()
