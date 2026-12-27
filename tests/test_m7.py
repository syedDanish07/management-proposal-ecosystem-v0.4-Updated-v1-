"""Milestone 7 — Template file upload tests."""
import io
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m7_test.db"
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


def test_admin_can_access_files_page():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        r = c.get("/admin/files")
        assert r.status_code == 200
        assert "Template Files" in r.text


def test_employee_cannot_access_files_page():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        r = c.get("/admin/files")
        assert r.status_code == 403


def test_upload_md_template_and_auto_activate():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        md_bytes = b"# Test template\n\nSome content."
        files = {"file": ("test_template.md", md_bytes, "text/markdown")}
        data = {"template_key": "primary_7section_en", "version_label": "v1", "note": "test upload", "csrf_token": tok}
        r = c.post("/admin/files/upload", data=data, files=files, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        row = conn.execute("SELECT * FROM template_files WHERE template_key=? ORDER BY id DESC LIMIT 1", ("primary_7section_en",)).fetchone()
        conn.close()
        assert row is not None
        assert row["is_active"] == 1
        assert "Test template" in row["content"]


def test_upload_new_version_deactivates_old():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        # Upload v1 first (self-contained — does not depend on other tests)
        files1 = {"file": ("v1.md", b"v1 content", "text/markdown")}
        data1 = {"template_key": "alternate_8section_ms", "version_label": "v1", "note": "first upload", "csrf_token": tok}
        r1 = c.post("/admin/files/upload", data=data1, files=files1, follow_redirects=False)
        assert r1.status_code == 303
        # Now upload v2 — should deactivate v1, keep both
        files2 = {"file": ("v2.md", b"v2 content", "text/markdown")}
        data2 = {"template_key": "alternate_8section_ms", "version_label": "v2", "note": "second upload", "csrf_token": tok}
        r2 = c.post("/admin/files/upload", data=data2, files=files2, follow_redirects=False)
        assert r2.status_code == 303
        conn = get_db()
        active_count = conn.execute("SELECT COUNT(*) AS n FROM template_files WHERE template_key=? AND is_active=1", ("alternate_8section_ms",)).fetchone()["n"]
        total = conn.execute("SELECT COUNT(*) AS n FROM template_files WHERE template_key=?", ("alternate_8section_ms",)).fetchone()["n"]
        conn.close()
        assert active_count == 1, f"expected exactly 1 active, got {active_count}"
        assert total >= 2, f"expected at least 2 versions kept, got {total}"


def test_upload_pdf_stored_as_binary():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        pdf_bytes = b"%PDF-1.4 dummy"
        files = {"file": ("dummy.pdf", pdf_bytes, "application/pdf")}
        data = {"template_key": "alternate_8section_en", "version_label": "v1", "note": "pdf", "csrf_token": tok}
        r = c.post("/admin/files/upload", data=data, files=files, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        row = conn.execute("SELECT * FROM template_files WHERE template_key=? ORDER BY id DESC LIMIT 1", ("alternate_8section_en",)).fetchone()
        conn.close()
        assert row is not None
        assert row["binary_path"]  # stored
        # extraction deferred for PDF -> content is empty string
        assert row["content"] == ""


def test_upload_requires_template_key():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        page = c.get("/admin/files")
        tok = csrf_from(page.text)
        files = {"file": ("x.md", b"x", "text/markdown")}
        data = {"template_key": "", "version_label": "v1", "csrf_token": tok}
        r = c.post("/admin/files/upload", data=data, files=files, follow_redirects=False)
        assert r.status_code == 400
