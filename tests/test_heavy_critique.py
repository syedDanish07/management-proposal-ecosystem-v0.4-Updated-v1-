"""Regression tests for Skill 04 — Heavy Critique (Director/ITDSM only)."""
import re

from fastapi.testclient import TestClient

from app.ai.orchestrator import run_pipeline, run_heavy_critique
from app.config import settings
from app.database import get_db
from app.main import app


def csrf_from(html: str) -> str:
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "csrf token not found in page"
    return m.group(1)


def login(client, email: str, password: str):
    r = client.get("/login")
    tok = csrf_from(r.text)
    r = client.post(
        "/login",
        data={"email": email, "password": password, "csrf_token": tok},
        follow_redirects=False,
    )
    assert r.status_code == 303, f"login failed for {email}: {r.status_code}"
    return r


def _first_proposal_id() -> str:
    conn = get_db()
    row = conn.execute("SELECT id FROM proposals ORDER BY id LIMIT 1").fetchone()
    conn.close()
    assert row is not None, "no proposals seeded"
    return str(row["id"])


# ---------- RBAC: non-director/itdsm must get 403 on GET & POST ----------

def test_non_allowed_roles_get_403():
    for email, pwd in [
        ("employee1@companya.example", "DemoEmp1!2026"),
        ("supervisor1@companya.example", "DemoSup1!2026"),
        ("admin@companya.example", "DemoAdmin!2026"),
    ]:
        with TestClient(app) as c:
            login(c, email, pwd)
            pid = _first_proposal_id()
            r = c.get(f"/proposals/{pid}/heavy-critique")
            assert r.status_code == 403, f"{email} GET should be 403, got {r.status_code}"
            tok = csrf_from(c.get("/").text)
            r = c.post(
                f"/proposals/{pid}/heavy-critique",
                data={"csrf_token": tok},
                follow_redirects=False,
            )
            assert r.status_code == 403, f"{email} POST should be 403, got {r.status_code}"


def test_allowed_roles_can_view():
    for email, pwd in [
        ("director@companya.example", "DemoDir1!2026"),
        ("itdsm@companya.example", "DemoITD1!2026"),
    ]:
        with TestClient(app) as c:
            login(c, email, pwd)
            pid = _first_proposal_id()
            r = c.get(f"/proposals/{pid}/heavy-critique")
            assert r.status_code == 200, f"{email} GET should be 200, got {r.status_code}"
            assert "Heavy Critique" in r.text


# ---------- SimulatedProvider.heavy_critique determinism ----------

def test_simulated_heavy_critique_shape():
    from app.ai.providers.simulated import SimulatedProvider

    draft = "# Draft\n[Missing Data] in one section"
    prior = [
        {"issue_id": "MAJ-01", "severity": "MAJ", "location": "REQ-01",
         "finding": "answer too brief", "remediation": "expand"},
    ]
    out = SimulatedProvider().heavy_critique(
        draft, "Title: X", prior, "RETURNED FOR REVISION", ""
    )
    assert out["readiness_status"] in (
        "BLOCKED", "CONDITIONAL", "READY FOR DIRECTOR/ITDSM REVIEW"
    )
    assert isinstance(out["findings"], list)
    assert any(f["issue_id"].startswith("HC-") for f in out["findings"])


# ---------- Orchestrator: supersede + persistence ----------

def test_run_heavy_critique_supersedes_previous():
    """Two runs → only the latest is superseded=0; findings are persisted."""
    conn = get_db()
    try:
        pid = _first_proposal_id()
        has_draft = conn.execute(
            "SELECT COUNT(*) FROM draft_versions WHERE proposal_id=?", (pid,)
        ).fetchone()[0]
        if not has_draft:
            run_pipeline(conn, pid)

        r1 = run_heavy_critique(conn, pid, triggered_by=1)
        r2 = run_heavy_critique(conn, pid, triggered_by=2)

        active = conn.execute(
            "SELECT COUNT(*) FROM heavy_critique_reports "
            "WHERE proposal_id=? AND superseded=0",
            (pid,),
        ).fetchone()[0]
        assert active == 1, f"expected 1 active report, got {active}"

        f = conn.execute(
            "SELECT COUNT(*) FROM heavy_critique_findings WHERE report_id=?",
            (r2["report_id"],),
        ).fetchone()[0]
        assert f == r2["findings"]
    finally:
        conn.close()
