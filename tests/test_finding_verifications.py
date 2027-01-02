"""Phase 1 — per-finding Critique Verification tests (self-contained fixture)."""
import re
import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db


def login(c, email, pw):
    page = c.get("/login")
    tok = re.search(r'name="csrf_token" value="([^"]+)"', page.text).group(1)
    r = c.post("/login", data={"email": email, "password": pw, "csrf_token": tok}, follow_redirects=False)
    assert r.status_code == 303, f"login failed: {r.status_code}"


def csrf_from(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "no csrf_token in page"
    return m.group(1)


def _make_proposal_with_findings(proposal_id):
    """Insert a proposal + 4 critique findings for test use."""
    conn = get_db()
    emp = conn.execute("SELECT id FROM users WHERE email='employee1@companya.example'").fetchone()
    if not emp:
        conn.close()
        pytest.skip("demo users not seeded")
    conn.execute(
        "INSERT OR IGNORE INTO proposals (id, title, owner_id, department, status, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (proposal_id, "Test proposal for critique verification", emp["id"], "Operations",
         "Pending Management Decision", "2025-01-01T00:00:00+00:00"),
    )
    # Ensure user role/users exist (seeded by bootstrap in test DB)
    conn.execute("DELETE FROM critique_findings WHERE proposal_id=?", (proposal_id,))
    conn.execute("DELETE FROM finding_verifications WHERE proposal_id=?", (proposal_id,))
    for i in range(4):
        conn.execute(
            "INSERT INTO critique_findings (proposal_id, draft_version, issue_id, severity, location, category, "
            "finding, remediation, resolution_state, source_ref, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (proposal_id, 1, f"MAJ-{i+1:02d}", "MAJ", f"Section {i+1}", "Evidence",
             f"AI finding number {i+1} — needs evidence", f"Remediation {i+1}",
             "open", "KB_02 §1", "2025-01-01T00:00:00+00:00"),
        )
    conn.commit()
    ids = [r["id"] for r in conn.execute(
        "SELECT id FROM critique_findings WHERE proposal_id=? ORDER BY id", (proposal_id,)
    ).fetchall()]
    conn.close()
    return ids


@pytest.fixture
def test_pid():
    pid = "PRP-TEST-FV-" + uuid.uuid4().hex[:8].upper()
    _make_proposal_with_findings(pid)
    return pid


def _finding_ids(pid):
    conn = get_db()
    ids = [r["id"] for r in conn.execute(
        "SELECT id FROM critique_findings WHERE proposal_id=? ORDER BY id", (pid,)
    ).fetchall()]
    conn.close()
    return ids


def test_employee_cannot_access_critique_verification(test_pid):
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get(f"/proposals/{test_pid}/critique-verification", follow_redirects=False)
        assert r.status_code == 403


def test_supervisor_can_verify_finding(test_pid):
    fid = _finding_ids(test_pid)[0]
    with TestClient(app) as c:
        login(c, "supervisor1@companya.example", "DemoSup1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        assert page.status_code == 200
        tok = csrf_from(page.text)
        r = c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
                   data={"action": "accepted", "csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
    conn = get_db()
    row = conn.execute("SELECT verifier_role, action FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    conn.close()
    assert row and row["action"] == "accepted" and row["verifier_role"] == "supervisor"


def test_director_can_access_and_verify_finding(test_pid):
    fid = _finding_ids(test_pid)[0]
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        assert page.status_code == 200
        tok = csrf_from(page.text)
        r = c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
                   data={"action": "accepted", "csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
    conn = get_db()
    row = conn.execute("SELECT verifier_role FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    conn.close()
    assert row and row["verifier_role"] == "director"


def test_itsm_can_access_and_verify_finding(test_pid):
    fid = _finding_ids(test_pid)[0]
    with TestClient(app) as c:
        login(c, "itsm@companya.example", "DemoITD1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        assert page.status_code == 200
        tok = csrf_from(page.text)
        r = c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
                   data={"action": "accepted", "csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
    conn = get_db()
    row = conn.execute("SELECT verifier_role FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    conn.close()
    assert row and row["verifier_role"] == "itsm"


def test_reject_requires_comment(test_pid):
    fid = _finding_ids(test_pid)[1]
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        tok = csrf_from(page.text)
        r = c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
                   data={"action": "rejected", "comment": "", "csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
        assert "error=comment_required" in r.headers.get("location", "")
    conn = get_db()
    row = conn.execute("SELECT action FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    conn.close()
    assert row is None or row["action"] != "rejected"


def test_reject_with_comment(test_pid):
    fid = _finding_ids(test_pid)[1]
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        tok = csrf_from(page.text)
        c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
               data={"action": "rejected", "comment": "Not supported by evidence", "csrf_token": tok},
               follow_redirects=False)
    conn = get_db()
    row = conn.execute("SELECT action, comment FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    res = conn.execute("SELECT resolution_state FROM critique_findings WHERE id=?", (fid,)).fetchone()
    conn.close()
    assert row["action"] == "rejected" and "evidence" in row["comment"]
    assert res["resolution_state"] == "dismissed"


def test_amend_retains_original_finding(test_pid):
    fid = _finding_ids(test_pid)[2]
    conn = get_db()
    original = conn.execute("SELECT finding FROM critique_findings WHERE id=?", (fid,)).fetchone()["finding"]
    conn.close()
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        tok = csrf_from(page.text)
        c.post(f"/proposals/{test_pid}/finding/{fid}/verify",
               data={"action": "amended", "amended_text": "Refined finding text",
                     "comment": "clarified", "csrf_token": tok}, follow_redirects=False)
    conn = get_db()
    fv = conn.execute("SELECT amended_text FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    still = conn.execute("SELECT finding FROM critique_findings WHERE id=?", (fid,)).fetchone()
    conn.close()
    assert fv["amended_text"] == "Refined finding text"
    assert still["finding"] == original


def test_reverify_preserves_audit_trail(test_pid):
    fid = _finding_ids(test_pid)[3]
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        for action, extra in [("accepted", {}), ("rejected", {"comment": "later rejected"})]:
            page = c.get(f"/proposals/{test_pid}/critique-verification")
            tok = csrf_from(page.text)
            data = {"action": action, "csrf_token": tok, **extra}
            c.post(f"/proposals/{test_pid}/finding/{fid}/verify", data=data, follow_redirects=False)
    conn = get_db()
    rows = conn.execute(
        "SELECT action FROM audit_log WHERE entity='critique_finding' AND entity_id=? ORDER BY id",
        (str(fid),),
    ).fetchall()
    fv = conn.execute("SELECT COUNT(*) AS n FROM finding_verifications WHERE finding_id=?", (fid,)).fetchone()
    conn.close()
    assert fv["n"] == 1
    find_events = [r for r in rows if r["action"].startswith("FINDING_")]
    assert len(find_events) >= 2


def test_management_decision_page_sections(test_pid):
    fid0 = _finding_ids(test_pid)[0]
    fid1 = _finding_ids(test_pid)[1]
    with TestClient(app) as c:
        # accept finding 0
        login(c, "director@companya.example", "DemoDir1!2026")
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        tok = csrf_from(page.text)
        c.post(f"/proposals/{test_pid}/finding/{fid0}/verify",
               data={"action": "accepted", "csrf_token": tok}, follow_redirects=False)
        # reject finding 1
        page = c.get(f"/proposals/{test_pid}/critique-verification")
        tok = csrf_from(page.text)
        c.post(f"/proposals/{test_pid}/finding/{fid1}/verify",
               data={"action": "rejected", "comment": "no evidence", "csrf_token": tok}, follow_redirects=False)
        # load management decision page
        page = c.get(f"/proposals/{test_pid}/management-decision")
        assert page.status_code == 200
        assert "Critique Verification" in page.text
        assert "Accepted findings" in page.text
        assert "Rejected findings" in page.text
        assert "Awaiting verification" in page.text
