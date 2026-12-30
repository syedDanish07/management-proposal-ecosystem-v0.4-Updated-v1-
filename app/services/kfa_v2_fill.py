"""KFA V2 template DOCX filler + mapping."""
from __future__ import annotations
import re
from io import BytesIO
from docx import Document

def _set_cell(cell, text: str):
    if not text:
        return
    cell.text = str(text)

def fill_kfa_v2_docx(data: dict, template_path: str) -> bytes:
    doc = Document(template_path)
    p = data.get("p") or {}
    answers = data.get("answers") or {}
    draft = data.get("draft") or {}
    title = p.get("title") or ""

    def ans(code):
        return (answers.get(code) or "").strip()

    tables = doc.tables
    # Table 1: Project Charter roles (PROJECT NAME + Role/Name/Position & Grade)
    if len(tables) > 1:
        t = tables[1]
        _set_cell(t.rows[0].cells[0], f"PROJECT NAME: {title}")
        # fill Team Leader / Project Coordinator from REQ-06 if present
        req06 = ans("REQ-06")
        if req06:
            _set_cell(t.rows[4].cells[1], req06[:120])
        # Team Members from REQ-03/REQ-08
        req08 = ans("REQ-08")
        if req08:
            _set_cell(t.rows[5].cells[1], req08[:120])

    # Table 2: Prepared / Checked / Endorsed
    if len(tables) > 2:
        t = tables[2]
        reviewer = p.get("reviewer_name") or ""
        if reviewer:
            _set_cell(t.rows[1].cells[1], f"NAME: {reviewer}\nPOSITION:\nDate:")

    # Table 3: Problem Statement (6 rows)
    if len(tables) > 3:
        t = tables[3]
        req01 = ans("REQ-01")
        req05 = ans("REQ-05")
        # split REQ-01 into up to 6 sentences/paragraphs
        lines = [x.strip() for x in re.split(r"\n+|(?<=[.!?])\s+", req01) if x.strip()]
        for i in range(1, 7):
            if i - 1 < len(lines):
                _set_cell(t.rows[i].cells[1], lines[i - 1][:200])
            _set_cell(t.rows[i].cells[2], f"C - {lines[i-1][:80] if i-1 < len(lines) else ''}\nI - {req05[:80] if req05 else ''}")
            _set_cell(t.rows[i].cells[3], "See Appendix I" if req01 else "")

    # Table 4: SMART Objectives
    if len(tables) > 4:
        t = tables[4]
        req02 = ans("REQ-02")
        if req02:
            _set_cell(t.rows[1].cells[1], req02)

    # Table 5: Scope / Stakeholders
    if len(tables) > 5:
        t = tables[5]
        req08 = ans("REQ-08")
        if req08:
            for i in range(1, 4):
                _set_cell(t.rows[i].cells[1], req08[:160])

    # Table 6: As-Is Documentation (rows 1-12)
    if len(tables) > 6:
        t = tables[6]
        req10 = ans("REQ-10")
        req09 = ans("REQ-09")
        # fill from baseline rows if parseable, else first rows from REQ-09
        if req09:
            lines = [x.strip() for x in re.split(r"\n+|(?<=[.!?])\s+", req09) if x.strip()]
            for i in range(1, min(13, len(lines) + 1)):
                _set_cell(t.rows[i].cells[1], lines[i - 1][:160])

    # Table 7: KPM
    if len(tables) > 7:
        t = tables[7]
        req10 = ans("REQ-10")
        if req10:
            lines = [x.strip() for x in re.split(r"\n+|(?<=[.!?])\s+", req10) if x.strip()]
            for i in range(1, min(6, len(lines) + 1)):
                _set_cell(t.rows[i].cells[0], "Digital Inventory Management"[:60])
                _set_cell(t.rows[i].cells[1], lines[i - 1][:160])

    # Table 8: Gap Analysis
    if len(tables) > 8:
        t = tables[8]
        req10 = ans("REQ-10")
        req01 = ans("REQ-01")
        if req10:
            _set_cell(t.rows[1].cells[1], req01[:120] if req01 else "")
            _set_cell(t.rows[1].cells[2], req10[:120])

    # Table 9: SCAMPERIA
    if len(tables) > 9:
        t = tables[9]
        req04 = ans("REQ-04")
        if req04:
            _set_cell(t.rows[1].cells[3], req04[:200])

    # Table 10: Impact Before/After
    if len(tables) > 10:
        t = tables[10]
        req10 = ans("REQ-10")
        if req10:
            _set_cell(t.rows[1].cells[0], req10[:120])
            _set_cell(t.rows[1].cells[1], req10[:120])

    # Table 11: Lead time summary
    if len(tables) > 11:
        t = tables[11]
        _set_cell(t.rows[1].cells[0], ans("REQ-09")[:80])

    # Table 12: Cost savings
    if len(tables) > 12:
        t = tables[12]
        req07 = ans("REQ-07")
        if req07:
            _set_cell(t.rows[1].cells[0], "Project implementation cost")
            _set_cell(t.rows[1].cells[1], req07[:160])

    # Table 13: Risk Assessment
    if len(tables) > 13:
        t = tables[13]
        req05 = ans("REQ-05")
        if req05:
            _set_cell(t.rows[1].cells[1], req05[:160])

    # Table 14: Phases
    if len(tables) > 14:
        t = tables[14]
        req09 = ans("REQ-09")
        if req09:
            lines = [x.strip() for x in re.split(r"\n+|(?<=[.!?])\s+", req09) if x.strip()]
            for i in range(1, min(8, len(lines) + 1)):
                _set_cell(t.rows[i].cells[1], lines[i - 1][:160])
                _set_cell(t.rows[i].cells[2], "Month " + str(i))

    # Table 15: Resources
    if len(tables) > 15:
        t = tables[15]
        _set_cell(t.rows[1].cells[0], ans("REQ-03")[:120])
        _set_cell(t.rows[1].cells[1], ans("REQ-07")[:120])

    # Table 18: KPIs
    if len(tables) > 18:
        t = tables[18]
        req10 = ans("REQ-10")
        if req10:
            _set_cell(t.rows[1].cells[0], "Digital Inventory System")
            _set_cell(t.rows[1].cells[1], req10[:160])

    # Table 19: Monitoring
    if len(tables) > 19:
        t = tables[19]
        req10 = ans("REQ-10")
        if req10:
            _set_cell(t.rows[1].cells[0], req10[:160])
            _set_cell(t.rows[1].cells[1], "Monthly")

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
