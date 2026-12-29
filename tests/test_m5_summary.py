"""Step 5 — outstanding fields shown on Verification Summary page."""
import json
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m5_summary_test.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["MPE_DB_PATH"] = str(TMP_DB)
os.environ["SEED_DEMO_DATA"] = "true"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from app.database import get_db  # noqa: E402


def csrf_from(html: str) -> str:
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "csrf token not found"
    return m.group(1)


def login(client, email: str, password: str):
    r = client.get("/login")
    tok = csrf_from(r.text)
    r = client.post("/login", data={"email": email, "password": password, "csrf_token": tok}, follow_redirects=False)
    assert r.status_code == 303, f"login failed for {email}"


def seed_proposal_with_checklist(pid: str, missing_fields: list, gate: str = "FORMATTED FOR HUMAN VERIFICATION") -> None:
    conn = get_db()
    emp = conn.execute("SELECT id FROM users WHERE email=?", ("employee1@companya.example",)).fetchone()
    conn.execute(
        "INSERT OR IGNORE INTO proposals (id, title, owner_id, department, status, created_at) VALUES (?,?,?,?,?,?)",
        (pid, "Summary page test", emp["id"], "Operations", "Submitted", "2025-01-01T00:00:00+00:00"),
    )
    checklist = {"structure": "PASS", "evidence": "PROVISIONAL", "missing_fields": missing_fields}
    conn.execute(
        "INSERT INTO verification_reports (proposal_id, draft_version, gate_status, summary, checklist_json, directives_json, is_simulated, created_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (pid, 1, gate, "simulated", json.dumps(checklist), "[]", 1, "2025-01-01T00:00:00+00:00"),
    )
    conn.commit()
    conn.close()


def test_verification_summary_shows_outstanding_fields():
    missing = [
        {"section": 1, "field": "PCDS 2030 Alignment", "req_code": None, "kind": "no_question"},
        {"section": None, "field": "REQ-05", "req_code": "REQ-05", "kind": "unanswered_req"},
        {"section": 6, "field": "Improvement (%)", "req_code": "REQ-10", "kind": "computed"},
    ]
    seed_proposal_with_checklist("PRP-M5-SUMMARY-001", missing)
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/proposals/PRP-M5-SUMMARY-001/verification-summary")
        assert r.status_code == 200
        body = r.text
        for needle in [
            "Outstanding Fields", "PCDS 2030 Alignment", "REQ-05", "Improvement (%)",
            "Unanswered questions", "No REQ covers this", "Derived fields",
        ]:
            assert needle in body, f"missing {needle!r} in page"


def test_verification_summary_no_outstanding_fields():
    seed_proposal_with_checklist("PRP-M5-SUMMARY-002", [])
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/proposals/PRP-M5-SUMMARY-002/verification-summary")
        assert r.status_code == 200
        body = r.text
        assert "Outstanding Fields" in body
        assert "No outstanding fields — all KFA sections resolved." in body
        assert "Unanswered questions" not in body
