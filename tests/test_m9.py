"""Milestone 9 — Full workflow tests (Critical Verification + Management Decision)."""
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m9_test.db"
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


def login(client, email, password):
    r = client.get("/login")
    tok = csrf_from(r.text)
    r = client.post("/login", data={"email": email, "password": password, "csrf_token": tok}, follow_redirects=False)
    assert r.status_code == 303, f"login failed for {email}"


def logout(client):
    r = client.get("/login")
    if "csrf_token" not in r.text:
        return
    tok = csrf_from(r.text)
    client.post("/logout", data={"csrf_token": tok}, follow_redirects=False)


def fill_all(c, pid):
    """Fill all 10 REQ answers + add link evidence + submit + run AI."""
    tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
    data = {"csrf_token": tok, "title": "Test workflow proposal"}
    for i in range(1, 11):
        data[f"ans_REQ-{i:02d}"] = f"Detailed test answer for REQ-{i:02d} covering problem, objective, resources, evidence, timeline and success criteria clearly."
    c.post(f"/proposals/{pid}/edit", data=data, follow_redirects=False)
    # Evidence for each
    for i in range(1, 11):
        tok2 = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        c.post(f"/proposals/{pid}/evidence",
               data={"csrf_token": tok2, "req_code": f"REQ-{i:02d}", "link_url": f"https://example.org/ev{i:02d}"},
               follow_redirects=False)
    # Submit
    tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
    c.post(f"/proposals/{pid}/submit", data={"csrf_token": tok}, follow_redirects=False)
    # Run AI
    tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
    c.post(f"/proposals/{pid}/run-ai", data={"csrf_token": tok}, follow_redirects=False)


def supervisor_verify(c, pid):
    login(c, "supervisor1@companya.example", "DemoSup1!2026")
    tok = csrf_from(c.get("/supervisor").text)
    r = c.post(f"/supervisor/proposals/{pid}/decision",
               data={"decision": "Verified — Ready for Delivery", "comments": "ok", "csrf_token": tok},
               follow_redirects=False)
    assert r.status_code == 303
    logout(c)


def cv_pass(c, pid):
    login(c, "itdsm@companya.example", "DemoITD1!2026")
    tok = csrf_from(c.get("/critical-verifications").text)
    r = c.post(f"/proposals/{pid}/critical-verification",
               data={"outcome": "Pass", "comments": "CV ok", "csrf_token": tok},
               follow_redirects=False)
    assert r.status_code == 303
    logout(c)


def cv_fail(c, pid):
    login(c, "itdsm@companya.example", "DemoITD1!2026")
    tok = csrf_from(c.get("/critical-verifications").text)
    r = c.post(f"/proposals/{pid}/critical-verification",
               data={"outcome": "Fail", "comments": "CV failed — needs changes", "csrf_token": tok},
               follow_redirects=False)
    assert r.status_code == 303
    logout(c)


def director_decide(c, pid, decision, comment="Director comment"):
    login(c, "director@companya.example", "DemoDir1!2026")
    r = c.get(f"/proposals/{pid}/management-decision")
    assert r.status_code == 200, f"MD detail page failed: {r.status_code}"
    tok = csrf_from(r.text)
    r = c.post(f"/proposals/{pid}/management-decision",
               data={"decision": decision, "comments": comment, "csrf_token": tok},
               follow_redirects=False)
    assert r.status_code == 303
    logout(c)


def _setup_employee_submit(c, pid):
    login(c, "employee1@companya.example", "DemoEmp1!2026")
    fill_all(c, pid)
    logout(c)


def _get_status(pid):
    conn = get_db()
    st = conn.execute("SELECT status FROM proposals WHERE id=?", (pid,)).fetchone()["status"]
    conn.close()
    return st


# ----------------------------------------------------------------------------
# 1. CV Fail → Needs Revision + employee can edit
# ----------------------------------------------------------------------------

def test_cv_fail_returns_to_needs_revision_and_employee_can_edit():
    with TestClient(app) as c:
        _setup_employee_submit(c, "PRP-DEMO0001")
        supervisor_verify(c, "PRP-DEMO0001")
        assert _get_status("PRP-DEMO0001") == "Pending Critical Verification"
        cv_fail(c, "PRP-DEMO0001")
        assert _get_status("PRP-DEMO0001") == "Needs Revision"
        # employee can open edit page → 200
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/proposals/PRP-DEMO0001/edit")
        assert r.status_code == 200


# ----------------------------------------------------------------------------
# 2. Director Reject → Rejected + not editable
# ----------------------------------------------------------------------------

def test_director_reject_is_final_not_editable():
    with TestClient(app) as c:
        _setup_employee_submit(c, "PRP-DEMO0001")
        supervisor_verify(c, "PRP-DEMO0001")
        cv_pass(c, "PRP-DEMO0001")
        assert _get_status("PRP-DEMO0001") == "Pending Management Decision"
        director_decide(c, "PRP-DEMO0001", "Rejected", "Not viable at this time")
        assert _get_status("PRP-DEMO0001") == "Rejected"
        # employee tries to edit → 409 (proposal is not in an editable status)
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.post("/proposals/PRP-DEMO0001/edit",
                   data={"csrf_token": "x", "title": "Trying to edit"},
                   follow_redirects=False)
        # Either 409 or 403 — but definitely not 200/303 success
        assert r.status_code in (409, 403), f"Expected 409 or 403, got {r.status_code}"


# ----------------------------------------------------------------------------
# 3. Director Further Review → employee edits → resubmit → cycle
# ----------------------------------------------------------------------------

def test_director_further_review_allows_edit_and_cycle():
    with TestClient(app) as c:
        _setup_employee_submit(c, "PRP-DEMO0001")
        supervisor_verify(c, "PRP-DEMO0001")
        cv_pass(c, "PRP-DEMO0001")
        director_decide(c, "PRP-DEMO0001", "Further Review", "Please add more evidence")
        assert _get_status("PRP-DEMO0001") == "Further Review"
        # employee can open edit page (200) — Further Review is editable
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/proposals/PRP-DEMO0001/edit")
        assert r.status_code == 200, f"Further Review should allow edit page, got {r.status_code}"
        # employee resubmits → status → Submitted
        tok = csrf_from(c.get("/proposals/PRP-DEMO0001/edit").text)
        r = c.post("/proposals/PRP-DEMO0001/submit", data={"csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
        assert _get_status("PRP-DEMO0001") == "Submitted"


# ----------------------------------------------------------------------------
# 4. Full happy path — Approved
# ----------------------------------------------------------------------------

def test_full_happy_path_approved():
    with TestClient(app) as c:
        _setup_employee_submit(c, "PRP-DEMO0001")
        supervisor_verify(c, "PRP-DEMO0001")
        cv_pass(c, "PRP-DEMO0001")
        director_decide(c, "PRP-DEMO0001", "Approved", "Great work")
        assert _get_status("PRP-DEMO0001") == "Approved"
        # snapshot exists
        conn = get_db()
        snap = conn.execute("SELECT * FROM document_snapshots WHERE proposal_id='PRP-DEMO0001'").fetchone()
        conn.close()
        assert snap is not None


# ----------------------------------------------------------------------------
# 5. CV Fail notifies supervisor + employee
# ----------------------------------------------------------------------------

def test_cv_fail_notifies_supervisor_and_employee():
    with TestClient(app) as c:
        _setup_employee_submit(c, "PRP-DEMO0001")
        supervisor_verify(c, "PRP-DEMO0001")
        cv_fail(c, "PRP-DEMO0001")
        # check notifications for employee + supervisor
        conn = get_db()
        # employee1 notifications for this proposal with NEEDS_REVISION kind
        emp_id = conn.execute("SELECT id FROM users WHERE email=?", ("employee1@companya.example",)).fetchone()["id"]
        sup_id = conn.execute("SELECT id FROM users WHERE email=?", ("supervisor1@companya.example",)).fetchone()["id"]
        emp_notifs = conn.execute(
            "SELECT COUNT(*) AS n FROM notifications WHERE user_id=? AND proposal_id=? AND kind='NEEDS_REVISION'",
            (emp_id, "PRP-DEMO0001"),
        ).fetchone()["n"]
        sup_notifs = conn.execute(
            "SELECT COUNT(*) AS n FROM notifications WHERE user_id=? AND proposal_id=? AND kind='NEEDS_REVISION'",
            (sup_id, "PRP-DEMO0001"),
        ).fetchone()["n"]
        conn.close()
        assert emp_notifs >= 1, "Employee should be notified on CV Fail"
        assert sup_notifs >= 1, "Supervisor should be notified on CV Fail"


# ----------------------------------------------------------------------------
# 6. CV can be recorded by ITDSM / Director / Admin
# ----------------------------------------------------------------------------

def _try_cv_as(c, email, password, pid, expect_status=303):
    login(c, email, password)
    tok = csrf_from(c.get("/critical-verifications").text)
    r = c.post(f"/proposals/{pid}/critical-verification",
               data={"outcome": "Pass", "comments": "CV by " + email, "csrf_token": tok},
               follow_redirects=False)
    logout(c)
    return r.status_code


def test_cv_can_be_recorded_by_itdsm_or_director_or_admin():
    # Test 3 separate flows — each in its own DB state
    for role_email, role_pw, role_label in [
        ("itdsm@companya.example", "DemoITD1!2026", "ITDSM"),
        ("director@companya.example", "DemoDir1!2026", "Director"),
        ("admin@companya.example", "DemoAdmin!2026", "Admin"),
    ]:
        with TestClient(app) as c:
            # Use a unique proposal id per role to avoid collisions
            pid = "PRP-DEMO0001"
            # Clean up if exists
            conn = get_db()
            conn.execute("DELETE FROM critical_verifications WHERE proposal_id=?", (pid,))
            conn.execute("DELETE FROM management_decisions WHERE proposal_id=?", (pid,))
            conn.execute("UPDATE proposals SET status='Draft' WHERE id=?", (pid,))
            conn.commit()
            conn.close()
            _setup_employee_submit(c, pid)
            supervisor_verify(c, pid)
            status_code = _try_cv_as(c, role_email, role_pw, pid)
            assert status_code == 303, f"CV by {role_label} should work, got {status_code}"
            assert _get_status(pid) == "Pending Management Decision", f"After CV by {role_label}, status should be Pending Management Decision"


# ----------------------------------------------------------------------------
# 7. Employee / Supervisor blocked from CV routes
# ----------------------------------------------------------------------------

def test_employee_and_supervisor_blocked_from_cv_routes():
    with TestClient(app) as c:
        # Employee
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        assert c.get("/critical-verifications").status_code == 403
        assert c.get("/proposals/PRP-DEMO0001/critical-verification").status_code == 403
        logout(c)
        # Supervisor
        login(c, "supervisor1@companya.example", "DemoSup1!2026")
        assert c.get("/critical-verifications").status_code == 403
        assert c.get("/proposals/PRP-DEMO0001/critical-verification").status_code == 403
        logout(c)


# ----------------------------------------------------------------------------
# 8. Non-Director blocked from management-decision route
# ----------------------------------------------------------------------------

def test_management_decision_requires_director():
    with TestClient(app) as c:
        for email, pw, label in [
            ("employee1@companya.example", "DemoEmp1!2026", "employee"),
            ("supervisor1@companya.example", "DemoSup1!2026", "supervisor"),
            ("itdsm@companya.example", "DemoITD1!2026", "ITDSM"),
            ("admin@companya.example", "DemoAdmin!2026", "admin"),
        ]:
            login(c, email, pw)
            r = c.get("/proposals/PRP-DEMO0001/management-decision")
            assert r.status_code == 403, f"{label} should be blocked from management-decision, got {r.status_code}"
            logout(c)
