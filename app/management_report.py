"""Builds the management-readable report (Skill 05 — Synthesis) from existing DB data.

No new AI call. Pulls from proposals, proposal_answers, evidence, draft_versions,
critique_findings, verification_reports, heavy_critique_reports, heavy_critique_findings,
kb_documents/kb_versions (via source_ref).
"""
from __future__ import annotations
from typing import Any


def _latest_draft(conn, pid: str) -> dict | None:
    row = conn.execute(
        "SELECT * FROM draft_versions WHERE proposal_id=? ORDER BY version DESC LIMIT 1",
        (pid,),
    ).fetchone()
    return dict(row) if row else None


def _latest_gate(conn, pid: str, version: int) -> dict | None:
    row = conn.execute(
        "SELECT * FROM verification_reports WHERE proposal_id=? AND draft_version=? "
        "AND superseded=0 ORDER BY id DESC LIMIT 1",
        (pid, version),
    ).fetchone()
    return dict(row) if row else None


def _latest_heavy(conn, pid: str) -> dict | None:
    row = conn.execute(
        "SELECT * FROM heavy_critique_reports WHERE proposal_id=? AND superseded=0 "
        "ORDER BY id DESC LIMIT 1",
        (pid,),
    ).fetchone()
    return dict(row) if row else None


def _findings(conn, pid: str, version: int) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM critique_findings WHERE proposal_id=? AND draft_version=? ORDER BY id",
        (pid, version),
    ).fetchall()]


def _hc_findings(conn, report_id: int) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM heavy_critique_findings WHERE report_id=? ORDER BY id",
        (report_id,),
    ).fetchall()]


def _answers(conn, pid: str) -> dict[str, str]:
    return {r["req_code"]: r["answer"] for r in conn.execute(
        "SELECT req_code, answer FROM proposal_answers WHERE proposal_id=?", (pid,)
    ).fetchall()}


def _evidence(conn, pid: str) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT req_code, kind, label, link_url, original_name FROM evidence WHERE proposal_id=?",
        (pid,),
    ).fetchall()]


def _kb_meta(conn) -> dict:
    n_docs = conn.execute("SELECT COUNT(*) AS n FROM kb_documents").fetchone()["n"]
    n_vers = conn.execute("SELECT COUNT(*) AS n FROM kb_versions").fetchone()["n"]
    return {"documents": n_docs, "versions": n_vers}


def _kb_cited(conn, findings: list[dict], hc_findings: list[dict]) -> list[dict]:
    """Collect unique KB source references cited in findings."""
    refs: dict[str, dict] = {}
    for f in findings + hc_findings:
        sref = (f.get("source_ref") or "").strip()
        if not sref:
            continue
        # format: "KB_02 §Section" or "KB_03 ..."
        part = sref.split(" ")[0]
        entry = refs.setdefault(sref, {"ref": sref, "document": part, "count": 0})
        entry["count"] += 1
    return sorted(refs.values(), key=lambda x: x["ref"])


def build_report(conn, pid: str) -> dict[str, Any]:
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (pid,)).fetchone()
    if not p:
        raise ValueError("proposal not found")
    p = dict(p)

    draft = _latest_draft(conn, pid)
    version = draft["version"] if draft else 0
    gate = _latest_gate(conn, pid, version) if version else None
    findings = _findings(conn, pid, version) if version else []
    heavy = _latest_heavy(conn, pid)
    hc_findings = _hc_findings(conn, heavy["id"]) if heavy else []
    answers = _answers(conn, pid)
    evidence = _evidence(conn, pid)
    kb = _kb_meta(conn)
    kb_refs = _kb_cited(conn, findings, hc_findings)

    maj_f = [f for f in findings if f["severity"] == "MAJ"]
    min_f = [f for f in findings if f["severity"] == "MIN"]
    hc_maj = [f for f in hc_findings if f["severity"] == "MAJ"]
    hc_min = [f for f in hc_findings if f["severity"] == "MIN"]

    readiness = heavy["readiness_status"] if heavy else None
    gate_status = gate["gate_status"] if gate else None

    # --- Executive summary (concise, DB-derived) ---
    req01 = (answers.get("REQ-01") or "").strip()
    req02 = (answers.get("REQ-02") or "").strip()
    owner = p.get("owner_id")
    summary_bits = [f"This proposal — {p['title']} — addresses: {(req01[:200] + '…') if len(req01) > 200 else req01 or '(no problem statement supplied)'}."]
    if version:
        summary_bits.append(
            f"Assessment of draft v{version} found {len(maj_f)} major and {len(min_f)} minor findings from Skill 02"
            + (f", and {len(hc_maj)} major / {len(hc_min)} minor heavy findings from Skill 04." if heavy else ".")
        )
    else:
        summary_bits.append("No draft version exists yet — run the AI pipeline first.")
    if readiness:
        summary_bits.append(f"Heavy Critique readiness: {readiness}.")
    if gate_status:
        summary_bits.append(f"Verification gate: {gate_status}.")
    if heavy and heavy.get("summary"):
        summary_bits.append(heavy["summary"])
    executive_summary = " ".join(summary_bits)

    # --- Recommendation ---
    if readiness:
        rec_map = {
            "BLOCKED": "Do not proceed. Major blockers remain; return for revision.",
            "CONDITIONAL": "Proceed to revision. Minor/provisional caveats remain; management decision deferred until resolved.",
            "READY FOR DIRECTOR/ITDSM REVIEW": "Ready for management review. No heavy blockers identified; decision rests with Director/ITDSM.",
            "READY FOR HUMAN VERIFICATION": "Ready for human verification.",
        }
        recommendation = rec_map.get(readiness, f"Readiness status: {readiness}")
    else:
        recommendation = "Run the AI pipeline and Heavy Critique before management review."

    return {
        "proposal": p,
        "draft_version": version,
        "draft_excerpt": (draft["content"][:600] + "…") if draft and len(draft["content"]) > 600 else (draft["content"] if draft else ""),
        "answers": answers,
        "evidence": evidence,
        "kb": kb,
        "kb_refs": kb_refs,
        "findings": findings,
        "hc_findings": hc_findings,
        "maj_count": len(maj_f),
        "min_count": len(min_f),
        "hc_maj_count": len(hc_maj),
        "hc_min_count": len(hc_min),
        "gate": gate,
        "heavy": heavy,
        "executive_summary": executive_summary,
        "recommendation": recommendation,
        "readiness": readiness,
        "gate_status": gate_status,
    }


def build_proposal_content(conn, pid: str) -> dict[str, Any]:
    """Proposal Content — what management is being asked to consider.

    Drawn from proposal answers + latest draft. No AI findings or verification here.
    """
    p = conn.execute("SELECT * FROM proposals WHERE id=?", (pid,)).fetchone()
    if not p:
        raise ValueError("proposal not found")
    p = dict(p)
    draft = _latest_draft(conn, pid)
    answers = _answers(conn, pid)
    evidence = _evidence(conn, pid)

    draft_content = draft["content"] if draft else ""
    if p.get("status") == "Approved" and "## VERIFICATION SUMMARY" not in draft_content:
        from app.services.documents import _collect, verification_summary
        draft_content = (
            draft_content.rstrip()
            + "\n\n---\n\n## Verification Summary\n\n"
            + verification_summary(_collect(conn, pid))
            + "\n"
        )

    return {
        "proposal": p,
        "draft_version": draft["version"] if draft else 0,
        "draft_content": draft_content,
        "answers": answers,
        "evidence": evidence,
    }
