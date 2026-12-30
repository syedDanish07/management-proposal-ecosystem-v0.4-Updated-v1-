"""KFA V2 template DOCX filler + REQ-11…REQ-20 parsers."""
from __future__ import annotations
import re
from io import BytesIO
from docx import Document

# ── tolerant line-based parsers for the structured REQ answers ──

def _lines(text: str) -> list[str]:
    return [ln.strip() for ln in (text or "").replace("\r", "\n").split("\n") if ln.strip()]

def _split_parts(line: str, sep_candidates=("—", " – ", " - ", ":", "|"), max_parts=4) -> list[str]:
    for sep in sep_candidates:
        if sep in line:
            parts = [p.strip() for p in line.split(sep, max_parts - 1)]
            while len(parts) < max_parts:
                parts.append("")
            return parts
    return [line.strip()] + [""] * (max_parts - 1)

def parse_team(text: str) -> dict:
    """REQ-11 → {'Champion': name, 'Project Coordinator': ..., 'Team Leader': ..., 'Team Members': ...}"""
    out = {"Champion": "", "Project Coordinator": "", "Team Leader": "", "Team Members": ""}
    for line in _lines(text):
        low = line.lower()
        for role in out:
            if role.lower() in low:
                after = line.split(role, 1)[1].lstrip(" —-:") if role in line else ""
                out[role] = after.strip() or line
                break
    return out

def parse_scope(text: str) -> list[tuple[str, str]]:
    """REQ-12 → [(area, stakeholders), …]"""
    return [tuple(_split_parts(line, max_parts=2)) for line in _lines(text)]

def parse_smart(text: str) -> dict:
    """REQ-13 → {'Specific': …}"""
    out = {"Specific": "", "Measurable": "", "Achievable": "", "Relevant": "", "Time-bound": ""}
    for line in _lines(text):
        for key in out:
            if line.lower().startswith(key.lower()) or key.lower() in line.lower()[:20]:
                out[key] = line.split(":", 1)[1].strip() if ":" in line else line
                break
    return out

def parse_as_is(text: str) -> list[tuple[str, str, str, str]]:
    """REQ-14 → [(activity, actor, cycle, lead), …] up to 12 rows."""
    rows = []
    for line in _lines(text)[:12]:
        parts = _split_parts(line, max_parts=4)
        while len(parts) < 4:
            parts.append("")
        rows.append(tuple(parts[:4]))
    return rows

def parse_gap(text: str) -> dict:
    """REQ-15 → {'Outcome Achievement': (current, desired, issues, action), …}"""
    keys = ["Outcome Achievement", "Service Delivery", "Resource Utilisation",
            "Stakeholder Engagement", "Risk Management"]
    out = {k: ("", "", "", "") for k in keys}
    for line in _lines(text):
        for k in keys:
            if k.lower() in line.lower():
                rest = line.split(k, 1)[1].lstrip(" —-:") if k in line else line
                parts = _split_parts(rest, max_parts=4)
                while len(parts) < 4:
                    parts.append("")
                out[k] = tuple(parts[:4])
                break
    return out

def parse_scamperia(text: str) -> dict:
    """REQ-16 → {'S': text, 'C': text, ...}"""
    keys = {"S": "", "C": "", "A": "", "M": "", "E": "", "I": "", "A2": ""}
    letters = ["S", "C", "A", "M", "E", "I", "A"]
    order = ["S", "C", "A", "M", "E", "I", "A2"]
    out = {k: "" for k in order}
    for line in _lines(text):
        up = line.upper()
        for letter, key in zip(letters, order):
            if up.startswith(letter) and (":" in line or "—" in line or "-" in line):
                out[key] = line.split(":", 1)[1].strip() if ":" in line else line.lstrip(letter + " —-:").strip()
                break
    return out

def parse_risks(text: str) -> list[tuple[str, str]]:
    """REQ-17 → [(risk, mitigation), …]"""
    return [tuple(_split_parts(line, max_parts=2)) for line in _lines(text)[:3]]

def parse_training(text: str) -> list[tuple[str, str, str, str]]:
    """REQ-18 → [(module, target, description, mode), …]"""
    rows = []
    for line in _lines(text):
        parts = _split_parts(line, max_parts=4)
        while len(parts) < 4:
            parts.append("")
        rows.append(tuple(parts[:4]))
    return rows

def parse_kpis(text: str) -> list[tuple[str, str, str, str]]:
    """REQ-19 → [(process, aspect, as_is, target), …]"""
    rows = []
    for line in _lines(text):
        parts = _split_parts(line, max_parts=4)
        while len(parts) < 4:
            parts.append("")
        rows.append(tuple(parts[:4]))
    return rows

def parse_monitoring(text: str) -> list[tuple[str, str, str]]:
    """REQ-20 → [(activity, frequency, responsible), …]"""
    rows = []
    for line in _lines(text):
        parts = _split_parts(line, max_parts=3)
        while len(parts) < 3:
            parts.append("")
        rows.append(tuple(parts[:3]))
    return rows


def _set_cell(cell, text: str):
    if not text:
        return
    cell.text = str(text)


def fill_kfa_v2_docx(data: dict, template_path: str) -> bytes:
    doc = Document(template_path)
    p = data.get("p") or {}
    answers = data.get("answers") or {}
    title = p.get("title") or ""

    def ans(code):
        return (answers.get(code) or "").strip()

    def from_or(code_new, code_old):
        v = ans(code_new) or ans(code_old)
        return v

    tables = doc.tables

    # Table 1 — Project Charter team (REQ-11 → fallback REQ-06)
    if len(tables) > 1:
        t = tables[1]
        _set_cell(t.rows[0].cells[0], f"PROJECT NAME: {title}")
        team = parse_team(from_or("REQ-11", "REQ-06"))
        role_rows = {2: "Champion", 3: "Project Coordinator", 4: "Team Leader", 5: "Team Members"}
        for row_idx, role in role_rows.items():
            if row_idx < len(t.rows) and team.get(role):
                _set_cell(t.rows[row_idx].cells[1], team[role][:180])

    # Table 3 — Problem Statement (REQ-01 → issues, REQ-05 → cause/impact)
    if len(tables) > 3:
        t = tables[3]
        lines = [ln[:200] for ln in _lines(ans("REQ-01"))][:6]
        req05 = ans("REQ-05")[:100]
        for i in range(1, min(7, len(t.rows))):
            if i - 1 < len(lines):
                _set_cell(t.rows[i].cells[1], lines[i - 1])
            _set_cell(t.rows[i].cells[2], f"C - {lines[i-1][:80] if i-1 < len(lines) else ''}\nI - {req05}")
            _set_cell(t.rows[i].cells[3], "See Appendix I" if ans("REQ-01") else "")

    # Table 4 — SMART objectives (REQ-13 → fallback REQ-02)
    if len(tables) > 4:
        t = tables[4]
        smart = parse_smart(ans("REQ-13"))
        if any(smart.values()):
            for row_i, key in enumerate(["Specific", "Measurable", "Achievable", "Relevant", "Time-bound"], start=1):
                if row_i < len(t.rows):
                    _set_cell(t.rows[row_i].cells[1], smart.get(key, ""))
        elif ans("REQ-02"):
            _set_cell(t.rows[1].cells[1], ans("REQ-02"))

    # Table 5 — Scope (REQ-12 → fallback REQ-08)
    if len(tables) > 5:
        t = tables[5]
        scope = parse_scope(ans("REQ-12"))
        if scope:
            for i, (area, stk) in enumerate(scope[:3], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[0], area[:60])
                    _set_cell(t.rows[i].cells[1], stk[:120])
        elif ans("REQ-08"):
            for i in range(1, min(4, len(t.rows))):
                _set_cell(t.rows[i].cells[1], ans("REQ-08")[:160])

    # Table 6 — As-Is (REQ-14 → fallback REQ-09 phases)
    if len(tables) > 6:
        t = tables[6]
        asis = parse_as_is(ans("REQ-14"))
        if asis:
            for i, (act, actor, cyc, lead) in enumerate(asis[:12], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[1], act[:140])
                    _set_cell(t.rows[i].cells[2], actor[:80])
                    _set_cell(t.rows[i].cells[3], cyc[:40])
                    _set_cell(t.rows[i].cells[4], lead[:40])
        elif ans("REQ-09"):
            for i, ln in enumerate(_lines(ans("REQ-09"))[:12], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[1], ln[:140])

    # Table 7 — KPM (REQ-19 → fallback REQ-10)
    if len(tables) > 7:
        t = tables[7]
        kpis = parse_kpis(ans("REQ-19"))
        if kpis:
            for i, (proc, aspect, asis_v, target) in enumerate(kpis[:5], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[0], proc[:80])
                    _set_cell(t.rows[i].cells[1], aspect[:80])
                    _set_cell(t.rows[i].cells[2], asis_v[:40] or target[:40])
                    _set_cell(t.rows[i].cells[3], target[:40])
        elif ans("REQ-10"):
            _set_cell(t.rows[1].cells[1], ans("REQ-10")[:140])

    # Table 8 — Gap Analysis (REQ-15)
    if len(tables) > 8:
        t = tables[8]
        gap = parse_gap(ans("REQ-15"))
        keys = ["Outcome Achievement", "Service Delivery", "Resource Utilisation",
                "Stakeholder Engagement", "Risk Management"]
        for i, k in enumerate(keys, start=1):
            if i < len(t.rows):
                cur, des, iss, act = gap.get(k, ("", "", "", ""))
                _set_cell(t.rows[i].cells[1], cur[:100])
                _set_cell(t.rows[i].cells[2], des[:100])
                _set_cell(t.rows[i].cells[3], iss[:100])
                _set_cell(t.rows[i].cells[4], act[:100])

    # Table 9 — SCAMPERIA (REQ-16)
    if len(tables) > 9:
        t = tables[9]
        sc = parse_scamperia(ans("REQ-16"))
        # The table layout: rows 1-2 = S (B,G), 3 = C, 4 = A, 5-6 = M, 7-9 = E, 10 = I, 11-12 = A
        row_map = {"S": [1, 2], "C": [3], "A": [4], "M": [5, 6], "E": [7, 8, 9], "I": [10], "A2": [11, 12]}
        for key, rows in row_map.items():
            txt = sc.get(key, "")
            for r in rows:
                if r < len(t.rows) and txt:
                    _set_cell(t.rows[r].cells[3], txt[:160])

    # Table 10 — Impact Before/After
    if len(tables) > 10:
        t = tables[10]
        req10 = ans("REQ-10")
        if req10:
            _set_cell(t.rows[1].cells[0], req10[:120])
            _set_cell(t.rows[1].cells[1], req10[:120])

    # Table 11 — Lead time summary
    if len(tables) > 11:
        t = tables[11]
        _set_cell(t.rows[1].cells[0], ans("REQ-09")[:80])

    # Table 12 — Cost savings (REQ-07)
    if len(tables) > 12:
        t = tables[12]
        req07 = ans("REQ-07")
        if req07:
            _set_cell(t.rows[1].cells[0], "Project implementation cost")
            _set_cell(t.rows[1].cells[1], req07[:160])

    # Table 13 — Risk (REQ-17 → fallback REQ-05)
    if len(tables) > 13:
        t = tables[13]
        risks = parse_risks(ans("REQ-17"))
        if risks:
            for i, (risk, mit) in enumerate(risks[:3], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[1], risk[:160])
                    _set_cell(t.rows[i].cells[2], mit[:160])
        elif ans("REQ-05"):
            _set_cell(t.rows[1].cells[1], ans("REQ-05")[:160])

    # Table 14 — Phases (REQ-09)
    if len(tables) > 14:
        t = tables[14]
        req09 = ans("REQ-09")
        if req09:
            for i, ln in enumerate(_lines(req09)[:7], start=1):
                if i < len(t.rows):
                    _set_cell(t.rows[i].cells[1], ln[:160])
                    _set_cell(t.rows[i].cells[2], f"Month {i}")

    # Table 15 — Resources (REQ-03 → Manpower, REQ-07 → Financial)
    if len(tables) > 15:
        t = tables[15]
        _set_cell(t.rows[1].cells[0], ans("REQ-03")[:120])
        _set_cell(t.rows[1].cells[1], ans("REQ-07")[:120])

    # Table 16 — Training modules (REQ-18)
    if len(tables) > 16:
        t = tables[16]
        tr = parse_training(ans("REQ-18"))
        for i, (module, tgt, desc, mode) in enumerate(tr[:6], start=1):
            if i < len(t.rows):
                _set_cell(t.rows[i].cells[0], module[:80])
                _set_cell(t.rows[i].cells[1], tgt[:80])
                _set_cell(t.rows[i].cells[2], desc[:120])
                _set_cell(t.rows[i].cells[3], mode[:40])

    # Table 18 — KPIs (REQ-19)
    if len(tables) > 18:
        t = tables[18]
        kpis = parse_kpis(ans("REQ-19"))
        for i, (proc, aspect, asis_v, target) in enumerate(kpis[:5], start=1):
            if i < len(t.rows):
                _set_cell(t.rows[i].cells[0], proc[:80])
                _set_cell(t.rows[i].cells[1], aspect[:80])
                _set_cell(t.rows[i].cells[2], asis_v[:40])
                _set_cell(t.rows[i].cells[3], target[:40])

    # Table 19 — Monitoring (REQ-20)
    if len(tables) > 19:
        t = tables[19]
        mon = parse_monitoring(ans("REQ-20"))
        for i, (act, freq, who) in enumerate(mon[:4], start=1):
            if i < len(t.rows):
                _set_cell(t.rows[i].cells[0], act[:120])
                _set_cell(t.rows[i].cells[1], freq[:40])
                _set_cell(t.rows[i].cells[2], who[:80])

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
