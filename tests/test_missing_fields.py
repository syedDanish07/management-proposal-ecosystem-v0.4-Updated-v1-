"""Step 4 — missing-field detection."""
from app.ai.missing_fields import detect_missing, parse_baseline_rows, parse_phases

FULL = {
    "title": "T", "department": "D", "kfa_type": "K", "category_name": "C",
    "REQ-01": "problem", "REQ-02": "objective",
    "REQ-03": "resources", "REQ-04": "Preferred solution X\nCompany A recommends...",
    "REQ-05": "external", "REQ-06": "managed by Lead supported by Team",
    "REQ-07": "Funding source Internal\nTotal RM45,000",
    "REQ-08": "Affected stakeholders Staff\nRequired approvals Boss",
    "REQ-09": "Month 1: Plan\nMonth 2: Build",
    "REQ-10": "Performance | Before | After\nStep time | 5h | 2h |",
}


def test_empty_inputs_reports_unanswered_reqs():
    out = detect_missing({})
    codes = {m["req_code"] for m in out if m["kind"] == "unanswered_req"}
    assert codes == {"REQ-01", "REQ-02", "REQ-04", "REQ-06",
                     "REQ-07", "REQ-08", "REQ-09", "REQ-10"}


def test_empty_inputs_reports_profile_and_no_question():
    kinds = {m["kind"] for m in detect_missing({})}
    assert "profile_empty" in kinds and "no_question" in kinds


def test_full_inputs_has_no_unanswered_or_no_question():
    out = detect_missing(FULL)
    assert not [m for m in out if m["kind"] in ("unanswered_req", "profile_empty")]
    fields = {m["field"] for m in out}
    assert "PCDS 2030 Alignment" in fields
    assert "Ease of Doing Business" in fields
    assert "Improvement (%)" in fields


def test_unparseable_req10_triggers_baseline_fallback():
    inp = dict(FULL, **{"REQ-10": "no table here at all"})
    out = detect_missing(inp)
    assert any(m["field"] == "Baseline Metrics (Before)" for m in out)


def test_unparseable_req09_triggers_phase_fallback():
    inp = dict(FULL, **{"REQ-09": "sometime next year"})
    out = detect_missing(inp)
    assert any(m["field"] == "Implementation phases" for m in out)


def test_parsers_agree_with_renderer():
    assert parse_baseline_rows(FULL["REQ-10"])
    assert parse_phases(FULL["REQ-09"])


def test_unmapped_reqs_surfaced_when_answered():
    out = detect_missing(FULL)
    unmapped = {m["req_code"] for m in out if m["kind"] == "unmapped_req"}
    assert unmapped == {"REQ-03", "REQ-05"}
