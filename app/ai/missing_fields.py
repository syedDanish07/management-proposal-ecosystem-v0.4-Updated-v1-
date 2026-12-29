"""Detect KFA 2.0 report fields that resolved to a placeholder sentinel.

Pure function over the same `inputs` dict the simulated provider renders from.
Shares the REQ-09/REQ-10 parsers with the renderer so the two cannot drift.
"""
import re

SENTINELS = ("[Missing Data]", "[To be confirmed]", "[To be confirmed by author]")


def extract_after(text, marker, stops=()):
    if not text or marker not in text:
        return ""
    rest = text.split(marker, 1)[1].lstrip(" :\n-")
    for stop in stops:
        if stop in rest:
            rest = rest.split(stop, 1)[0]
    return rest.strip(" ,.;\n")


def parse_baseline_rows(req10: str):
    rows = []
    for line in (req10 or "").splitlines():
        s = line.strip()
        if "|" in s and not s.startswith("Performance") and "---" not in s:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 3 and cells[1] and cells[1] != "[To be confirmed]":
                rows.append(cells[:3])
    if not rows:
        for line in (req10 or "").splitlines():
            s = line.strip()
            m = re.match(
                r'^(.+?)\s+([\d.,]+%|RM[\d,]+|\d+\s*incidents?|\d+\s*hours(?:/month)?)\s+(.+)$', s
            )
            if m and not s.lower().startswith("performance"):
                rows.append([m.group(1).strip(), m.group(2).strip(), m.group(3).strip()])
    return rows


def parse_phases(req09: str):
    phases = []
    for line in (req09 or "").splitlines():
        s = line.strip()
        if "|" in s:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2 and cells[0].lower().startswith("month"):
                phases.append((cells[0], cells[1]))
        else:
            m = re.match(r'^(Month\s+\d+)\s*[:\-]?\s+(.+)$', s, re.IGNORECASE)
            if m:
                phases.append((m.group(1).strip(), m.group(2).strip()))
    return phases


def detect_missing(inputs: dict) -> list[dict]:
    """Return [{section, field, req_code, kind}] for every sentinel the draft would emit.

    kind:
      unanswered_req  - v(code) fell back to [Missing Data]
      no_question     - field hardcoded to [To be confirmed], no REQ bound
      profile_empty   - profile field fell back to [To be confirmed by author]
      computed        - derivable, not a question (Improvement %)
      unmapped_req    - REQ has no KFA section at all (informational)
    """
    out = []

    def ans(code):
        return (inputs.get(code) or "").strip()

    # profile fields
    if not (inputs.get("department") or "").strip():
        out.append({"section": 1, "field": "Ministry / Department / Agency",
                    "req_code": None, "kind": "profile_empty"})
    if not ((inputs.get("category_name") or "").strip() or (inputs.get("kfa_type") or "").strip()):
        out.append({"section": 1, "field": "KFA Category",
                    "req_code": None, "kind": "profile_empty"})

    # fields with no questionnaire question
    for sec, label in [
        (1, "PCDS 2030 Alignment"),
        (6, "Ease of Doing Business"),
        (6, "Social Well-Being"),
        (6, "Community Participation"),
        (7, "Replication Potential"),
    ]:
        out.append({"section": sec, "field": label, "req_code": None, "kind": "no_question"})

    # REQ codes that feed the draft; empty -> [Missing Data]
    for code in ("REQ-01", "REQ-02", "REQ-04", "REQ-06", "REQ-07", "REQ-08", "REQ-09", "REQ-10"):
        if not ans(code):
            out.append({"section": None, "field": code, "req_code": code,
                        "kind": "unanswered_req"})

    # conditional fallbacks: only sentinel if the parser yields nothing
    if ans("REQ-10") and not parse_baseline_rows(inputs.get("REQ-10") or ""):
        out.append({"section": 2, "field": "Baseline Metrics (Before)",
                    "req_code": "REQ-10", "kind": "no_question"})
    if ans("REQ-09") and not parse_phases(inputs.get("REQ-09") or ""):
        out.append({"section": 5, "field": "Implementation phases",
                    "req_code": "REQ-09", "kind": "no_question"})

    # extract-derived fields
    if ans("REQ-08"):
        if not extract_after(inputs["REQ-08"], "Affected stakeholders",
                             ["Required approvals", "\n\n"]):
            out.append({"section": 4, "field": "Stakeholder Consultation",
                        "req_code": "REQ-08", "kind": "no_question"})
    if ans("REQ-04"):
        if not extract_after(inputs["REQ-04"], "Preferred solution",
                             ["Company A recommends", "\n\n"]):
            out.append({"section": 4, "field": "Recommended Option",
                        "req_code": "REQ-04", "kind": "no_question"})

    # Improvement % is a computation, not a question
    out.append({"section": 6, "field": "Improvement (%)", "req_code": "REQ-10",
                "kind": "computed"})

    # REQs with no KFA section at all
    for code, label in (("REQ-03", "Resources available/needed"),
                        ("REQ-05", "External factors / rules")):
        if ans(code):
            out.append({"section": None, "field": label, "req_code": code,
                        "kind": "unmapped_req"})

    return out
