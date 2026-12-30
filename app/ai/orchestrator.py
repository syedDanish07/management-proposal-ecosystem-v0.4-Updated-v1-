"""Runs the three Skill Files through the configured AI provider and stores outputs."""
from app.ai.skill_loader import load_skill_files
from app.ai.kb_retrieval import retrieve
from app.ai.providers.simulated import SimulatedProvider
from app.ai.providers.gemini import GeminiProvider
from app.database import utcnow


def _build_kb_context(conn, query: str, top_k: int = 5) -> str:
    """Retrieve top-k KB sections and format them with source refs for the AI prompt."""
    hits = retrieve(conn, query, top_k=top_k)
    if not hits:
        return ""
    parts = []
    for text, source_ref, _score in hits:
        parts.append(f"[{source_ref}]\n{text}")
    return "\n\n".join(parts)


def _quality_findings(conn, proposal_id, answers):
    """SIMULATED quality rule: flag too-brief answers and missing evidence per REQ."""
    findings = []
    reqs = [r["code"] for r in conn.execute(
        "SELECT code FROM requirement_definitions ORDER BY code"
    ).fetchall()]
    for code in reqs:
        ans = (answers.get(code) or "").strip()
        if not ans or ans.upper() == "N/A":
            continue
        n_ev = conn.execute(
            "SELECT COUNT(*) AS n FROM evidence WHERE proposal_id=? AND req_code=?",
            (proposal_id, code),
        ).fetchone()["n"]
        if len(ans) < 80:
            findings.append({
                "issue_id": f"MAJ-{code}-LEN", "severity": "MAJ", "location": code,
                "category": "Clarity",
                "finding": f"{code} answer is too brief ({len(ans)} chars).",
                "remediation": f"Expand {code} with a specific, detailed answer (at least 80 characters).",
            })
        if n_ev == 0:
            findings.append({
                "issue_id": f"MAJ-{code}-EV", "severity": "MAJ", "location": code,
                "category": "Evidence",
                "finding": f"{code} has no supporting evidence attached.",
                "remediation": f"Attach at least one evidence link or file for {code}.",
            })
    return findings


DEFAULT_TEMPLATE_KEY = "primary_7section_en"


def _load_category_context(conn, category_id) -> str:
    """Load all reference material for the proposal's category, concatenated.
    Empty string if no category or no references.
    """
    if not category_id:
        return ""
    try:
        rows = conn.execute(
            "SELECT title, provenance, content FROM category_references WHERE category_id=? ORDER BY id",
            (category_id,),
        ).fetchall()
    except Exception:
        return ""
    if not rows:
        return ""
    parts = []
    for r in rows:
        header = f"### Reference: {r['title']}"
        if r["provenance"]:
            header += f" (provenance: {r['provenance']})"
        parts.append(header + "\n" + (r["content"] or ""))
    return "\n\n".join(parts)


def _load_active_template(conn, template_key: str = DEFAULT_TEMPLATE_KEY) -> str:
    """Return the content of the active template for template_key, or "" if none."""
    try:
        row = conn.execute(
            "SELECT content FROM template_files WHERE template_key=? AND is_active=1 ORDER BY id DESC LIMIT 1",
            (template_key,),
        ).fetchone()
    except Exception:
        return ""
    if row and row["content"]:
        return row["content"]
    return ""


def get_provider():
    # To connect a real provider later, return it here — no other changes needed.
    import os, sys
    if 'pytest' in sys.modules:
        return SimulatedProvider()
    if os.environ.get('GEMINI_API_KEY'):
        return GeminiProvider()
    return SimulatedProvider()


def run_pipeline(conn, proposal_id: str) -> dict:
    texts, combined_sha = load_skill_files(conn)
    provider = get_provider()

    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    answers = {r["req_code"]: r["answer"] for r in conn.execute(
        "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?", (proposal_id,)
    ).fetchall()}
    _dept = p["department"] if "department" in p.keys() and p["department"] else ""
    _kfa = p["kfa_type"] if "kfa_type" in p.keys() and p["kfa_type"] else ""
    _cat = ""
    if "category_id" in p.keys() and p["category_id"]:
        _row = conn.execute("SELECT name FROM categories WHERE id=?", (p["category_id"],)).fetchone()
        if _row:
            _cat = _row["name"] or ""
    inputs = {
        "title": p["title"],
        "department": _dept,
        "kfa_type": _kfa,
        "category_name": _cat,
        **answers,
    }

    template_text = _load_active_template(conn)
    category_context = _load_category_context(conn, p["category_id"] if "category_id" in p.keys() else None)
    query = " ".join([p["title"] or ""] + [str(v or "") for v in answers.values()])
    kb_context = _build_kb_context(conn, query)
    from app.services.documents import _collect, verification_summary
    _vdata = _collect(conn, proposal_id)
    _verification = verification_summary(_vdata) if _vdata["proposal"].get("status") == "Approved" else ""
    draft = provider.generate_draft(inputs, texts["management_proposal_v0_1.md"], template_text, category_context, kb_context, verification=_verification)
    findings = provider.critique(draft, p["title"], texts["critique_skill_file_v0_1.md"], kb_context)
    findings = findings + _quality_findings(conn, proposal_id, answers)
    report = provider.verify_and_format(draft, findings, texts["formatting_verification_skill_file_v0_1.md"], kb_context)
    from app.ai.missing_fields import detect_missing
    missing_fields = detect_missing(inputs)
    report["checklist"]["missing_fields"] = missing_fields

    next_version = (conn.execute(
        "SELECT COALESCE(MAX(version),0)+1 AS v FROM draft_versions WHERE proposal_id=?", (proposal_id,)
    ).fetchone()["v"])
    conn.execute(
        "INSERT INTO draft_versions (proposal_id, version, content, provider, is_simulated, skill_files_sha, created_at) VALUES (?,?,?,?,?,?,?)",
        (proposal_id, next_version, draft, provider.provider_id, int(provider.is_simulated), combined_sha, utcnow()),
    )
    for f in findings:
        conn.execute(
            "INSERT INTO critique_findings (proposal_id, draft_version, issue_id, severity, location, category, finding, remediation, source_ref, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (proposal_id, next_version, f["issue_id"], f["severity"], f["location"], f["category"], f["finding"], f["remediation"], f.get("source_ref", ""), utcnow()),
        )
    import json
    conn.execute(
        "INSERT INTO verification_reports (proposal_id, draft_version, gate_status, summary, checklist_json, directives_json, is_simulated, created_at) VALUES (?,?,?,?,?,?,?,?)",
        (proposal_id, next_version, report["gate_status"], report["summary"],
         json.dumps(report["checklist"]), json.dumps(report["directives"]), int(provider.is_simulated), utcnow()),
    )
    conn.commit()
    return {"version": next_version, "gate_status": report["gate_status"], "is_simulated": provider.is_simulated, "missing_fields": missing_fields}


def run_heavy_critique(conn, proposal_id: str, triggered_by: int) -> dict:
    """Skill 04 — Heavy Critique (Director/ITDSM second pass).

    Reads the latest draft_version produced by run_pipeline() plus prior Skill 02
    findings and Skill 03 gate status for that version. Writes ONLY
    heavy_critique_reports + heavy_critique_findings — never touches
    critique_findings / verification_reports. Supersedes prior heavy reports for
    the same proposal.
    """
    texts, combined_sha = load_skill_files(conn)
    provider = get_provider()

    p = conn.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    if not p:
        raise ValueError("proposal not found")

    latest = conn.execute(
        "SELECT COALESCE(MAX(version),0) AS v FROM draft_versions WHERE proposal_id=?",
        (proposal_id,),
    ).fetchone()["v"]
    if latest == 0:
        raise ValueError("no draft version yet; run Skill 01-03 pipeline first")

    draft = conn.execute(
        "SELECT content FROM draft_versions WHERE proposal_id=? AND version=?",
        (proposal_id, latest),
    ).fetchone()["content"]

    answers = {r["req_code"]: r["answer"] for r in conn.execute(
        "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?",
        (proposal_id,),
    ).fetchall()}

    evidence = [dict(r) for r in conn.execute(
        "SELECT req_code, kind, label, link_url, original_name FROM evidence WHERE proposal_id=?",
        (proposal_id,),
    ).fetchall()]

    prior_findings = [dict(r) for r in conn.execute(
        "SELECT * FROM critique_findings WHERE proposal_id=? AND draft_version=? ORDER BY id",
        (proposal_id, latest),
    ).fetchall()]

    prior_report = conn.execute(
        "SELECT gate_status FROM verification_reports WHERE proposal_id=? AND draft_version=? "
        "AND superseded=0 ORDER BY id DESC LIMIT 1",
        (proposal_id, latest),
    ).fetchone()
    prior_gate = prior_report["gate_status"] if prior_report else None

    # Build the mandate string (title + every REQ answer + evidence summary)
    mandate_lines = [f"Title: {p['title']}"]
    for code in sorted(answers):
        mandate_lines.append(f"{code}: {answers[code]}")
    ev_bits = []
    for e in evidence:
        ev_bits.append(
            f"{e['req_code']}:{e.get('label') or e.get('link_url') or e.get('original_name') or e['kind']}"
        )
    mandate_lines.append("Evidence: " + (", ".join(ev_bits) if ev_bits else "(none)"))
    mandate = "\n".join(mandate_lines)

    hc_query = " ".join([p["title"] or ""] + [str(v or "") for v in answers.values()] + [draft[:2000]])
    kb_context = _build_kb_context(conn, hc_query)
    result = provider.heavy_critique(
        draft, mandate, prior_findings, prior_gate,
        texts["heavy_critique_skill_file_v0_1.md"],
        kb_context,
    )

    # Supersede any previous heavy critique for this proposal
    conn.execute(
        "UPDATE heavy_critique_reports SET superseded=1 WHERE proposal_id=? AND superseded=0",
        (proposal_id,),
    )

    cur = conn.execute(
        "INSERT INTO heavy_critique_reports "
        "(proposal_id, draft_version, readiness_status, summary, kb_caveats, "
        " skill_files_sha, provider, is_simulated, triggered_by, created_at) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        (
            proposal_id, latest,
            result["readiness_status"],
            result["summary"],
            result.get("kb_caveats", ""),
            combined_sha,
            provider.provider_id,
            int(provider.is_simulated),
            triggered_by,
            utcnow(),
        ),
    )
    report_id = cur.lastrowid

    for f in result.get("findings", []):
        conn.execute(
            "INSERT INTO heavy_critique_findings "
            "(report_id, proposal_id, issue_id, severity, location, category, "
            " finding, remediation, prior_ref, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                report_id, proposal_id,
                f["issue_id"], f["severity"],
                f.get("location", ""), f.get("category", ""),
                f["finding"], f.get("remediation", ""),
                f.get("prior_ref", ""), utcnow(),
            ),
        )

    conn.commit()
    return {
        "report_id": report_id,
        "readiness_status": result["readiness_status"],
        "findings": len(result.get("findings", [])),
        "is_simulated": provider.is_simulated,
    }
