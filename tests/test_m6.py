"""Milestone 6 — Director and ITDSM role tests."""
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m6_test.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["MPE_DB_PATH"] = str(TMP_DB)
os.environ["SEED_DEMO_DATA"] = "true"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def csrf_from(html: str) -> str:
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "csrf token not found in page"
    return m.group(1)


def login(client, email: str, password: str):
    r = client.get("/login")
    tok = csrf_from(r.text)
    r = client.post("/login", data={"email": email, "password": password, "csrf_token": tok}, follow_redirects=False)
    assert r.status_code == 303, f"login failed for {email}: {r.status_code} {r.text[:200]}"
    return r


def logout(client):
    r = client.get("/login")
    tok = csrf_from(r.text)
    client.post("/logout", data={"csrf_token": tok}, follow_redirects=False)


def test_director_login_redirects_to_director_dashboard():
    with TestClient(app) as c:
        r = login(c, "director@companya.example", "DemoDir1!2026")
        assert r.headers.get("location") == "/director", f"expected redirect to /director, got {r.headers.get('location')}"


def test_itdsm_login_redirects_to_itdsm_dashboard():
    with TestClient(app) as c:
        r = login(c, "itdsm@companya.example", "DemoITD1!2026")
        assert r.headers.get("location") == "/itdsm", f"expected redirect to /itdsm, got {r.headers.get('location')}"


def test_director_can_access_director_dashboard():
    with TestClient(app) as c:
        login(c, "director@companya.example", "DemoDir1!2026")
        r = c.get("/director")
        assert r.status_code == 200
        assert "Director Dashboard" in r.text


def test_itdsm_can_access_itdsm_dashboard():
    with TestClient(app) as c:
        login(c, "itdsm@companya.example", "DemoITD1!2026")
        r = c.get("/itdsm")
        assert r.status_code == 200
        assert "ITDSM Dashboard" in r.text


def test_employee_cannot_access_director_dashboard():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/director")
        assert r.status_code == 403


def test_supervisor_cannot_access_itdsm_dashboard():
    with TestClient(app) as c:
        login(c, "supervisor1@companya.example", "DemoSup1!2026")
        r = c.get("/itdsm")
        assert r.status_code == 403
