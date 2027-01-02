import markdown as md_lib
from dotenv import load_dotenv
load_dotenv()
import time
"""Company A — Management Proposal Ecosystem: FastAPI application."""
import secrets
import shutil
from pathlib import Path
from fastapi import FastAPI, Request, Form, HTTPException, UploadFile, File
from fastapi.responses import RedirectResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.config import settings
from app.database import init_db, get_db, utcnow
from app.security import (
    COOKIE, verify_password, make_session_cookie, read_session,
    get_current_user, require_role, check_csrf, hash_password,
)
from app.services.bootstrap import seed_all
from docx import Document as _Docx
import io as _io


def _extract_text(filename: str, data: bytes):
    """Extract text from uploaded file. Returns (text_or_None, extraction_status)."""
    ext = Path(filename).suffix.lower()
    if ext in (".md", ".txt"):
        try:
            return data.decode("utf-8"), "text"
        except UnicodeDecodeError:
            return data.decode("latin-1", errors="replace"), "text"
    if ext == ".docx":
        try:
            doc = _Docx(_io.BytesIO(data))
            parts = []
            for para in doc.paragraphs:
                parts.append(para.text)
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(c.text for c in row.cells))
            return "\n".join(parts), "docx"
        except Exception as exc:
            return None, f"docx-extract-error: {exc}"
    return None, "binary-no-extract"

app = FastAPI(title=settings.APP_NAME)
templates = Jinja2Templates(directory=str(settings.BASE_DIR / "app" / "templates"))
app.mount("/static", StaticFiles(directory=str(settings.BASE_DIR / "app" / "static")), name="static")


@app.on_event("startup")
def startup():
    conn = init_db()
    seed_all(conn)
    conn.close()


def audit(conn, actor_id, action, entity="", entity_id="", detail=""):
    conn.execute(
        "INSERT INTO audit_log (actor_id, action, entity, entity_id, detail, created_at) VALUES (?,?,?,?,?,?)",
        (actor_id, action, entity, entity_id, detail, utcnow()),
    )
    conn.commit()


STATUS_LABELS = {
    "Pending Critical Verification": "Under Review",
    "Pending Management Decision": "Under Review",
    "Approved": "Approved ✓",
    "Rejected": "Rejected ✗",
    "Further Review": "Returned for Further Review",
}


def _status_label(status):
    """Neutral display label — hides internal CV/MD wording from employee/supervisor."""
    return STATUS_LABELS.get(status, status)


templates.env.filters["status_label"] = _status_label

STATUS_PILL_CLASS = {
    "Draft": "pill--draft",
    "Submitted": "pill--submitted",
    "Pending Critical Verification": "pill--review",
    "Pending Management Decision": "pill--review",
    "Needs Revision": "pill--needs-revision",
    "Clarification Required": "pill--clarification",
    "Approved": "pill--approved",
    "Rejected": "pill--rejected",
    "Further Review": "pill--further-review",
    "Deleted": "pill--muted",
}


def _status_pill_class(status):
    return STATUS_PILL_CLASS.get(status, "pill--muted")


templates.env.filters["status_pill_class"] = _status_pill_class


def render(request, name, title, user=None, flash=None, csrf_token=None, **ctx):
    sess = read_session(request)
    token = csrf_token or (sess or {}).get("csrf", "")
    return templates.TemplateResponse(name, {
        "request": request, "title": title, "user": user,
        "flash": flash, "csrf_token": token, **ctx,
    })


@app.get("/health")
def health():
    return {"status": "ok", "version": settings.APP_VERSION}


@app.get("/")
def home(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    conn.close()
    if not user:
        return RedirectResponse("/login", status_code=303)
    target = {"employee": "/employee", "supervisor": "/supervisor", "director": "/director", "itsm": "/itsm"}[user["role"]]
    return RedirectResponse(target, status_code=303)


@app.get("/login")
def login_page(request: Request):
    sess = read_session(request)
    csrf = (sess or {}).get("csrf")
    if not csrf:
        token, csrf = make_session_cookie(None)
        resp = render(request, "login.html", "Sign in", csrf_token=csrf)
        resp.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=settings.SESSION_HTTPS_ONLY, max_age=settings.SESSION_MAX_AGE_SECONDS)
        return resp
    return render(request, "login.html", "Sign in", csrf_token=csrf)


# PATCH-B-MARKER: rate limiting store
_LOGIN_FAILS = {}

@app.post("/login")
def login_submit(request: Request, email: str = Form(...), password: str = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    email_clean = email.strip().lower()
    now = time.time()
    # Check rate limit (2 attempts = 300s lockout)
    fails = [t for t in _LOGIN_FAILS.get(email_clean, []) if now - t < 300]
    _LOGIN_FAILS[email_clean] = fails
    if len(fails) >= 2:
        return render(request, "login.html", "Sign in", error="Too many failed attempts. Account locked for 5 minutes.", csrf_token=csrf_token, lockout=True)

    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE lower(email)=lower(?) AND active=1", (email_clean,)).fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        # Record failure + audit
        _LOGIN_FAILS[email_clean].append(now)
        if row:
            audit(conn, row["id"], "LOGIN FAILED", "user", str(row["id"]))
        else:
            audit(conn, None, "LOGIN FAILED (UNKNOWN)", "user", email_clean)
        conn.close()
        return render(request, "login.html", "Sign in", error="Invalid email or password", csrf_token=csrf_token)
    token, csrf = make_session_cookie(row["id"])
    audit(conn, row["id"], "LOGIN", "user", str(row["id"]))
    conn.close()
    target = {"employee": "/employee", "supervisor": "/supervisor", "director": "/director", "itsm": "/itsm"}[row["role"]]
    resp = RedirectResponse(target, status_code=303)
    resp.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=settings.SESSION_HTTPS_ONLY, max_age=settings.SESSION_MAX_AGE_SECONDS)
    return resp


@app.post("/logout")
def logout(request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(COOKIE)
    return resp


@app.get("/employee")
def employee_dashboard(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    proposals = [dict(r) for r in conn.execute(
        "SELECT p.*, c.name AS category_name FROM proposals p "
        "LEFT JOIN categories c ON c.id=p.category_id "
        "WHERE p.owner_id=? AND p.status != 'Deleted' ORDER BY p.created_at DESC",
        (user["id"],),
    ).fetchall()]
    categories = [dict(r) for r in conn.execute(
        "SELECT * FROM categories WHERE is_active=1 ORDER BY name"
    ).fetchall()]
    conn.close()
    return render(request, "employee.html", "My Proposals", user=user, proposals=proposals, categories=categories)


@app.post("/employee/proposals")
def create_proposal(request: Request, title: str = Form(...), category_id: int = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    # Validate category exists and is active
    cat = conn.execute("SELECT id, name FROM categories WHERE id=? AND is_active=1", (category_id,)).fetchone()
    if not cat:
        conn.close(); raise HTTPException(status_code=400, detail="Invalid category")
    pid = "PRP-" + secrets.token_hex(4).upper()
    conn.execute(
        "INSERT INTO proposals (id, title, owner_id, department, status, created_at, category_id) VALUES (?,?,?,?,?,?,?)",
        (pid, title.strip(), user["id"], user["department"], "Draft", utcnow(), category_id),
    )
    audit(conn, user["id"], "CREATE_PROPOSAL", "proposal", pid, f"{title.strip()} [category: {cat['name']}]")
    conn.close()
    return RedirectResponse("/employee", status_code=303)




def _supervisor_blocked(user, p) -> bool:
    """True if a supervisor is not allowed to view this proposal (assigned to someone else)."""
    return (user["role"] == "supervisor"
            and p["assigned_reviewer_id"] is not None
            and p["assigned_reviewer_id"] != user["id"])


@app.get("/proposals/{proposal_id}")
def proposal_detail(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close()
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    row = conn.execute(
        "SELECT p.*, u.display_name, u.email, r.display_name AS reviewer_name "
        "FROM proposals p JOIN users u ON u.id=p.owner_id "
        "LEFT JOIN users r ON r.id=p.assigned_reviewer_id WHERE p.id=?",
        (proposal_id,),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Proposal not found")
    p = dict(row)
    if _supervisor_blocked(user, p):
        conn.close()
        raise HTTPException(status_code=403, detail="Forbidden: this proposal is assigned to another supervisor")
    if user["role"] == "employee" and p["owner_id"] != user["id"]:
        audit(conn, user["id"], "ACCESS_DENIED", "proposal", proposal_id, "Employee attempted to view another employee's proposal")
        conn.close()
        raise HTTPException(status_code=403, detail="Forbidden: you may only view your own proposals")
    reviews = [dict(r) for r in conn.execute(
        "SELECT rv.*, u.display_name AS reviewer_name FROM reviews rv JOIN users u ON u.id=rv.reviewer_id WHERE rv.proposal_id=? ORDER BY rv.created_at DESC",
        (proposal_id,),
    ).fetchall()]
    summary = ""
    if p["status"] == "Approved":
        from app.services.documents import _collect, verification_summary
        summary = verification_summary(_collect(conn, proposal_id))
    req_reviews = {}
    req_rows = []
    answers = {}
    if user["role"] in ("director", "itsm"):
        req_reviews = {r["req_code"]: dict(r) for r in conn.execute(
            "SELECT rr.*, u.display_name AS reviewer_name FROM req_reviews rr "
            "JOIN users u ON u.id=rr.reviewer_id WHERE rr.proposal_id=?", (proposal_id,)
        ).fetchall()}
        req_rows = [dict(r) for r in conn.execute(
            "SELECT code, question FROM requirement_definitions ORDER BY code"
        ).fetchall()]
        answers = {r["req_code"]: r["answer"] for r in conn.execute(
            "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?", (proposal_id,)
        ).fetchall()}
    conn.close()
    req_error = request.query_params.get("req_error", "")
    req_reviewed = request.query_params.get("req_reviewed", "")
    return render(request, "proposal_detail.html", f"Proposal {proposal_id}", user=user, p=p, reviews=reviews, summary=summary,
                  req_reviews=req_reviews, req_rows=req_rows, answers=answers,
                  req_error=req_error, req_reviewed=req_reviewed)


@app.get("/supervisor")
def supervisor_dashboard(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["supervisor"])
    proposals = [dict(r) for r in conn.execute(
        "SELECT * FROM proposals WHERE status != 'Deleted' AND "
        "(assigned_reviewer_id = ? OR assigned_reviewer_id IS NULL) ORDER BY created_at DESC",
        (user["id"],),
    ).fetchall()]
    for pr in proposals:
        pr["gate_status"] = _latest_gate(conn, pr["id"]) or "Not run"
    reviews = [dict(r) for r in conn.execute("SELECT * FROM reviews ORDER BY created_at DESC LIMIT 20").fetchall()]

    awaiting = sum(1 for pr in proposals if pr["status"] == "Submitted")
    awaiting_revision = sum(1 for pr in proposals if pr["gate_status"] == "RETURNED FOR REVISION")
    my_decisions = conn.execute("SELECT COUNT(*) AS n FROM reviews WHERE reviewer_id=?", (user["id"],)).fetchone()["n"]
    last_row = conn.execute("SELECT MAX(created_at) AS d FROM reviews WHERE reviewer_id=?", (user["id"],)).fetchone()
    stats = {
        "awaiting": awaiting,
        "awaiting_revision": awaiting_revision,
        "my_decisions": my_decisions,
        "last_decision": last_row["d"] if last_row and last_row["d"] else "—",
    }
    conn.close()
    return render(request, "supervisor.html", "Review Queue", user=user, proposals=proposals, reviews=reviews, stats=stats)




def _latest_gate(conn, proposal_id):
    row = conn.execute(
        "SELECT gate_status FROM verification_reports WHERE proposal_id=? AND superseded=0 ORDER BY draft_version DESC, id DESC LIMIT 1",
        (proposal_id,),
    ).fetchone()
    return row["gate_status"] if row else None


@app.post("/supervisor/proposals/{proposal_id}/decision")
def supervisor_decision(proposal_id: str, request: Request, decision: str = Form(...), comments: str = Form(""), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["supervisor"])
    allowed = {"Verified — Ready for Delivery", "Needs Revision", "Insufficient Supporting Evidence"}
    if decision not in allowed:
        conn.close()
        return RedirectResponse(f"/supervisor/proposals/{proposal_id}?error=invalid_decision", status_code=303)
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close()
        raise HTTPException(status_code=404, detail="Proposal not found")
    if p["status"] != "Submitted":
        conn.close()
        return RedirectResponse(f"/supervisor/proposals/{proposal_id}?error=not_submitted", status_code=303)
    gate = _latest_gate(conn, proposal_id)
    if gate == "RETURNED FOR REVISION":
        conn.close()
        return RedirectResponse(f"/supervisor/proposals/{proposal_id}?error=awaiting_revision", status_code=303)
    if gate != "FORMATTED FOR HUMAN VERIFICATION":
        conn.close()
        return RedirectResponse(f"/supervisor/proposals/{proposal_id}?error=gate_not_passed", status_code=303)
    if p["assigned_reviewer_id"] is not None and p["assigned_reviewer_id"] != user["id"]:
        conn.close()
        return RedirectResponse(f"/supervisor/proposals/{proposal_id}?error=not_assigned", status_code=303)
    conn.execute(
        "INSERT INTO reviews (proposal_id, reviewer_id, decision, comments, created_at) VALUES (?,?,?,?,?)",
        (proposal_id, user["id"], decision, comments.strip(), utcnow()),
    )
    new_status = "Pending Critical Verification" if decision.startswith("Verified") else ("Needs Revision" if decision == "Needs Revision" else "Clarification Required")
    conn.execute("UPDATE proposals SET status=? WHERE id=?", (new_status, proposal_id))
    if not decision.startswith("Verified"):
        conn.execute(
            "UPDATE verification_reports SET superseded=1 WHERE proposal_id=? AND superseded=0",
            (proposal_id,),
        )
    if decision.startswith("Verified"):
        # Phase 4.1: Verified → Pending Critical Verification. Snapshot moved to Approved (Phase 4.7).
        notify(conn, p["owner_id"], proposal_id, "DECISION", f"Proposal {proposal_id} is now Under Review.")
        # Notify ITSM, Director, Admin — they do Critical Verification
        cv_users = conn.execute("SELECT id FROM users WHERE role IN ('itsm','director') AND active=1").fetchall()
        for r_user in cv_users:
            notify(conn, r_user["id"], proposal_id, "CRITICAL_VERIFICATION", f"Proposal {proposal_id} ({p['title']}) is ready for Critical Verification.")
    else:
        notify(conn, p["owner_id"], proposal_id, "DECISION", f"Decision on {proposal_id}: {decision}. {comments.strip()}")
    audit(conn, user["id"], "REVIEW_DECISION", "proposal", proposal_id, decision)
    conn.commit()
    conn.close()
    code = "verified" if decision.startswith("Verified") else ("revision" if decision == "Needs Revision" else "clarification")
    return RedirectResponse(f"/supervisor/proposals/{proposal_id}?recorded={code}", status_code=303)


@app.get("/critical-verifications")
def critical_verifications_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm", "director"])
    proposals = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status = 'Pending Critical Verification' ORDER BY p.submitted_at DESC"
    ).fetchall()]
    conn.close()
    return render(request, "critical_verifications.html", "Critical Verification Queue", user=user, proposals=proposals)


@app.get("/proposals/{proposal_id}/critical-verification")
def proposal_critical_verification(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm", "director"])
    p = conn.execute("SELECT p.*, u.display_name, u.email, u.department AS owner_dept "
                     "FROM proposals p JOIN users u ON u.id=p.owner_id WHERE p.id=?",
                     (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    rows = _load_form(conn, proposal_id)
    drafts = [dict(r) for r in conn.execute(
        "SELECT * FROM draft_versions WHERE proposal_id=? ORDER BY version DESC", (proposal_id,)
    ).fetchall()]
    latest_draft = drafts[0] if drafts else None
    cv_records = [dict(r) for r in conn.execute(
        "SELECT cv.*, u.display_name AS verifier_name FROM critical_verifications cv "
        "JOIN users u ON u.id=cv.verifier_id WHERE cv.proposal_id=? ORDER BY cv.id DESC",
        (proposal_id,)
    ).fetchall()]
    from app.services.markdown import render_markdown
    draft_html = render_markdown(latest_draft["content"]) if latest_draft else ""
    conn.close()
    return render(request, "critical_verification_detail.html", f"Critical Verification {proposal_id}",
                  user=user, p=dict(p), rows=rows, draft_html=draft_html, latest_draft=latest_draft,
                  cv_records=cv_records)


@app.post("/proposals/{proposal_id}/critical-verification")
def proposal_critical_verification_record(proposal_id: str, request: Request,
                                           outcome: str = Form(...), comments: str = Form(""),
                                           csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm", "director"])
    if outcome not in ("Pass", "Fail"):
        conn.close(); raise HTTPException(status_code=400, detail="Invalid outcome — must be Pass or Fail")
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if p["status"] != "Pending Critical Verification":
        conn.close(); raise HTTPException(status_code=409, detail="Proposal is not in Pending Critical Verification")
    conn.execute(
        "INSERT INTO critical_verifications (proposal_id, verifier_id, verifier_role, decision, comments, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (proposal_id, user["id"], user["role"], outcome, comments.strip(), utcnow()),
    )
    if outcome == "Pass":
        conn.execute("UPDATE proposals SET status=? WHERE id=?", ("Pending Management Decision", proposal_id))
        # Notify the Director(s) — they make the management decision
        directors = conn.execute("SELECT id FROM users WHERE role='director' AND active=1").fetchall()
        for d in directors:
            notify(conn, d["id"], proposal_id, "MANAGEMENT_DECISION",
                   f"Proposal {proposal_id} ({p['title']}) passed Critical Verification — awaiting your Management Decision.")
    else:
        conn.execute("UPDATE proposals SET status=? WHERE id=?", ("Needs Revision", proposal_id))
        conn.execute("UPDATE verification_reports SET superseded=1 WHERE proposal_id=? AND superseded=0", (proposal_id,))
        # Notify supervisor (no CV details) + employee (no CV details)
        if p["assigned_reviewer_id"]:
            notify(conn, p["assigned_reviewer_id"], proposal_id, "NEEDS_REVISION",
                   f"Proposal {proposal_id} ({p['title']}) returned for revision after Critical Verification.")
        notify(conn, p["owner_id"], proposal_id, "NEEDS_REVISION",
               f"Proposal {proposal_id} returned for revision. Please revise and resubmit.")
    audit(conn, user["id"], "CRITICAL_VERIFICATION", "proposal", proposal_id, f"{outcome} — {comments.strip()[:100]}")
    conn.commit(); conn.close()
    return RedirectResponse("/critical-verifications", status_code=303)



# ── Critique Verification (per-finding) — Phase 1 ──────────────
def _finding_verification_rows(conn, proposal_id):
    """Return latest findings + current verification per finding for a proposal."""
    latest_ver = conn.execute(
        "SELECT MAX(draft_version) AS v FROM critique_findings WHERE proposal_id=?",
        (proposal_id,),
    ).fetchone()["v"] or 0
    findings = [dict(r) for r in conn.execute(
        "SELECT * FROM critique_findings WHERE proposal_id=? AND draft_version=? ORDER BY id",
        (proposal_id, latest_ver),
    ).fetchall()]
    fvs = {r["finding_id"]: dict(r) for r in conn.execute(
        "SELECT fv.*, u.display_name AS verifier_name FROM finding_verifications fv "
        "JOIN users u ON u.id=fv.verifier_id WHERE fv.proposal_id=?", (proposal_id,)
    ).fetchall()}
    return findings, fvs


@app.get("/proposals/{proposal_id}/critique-verification")
def critique_verification_page(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    require_role(user, ["supervisor", "director", "itsm"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    findings, fvs = _finding_verification_rows(conn, proposal_id)
    conn.close()
    return render(request, "critique_verification.html", f"Critique Verification {proposal_id}",
                  user=user, p=dict(p), findings=findings, fvs=fvs,
                  error=request.query_params.get("error", ""),
                  reviewed=request.query_params.get("reviewed", ""))


@app.post("/proposals/{proposal_id}/finding/{finding_id}/verify")
def finding_verify(proposal_id: str, finding_id: int, request: Request,
                   action: str = Form(...), amended_text: str = Form(""),
                   comment: str = Form(""), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db(); user = get_current_user(request, conn)
    require_role(user, ["supervisor", "director", "itsm"])
    if action not in ("accepted", "rejected", "amended"):
        conn.close(); raise HTTPException(status_code=400, detail="Invalid action")
    finding = conn.execute(
        "SELECT * FROM critique_findings WHERE id=? AND proposal_id=?", (finding_id, proposal_id)
    ).fetchone()
    if not finding:
        conn.close(); raise HTTPException(status_code=404, detail="Finding not found")
    if action == "rejected" and not comment.strip():
        conn.close()
        return RedirectResponse(f"/proposals/{proposal_id}/critique-verification?error=comment_required#finding-{finding_id}", status_code=303)
    if action == "amended" and not amended_text.strip():
        conn.close()
        return RedirectResponse(f"/proposals/{proposal_id}/critique-verification?error=amended_required#finding-{finding_id}", status_code=303)

    prev = conn.execute(
        "SELECT action FROM finding_verifications WHERE finding_id=?", (finding_id,)
    ).fetchone()
    prev_action = prev["action"] if prev else ""
    now = utcnow()

    conn.execute(
        "INSERT INTO finding_verifications (finding_id, proposal_id, verifier_id, verifier_role, action, amended_text, comment, created_at) "
        "VALUES (?,?,?,?,?,?,?,?) "
        "ON CONFLICT(finding_id) DO UPDATE SET verifier_id=excluded.verifier_id, verifier_role=excluded.verifier_role, "
        "action=excluded.action, amended_text=excluded.amended_text, comment=excluded.comment, created_at=excluded.created_at",
        (finding_id, proposal_id, user["id"], user["role"], action, amended_text.strip(), comment.strip(), now),
    )
    new_res_state = {"accepted": "resolved", "rejected": "dismissed", "amended": "amended"}[action]
    conn.execute("UPDATE critique_findings SET resolution_state=? WHERE id=?", (new_res_state, finding_id))

    import json as _json
    audit(conn, user["id"], f"FINDING_{action.upper()}", "critique_finding", str(finding_id),
          _json.dumps({
              "proposal_id": proposal_id, "finding_id": finding_id,
              "user_id": user["id"], "role": user["role"],
              "previous_status": prev_action, "new_status": action,
              "original_finding": finding["finding"] or "",
              "amended_text": amended_text.strip(),
              "comment": comment.strip(), "timestamp": now,
          }))
    conn.commit(); conn.close()
    return RedirectResponse(f"/proposals/{proposal_id}/critique-verification?reviewed={finding_id}#finding-{finding_id}", status_code=303)


@app.get("/proposals/{proposal_id}/management-decision")
def proposal_management_decision(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director"])
    p = conn.execute("SELECT p.*, u.display_name, u.email, u.department AS owner_dept "
                     "FROM proposals p JOIN users u ON u.id=p.owner_id WHERE p.id=?",
                     (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if p["status"] != "Pending Management Decision":
        conn.close(); raise HTTPException(status_code=409, detail=f"Proposal is not in Pending Management Decision (status: {p['status']})")
    rows = _load_form(conn, proposal_id)
    drafts = [dict(r) for r in conn.execute(
        "SELECT * FROM draft_versions WHERE proposal_id=? ORDER BY version DESC", (proposal_id,)
    ).fetchall()]
    latest_draft = drafts[0] if drafts else None
    cv_records = [dict(r) for r in conn.execute(
        "SELECT cv.*, u.display_name AS verifier_name FROM critical_verifications cv "
        "JOIN users u ON u.id=cv.verifier_id WHERE cv.proposal_id=? ORDER BY cv.id DESC",
        (proposal_id,)
    ).fetchall()]
    findings, fvs = _finding_verification_rows(conn, proposal_id)
    accepted = [f for f in findings if fvs.get(f["id"], {}).get("action") == "accepted"]
    amended  = [f for f in findings if fvs.get(f["id"], {}).get("action") == "amended"]
    rejected = [f for f in findings if fvs.get(f["id"], {}).get("action") == "rejected"]
    awaiting = [f for f in findings if f["id"] not in fvs]
    from app.services.markdown import render_markdown
    draft_html = render_markdown(latest_draft["content"]) if latest_draft else ""
    conn.close()
    return render(request, "management_decision_detail.html", f"Management Decision {proposal_id}",
                  user=user, p=dict(p), rows=rows, draft_html=draft_html, latest_draft=latest_draft,
                  cv_records=cv_records, findings=findings, fvs=fvs,
                  accepted=accepted, amended=amended, rejected=rejected, awaiting=awaiting)


@app.post("/proposals/{proposal_id}/management-decision")
def proposal_management_decision_record(proposal_id: str, request: Request,
                                        decision: str = Form(...), comments: str = Form(""),
                                        csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director"])
    if decision not in ("Approved", "Rejected", "Further Review"):
        conn.close(); raise HTTPException(status_code=400, detail="Invalid decision")
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if p["status"] != "Pending Management Decision":
        conn.close(); raise HTTPException(status_code=409, detail="Proposal is not in Pending Management Decision")
    conn.execute(
        "INSERT INTO management_decisions (proposal_id, director_id, decision, comments, created_at) "
        "VALUES (?,?,?,?,?)",
        (proposal_id, user["id"], decision, comments.strip(), utcnow()),
    )
    if decision == "Approved":
        conn.execute("UPDATE proposals SET status=? WHERE id=?", ("Approved", proposal_id))
        # Snapshot — moved here from Verified (Phase 4.7/4.6)
        from app.services.documents import _collect, to_pdf, to_docx
        conn.commit()
        data_obj = _collect(conn, proposal_id)
        sdir = _snapshot_dir()
        import secrets as _secrets
        token = _secrets.token_hex(6)
        pdf_name = f"{proposal_id}_{token}.pdf"
        docx_name = f"{proposal_id}_{token}.docx"
        (sdir / pdf_name).write_bytes(to_pdf(data_obj))
        (sdir / docx_name).write_bytes(to_docx(data_obj))
        md_id = conn.execute("SELECT id FROM management_decisions WHERE proposal_id=? ORDER BY id DESC LIMIT 1", (proposal_id,)).fetchone()["id"]
        conn.execute("INSERT INTO document_snapshots (proposal_id, review_id, pdf_path, docx_path, created_at) VALUES (?,?,?,?,?)",
                     (proposal_id, md_id, pdf_name, docx_name, utcnow()))
        notify(conn, p["owner_id"], proposal_id, "APPROVED", f"Proposal {proposal_id} APPROVED by Director. {comments.strip()}")
        if p["assigned_reviewer_id"]:
            notify(conn, p["assigned_reviewer_id"], proposal_id, "APPROVED", f"Proposal {proposal_id} APPROVED by Director.")
    elif decision == "Rejected":
        conn.execute("UPDATE proposals SET status=? WHERE id=?", ("Rejected", proposal_id))
        notify(conn, p["owner_id"], proposal_id, "REJECTED", f"Proposal {proposal_id} REJECTED by Director. {comments.strip()}")
        if p["assigned_reviewer_id"]:
            notify(conn, p["assigned_reviewer_id"], proposal_id, "REJECTED", f"Proposal {proposal_id} REJECTED by Director.")
    else:  # Further Review
        conn.execute("UPDATE proposals SET status=? WHERE id=?", ("Further Review", proposal_id))
        notify(conn, p["owner_id"], proposal_id, "FURTHER_REVIEW", f"Proposal {proposal_id} returned for Further Review. {comments.strip()}")
        if p["assigned_reviewer_id"]:
            notify(conn, p["assigned_reviewer_id"], proposal_id, "FURTHER_REVIEW", f"Proposal {proposal_id} returned for Further Review by Director.")
    audit(conn, user["id"], "MANAGEMENT_DECISION", "proposal", proposal_id, f"{decision} — {comments.strip()[:100]}")
    conn.commit(); conn.close()
    return RedirectResponse("/director", status_code=303)


@app.get("/admin/categories")
def admin_categories_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    categories = [dict(r) for r in conn.execute(
        "SELECT c.*, (SELECT COUNT(*) FROM proposals p WHERE p.category_id=c.id) AS proposal_count "
        "FROM categories c ORDER BY c.name"
    ).fetchall()]
    conn.close()
    return render(request, "admin_categories.html", "Categories", user=user, categories=categories)


@app.post("/admin/categories")
def admin_category_create(request: Request, name: str = Form(...), description: str = Form(""),
                          csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    name_clean = name.strip()
    if not name_clean:
        conn.close(); raise HTTPException(status_code=400, detail="Name required")
    import re as _re
    slug = _re.sub(r"[^a-z0-9]+", "_", name_clean.lower()).strip("_") or f"cat_{secrets.token_hex(3)}"
    try:
        conn.execute(
            "INSERT INTO categories (name, slug, description, is_official, is_active, created_at) VALUES (?,?,?,?,?,?)",
            (name_clean, slug, description.strip(), 0, 1, utcnow()),
        )
    except Exception as e:
        conn.close(); raise HTTPException(status_code=400, detail=f"Could not create category: {e}")
    audit(conn, user["id"], "CREATE_CATEGORY", "category", slug, name_clean)
    conn.commit(); conn.close()
    return RedirectResponse("/admin/categories", status_code=303)


@app.post("/admin/categories/{category_id}/toggle")
def admin_category_toggle(category_id: int, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT is_active FROM categories WHERE id=?", (category_id,)).fetchone()
    if not row:
        conn.close(); raise HTTPException(status_code=404, detail="Category not found")
    new_val = 0 if row["is_active"] else 1
    conn.execute("UPDATE categories SET is_active=? WHERE id=?", (new_val, category_id))
    audit(conn, user["id"], "TOGGLE_CATEGORY", "category", str(category_id), f"active={new_val}")
    conn.commit(); conn.close()
    return RedirectResponse("/admin/categories", status_code=303)


@app.post("/admin/categories/{category_id}/edit")
def admin_category_edit(category_id: int, request: Request, name: str = Form(...),
                        description: str = Form(""), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT id FROM categories WHERE id=?", (category_id,)).fetchone()
    if not row:
        conn.close(); raise HTTPException(status_code=404, detail="Category not found")
    conn.execute("UPDATE categories SET name=?, description=? WHERE id=?",
                 (name.strip(), description.strip(), category_id))
    audit(conn, user["id"], "EDIT_CATEGORY", "category", str(category_id), name.strip())
    conn.commit(); conn.close()
    return RedirectResponse("/admin/categories", status_code=303)


@app.get("/admin/categories/{category_id}/reference")
def admin_category_reference_page(category_id: int, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    cat = conn.execute("SELECT * FROM categories WHERE id=?", (category_id,)).fetchone()
    if not cat:
        conn.close(); raise HTTPException(status_code=404, detail="Category not found")
    refs = [dict(r) for r in conn.execute(
        "SELECT * FROM category_references WHERE category_id=? ORDER BY id DESC", (category_id,)
    ).fetchall()]
    conn.close()
    return render(request, "admin_category_reference.html",
                  f"Reference: {cat['name']}", user=user, category=dict(cat), refs=refs)


@app.post("/admin/categories/{category_id}/reference")
async def admin_category_reference_upload(category_id: int, request: Request):
    form = await request.form()
    check_csrf(request, form.get("csrf_token", ""))
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    cat = conn.execute("SELECT id, name FROM categories WHERE id=?", (category_id,)).fetchone()
    if not cat:
        conn.close(); raise HTTPException(status_code=404, detail="Category not found")
    title = str(form.get("title", "")).strip()
    provenance = str(form.get("provenance", "")).strip()
    content = str(form.get("content", ""))
    upload = form.get("file")
    if not title:
        conn.close(); raise HTTPException(status_code=400, detail="title is required")
    source = "paste"
    if upload is not None and getattr(upload, "filename", ""):
        original = Path(upload.filename).name
        upload.file.seek(0)
        data = upload.file.read()
        if len(data) > settings.MAX_UPLOAD_BYTES:
            conn.close(); raise HTTPException(status_code=400, detail="File too large")
        extracted, status = _extract_text(original, data)
        if extracted is None:
            conn.close(); raise HTTPException(status_code=400, detail=f"Could not extract text ({status}); paste the content instead")
        content = extracted
        source = f"file:{original} [{status}]"
        if not provenance:
            provenance = original
    if not content.strip():
        conn.close(); raise HTTPException(status_code=400, detail="Either content or a file is required")
    next_version = (conn.execute(
        "SELECT COALESCE(MAX(version),0)+1 AS v FROM category_references WHERE category_id=?", (category_id,)
    ).fetchone()["v"])
    conn.execute(
        "INSERT INTO category_references (category_id, title, provenance, content, version, created_at) VALUES (?,?,?,?,?,?)",
        (category_id, title, provenance, content, next_version, utcnow()),
    )
    audit(conn, user["id"], "ADD_CATEGORY_REF", "category", str(category_id), f"{title} v{next_version} [{source}]")
    conn.commit(); conn.close()
    return RedirectResponse(f"/admin/categories/{category_id}/reference", status_code=303)


@app.post("/admin/categories/{category_id}/reference/{ref_id}/delete")
def admin_category_reference_delete(category_id: int, ref_id: int, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT * FROM category_references WHERE id=? AND category_id=?", (ref_id, category_id)).fetchone()
    if not row:
        conn.close(); raise HTTPException(status_code=404, detail="Reference not found")
    conn.execute("DELETE FROM category_references WHERE id=?", (ref_id,))
    audit(conn, user["id"], "DELETE_CATEGORY_REF", "category", str(category_id), f"deleted ref {ref_id}: {row['title']}")
    conn.commit(); conn.close()
    return RedirectResponse(f"/admin/categories/{category_id}/reference", status_code=303)


@app.get("/admin")
def admin_dashboard(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    users = [dict(r) for r in conn.execute("SELECT * FROM users ORDER BY id").fetchall()]
    skill_files = [dict(r) for r in conn.execute("SELECT * FROM skill_files ORDER BY filename").fetchall()]
    notes = [dict(r) for r in conn.execute("SELECT * FROM methodology_notes").fetchall()]
    audit_rows = [dict(r) for r in conn.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 25").fetchall()]
    conn.close()
    return render(request, "admin.html", "Admin", user=user, users=users, skill_files=skill_files, notes=notes, audit=audit_rows)

@app.get("/director")
def director_dashboard(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director"])
    # Pipeline counts by status
    counts_rows = conn.execute(
        "SELECT status, COUNT(*) AS n FROM proposals WHERE status != 'Deleted' GROUP BY status"
    ).fetchall()
    pipeline_counts = {r["status"]: r["n"] for r in counts_rows}
    # Management Decision queue
    md_queue = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status = 'Pending Management Decision' ORDER BY p.submitted_at DESC"
    ).fetchall()]
    # Critical Verification queue
    cv_queue = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status = 'Pending Critical Verification' ORDER BY p.submitted_at DESC"
    ).fetchall()]
    # Recent decisions by this director
    recent_decisions = [dict(r) for r in conn.execute(
        "SELECT md.*, p.title AS proposal_title FROM management_decisions md "
        "JOIN proposals p ON p.id=md.proposal_id "
        "WHERE md.director_id=? ORDER BY md.id DESC LIMIT 10", (user["id"],)
    ).fetchall()]
    # Approval rate — this director's own decisions
    dir_decisions = [dict(r) for r in conn.execute(
        "SELECT decision, COUNT(*) AS n FROM management_decisions WHERE director_id=? GROUP BY decision",
        (user["id"],)
    ).fetchall()]
    decision_stats = {r["decision"]: r["n"] for r in dir_decisions}
    total_decisions = sum(decision_stats.values())
    approval_rate = (
        round(decision_stats.get("Approved", 0) / total_decisions * 100, 1)
        if total_decisions else 0
    )
    # All proposals — read-only full list
    all_proposals = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status != 'Deleted' ORDER BY p.created_at DESC LIMIT 200"
    ).fetchall()]
    conn.close()
    return render(request, "director.html", "Director Dashboard", user=user,
                  pipeline_counts=pipeline_counts, md_queue=md_queue, cv_queue=cv_queue,
                  recent_decisions=recent_decisions, decision_stats=decision_stats,
                  total_decisions=total_decisions, approval_rate=approval_rate,
                  all_proposals=all_proposals)


@app.get("/itsm")
def itsm_dashboard(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    cv_queue = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status = 'Pending Critical Verification' "
        "ORDER BY p.submitted_at DESC"
    ).fetchall()]
    proposals = [dict(r) for r in conn.execute(
        "SELECT p.*, u.display_name AS owner_name FROM proposals p "
        "JOIN users u ON u.id=p.owner_id "
        "WHERE p.status NOT IN ('Draft','Deleted') ORDER BY p.created_at DESC LIMIT 50"
    ).fetchall()]
    conn.close()
    return render(request, "itsm.html", "ITSM Dashboard", user=user, cv_queue=cv_queue, proposals=proposals)


@app.post("/employee/proposals/{proposal_id}/delete")
def delete_proposal(proposal_id: str, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close()
        raise HTTPException(status_code=404, detail="Proposal not found")
    if p["owner_id"] != user["id"]:
        audit(conn, user["id"], "DELETE_DENIED", "proposal", proposal_id, "Employee attempted to delete another employee's proposal")
        conn.close()
        raise HTTPException(status_code=403, detail="Forbidden: you may only delete your own proposals")
    if p["status"] == "Approved":
        conn.close(); raise HTTPException(status_code=409, detail="Proposal is Verified and locked; it cannot be deleted")
    conn.execute("UPDATE proposals SET status='Deleted' WHERE id=?", (proposal_id,))
    audit(conn, user["id"], "DELETE_PROPOSAL", "proposal", proposal_id, f"Soft-deleted (was: {p['status']}) — {p['title']}")
    conn.close()
    return RedirectResponse("/employee", status_code=303)

def _status_for(conn, proposal_id, req_code, req_type, answer):
    has_answer = bool(answer and answer.strip())
    is_na = has_answer and answer.strip().upper() == "N/A"
    ev_count = conn.execute(
        "SELECT COUNT(*) AS n FROM evidence WHERE proposal_id=? AND req_code=?",
        (proposal_id, req_code),
    ).fetchone()["n"]
    if not has_answer:
        return "Pending"
    if is_na:
        if req_type == "Conditional":
            return "N/A for review" if ev_count > 0 else "N/A reason pending"
        return "Input required"
    if ev_count == 0:
        return "Evidence Pending"
    return "Ready for Review"


def _load_form(conn, proposal_id):
    reqs = [dict(r) for r in conn.execute("SELECT * FROM requirement_definitions ORDER BY code").fetchall()]
    answers = {r["req_code"]: r["answer"] for r in conn.execute(
        "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?", (proposal_id,)
    ).fetchall()}
    evidence = [dict(r) for r in conn.execute(
        "SELECT * FROM evidence WHERE proposal_id=? ORDER BY req_code, id", (proposal_id,)
    ).fetchall()]
    rows = []
    for r in reqs:
        ans = answers.get(r["code"], "")
        rows.append({
            "code": r["code"], "framework": r["framework"], "question": r["question"],
            "requirement_type": r["requirement_type"], "answer": ans,
            "status": _status_for(conn, proposal_id, r["code"], r["requirement_type"], ans),
            "evidence": [e for e in evidence if e["req_code"] == r["code"]],
        })
    return rows



@app.post("/proposals/{proposal_id}/req/{req_code}/review")
def req_review(proposal_id: str, request: Request, req_code: str,
               decision: str = Form(...), comment: str = Form(""), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db(); user = get_current_user(request, conn)
    require_role(user, ["director", "itsm"])
    if decision not in ("approved", "not_approved"):
        conn.close(); raise HTTPException(status_code=400, detail="Invalid decision")
    if decision == "not_approved" and not comment.strip():
        conn.close()
        return RedirectResponse(f"/proposals/{proposal_id}?req_error=comment_required#{req_code}", status_code=303)
    conn.execute(
        "INSERT INTO req_reviews (proposal_id, req_code, reviewer_id, decision, comment, updated_at) "
        "VALUES (?,?,?,?,?,?) "
        "ON CONFLICT(proposal_id, req_code) DO UPDATE SET reviewer_id=excluded.reviewer_id, "
        "decision=excluded.decision, comment=excluded.comment, updated_at=excluded.updated_at",
        (proposal_id, req_code, user["id"], decision, comment.strip(), utcnow()),
    )
    audit(conn, user["id"], "REQ_REVIEW", "proposal", proposal_id, f"{req_code}:{decision}")
    conn.commit(); conn.close()
    return RedirectResponse(f"/proposals/{proposal_id}?req_reviewed={req_code}#{req_code}", status_code=303)


@app.get("/proposals/{proposal_id}/edit")
def edit_proposal(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden: not your proposal")
    rows = _load_form(conn, proposal_id)
    categories = [dict(r) for r in conn.execute("SELECT id, name FROM categories WHERE is_active=1 ORDER BY name").fetchall()]
    req_reviews = {r["req_code"]: dict(r) for r in conn.execute(
        "SELECT rr.*, u.display_name AS reviewer_name FROM req_reviews rr "
        "JOIN users u ON u.id=rr.reviewer_id WHERE rr.proposal_id=?", (proposal_id,)
    ).fetchall()}
    conn.close()
    return render(request, "proposal_form.html", f"Edit {proposal_id}", user=user, p=dict(p), rows=rows, categories=categories, req_reviews=req_reviews)


@app.post("/proposals/{proposal_id}/edit")
async def save_proposal(proposal_id: str, request: Request):
    form = await request.form()
    csrf_token = form.get("csrf_token", "")
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if p["status"] in ("Submitted", "Verified"):
        conn.close(); raise HTTPException(status_code=409, detail="Proposal is locked while under review or after verification")
    title = str(form.get("title", "")).strip() or p["title"]
    conn.execute("UPDATE proposals SET title=? WHERE id=?", (title, proposal_id))
    # Phase 5.2: optional category change
    category_id_raw = form.get("category_id", "")
    if category_id_raw and str(category_id_raw).strip().isdigit():
        cat_id = int(str(category_id_raw).strip())
        cat = conn.execute("SELECT id FROM categories WHERE id=? AND is_active=1", (cat_id,)).fetchone()
        if cat:
            conn.execute("UPDATE proposals SET category_id=? WHERE id=?", (cat_id, proposal_id))
    reqs = [r["code"] for r in conn.execute("SELECT code FROM requirement_definitions").fetchall()]
    for code in reqs:
        ans = str(form.get(f"ans_{code}", "")).strip()
        old_row = conn.execute(
            "SELECT answer FROM proposal_answers WHERE proposal_id=? AND req_code=?", (proposal_id, code)
        ).fetchone()
        old_ans = (old_row["answer"] if old_row else "") or ""
        if old_ans != ans:
            rr = conn.execute(
                "SELECT decision FROM req_reviews WHERE proposal_id=? AND req_code=?", (proposal_id, code)
            ).fetchone()
            if rr and rr["decision"] == "not_approved":
                conn.execute("DELETE FROM req_reviews WHERE proposal_id=? AND req_code=?", (proposal_id, code))
        conn.execute(
            "INSERT INTO proposal_answers (proposal_id, req_code, answer, updated_at) VALUES (?,?,?,?) "
            "ON CONFLICT(proposal_id, req_code) DO UPDATE SET answer=excluded.answer, updated_at=excluded.updated_at",
            (proposal_id, code, ans, utcnow()),
        )
    audit(conn, user["id"], "SAVE_PROPOSAL", "proposal", proposal_id, "answers saved")
    conn.close()
    return RedirectResponse(f"/proposals/{proposal_id}/edit?saved=1", status_code=303)


ALLOWED_EXT = {".pdf", ".docx", ".xlsx", ".xls", ".png", ".jpg", ".jpeg", ".txt", ".csv"}




def _safe_link(url: str) -> str | None:
    """Return the url only if it is http/https, otherwise None."""
    u = (url or "").strip()
    if not u:
        return ""
    low = u.lower()
    if low.startswith("http://") or low.startswith("https://"):
        return u
    return None


@app.post("/proposals/{proposal_id}/evidence")
async def add_evidence(proposal_id: str, request: Request):
    form = await request.form()
    check_csrf(request, form.get("csrf_token", ""))
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if p["status"] not in ("Draft", "Needs Revision", "Clarification Required", "Further Review"):
        conn.close(); raise HTTPException(status_code=409, detail="Evidence is locked while the proposal is under review or verified")
    req_code = str(form.get("req_code", "")).strip()
    raw_link = str(form.get("link_url", "")).strip()
    # Only validate link if the user actually typed something.
    # If link is empty, we allow file-only uploads.
    if raw_link:
        link_url = _safe_link(raw_link)
        if link_url is None:
            conn.close()
            raise HTTPException(status_code=400, detail="Evidence link must start with http:// or https://")
    else:
        link_url = None
    upload = form.get("file")
    now = utcnow()
    if link_url:
        conn.execute(
            "INSERT INTO evidence (proposal_id, req_code, kind, label, link_url, uploaded_by, uploaded_at) VALUES (?,?,?,?,?,?,?)",
            (proposal_id, req_code, "link", link_url, link_url, user["id"], now),
        )
    if upload is not None and getattr(upload, "filename", ""):
        original = Path(upload.filename).name
        ext = Path(original).suffix.lower()
        if ext not in ALLOWED_EXT:
            conn.close(); raise HTTPException(status_code=400, detail=f"File type not allowed: {ext}")
        settings.PRIVATE_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        upload.file.seek(0)
        data = upload.file.read()
        if len(data) > settings.MAX_UPLOAD_BYTES:
            conn.close()
            raise HTTPException(status_code=400, detail=f"File too large: max {settings.MAX_UPLOAD_BYTES // (1024*1024)} MB")
        stored = f"{proposal_id}_{secrets.token_hex(6)}{ext}"
        dest = settings.PRIVATE_UPLOADS_DIR / stored
        with dest.open("wb") as fh:
            fh.write(data)
        conn.execute(
            "INSERT INTO evidence (proposal_id, req_code, kind, label, original_name, stored_name, uploaded_by, uploaded_at) VALUES (?,?,?,?,?,?,?,?)",
            (proposal_id, req_code, "file", original, original, stored, user["id"], now),
        )
    audit(conn, user["id"], "ADD_EVIDENCE", "proposal", proposal_id, req_code)
    conn.close()
    _frag = f"#req-{req_code}" if req_code else ""
    return RedirectResponse(f"/proposals/{proposal_id}/edit?saved=1{_frag}", status_code=303)


@app.post("/proposals/{proposal_id}/evidence/{eid}/delete")
def delete_evidence(proposal_id: str, eid: int, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if p["status"] not in ("Draft", "Needs Revision", "Clarification Required", "Further Review"):
        conn.close(); raise HTTPException(status_code=409, detail="Evidence is locked while the proposal is under review or verified")
    ev = conn.execute("SELECT * FROM evidence WHERE id=? AND proposal_id=?", (eid, proposal_id)).fetchone()
    if ev and ev["stored_name"]:
        f = settings.PRIVATE_UPLOADS_DIR / ev["stored_name"]
        if f.exists():
            f.unlink()
    conn.execute("DELETE FROM evidence WHERE id=? AND proposal_id=?", (eid, proposal_id))
    audit(conn, user["id"], "DELETE_EVIDENCE", "proposal", proposal_id, str(eid))
    conn.close()
    _req = locals().get("req_code") or locals().get("code") or ""
    _frag = f"#req-{_req}" if _req else ""
    return RedirectResponse(f"/proposals/{proposal_id}/edit?saved=1{_frag}", status_code=303)

def notify(conn, user_id, proposal_id, kind, message):
    conn.execute(
        "INSERT INTO notifications (user_id, proposal_id, kind, message, is_read, created_at) VALUES (?,?,?,?,0,?)",
        (user_id, proposal_id, kind, message, utcnow()),
    )


def _validate_for_submit(conn, proposal_id):
    reqs = [dict(r) for r in conn.execute("SELECT * FROM requirement_definitions ORDER BY code").fetchall()]
    answers = {r["req_code"]: r["answer"] for r in conn.execute(
        "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?", (proposal_id,)
    ).fetchall()}
    ev = {r["req_code"]: r["n"] for r in conn.execute(
        "SELECT req_code, COUNT(*) AS n FROM evidence WHERE proposal_id=? GROUP BY req_code", (proposal_id,)
    ).fetchall()}
    missing_mandatory = []
    warnings = []
    for r in reqs:
        code = r["code"]
        ans = (answers.get(code) or "").strip()
        if r["requirement_type"] == "Mandatory" and not ans:
            missing_mandatory.append(code)
        elif ans and ans.upper() != "N/A" and ev.get(code, 0) == 0:
            warnings.append(code)
    return missing_mandatory, warnings


@app.post("/proposals/{proposal_id}/submit")
def submit_proposal(proposal_id: str, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if p["status"] not in ("Draft", "Needs Revision", "Clarification Required", "Further Review"):
        conn.close(); raise HTTPException(status_code=409, detail="Proposal is not in an editable state")
    missing, warnings = _validate_for_submit(conn, proposal_id)

    if missing:
        conn.close()
        return RedirectResponse(f"/proposals/{proposal_id}/edit?error=missing&codes={','.join(missing)}", status_code=303)
    conn.execute("UPDATE verification_reports SET superseded=1 WHERE proposal_id=?", (proposal_id,))
    conn.execute("UPDATE proposals SET status='Submitted', submitted_at=? WHERE id=?", (utcnow(), proposal_id))
    routed = conn.execute(
        "SELECT reviewer_id FROM reviewer_routing WHERE department=?", (p["department"],)
    ).fetchone()
    if routed:
        conn.execute("UPDATE proposals SET assigned_reviewer_id=? WHERE id=?", (routed["reviewer_id"], proposal_id))
        notify(conn, routed["reviewer_id"], proposal_id, "SUBMITTED",
               f"Proposal {proposal_id} ({p['title']}) submitted for review (routed to you for {p['department']}).")
    else:
        reviewers = conn.execute("SELECT id FROM users WHERE role='supervisor' AND active=1").fetchall()
        for rv in reviewers:
            notify(conn, rv["id"], proposal_id, "SUBMITTED", f"Proposal {proposal_id} ({p['title']}) submitted for review.")
    audit(conn, user["id"], "SUBMIT_PROPOSAL", "proposal", proposal_id, "warnings: " + (",".join(warnings) if warnings else "none"))
    conn.close()
    return RedirectResponse("/employee", status_code=303)


@app.get("/notifications")
def notifications_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close()
        return RedirectResponse("/login", status_code=303)
    rows = [dict(r) for r in conn.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 50", (user["id"],)
    ).fetchall()]
    conn.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user["id"],))
    conn.commit()
    conn.close()
    return render(request, "notifications.html", "Notifications", user=user, rows=rows)

@app.get("/supervisor/proposals/{proposal_id}")
def supervisor_review_page(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["supervisor"])
    p = conn.execute(
        "SELECT p.*, u.display_name, u.email, u.department AS owner_dept "
        "FROM proposals p JOIN users u ON u.id=p.owner_id WHERE p.id=?",
        (proposal_id,),
    ).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if p["assigned_reviewer_id"] is not None and p["assigned_reviewer_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden: this proposal is assigned to another supervisor")
    rows = _load_form(conn, proposal_id)
    gate_status = _latest_gate(conn, proposal_id) or "Not run"
    reviews = [dict(r) for r in conn.execute(
        "SELECT rv.*, u.display_name AS reviewer_name FROM reviews rv JOIN users u ON u.id=rv.reviewer_id "
        "WHERE rv.proposal_id=? ORDER BY rv.created_at DESC",
        (proposal_id,),
    ).fetchall()]
    conn.close()
    can_decide = (p["status"] == "Submitted" and gate_status == "FORMATTED FOR HUMAN VERIFICATION")
    recorded = request.query_params.get("recorded")
    error = request.query_params.get("error")
    return render(request, "supervisor_review.html", f"Review {proposal_id}", user=user, p=dict(p), rows=rows, reviews=reviews, gate_status=gate_status, can_decide=can_decide, recorded=recorded, error=error)

@app.post("/proposals/{proposal_id}/run-ai")
def run_ai_processing(proposal_id: str, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if p["status"] != "Submitted":
        conn.close(); raise HTTPException(status_code=409, detail="Run AI processing only on a Submitted proposal")
    missing, _ = _validate_for_submit(conn, proposal_id)
    if missing:
        conn.close()
        return RedirectResponse(f"/proposals/{proposal_id}/edit?error=missing&codes={','.join(missing)}", status_code=303)
    from app.ai.orchestrator import run_pipeline
    result = run_pipeline(conn, proposal_id)
    if result["gate_status"] == "RETURNED FOR REVISION":
        conn.execute("UPDATE proposals SET status='Needs Revision' WHERE id=?", (proposal_id,))
        conn.commit()
    audit(conn, user["id"], "RUN_AI", "proposal", proposal_id, f"SIMULATED gate={result['gate_status']} v{result['version']}")
    conn.close()
    return RedirectResponse(f"/proposals/{proposal_id}/ai-result", status_code=303)


@app.get("/proposals/{proposal_id}/ai-result")
def ai_result_page(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close(); return RedirectResponse("/login", status_code=303)
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if user["role"] == "employee" and p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if _supervisor_blocked(user, dict(p)):
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden: this proposal is assigned to another supervisor")
    drafts = [dict(r) for r in conn.execute("SELECT * FROM draft_versions WHERE proposal_id=? ORDER BY version DESC", (proposal_id,)).fetchall()]
    latest = drafts[0]["version"] if drafts else 0
    findings = [dict(r) for r in conn.execute("SELECT * FROM critique_findings WHERE proposal_id=? AND draft_version=? ORDER BY id", (proposal_id, latest)).fetchall()]
    report = conn.execute("SELECT * FROM verification_reports WHERE proposal_id=? AND draft_version=?", (proposal_id, latest)).fetchone()
    import json
    checklist = json.loads(report["checklist_json"]) if report and report["checklist_json"] else {}
    directives = json.loads(report["directives_json"]) if report and report["directives_json"] else []
    from app.services.markdown import render_markdown
    draft_html = render_markdown(drafts[0]["content"]) if drafts else ""
    maj = sum(1 for f in findings if f["severity"] == "MAJ")
    minr = sum(1 for f in findings if f["severity"] == "MIN")
    has_result = bool(drafts)
    summary = ""
    if p["status"] == "Approved":
        from app.services.documents import _collect, verification_summary
        summary = verification_summary(_collect(conn, proposal_id))
    conn.close()
    return render(request, "ai_result.html", f"AI result {proposal_id}", user=user, p=dict(p),
                  drafts=drafts, latest=latest, findings=findings,
                  report=dict(report) if report else None, checklist=checklist, directives=directives,
                  draft_html=draft_html, maj=maj, minr=minr, has_result=has_result, summary=summary)

@app.get("/proposals/{proposal_id}/heavy-critique")
def heavy_critique_page(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director", "itsm"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")

    latest_draft = conn.execute(
        "SELECT COALESCE(MAX(version),0) AS v FROM draft_versions WHERE proposal_id=?",
        (proposal_id,),
    ).fetchone()["v"]

    report = conn.execute(
        "SELECT * FROM heavy_critique_reports WHERE proposal_id=? AND superseded=0 "
        "ORDER BY id DESC LIMIT 1",
        (proposal_id,),
    ).fetchone()

    findings = []
    if report:
        findings = [dict(r) for r in conn.execute(
            "SELECT * FROM heavy_critique_findings WHERE report_id=? ORDER BY id",
            (report["id"],),
        ).fetchall()]

    conn.close()
    maj = sum(1 for f in findings if f["severity"] == "MAJ")
    minr = sum(1 for f in findings if f["severity"] == "MIN")
    return render(
        request, "heavy_critique_result.html", f"Heavy Critique {proposal_id}",
        user=user, p=dict(p),
        report=dict(report) if report else None,
        findings=findings, maj=maj, minr=minr, latest_draft=latest_draft,
    )


@app.post("/proposals/{proposal_id}/heavy-critique")
def heavy_critique_run(proposal_id: str, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director", "itsm"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")

    latest = conn.execute(
        "SELECT COALESCE(MAX(version),0) AS v FROM draft_versions WHERE proposal_id=?",
        (proposal_id,),
    ).fetchone()["v"]
    if latest == 0:
        conn.close()
        return RedirectResponse(
            f"/proposals/{proposal_id}/heavy-critique?error=no_draft", status_code=303
        )

    from app.ai.orchestrator import run_heavy_critique
    result = run_heavy_critique(conn, proposal_id, user["id"])
    audit(
        conn, user["id"], "RUN_HEAVY_CRITIQUE", "proposal", proposal_id,
        f"SIMULATED readiness={result['readiness_status']} findings={result['findings']}",
    )
    conn.close()
    return RedirectResponse(f"/proposals/{proposal_id}/heavy-critique?run=1", status_code=303)








@app.get("/admin/users")
def admin_users_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    users = [dict(r) for r in conn.execute("SELECT * FROM users ORDER BY id").fetchall()]
    conn.close()
    return render(request, "admin_users.html", "Users", user=user, users=users)


@app.post("/admin/users")
def admin_create_user(request: Request, email: str = Form(...), display_name: str = Form(...),
                      department: str = Form(...), role: str = Form(...), password: str = Form(...),
                      csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    if role not in ("employee", "supervisor", "director", "itsm"):
        conn.close(); raise HTTPException(status_code=400, detail="Invalid role")
    try:
        conn.execute(
            "INSERT INTO users (email, display_name, department, role, password_hash) VALUES (?,?,?,?,?)",
            (email.strip().lower(), display_name.strip(), department.strip(), role, hash_password(password)),
        )
    except Exception as e:
        conn.close(); raise HTTPException(status_code=400, detail=f"Could not create user: {e}")
    audit(conn, user["id"], "CREATE_USER", "user", email.strip().lower())
    conn.commit(); conn.close()
    return RedirectResponse("/admin/users", status_code=303)


@app.post("/admin/users/{uid}/toggle")
def admin_toggle_user(uid: int, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT active FROM users WHERE id=?", (uid,)).fetchone()
    if not row:
        conn.close(); raise HTTPException(status_code=404, detail="User not found")
    new = 0 if row["active"] else 1
    conn.execute("UPDATE users SET active=? WHERE id=?", (new, uid))
    audit(conn, user["id"], "TOGGLE_USER", "user", str(uid), f"active={new}")
    conn.commit(); conn.close()
    return RedirectResponse("/admin/users", status_code=303)


@app.get("/admin/routing")
def admin_routing_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    routes = [dict(r) for r in conn.execute(
        "SELECT rr.*, u.display_name FROM reviewer_routing rr JOIN users u ON u.id=rr.reviewer_id ORDER BY rr.department"
    ).fetchall()]
    supervisors = [dict(r) for r in conn.execute("SELECT id, display_name, department FROM users WHERE role='supervisor' AND active=1 ORDER BY display_name").fetchall()]
    conn.close()
    return render(request, "admin_routing.html", "Reviewer routing", user=user, routes=routes, supervisors=supervisors)


@app.post("/admin/routing")
def admin_set_routing(request: Request, department: str = Form(...), reviewer_id: int = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    conn.execute(
        "INSERT INTO reviewer_routing (department, reviewer_id, updated_at) VALUES (?,?,?) "
        "ON CONFLICT(department) DO UPDATE SET reviewer_id=excluded.reviewer_id, updated_at=excluded.updated_at",
        (department.strip(), reviewer_id, utcnow()),
    )
    audit(conn, user["id"], "SET_ROUTING", "routing", department.strip(), f"reviewer_id={reviewer_id}")
    conn.commit(); conn.close()
    return RedirectResponse("/admin/routing", status_code=303)

@app.get("/admin/kb")
def admin_kb_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    docs = [dict(r) for r in conn.execute(
        "SELECT d.*, (SELECT COUNT(*) FROM kb_versions v WHERE v.document_id=d.id) AS version_count, "
        "(SELECT MAX(version) FROM kb_versions v WHERE v.document_id=d.id) AS latest_version "
        "FROM kb_documents d ORDER BY d.id DESC"
    ).fetchall()]
    conn.close()
    return render(request, "admin_kb.html", "Knowledge Base", user=user, docs=docs)


@app.post("/admin/kb")
def admin_kb_create(request: Request, title: str = Form(...), provenance: str = Form(""),
                    content: str = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    cur = conn.execute("INSERT INTO kb_documents (title, provenance, created_at) VALUES (?,?,?)",
                       (title.strip(), provenance.strip(), utcnow()))
    doc_id = cur.lastrowid
    conn.execute("INSERT INTO kb_versions (document_id, version, content, note, created_at) VALUES (?,?,?,?,?)",
                 (doc_id, 1, content, "initial version", utcnow()))
    audit(conn, user["id"], "CREATE_KB_DOC", "kb_document", str(doc_id), title.strip())
    conn.commit(); conn.close()
    return RedirectResponse("/admin/kb", status_code=303)


@app.post("/admin/kb/{doc_id}/version")
def admin_kb_add_version(doc_id: int, request: Request, content: str = Form(...), note: str = Form(""),
                         csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    doc = conn.execute("SELECT * FROM kb_documents WHERE id=?", (doc_id,)).fetchone()
    if not doc:
        conn.close(); raise HTTPException(status_code=404, detail="Document not found")
    next_v = conn.execute("SELECT COALESCE(MAX(version),0)+1 AS v FROM kb_versions WHERE document_id=?", (doc_id,)).fetchone()["v"]
    conn.execute("INSERT INTO kb_versions (document_id, version, content, note, created_at) VALUES (?,?,?,?,?)",
                 (doc_id, next_v, content, note.strip(), utcnow()))
    audit(conn, user["id"], "ADD_KB_VERSION", "kb_document", str(doc_id), f"v{next_v}")
    conn.commit(); conn.close()
    return RedirectResponse(f"/admin/kb/{doc_id}", status_code=303)


@app.get("/admin/kb/{doc_id}")
def admin_kb_view(doc_id: int, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    doc = conn.execute("SELECT * FROM kb_documents WHERE id=?", (doc_id,)).fetchone()
    if not doc:
        conn.close(); raise HTTPException(status_code=404, detail="Document not found")
    versions = [dict(r) for r in conn.execute("SELECT * FROM kb_versions WHERE document_id=? ORDER BY version DESC", (doc_id,)).fetchall()]
    conn.close()
    return render(request, "admin_kb_view.html", f"KB {doc_id}", user=user, doc=dict(doc), versions=versions)

@app.get("/admin/skill-files")
def admin_skill_files_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    originals = [dict(r) for r in conn.execute("SELECT * FROM skill_files ORDER BY filename").fetchall()]
    versions = [dict(r) for r in conn.execute(
        "SELECT v.*, u.display_name AS created_by_name FROM skill_file_versions v "
        "LEFT JOIN users u ON u.id=v.created_by ORDER BY v.filename, v.id DESC"
    ).fetchall()]
    conn.close()
    return render(request, "admin_skill_files.html", "Skill Files", user=user, originals=originals, versions=versions)


@app.post("/admin/skill-files/version")
async def admin_skill_file_add_version(request: Request):
    form = await request.form()
    check_csrf(request, form.get("csrf_token", ""))
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    filename = str(form.get("filename", "")).strip()
    version_label = str(form.get("version_label", "")).strip()
    note = str(form.get("note", "")).strip()
    content = str(form.get("content", ""))
    upload = form.get("file")
    if not filename or not version_label:
        conn.close(); raise HTTPException(status_code=400, detail="filename and version_label are required")
    source = "paste"
    if upload is not None and getattr(upload, "filename", ""):
        original = Path(upload.filename).name
        upload.file.seek(0)
        data = upload.file.read()
        if len(data) > settings.MAX_UPLOAD_BYTES:
            conn.close(); raise HTTPException(status_code=400, detail="File too large")
        extracted, status = _extract_text(original, data)
        if extracted is None:
            conn.close(); raise HTTPException(status_code=400, detail=f"Could not extract text from file ({status}); paste the content instead")
        content = extracted
        source = f"file:{original} [{status}]"
    if not content.strip():
        conn.close(); raise HTTPException(status_code=400, detail="Either content or a file is required")
    conn.execute("UPDATE skill_file_versions SET is_active=0 WHERE filename=?", (filename,))
    conn.execute(
        "INSERT INTO skill_file_versions (filename, version_label, content, note, is_active, created_by, created_at) VALUES (?,?,?,?,1,?,?)",
        (filename, version_label, content, note, user["id"], utcnow()),
    )
    audit(conn, user["id"], "ADD_SKILL_VERSION", "skill_file", filename, f"{version_label} [{source}] (auto-activated)")
    conn.commit(); conn.close()
    return RedirectResponse("/admin/skill-files", status_code=303)


@app.post("/admin/skill-files/version/{vid}/activate")
def admin_skill_file_activate(vid: int, request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT * FROM skill_file_versions WHERE id=?", (vid,)).fetchone()
    if not row:
        conn.close(); raise HTTPException(status_code=404, detail="Version not found")
    conn.execute("UPDATE skill_file_versions SET is_active=0 WHERE filename=?", (row["filename"],))
    conn.execute("UPDATE skill_file_versions SET is_active=1 WHERE id=?", (vid,))
    audit(conn, user["id"], "ACTIVATE_SKILL_VERSION", "skill_file", row["filename"], row["version_label"])
    conn.commit(); conn.close()
    return RedirectResponse("/admin/skill-files", status_code=303)

def _snapshot_dir():
    d = settings.PRIVATE_UPLOADS_DIR / "snapshots"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _latest_snapshot(conn, proposal_id):
    return conn.execute(
        "SELECT * FROM document_snapshots WHERE proposal_id=? ORDER BY id DESC LIMIT 1", (proposal_id,)
    ).fetchone()


def _serve_doc(proposal_id, request, fmt):
    from app.services.documents import _collect, to_pdf, to_docx
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close(); return RedirectResponse("/login", status_code=303)
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    if user["role"] == "employee" and p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if _supervisor_blocked(user, dict(p)):
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden: this proposal is assigned to another supervisor")
    snap = _latest_snapshot(conn, proposal_id) if p["status"] == "Approved" else None
    if snap:
        path = settings.PRIVATE_UPLOADS_DIR / "snapshots" / (snap["pdf_path"] if fmt == "pdf" else snap["docx_path"])
        conn.close()
        if not path.exists():
            raise HTTPException(status_code=404, detail="Snapshot file missing")
        data = path.read_bytes()
    else:
        data_obj = _collect(conn, proposal_id)
        conn.close()
        data = to_pdf(data_obj) if fmt == "pdf" else to_docx(data_obj)
    if fmt == "pdf":
        return Response(content=data, media_type="application/pdf",
                        headers={"Content-Disposition": f'inline; filename="{proposal_id}.pdf"'})
    return Response(content=data,
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="{proposal_id}.docx"'})


@app.get("/proposals/{proposal_id}/document.pdf")
def proposal_pdf(proposal_id: str, request: Request):
    return _serve_doc(proposal_id, request, "pdf")


@app.get("/proposals/{proposal_id}/document.docx")
def proposal_docx(proposal_id: str, request: Request):
    return _serve_doc(proposal_id, request, "docx")

@app.get("/admin/files")
def admin_files_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    templates_rows = [dict(r) for r in conn.execute(
        "SELECT t.*, u.display_name AS created_by_name FROM template_files t "
        "LEFT JOIN users u ON u.id=t.created_by ORDER BY t.template_key, t.id DESC"
    ).fetchall()]
    conn.close()
    return render(request, "admin_files.html", "Template Files", user=user, templates=templates_rows)


@app.post("/admin/files/upload")
async def admin_files_upload(request: Request):
    form = await request.form()
    check_csrf(request, form.get("csrf_token", ""))
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    template_key = str(form.get("template_key", "")).strip()
    version_label = str(form.get("version_label", "")).strip() or "v1"
    note = str(form.get("note", "")).strip()
    upload = form.get("file")
    if not template_key:
        conn.close(); raise HTTPException(status_code=400, detail="template_key is required")
    if upload is None or not getattr(upload, "filename", ""):
        conn.close(); raise HTTPException(status_code=400, detail="No file uploaded")
    original = Path(upload.filename).name
    upload.file.seek(0)
    data = upload.file.read()
    if len(data) > settings.MAX_UPLOAD_BYTES:
        conn.close(); raise HTTPException(status_code=400, detail="File too large")
    content, status = _extract_text(original, data)
    if content is None:
        content = ""
    settings.PRIVATE_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    tdir = settings.PRIVATE_UPLOADS_DIR / "templates"
    tdir.mkdir(parents=True, exist_ok=True)
    stored = f"{template_key}_{secrets.token_hex(6)}{Path(original).suffix.lower()}"
    dest = tdir / stored
    with dest.open("wb") as fh:
        fh.write(data)
    conn.execute("UPDATE template_files SET is_active=0 WHERE template_key=?", (template_key,))
    conn.execute(
        "INSERT INTO template_files (template_key, filename, version_label, content, binary_path, is_active, note, created_by, created_at) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (template_key, original, version_label, content, stored, 1, note, user["id"], utcnow()),
    )
    audit(conn, user["id"], "UPLOAD_TEMPLATE", "template_file", template_key, f"{original} [{status}]")
    conn.commit(); conn.close()
    return RedirectResponse("/admin/files", status_code=303)


@app.get("/admin/analytics")
def admin_analytics_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])

    by_status = [dict(r) for r in conn.execute(
        "SELECT status, COUNT(*) AS n FROM proposals GROUP BY status ORDER BY n DESC").fetchall()]
    by_dept = [dict(r) for r in conn.execute(
        "SELECT department, COUNT(*) AS n FROM proposals GROUP BY department ORDER BY n DESC").fetchall()]

    gate_rows = [dict(r) for r in conn.execute(
        "SELECT p.id, (SELECT gate_status FROM verification_reports v WHERE v.proposal_id=p.id "
        "ORDER BY draft_version DESC, id DESC LIMIT 1) AS g FROM proposals p WHERE p.status != 'Deleted'"
    ).fetchall()]
    gate_health = {"FORMATTED FOR HUMAN VERIFICATION": 0, "RETURNED FOR REVISION": 0, "Not run": 0}
    for r in gate_rows:
        key = r["g"] or "Not run"
        gate_health[key] = gate_health.get(key, 0) + 1

    users_by_role = [dict(r) for r in conn.execute(
        "SELECT role, COUNT(*) AS n, SUM(active) AS active FROM users GROUP BY role ORDER BY role").fetchall()]

    seven_days_ago = utcnow()[:10]
    recent = {
        "created": conn.execute("SELECT COUNT(*) AS n FROM proposals WHERE substr(created_at,1,10) >= date('now','-7 day')").fetchone()["n"],
        "submitted": conn.execute("SELECT COUNT(*) AS n FROM proposals WHERE submitted_at IS NOT NULL AND substr(submitted_at,1,10) >= date('now','-7 day')").fetchone()["n"],
        "decided": conn.execute("SELECT COUNT(*) AS n FROM reviews WHERE substr(created_at,1,10) >= date('now','-7 day')").fetchone()["n"],
    }

    kb_docs = conn.execute("SELECT COUNT(*) AS n FROM kb_documents").fetchone()["n"]
    kb_versions = conn.execute("SELECT COUNT(*) AS n FROM kb_versions").fetchone()["n"]
    skill_versions = conn.execute("SELECT COUNT(*) AS n FROM skill_file_versions").fetchone()["n"]
    skill_active = conn.execute("SELECT COUNT(*) AS n FROM skill_file_versions WHERE is_active=1").fetchone()["n"]

    conn.close()
    return render(request, "admin_analytics.html", "Analytics", user=user,
                  by_status=by_status, by_dept=by_dept, gate_health=gate_health,
                  users_by_role=users_by_role, recent=recent,
                  kb_docs=kb_docs, kb_versions=kb_versions,
                  skill_versions=skill_versions, skill_active=skill_active)

@app.get("/api/notifications/unread-count")
def api_notifications_unread_count(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close()
        return {"count": 0}
    n = conn.execute(
        "SELECT COUNT(*) AS n FROM notifications WHERE user_id=? AND is_read=0", (user["id"],)
    ).fetchone()["n"]
    conn.close()
    return {"count": n}

@app.get("/help")
def help_page(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    conn.close()
    return render(request, "help.html", "Help", user=user)

@app.get("/proposals/{proposal_id}/evidence/{eid}")
def download_evidence(proposal_id: str, eid: int, request: Request):
    from fastapi.responses import FileResponse
    conn = get_db()
    user = get_current_user(request, conn)
    if not user:
        conn.close(); return RedirectResponse("/login", status_code=303)
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        conn.close(); raise HTTPException(status_code=404, detail="Proposal not found")
    # permissions: owner, admin, or supervisor (routed or unrouted)
    if user["role"] == "employee" and p["owner_id"] != user["id"]:
        conn.close(); raise HTTPException(status_code=403, detail="Forbidden")
    if user["role"] == "supervisor":
        if p["assigned_reviewer_id"] is not None and p["assigned_reviewer_id"] != user["id"]:
            conn.close(); raise HTTPException(status_code=403, detail="Forbidden: assigned to another supervisor")
    ev = conn.execute("SELECT * FROM evidence WHERE id=? AND proposal_id=?", (eid, proposal_id)).fetchone()
    conn.close()
    if not ev or not ev["stored_name"]:
        raise HTTPException(status_code=404, detail="Evidence file not found")
    path = settings.PRIVATE_UPLOADS_DIR / ev["stored_name"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on disk")
    return FileResponse(str(path), filename=ev["original_name"] or ev["stored_name"])

@app.get("/employee/proposals/{proposal_id}/delete")
def delete_proposal_page(proposal_id: str, request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    conn.close()
    if not p:
        raise HTTPException(status_code=404, detail="Proposal not found")
    if p["owner_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Forbidden: not your proposal")
    if p["status"] == "Approved":
        return render(request, "delete_blocked.html", "Cannot delete", user=user, p=dict(p),
                      reason="This proposal is Verified and locked. Verified proposals cannot be deleted.")
    if p["status"] == "Submitted":
        return render(request, "delete_blocked.html", "Cannot delete", user=user, p=dict(p),
                      reason="This proposal is under review. Wait for a decision, or ask your supervisor to return it for revision.")
    return render(request, "delete_blocked.html", "Delete proposal", user=user, p=dict(p),
                  reason="To delete this proposal, use the Delete option from the ⋮ menu on My Proposals.")


# ── PATCH-B: Change Password ───────────────────────────────
@app.post("/account/change-password")
def change_password(request: Request, current_password: str = Form(...), new_password: str = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    row = conn.execute("SELECT * FROM users WHERE id=?", (user["id"],)).fetchone()
    if not row or not verify_password(current_password, row["password_hash"]):
        conn.close()
        return RedirectResponse("/?error=wrong_password", status_code=303)
    conn.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_password(new_password), user["id"]))
    audit(conn, user["id"], "CHANGE PASSWORD", "user", str(user["id"]))
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)

# ── PATCH-B: Director Analytics ─────────────────────────────
@app.get("/director/analytics")
def director_analytics(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["director"])
    by_status = [dict(r) for r in conn.execute(
        "SELECT status, count(*) as n FROM proposals GROUP BY status"
    )]
    by_dept = [dict(r) for r in conn.execute(
        "SELECT department, count(*) as n FROM proposals GROUP BY department"
    )]
    # Gate health comes from verification_reports (latest per proposal)
    gate_rows = conn.execute("""
        SELECT COALESCE(vr.gate_status, 'Not run') as gate_status, count(*) as n
        FROM proposals p
        LEFT JOIN (
            SELECT proposal_id, gate_status FROM verification_reports
            WHERE id IN (SELECT MAX(id) FROM verification_reports GROUP BY proposal_id)
        ) vr ON vr.proposal_id = p.id
        
        GROUP BY gate_status
    """).fetchall()
    gate_health = {r["gate_status"]: r["n"] for r in gate_rows}

    # Recent decisions — join with proposal title
    recent_decisions = [dict(r) for r in conn.execute("""
        SELECT md.*, p.title as proposal_title
        FROM management_decisions md
        LEFT JOIN proposals p ON p.id = md.proposal_id
        ORDER BY md.created_at DESC LIMIT 20
    """)]
    decision_counts = {r["decision"]: r["n"] for r in conn.execute(
        "SELECT decision, count(*) as n FROM management_decisions GROUP BY decision"
    )}
    total_decisions = sum(decision_counts.values()) or 0
    approval_rate = round(decision_counts.get("Approved", 0) / total_decisions * 100) if total_decisions else 0
    conn.close()
    return render(request, "director_analytics.html", "Director Analytics",
                  by_status=by_status, by_dept=by_dept, gate_health=gate_health,
                  recent_decisions=recent_decisions, decision_counts=decision_counts,
                  approval_rate=approval_rate)

@app.get("/itsm/system")
def itsm_system(request: Request):
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    unlocked = request.cookies.get("itsm_unlocked") == "1"
    users_by_role = [dict(r) for r in conn.execute(
        "SELECT role, count(*) as n, sum(active) as active FROM users GROUP BY role"
    )]
    gate_rows = conn.execute("""
        SELECT COALESCE(vr.gate_status, 'Not run') as gate_status, count(*) as n
        FROM proposals p
        LEFT JOIN (
            SELECT proposal_id, gate_status FROM verification_reports
            WHERE id IN (SELECT MAX(id) FROM verification_reports GROUP BY proposal_id)
        ) vr ON vr.proposal_id = p.id
        
        GROUP BY gate_status
    """).fetchall()
    gate_health = {r["gate_status"]: r["n"] for r in gate_rows}
    cv_pending = conn.execute(
        "SELECT count(*) FROM proposals WHERE status='Pending Critical Verification'"
    ).fetchone()[0]
    cv_records = [dict(r) for r in conn.execute("""
        SELECT cv.*, p.title as proposal_title
        FROM critical_verifications cv
        LEFT JOIN proposals p ON p.id = cv.proposal_id
        ORDER BY cv.created_at DESC LIMIT 15
    """)]
    audit_recent = [dict(r) for r in conn.execute(
        "SELECT * FROM audit_log ORDER BY created_at DESC LIMIT 20"
    )]
    skill_files = [dict(r) for r in conn.execute(
        "SELECT * FROM skill_file_versions ORDER BY created_at DESC LIMIT 20"
    )]
    templates = [dict(r) for r in conn.execute(
        "SELECT * FROM template_files ORDER BY created_at DESC LIMIT 20"
    )]
    users = [dict(r) for r in conn.execute(
        "SELECT id, email, display_name, role, department, active FROM users ORDER BY id"
    )]
    conn.close()
    return render(request, "itsm_system.html", "ITSM System",
                  unlocked=unlocked, users_by_role=users_by_role, gate_health=gate_health,
                  cv_pending=cv_pending, cv_records=cv_records, audit_recent=audit_recent,
                  skill_files=skill_files, templates=templates, users=users)

# ── ITSM write actions (all require unlocked cookie + audit) ──
@app.post("/itsm/system/skill-file/{sf_id}/activate")
def itsm_activate_skill_file(request: Request, sf_id: int, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    if request.cookies.get("itsm_unlocked") != "1":
        return RedirectResponse("/itsm/system?locked=1", status_code=303)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT filename FROM skill_file_versions WHERE id=?", (sf_id,)).fetchone()
    if row:
        conn.execute("UPDATE skill_file_versions SET is_active=0 WHERE filename=?", (row["filename"],))
        conn.execute("UPDATE skill_file_versions SET is_active=1 WHERE id=?", (sf_id,))
        audit(conn, user["id"], "ITSM ACTIVATE SKILL FILE", "skill_file_version", str(sf_id), row["filename"])
        conn.commit()
    conn.close()
    return RedirectResponse("/itsm/system?done=1", status_code=303)

@app.post("/itsm/system/template/{tpl_id}/activate")
def itsm_activate_template(request: Request, tpl_id: int, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    if request.cookies.get("itsm_unlocked") != "1":
        return RedirectResponse("/itsm/system?locked=1", status_code=303)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    row = conn.execute("SELECT template_key FROM template_files WHERE id=?", (tpl_id,)).fetchone()
    if row:
        conn.execute("UPDATE template_files SET is_active=0 WHERE template_key=?", (row["template_key"],))
        conn.execute("UPDATE template_files SET is_active=1 WHERE id=?", (tpl_id,))
        audit(conn, user["id"], "ITSM ACTIVATE TEMPLATE", "template_file", str(tpl_id), row["template_key"])
        conn.commit()
    conn.close()
    return RedirectResponse("/itsm/system?done=1", status_code=303)

@app.post("/itsm/system/user/{uid}/toggle")
def itsm_toggle_user(request: Request, uid: int, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    if request.cookies.get("itsm_unlocked") != "1":
        return RedirectResponse("/itsm/system?locked=1", status_code=303)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    target = conn.execute("SELECT email, role, active FROM users WHERE id=?", (uid,)).fetchone()
    if target:
        # safety: don't deactivate the last active itsm
        if target["role"] == "itsm" and target["active"]:
            itsm_count = conn.execute(
                "SELECT count(*) FROM users WHERE role='itsm' AND active=1"
            ).fetchone()[0]
            if itsm_count <= 1:
                conn.close()
                return RedirectResponse("/itsm/system?error=last_itsm", status_code=303)
        new_active = 0 if target["active"] else 1
        conn.execute("UPDATE users SET active=? WHERE id=?", (new_active, uid))
        audit(conn, user["id"], "ITSM USER TOGGLE", "user", str(uid),
              f"{target['email']} -> active={new_active}")
        conn.commit()
    conn.close()
    return RedirectResponse("/itsm/system?done=1", status_code=303)

@app.post("/itsm/system/unlock")
def itsm_system_unlock(request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["itsm"])
    conn.close()
    resp = RedirectResponse("/itsm/system", status_code=303)
    resp.set_cookie("itsm_unlocked", "1", max_age=300, httponly=True)
    return resp

@app.post("/itsm/system/lock")
def itsm_system_lock(request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    resp = RedirectResponse("/itsm/system", status_code=303)
    resp.delete_cookie("itsm_unlocked")
    return resp


# ── Auto-save endpoint for requirement answers ──
@app.post("/proposals/{proposal_id}/autosave")
def autosave_answer(request: Request, proposal_id: str, code: str = Form(...), answer: str = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    conn = get_db()
    user = get_current_user(request, conn)
    require_role(user, ["employee"])
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p or p["owner_id"] != user["id"]:
        conn.close()
        return JSONResponse({"error": "not allowed"}, status_code=403)
    if p["status"] not in ("Draft", "Needs Revision", "Further Review", "Clarification Required"):
        conn.close()
        return JSONResponse({"error": "locked"}, status_code=400)
    conn.execute(
        "INSERT INTO proposal_answers (proposal_id, req_code, answer, updated_at) VALUES (?,?,?,?) "
        "ON CONFLICT(proposal_id, req_code) DO UPDATE SET answer=excluded.answer, updated_at=excluded.updated_at",
        (proposal_id, code, answer, utcnow())
    )
    conn.commit()
    conn.close()
    return JSONResponse({"ok": True})


# ── PDF / DOCX Downloads for Reports (Option A) ──
from app.services.documents import to_pdf, to_docx
from fastapi.responses import Response


# ═══════════════════════════════════════════════════════════════
# SEPARATED REPORTS + PDF / DOCX / MD DOWNLOADS
# Each report contains ONLY its own section. Role/ownership enforced.
# ═══════════════════════════════════════════════════════════════

def _can_view_proposal(conn, user, proposal_id):
    """Role-based access check for viewing a proposal's reports."""
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        return None, False
    role = user["role"]
    if role in ("director", "itsm"):
        return dict(p), True
    if role == "employee":
        return dict(p), (p["owner_id"] == user["id"])
    if role == "supervisor":
        # assigned to this supervisor or unrouted (assigned_reviewer_id is null)
        return dict(p), (p["assigned_reviewer_id"] == user["id"] or p["assigned_reviewer_id"] is None)
    return dict(p), False


def _md_blocks_to_lines(text):
    """Very lightweight markdown -> (kind, val) blocks for to_pdf/to_docx."""
    for line in (text or "").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("### "):
            yield ("h3", s[4:])
        elif s.startswith("## "):
            yield ("h2", s[3:])
        elif s.startswith("# "):
            yield ("h1", s[2:])
        elif s.startswith("- ") or s.startswith("* "):
            yield ("li", s[2:])
        else:
            yield ("p", s)


def _report_blocks(conn, proposal_id, report_type):
    """Build (kind, val) blocks for a given report type."""
    from app.management_report import build_proposal_content
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        return None
    p = dict(p)
    pc = build_proposal_content(conn, proposal_id)

    if report_type == "management-report":
        # KFA Draft only
        blocks = [
            ("h1", f"Management Report — KFA 2.0 Draft — {p['title']}"),
            ("p", f"Proposal ID: {p['id']} · Status: {p['status']}"),
            ("h2", "KFA 2.0 Draft"),
        ]
        blocks.extend(_md_blocks_to_lines(pc.get("draft_content") or "(no draft)"))
        if p.get("status") == "Approved" and "## VERIFICATION SUMMARY" not in (pc.get("draft_content") or ""):
            from app.services.documents import _collect, verification_summary
            blocks.append(("h2", "Verification Summary"))
            blocks.append(("p", verification_summary(_collect(conn, proposal_id))))
        return blocks

    if report_type == "verification-summary":
        vr = conn.execute(
            "SELECT * FROM verification_reports WHERE proposal_id=? ORDER BY id DESC LIMIT 1",
            (proposal_id,),
        ).fetchone()
        blocks = [
            ("h1", f"Verification Summary — {p['title']}"),
            ("p", f"Proposal ID: {p['id']} · Status: {p['status']}"),
        ]
        if vr:
            blocks.append(("h2", f"Gate Status: {vr['gate_status']}"))
            blocks.append(("p", vr["summary"] or ""))
        else:
            blocks.append(("p", "No verification report recorded yet."))
        cvs = conn.execute(
            "SELECT * FROM critical_verifications WHERE proposal_id=? ORDER BY id DESC",
            (proposal_id,),
        ).fetchall()
        if cvs:
            blocks.append(("h2", "Critical Verification Records"))
            for cv in cvs:
                blocks.append(("p", f"{cv['created_at']} — {cv['verifier_role']}: {cv['decision']} — {cv['comments'] or ''}"))
        return blocks

    if report_type == "proposal-content":
        blocks = [
            ("h1", f"Proposal Content — {p['title']}"),
            ("p", f"Proposal ID: {p['id']} · Status: {p['status']}"),
        ]
        for code, ans in (pc.get("answers") or {}).items():
            blocks.append(("h3", code))
            blocks.append(("p", ans or "(no answer)"))
        return blocks

    if report_type == "template-with-answers":
        # KFA template + filled answers merged
        tpl_row = conn.execute(
            "SELECT content FROM template_files WHERE template_key='primary_kfa_v2_en' AND is_active=1 ORDER BY id DESC LIMIT 1"
        ).fetchone()
        tpl_text = tpl_row["content"] if tpl_row else ""
        blocks = [
            ("h1", f"KFA 2.0 Template with Answers — {p['title']}"),
            ("p", f"Proposal ID: {p['id']} · Status: {p['status']}"),
            ("h2", "Template"),
        ]
        blocks.extend(_md_blocks_to_lines(tpl_text or "(no active template)"))
        blocks.append(("h2", "Employee Answers"))
        for code, ans in (pc.get("answers") or {}).items():
            blocks.append(("h3", code))
            blocks.append(("p", ans or "(no answer)"))
        return blocks

    return None



@app.get("/proposals/{proposal_id}/template-with-answers.docx")
def template_with_answers_docx(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    p, ok = _can_view_proposal(conn, user, proposal_id)
    if not p: conn.close(); raise HTTPException(404, "Proposal not found")
    if not ok: conn.close(); raise HTTPException(403, "Forbidden")
    from app.services.documents import _collect
    from app.services.kfa_v2_fill import fill_kfa_v2_docx
    from fastapi.responses import Response
    data = _collect(conn, proposal_id)
    conn.close()
    if not data:
        raise HTTPException(404, "Proposal data not found")
    pdf_bytes = fill_kfa_v2_docx(data, "app/templates_docs/kfa_v2_template.docx")
    return Response(content=pdf_bytes, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="KFA_V2_{proposal_id}.docx"'})


# ── HTML pages ──────────────────────────────────────────────
@app.get("/proposals/{proposal_id}/management-report")
def management_report_page(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    p, ok = _can_view_proposal(conn, user, proposal_id)
    if not p: conn.close(); raise HTTPException(404, "Proposal not found")
    if not ok: conn.close(); raise HTTPException(403, "Forbidden")
    from app.management_report import build_proposal_content
    pc = build_proposal_content(conn, proposal_id)
    conn.close()
    draft_html = md_lib.markdown(pc.get("draft_content") or "", extensions=["tables", "fenced_code"])
    return render(request, "proposal_content.html", f"Management Report {proposal_id}",
                  user=user, p=p, pc=pc, draft_html=draft_html)


@app.get("/proposals/{proposal_id}/verification-summary")
def verification_summary_page(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    p, ok = _can_view_proposal(conn, user, proposal_id)
    if not p: conn.close(); raise HTTPException(404, "Proposal not found")
    if not ok: conn.close(); raise HTTPException(403, "Forbidden")
    vr = conn.execute("SELECT * FROM verification_reports WHERE proposal_id=? ORDER BY id DESC LIMIT 1", (proposal_id,)).fetchone()
    cvs = conn.execute("SELECT * FROM critical_verifications WHERE proposal_id=? ORDER BY id DESC", (proposal_id,)).fetchall()
    import json
    _checklist = json.loads(vr["checklist_json"]) if vr and vr["checklist_json"] else {}
    missing = _checklist.get("missing_fields", [])
    conn.close()
    return render(request, "verification_summary.html", f"Verification Summary {proposal_id}",
                  user=user, p=p, vr=dict(vr) if vr else None, cvs=[dict(c) for c in cvs],
                  missing=missing)



@app.get("/proposals/{proposal_id}/template-with-answers")
def template_with_answers_page(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    p, ok = _can_view_proposal(conn, user, proposal_id)
    if not p: conn.close(); raise HTTPException(404, "Proposal not found")
    if not ok: conn.close(); raise HTTPException(403, "Forbidden")
    blocks = _report_blocks(conn, proposal_id, "template-with-answers")
    conn.close()
    if blocks is None: raise HTTPException(404)
    return render(request, "report_blocks_view.html", f"Template with Answers {proposal_id}",
                  user=user, p=p, blocks=blocks, report_title="KFA 2.0 Template with Answers")


@app.get("/proposals/{proposal_id}/proposal-content")
def proposal_content_page(proposal_id: str, request: Request):
    conn = get_db(); user = get_current_user(request, conn)
    p, ok = _can_view_proposal(conn, user, proposal_id)
    if not p: conn.close(); raise HTTPException(404, "Proposal not found")
    if not ok: conn.close(); raise HTTPException(403, "Forbidden")
    from app.management_report import build_proposal_content
    pc = build_proposal_content(conn, proposal_id)
    conn.close()
    return render(request, "proposal_content_answers.html", f"Proposal Content {proposal_id}",
                  user=user, p=p, pc=pc)


# ── MD / PDF / DOCX download routes ────────────────────────
for _rtype in ("management-report", "verification-summary", "proposal-content", "template-with-answers"):
    _endpoint = f"download_{_rtype.replace('-', '_')}"

    def _make_download(rtype):
        def _route(proposal_id: str, request: Request):
            conn = get_db(); user = get_current_user(request, conn)
            p, ok = _can_view_proposal(conn, user, proposal_id)
            if not p: conn.close(); raise HTTPException(404, "Proposal not found")
            if not ok: conn.close(); raise HTTPException(403, "Forbidden")
            blocks = _report_blocks(conn, proposal_id, rtype)
            conn.close()
            if blocks is None: raise HTTPException(404)
            return blocks
        return _route

    @app.get(f"/proposals/{{proposal_id}}/{_rtype}.md", name=f"{_endpoint}_md")
    def _md_route(proposal_id: str, request: Request, _rtype=_rtype):
        blocks = _make_download(_rtype)(proposal_id, request)
        lines = []
        for kind, val in blocks:
            if kind == "h1": lines.append(f"# {val}")
            elif kind == "h2": lines.append(f"## {val}")
            elif kind == "h3": lines.append(f"### {val}")
            elif kind == "li": lines.append(f"- {val}")
            else: lines.append(str(val))
        md = "\n\n".join(lines)
        return Response(md, media_type="text/markdown",
                        headers={"Content-Disposition": f'attachment; filename="{_rtype}-{proposal_id}.md"'})

    @app.get(f"/proposals/{{proposal_id}}/{_rtype}.pdf", name=f"{_endpoint}_pdf")
    def _pdf_route(proposal_id: str, request: Request, _rtype=_rtype):
        blocks = _make_download(_rtype)(proposal_id, request)
        data = {"title": f"{_rtype} {proposal_id}", "id": proposal_id, "blocks": blocks,
                "draft": None, "reviews": [], "answers": {}}
        return Response(to_pdf(data), media_type="application/pdf",
                        headers={"Content-Disposition": f'attachment; filename="{_rtype}-{proposal_id}.pdf"'})

    @app.get(f"/proposals/{{proposal_id}}/{_rtype}.docx", name=f"{_endpoint}_docx")
    def _docx_route(proposal_id: str, request: Request, _rtype=_rtype):
        blocks = _make_download(_rtype)(proposal_id, request)
        data = {"title": f"{_rtype} {proposal_id}", "id": proposal_id, "blocks": blocks,
                "draft": None, "reviews": [], "answers": {}}
        return Response(to_docx(data),
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        headers={"Content-Disposition": f'attachment; filename="{_rtype}-{proposal_id}.docx"'})


