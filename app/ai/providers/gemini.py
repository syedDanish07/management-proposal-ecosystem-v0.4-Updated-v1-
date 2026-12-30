"""Gemini AI provider — real Google Gemini calls."""
import json
import os
import re

from app.ai.providers.base import AIProvider

try:
    import google.generativeai as genai
except ImportError:
    genai = None

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

_ENABLED = bool(API_KEY and genai is not None)
if _ENABLED:
    genai.configure(api_key=API_KEY)


def _call_gemini(prompt: str, expect_json: bool = False) -> str:
    if not _ENABLED:
        raise RuntimeError("Gemini not configured")
    model = genai.GenerativeModel(MODEL_NAME)
    if expect_json:
        resp = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
    else:
        resp = model.generate_content(prompt)
    return (resp.text or "").strip()


def _strip_code_fence(s: str) -> str:
    s = s.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    return s.strip()


class GeminiProvider(AIProvider):
    provider_id = "gemini"
    is_simulated = False

    def generate_draft(self, inputs: dict, skill_text: str, template_text: str = "", category_context: str = "", kb_context: str = "", verification: str = "") -> str:
        if not _ENABLED:
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().generate_draft(inputs, skill_text, template_text, category_context, kb_context)
        title = inputs.get("title", "Untitled")
        answers_block = "\n".join(f"**{k}**: {v}" for k, v in inputs.items() if k != "title")
        prompt = f"""You are drafting a management proposal for Yayasan Sarawak.
=== SKILL INSTRUCTIONS ===
{skill_text[:6000]}
=== TEMPLATE ===
{template_text[:4000] if template_text else "(no template)"}
=== CATEGORY REFERENCE ===
{category_context[:4000] if category_context else "(no category reference)"}
=== KNOWLEDGE BASE ===
{kb_context[:8000] if kb_context else "(no KB retrieved)"}
=== PROPOSAL TITLE ===
{title}
=== REQUIREMENT ANSWERS ===
{answers_block}
Write a complete, professional management proposal in Markdown. Return ONLY the Markdown draft."""
        try:
            return _call_gemini(prompt)
        except Exception as e:
            print(f"[gemini] generate_draft failed: {e}")
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().generate_draft(inputs, skill_text, template_text, category_context, kb_context)

    def critique(self, draft: str, mandate: str, skill_text: str, kb_context: str = "") -> list[dict]:
        if not _ENABLED:
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().critique(draft, mandate, skill_text, kb_context)
        prompt = f"""Critique this proposal draft. Return ONLY a JSON array of findings.
Each finding: issue_id, severity ("MAJ" or "MIN"), location, category, finding, remediation, source_ref.
If a finding is based on the KNOWLEDGE BASE, set source_ref to the KB section (e.g. "KB_03 §3"). Otherwise "" .
=== SKILL ===
{skill_text[:5000]}
=== TITLE ===
{mandate}
=== KNOWLEDGE BASE ===
{kb_context[:8000] if kb_context else "(no KB retrieved)"}
=== DRAFT ===
{draft[:12000]}"""
        try:
            raw = _strip_code_fence(_call_gemini(prompt, expect_json=True))
            data = json.loads(raw)
            if not isinstance(data, list):
                raise ValueError("expected JSON array")
            return [{
                "issue_id": str(f.get("issue_id", "MAJ-AUTO")),
                "severity": "MAJ" if str(f.get("severity", "MAJ")).upper().startswith("MAJ") else "MIN",
                "location": str(f.get("location", "Draft")),
                "category": str(f.get("category", "Clarity")),
                "finding": str(f.get("finding", "")),
                "remediation": str(f.get("remediation", "")),
                "source_ref": str(f.get("source_ref", "")),
            } for f in data[:30] if isinstance(f, dict)]
        except Exception as e:
            print(f"[gemini] critique failed: {e}")
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().critique(draft, mandate, skill_text, kb_context)

    def verify_and_format(self, draft: str, findings: list[dict], skill_text: str, kb_context: str = "") -> dict:
        if not _ENABLED:
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().verify_and_format(draft, findings, skill_text, kb_context)
        findings_json = json.dumps(findings, ensure_ascii=False)
        prompt = f"""Verify this proposal. Return ONLY a JSON object with:
gate_status ("FORMATTED FOR HUMAN VERIFICATION" or "RETURNED FOR REVISION"),
summary, checklist (array), directives (array).
=== SKILL ===
{skill_text[:5000]}
=== KNOWLEDGE BASE ===
{kb_context[:6000] if kb_context else "(no KB retrieved)"}
=== DRAFT ===
{draft[:12000]}
=== FINDINGS ===
{findings_json[:4000]}"""
        try:
            raw = _strip_code_fence(_call_gemini(prompt, expect_json=True))
            data = json.loads(raw)
            gate = str(data.get("gate_status", "")).upper().strip()
            if gate not in ("FORMATTED FOR HUMAN VERIFICATION", "RETURNED FOR REVISION"):
                has_maj = any(f.get("severity") == "MAJ" for f in findings)
                gate = "RETURNED FOR REVISION" if has_maj else "FORMATTED FOR HUMAN VERIFICATION"
            return {
                "gate_status": gate,
                "summary": str(data.get("summary", "")),
                "checklist": data.get("checklist", []) or [],
                "directives": data.get("directives", []) or [],
            }
        except Exception as e:
            print(f"[gemini] verify_and_format failed: {e}")
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().verify_and_format(draft, findings, skill_text, kb_context)

    def heavy_critique(self, draft: str, mandate: str, prior_findings: list[dict],
                       prior_gate: str | None, skill_text: str, kb_context: str = "") -> dict:
        """Skill 04 — second-pass heavy critique (Director/ITDSM)."""
        if not _ENABLED:
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().heavy_critique(
                draft, mandate, prior_findings, prior_gate, skill_text, kb_context
            )
        prior_json = json.dumps(prior_findings or [], ensure_ascii=False)[:6000]
        prompt = f"""You are performing a HEAVY second-pass critique for the Director / ITDSM.
Return ONLY a JSON object with keys:
  readiness_status: "BLOCKED" | "CONDITIONAL" | "READY FOR DIRECTOR/ITDSM REVIEW"
  summary: 2-3 sentence synthesis
  kb_caveats: string (may be empty)
  findings: array of objects each with
    issue_id, severity ("MAJ" or "MIN"), location, category,
    finding, remediation, prior_ref
Rules: zero fabrication; no rewriting; no approval; highest state is
"READY FOR DIRECTOR/ITDSM REVIEW". You may challenge prior Skill 02/03 findings
(put the original issue_id in prior_ref).
=== SKILL 04 ===
{skill_text[:6000]}
=== PROPOSAL MANDATE ===
{mandate[:5000]}
=== PRIOR SKILL 02 FINDINGS ===
{prior_json}
=== PRIOR SKILL 03 GATE ===
{prior_gate or "n/a"}
=== KNOWLEDGE BASE ===
{kb_context[:8000] if kb_context else "(no KB retrieved)"}
=== DRAFT ===
{draft[:12000]}"""
        try:
            raw = _strip_code_fence(_call_gemini(prompt, expect_json=True))
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("expected JSON object")
            readiness = str(data.get("readiness_status", "")).upper().strip()
            if readiness not in ("BLOCKED", "CONDITIONAL", "READY FOR DIRECTOR/ITDSM REVIEW"):
                has_maj = any(
                    str(f.get("severity", "")).upper().startswith("MAJ")
                    for f in (data.get("findings") or [])
                    if isinstance(f, dict)
                )
                readiness = "BLOCKED" if has_maj else "READY FOR DIRECTOR/ITDSM REVIEW"
            findings = []
            for i, f in enumerate((data.get("findings") or [])[:30], 1):
                if not isinstance(f, dict):
                    continue
                sev = "MAJ" if str(f.get("severity", "MAJ")).upper().startswith("MAJ") else "MIN"
                findings.append({
                    "issue_id": str(f.get("issue_id") or f"HC-{sev}-{i:02d}"),
                    "severity": sev,
                    "location": str(f.get("location", "draft")),
                    "category": str(f.get("category", "Second-pass")),
                    "finding": str(f.get("finding", "")),
                    "remediation": str(f.get("remediation", "")),
                    "prior_ref": str(f.get("prior_ref", "")),
                })
            return {
                "readiness_status": readiness,
                "summary": str(data.get("summary", "")),
                "kb_caveats": str(data.get("kb_caveats", "")),
                "findings": findings,
            }
        except Exception as e:
            print(f"[gemini] heavy_critique failed: {e}")
            from app.ai.providers.simulated import SimulatedProvider
            return SimulatedProvider().heavy_critique(
                draft, mandate, prior_findings, prior_gate, skill_text, kb_context
            )

