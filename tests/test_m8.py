"""Milestone 8 — Template-aware Skill 01 draft tests."""
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m8_test.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["MPE_DB_PATH"] = str(TMP_DB)
os.environ["SEED_DEMO_DATA"] = "true"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from app.database import get_db  # noqa: E402
from app.ai.orchestrator import _load_active_template, DEFAULT_TEMPLATE_KEY  # noqa: E402


PRIMARY_7SECTION_MD = (
    "# KEY FOCUS ACTIVITIES (KFA 2.0) PROJECT REPORT\n"
    "\n"
    "## 1. PROJECT PROFILE\n"
    "- Ministry / Department / Agency\n"
    "- Project Title\n"
    "- KFA Category\n"
    "- PCDS 2030 Alignment\n"
    "\n"
    "## 2. PROBLEM STATEMENT & BASELINE DATA\n"
    "- Current Bottleneck\n"
    "- Stakeholders Affected\n"
    "\n"
    "## 3. PROJECT OBJECTIVES\n"
    "\n"
    "## 4. REGULATORY IMPACT ANALYSIS (RIA) SUMMARY\n"
    "\n"
    "## 5. IMPLEMENTATION & INTER-AGENCY COLLABORATION\n"
    "\n"
    "## 6. OUTCOMES & STRATEGIC IMPACT (BEFORE VS. AFTER)\n"
    "\n"
    "## 7. SUSTAINABILITY & NEXT STEPS\n"
)


def csrf_from(html: str) -> str:
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "csrf token not found"
    return m.group(1)


def login(client, email: str, password: str):
    r = client.get("/login")
    tok = csrf_from(r.text)
    r = client.post("/login", data={"email": email, "password": password, "csrf_token": tok}, follow_redirects=False)
    assert r.status_code == 303, f"login failed for {email}"


def test_no_template_falls_back_to_old_osit_draft():
    with TestClient(app) as c:
        conn = get_db()
        active = conn.execute("SELECT content FROM template_files WHERE template_key=? AND is_active=1", (DEFAULT_TEMPLATE_KEY,)).fetchone()
        conn.close()
        assert active is None, "expected no active template on fresh DB"
        from app.ai.providers.simulated import SimulatedProvider
        provider = SimulatedProvider()
        draft = provider.generate_draft({"title": "Test", "REQ-01": "p", "REQ-02": "o"}, "skill text", "")
        assert "OSIT Pillar 1" in draft
        assert "PROJECT PROFILE" not in draft


def test_template_uploaded_and_used_in_draft():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        files = {"file": ("primary.md", PRIMARY_7SECTION_MD.encode("utf-8"), "text/markdown")}
        data = {"template_key": DEFAULT_TEMPLATE_KEY, "version_label": "v1", "note": "test", "csrf_token": tok}
        r = c.post("/admin/files/upload", data=data, files=files, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        template_text = _load_active_template(conn)
        conn.close()
        assert "PROJECT PROFILE" in template_text
        from app.ai.providers.simulated import SimulatedProvider
        provider = SimulatedProvider()
        draft = provider.generate_draft(
            {"title": "Test", "REQ-01": "bottleneck X", "REQ-02": "obj Y", "REQ-07": "cost Z"},
            "skill text",
            template_text,
        )
        assert "KEY FOCUS ACTIVITIES" in draft
        assert "PROJECT PROFILE" in draft
        assert "REGULATORY IMPACT ANALYSIS" in draft
        assert "OUTCOMES & STRATEGIC IMPACT" in draft
        assert "bottleneck X" in draft
        assert "SIMULATED" in draft


def test_pipeline_uses_template_when_active():
    with TestClient(app) as c:
        # Step 1: admin uploads the primary 7-section template (self-contained)
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        files = {"file": ("primary.md", PRIMARY_7SECTION_MD.encode("utf-8"), "text/markdown")}
        data = {"template_key": DEFAULT_TEMPLATE_KEY, "version_label": "v1", "note": "pipeline test", "csrf_token": tok}
        r = c.post("/admin/files/upload", data=data, files=files, follow_redirects=False)
        assert r.status_code == 303
        # Step 2: create a Submitted proposal with all required answers
        conn = get_db()
        pid = "PRP-TEST-002"
        emp = conn.execute("SELECT id FROM users WHERE email=?", ("employee1@companya.example",)).fetchone()
        conn.execute(
            "INSERT OR IGNORE INTO proposals (id, title, owner_id, department, status, created_at) VALUES (?,?,?,?,?,?)",
            (pid, "Template pipeline test", emp["id"], "Operations", "Submitted", "2025-01-01T00:00:00+00:00"),
        )
        for code in ["REQ-01","REQ-02","REQ-03","REQ-04","REQ-06","REQ-07","REQ-08","REQ-09","REQ-10"]:
            conn.execute(
                "INSERT OR REPLACE INTO proposal_answers (proposal_id, req_code, answer, updated_at) VALUES (?,?,?,?)",
                (pid, code, "answer " + code, "2025-01-01T00:00:00+00:00"),
            )
        conn.commit(); conn.close()
        # Step 3: run pipeline
        from app.ai.orchestrator import run_pipeline
        conn = get_db()
        result = run_pipeline(conn, pid)
        conn.close()
        assert result["version"] >= 1
        # Step 4: check the draft content
        conn = get_db()
        draft_row = conn.execute(
            "SELECT content FROM draft_versions WHERE proposal_id=? ORDER BY version DESC LIMIT 1", (pid,)
        ).fetchone()
        conn.close()
        assert draft_row
        assert "PROJECT PROFILE" in draft_row["content"]
        assert "KEY FOCUS ACTIVITIES" in draft_row["content"]
