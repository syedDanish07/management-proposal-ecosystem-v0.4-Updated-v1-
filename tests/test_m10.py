"""Milestone 10 — Category tests (dropdown, admin CRUD, reference upload, pipeline context)."""
import os
import re
import tempfile
from pathlib import Path

TMP_DB = Path(tempfile.gettempdir()) / "mpe_m10_test.db"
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


def _get_first_category_id(c):
    """Fetch the first seeded active category id via the employee create form."""
    login(c, "employee1@companya.example", "DemoEmp1!2026")
    r = c.get("/employee")
    # find first <option value="N">
    m = re.search(r'<option value="(\d+)"', r.text)
    logout(c)
    return int(m.group(1)) if m else 1


# ----------------------------------------------------------------------------
# 1. Category required on create — missing category_id → 422 (FastAPI Form(...) required)
# ----------------------------------------------------------------------------

def test_create_proposal_requires_category():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        tok = csrf_from(c.get("/employee").text)
        # POST without category_id → 422 (FastAPI validation error)
        r = c.post("/employee/proposals",
                   data={"title": "No category test", "csrf_token": tok},
                   follow_redirects=False)
        assert r.status_code == 422, f"Expected 422 (missing category), got {r.status_code}"


# ----------------------------------------------------------------------------
# 2. Category stored on proposal
# ----------------------------------------------------------------------------

def test_create_proposal_with_category_saves_it():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        cat_id = _get_first_category_id(c)
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        tok = csrf_from(c.get("/employee").text)
        r = c.post("/employee/proposals",
                   data={"title": "With category", "category_id": cat_id, "csrf_token": tok},
                   follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        row = conn.execute("SELECT category_id FROM proposals WHERE title='With category'").fetchone()
        conn.close()
        assert row is not None
        assert row["category_id"] == cat_id


# ----------------------------------------------------------------------------
# 3. Invalid category on create → 400
# ----------------------------------------------------------------------------

def test_create_proposal_with_invalid_category_returns_400():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        tok = csrf_from(c.get("/employee").text)
        r = c.post("/employee/proposals",
                   data={"title": "Bad category", "category_id": 999999, "csrf_token": tok},
                   follow_redirects=False)
        assert r.status_code == 400, f"Expected 400 for invalid category, got {r.status_code}"


# ----------------------------------------------------------------------------
# 4. Admin can access categories page
# ----------------------------------------------------------------------------

def test_admin_can_access_categories_page():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        r = c.get("/admin/categories")
        assert r.status_code == 200
        assert "Categories" in r.text


# ----------------------------------------------------------------------------
# 5. Non-admin blocked from admin categories
# ----------------------------------------------------------------------------

def test_non_admin_blocked_from_admin_categories():
    with TestClient(app) as c:
        for email, pw in [
            ("employee1@companya.example", "DemoEmp1!2026"),
            ("supervisor1@companya.example", "DemoSup1!2026"),
            ("director@companya.example", "DemoDir1!2026"),
            ("itdsm@companya.example", "DemoITD1!2026"),
        ]:
            login(c, email, pw)
            r = c.get("/admin/categories")
            assert r.status_code == 403, f"{email} should get 403, got {r.status_code}"
            logout(c)


# ----------------------------------------------------------------------------
# 6. Admin can add a new category
# ----------------------------------------------------------------------------

def test_admin_can_add_category():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        tok = csrf_from(c.get("/admin/categories").text)
        r = c.post("/admin/categories",
                   data={"name": "Data Governance", "description": "Data management",
                         "csrf_token": tok},
                   follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        row = conn.execute("SELECT * FROM categories WHERE name='Data Governance'").fetchone()
        conn.close()
        assert row is not None
        assert row["is_active"] == 1


# ----------------------------------------------------------------------------
# 7. Admin can toggle a category (deactivate)
# ----------------------------------------------------------------------------

def test_admin_can_toggle_category():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        conn = get_db()
        row = conn.execute("SELECT id FROM categories WHERE name='Business'").fetchone()
        conn.close()
        cat_id = row["id"]
        tok = csrf_from(c.get("/admin/categories").text)
        r = c.post(f"/admin/categories/{cat_id}/toggle",
                   data={"csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        row2 = conn.execute("SELECT is_active FROM categories WHERE id=?", (cat_id,)).fetchone()
        conn.close()
        assert row2["is_active"] == 0


# ----------------------------------------------------------------------------
# 8. Admin can upload category reference
# ----------------------------------------------------------------------------

def test_admin_can_upload_category_reference():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        conn = get_db()
        row = conn.execute("SELECT id FROM categories WHERE name='Education'").fetchone()
        conn.close()
        cat_id = row["id"]
        tok = csrf_from(c.get(f"/admin/categories/{cat_id}/reference").text)
        r = c.post(f"/admin/categories/{cat_id}/reference",
                   data={"title": "Education Guidance", "provenance": "test",
                         "content": "Ref content for education proposals",
                         "csrf_token": tok},
                   files={}, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        ref = conn.execute("SELECT * FROM category_references WHERE category_id=?", (cat_id,)).fetchone()
        conn.close()
        assert ref is not None
        assert "Ref content" in ref["content"]


# ----------------------------------------------------------------------------
# 9. Admin can delete a category reference
# ----------------------------------------------------------------------------

def test_admin_can_delete_category_reference():
    with TestClient(app) as c:
        # Setup: create a category + upload a reference (self-contained)
        login(c, "admin@companya.example", "DemoAdmin!2026")
        conn = get_db()
        # Ensure a dedicated category exists for this test
        cat_row = conn.execute("SELECT id FROM categories WHERE name='Education'").fetchone()
        conn.close()
        cat_id = cat_row["id"]
        # Upload a fresh reference
        tok = csrf_from(c.get(f"/admin/categories/{cat_id}/reference").text)
        c.post(f"/admin/categories/{cat_id}/reference",
               data={"title": "Ref to delete", "provenance": "test",
                     "content": "This reference will be deleted",
                     "csrf_token": tok},
               files={}, follow_redirects=False)
        # Find its id
        conn = get_db()
        ref = conn.execute(
            "SELECT id FROM category_references WHERE category_id=? AND title='Ref to delete' ORDER BY id DESC LIMIT 1",
            (cat_id,),
        ).fetchone()
        conn.close()
        assert ref is not None, "Fresh reference should be created"
        # Now delete it
        tok = csrf_from(c.get(f"/admin/categories/{cat_id}/reference").text)
        r = c.post(f"/admin/categories/{cat_id}/reference/{ref['id']}/delete",
                   data={"csrf_token": tok}, follow_redirects=False)
        assert r.status_code == 303
        conn = get_db()
        exists = conn.execute("SELECT id FROM category_references WHERE id=?", (ref["id"],)).fetchone()
        conn.close()
        assert exists is None, "Reference should be deleted"

def test_pipeline_uses_category_reference():
    with TestClient(app) as c:
        login(c, "admin@companya.example", "DemoAdmin!2026")
        # Create/ensure a category + reference
        tok = csrf_from(c.get("/admin/categories").text)
        c.post("/admin/categories",
               data={"name": "Pipeline Ref Test", "description": "for pipeline",
                     "csrf_token": tok}, follow_redirects=False)
        conn = get_db()
        cat = conn.execute("SELECT id FROM categories WHERE name='Pipeline Ref Test'").fetchone()
        conn.close()
        tok = csrf_from(c.get(f"/admin/categories/{cat['id']}/reference").text)
        c.post(f"/admin/categories/{cat['id']}/reference",
               data={"title": "Pipeline Ref", "provenance": "test",
                     "content": "SPECIAL_CATEGORY_REFERENCE_TEXT_XYZ",
                     "csrf_token": tok}, files={}, follow_redirects=False)
        logout(c)
        # Employee creates a proposal in that category, submits, runs AI
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        tok = csrf_from(c.get("/employee").text)
        c.post("/employee/proposals",
               data={"title": "Pipeline ref proposal", "category_id": cat["id"], "csrf_token": tok},
               follow_redirects=False)
        conn = get_db()
        pid = conn.execute("SELECT id FROM proposals WHERE title='Pipeline ref proposal'").fetchone()["id"]
        conn.close()
        # Fill all 10 REQs + evidence + submit + AI
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        data = {"csrf_token": tok, "title": "Pipeline ref proposal"}
        for i in range(1, 11):
            data[f"ans_REQ-{i:02d}"] = f"Detailed test answer for REQ-{i:02d} covering problem, objective, resources, evidence, timeline and success criteria clearly."
        c.post(f"/proposals/{pid}/edit", data=data, follow_redirects=False)
        for i in range(1, 11):
            tok2 = csrf_from(c.get(f"/proposals/{pid}/edit").text)
            c.post(f"/proposals/{pid}/evidence",
                   data={"csrf_token": tok2, "req_code": f"REQ-{i:02d}", "link_url": f"https://example.org/ev{i:02d}"},
                   follow_redirects=False)
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        c.post(f"/proposals/{pid}/submit", data={"csrf_token": tok}, follow_redirects=False)
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        c.post(f"/proposals/{pid}/run-ai", data={"csrf_token": tok}, follow_redirects=False)
        # Check the draft contains the reference
        conn = get_db()
        draft = conn.execute("SELECT content FROM draft_versions WHERE proposal_id=? ORDER BY version DESC LIMIT 1", (pid,)).fetchone()
        conn.close()
        assert draft is not None
        assert "SPECIAL_CATEGORY_REFERENCE_TEXT_XYZ" in draft["content"], \
            "Category reference text should appear in the draft"


# ----------------------------------------------------------------------------
# 11. Pipeline without category reference still works
# ----------------------------------------------------------------------------

def test_pipeline_without_category_reference_works():
    with TestClient(app) as c:
        login(c, "employee1@companya.example", "DemoEmp1!2026")
        # Create in a category without references (Business)
        conn = get_db()
        cat = conn.execute("SELECT id FROM categories WHERE name='Business'").fetchone()
        conn.close()
        tok = csrf_from(c.get("/employee").text)
        c.post("/employee/proposals",
               data={"title": "No ref proposal", "category_id": cat["id"], "csrf_token": tok},
               follow_redirects=False)
        conn = get_db()
        pid = conn.execute("SELECT id FROM proposals WHERE title='No ref proposal'").fetchone()["id"]
        conn.close()
        # Fill + submit + AI
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        data = {"csrf_token": tok, "title": "No ref proposal"}
        for i in range(1, 11):
            data[f"ans_REQ-{i:02d}"] = f"Detailed test answer for REQ-{i:02d} covering problem, objective, resources, evidence, timeline and success criteria clearly."
        c.post(f"/proposals/{pid}/edit", data=data, follow_redirects=False)
        for i in range(1, 11):
            tok2 = csrf_from(c.get(f"/proposals/{pid}/edit").text)
            c.post(f"/proposals/{pid}/evidence",
                   data={"csrf_token": tok2, "req_code": f"REQ-{i:02d}", "link_url": f"https://example.org/ev{i:02d}"},
                   follow_redirects=False)
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        c.post(f"/proposals/{pid}/submit", data={"csrf_token": tok}, follow_redirects=False)
        tok = csrf_from(c.get(f"/proposals/{pid}/edit").text)
        c.post(f"/proposals/{pid}/run-ai", data={"csrf_token": tok}, follow_redirects=False)
        conn = get_db()
        draft = conn.execute("SELECT content FROM draft_versions WHERE proposal_id=? ORDER BY version DESC LIMIT 1", (pid,)).fetchone()
        conn.close()
        assert draft is not None
        # No "Category Reference Material" section
        assert "Category Reference Material" not in draft["content"]
