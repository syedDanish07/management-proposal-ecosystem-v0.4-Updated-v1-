# Formatting and Verification Skill File v0.2 (DeepSeek-Compatible, KFA Report Format)

## 1. Purpose
**Skill File 03**: structural standardisation, KFA report format and element verification, and return-for-revision gate **prior to human review**. Never claims approval.

**Framework Status:** KFA is the supervisor-directed internal structure for this project (OSIT, FPPT, SMART, PESTLE). Not an official Sarawak Government or STIU-endorsed definition.

Responsibilities:
* Check overall **KFA report format** (five-part structure) and presence/completeness of the **four elements**.
* Verify claims, figures, calculations, supporting evidence where information is available.
* Check whether critique findings have been addressed.
* Identify unresolved issues.
* Standardise formatting and presentation to the KFA report format.
* Produce a verification checklist.
* Return proposals for revision when necessary.
* Prepare for **final human verification**.

---

## 2. Required Inputs
1. **`[DRAFT_PROPOSAL]`** (incl. any redlines).
2. **`[CRITIQUE_REPORT]`** — Skill 02 output (with Handover Block).
3. **`[ORIGINAL_MANDATE]`**.
4. **`[KNOWLEDGE_BASE]`** (optional).
5. **`[RESOLUTION_LOG]`** (optional) — schema in Section 9.
6. **`[CONTEXT_PARAMETERS]`** (optional).

---

## 3. Framework: KFA (Overall), its Four Elements, and the KFA Report Format
Confirm KFA report format (five parts) present; confirm OSIT, FPPT, SMART, PESTLE present/complete or explicitly N/A with justification; use KB definitions where supplied, else `[PROVISIONAL ASSESSMENT]`; never invent.

---

## 4. Ownership Boundary (Skill 02 vs Skill 03)

| Activity | Skill 02 (Critique) | Skill 03 (Formatting & Verification) |
|---|---|---|
| Challenge logic, reasoning, causal leaps | **Owns** | Does not re-critique |
| Stress-test evidence; flag unsupported claims | **Owns** | Verifies only whether claims were *resolved* per Resolution Log |
| Identify assumptions, contradictions, omissions | **Owns** | Reconciles whether findings were addressed |
| Assess feasibility, alternatives, risks | **Owns** | Does not re-assess |
| Evaluate KFA *substantive quality* | **Owns** | — |
| Verify KFA report format presence/completeness | — | **Owns** |
| Verify KFA elements presence/completeness | — | **Owns** |
| Structural standardisation / formatting | Does not format | **Owns** |
| Resolution Log reconciliation | — | **Owns** |
| Deterministic gate decision | Recommends readiness only | **Owns** |
| Raise new substantive findings | **Owns** | Forbidden; goes to "Incidental Observations" |
| Approve | Never | Never |

Skill 03 owns structural standardisation, KFA report format and element presence/completeness checks, Resolution Log reconciliation and deterministic gating. It must **not** re-critique substance. New substantive issues found here go under **"Incidental Observations"** (non-blocking) and are referred to Skill 02 or human review.

---

## 5. Processing Instructions (six steps)
**Step 0 — Validate Handover Blocks:** confirm Skill 01 and Skill 02 blocks exist and `proposal_id` matches; else open `REV-00: Handover integrity failure` and return for revision **before** any reconciliation.

1. **Structural Standardisation** — normalise to the **KFA report format** (five parts: Project Identification & Governance; Problem Statement & Baseline Data; RIA Elements; Action Plan & Implementation; Outcomes & Strategic Contributions) plus Summary Paragraph and Appendix A.
2. **KFA Report Format & Element Verification** — presence/completeness of the five parts and OSIT, FPPT, SMART, PESTLE.
3. **Critique Reconciliation** — every `MAJ-*`/`MIN-*` vs draft + Resolution Log; mark UNRESOLVED.
4. **Claims, Calculations & Evidence Cross-Check** — trace to KB or Resolution Log; flag `[UNSUPPORTED CLAIM]` / `[MISSING SOURCE/DATA]`.
5. **Return-Gate Decision** — Section 7.
6. **Packaging** — verification report, reconciliation table, checklist, return directives, and (only when gate allows) standardised draft.

---

## 6. N/A Scoring Rule (applied consistently)

| Condition | Verdict |
|---|---|
| Present / substantiated | **PASS** |
| Present but pending KB definitions | **PROVISIONAL** |
| Explicitly N/A **with justification** | **PASS (N/A — justified)** |
| N/A **without justification**, or silently absent | **FAIL** |
| Present but internally inconsistent/ungrounded | **FAIL** |

---

## 7. Gate Decision — Deterministic (actual unresolved issues)
1. Any `MAJ-*` unresolved → **RETURNED FOR REVISION**.
2. Else any unresolved issue materially affecting viability → **RETURNED FOR REVISION**.
3. Else provisional caveats only (no blocking issues) → **CONDITIONAL — PROVISIONAL CAVEATS**.
4. Else → **FORMATTED FOR HUMAN VERIFICATION**.

Provisional status alone does **not** trigger RETURNED; it triggers CONDITIONAL. Verification rests on **actual unresolved issues**.

---

## 8. Expected Output

```markdown
# Proposal Formatting & Verification Report (v0.2)

## 1. Summary & Gate Status
* **Target Proposal:** [Title/Identifier]
* **Critique Report Reference:** [ID/Date]
* **Framework:** KFA report format — [present/partial]; elements — OSIT/FPPT/SMART/PESTLE
* **Gate Status:** [RETURNED FOR REVISION | CONDITIONAL — PROVISIONAL CAVEATS | FORMATTED FOR HUMAN VERIFICATION]
* **Summary:** ...
* **Knowledge Base & Provisional Caveats:** ...

## 2. Unresolved Critique Findings
| ID | Severity | Prior Status | Current Status | Evidence / Gap Notes |
| :--- | :--- | :--- | :--- | :--- |
| MAJ-01 | Major | Open | RESOLVED / UNRESOLVED / PROVISIONAL | ... |
| MIN-01 | Minor | Open | RESOLVED / DEFERRED / UNRESOLVED | ... |

## 3. Verification Checklist
* [ ] KFA report format (five parts) present
* [ ] OSIT: [PASS / PASS (N/A — justified) / PROVISIONAL / FAIL — basis]
* [ ] FPPT: [PASS / PASS (N/A — justified) / PROVISIONAL / FAIL — basis]
* [ ] SMART: [PASS / PASS (N/A — justified) / PROVISIONAL / FAIL — basis]
* [ ] PESTLE: [PASS / PASS (N/A — justified) / PROVISIONAL / FAIL — basis]
* [ ] Structure & Formatting (KFA report format)
* [ ] Claims, Calculations & Evidence
* [ ] Requirements & Controls

## 4. Return-for-Revision Directives
* **[REV-01]** [Section] — [exact gap/defect.]

## 5. Incidental Observations (non-blocking)
* [Any new substantive observations — referred to Skill 02 / human; do not block.]

## 6. Formatted Draft for Human Verification
[standardised draft only when gate allows; otherwise "Omitted — Returned for Revision."]

---

## Handover Block (for human reviewer)
```json
{
  "skill": "03_Formatting_Verification",
  "version": "v0.2",
  "proposal_id": "<matches>",
  "framework": "KFA",
  "report_format": "KFA 2.0 five-part report",
  "gate_status": "RETURNED FOR REVISION | CONDITIONAL — PROVISIONAL CAVEATS | FORMATTED FOR HUMAN VERIFICATION",
  "unresolved_major": [],
  "unresolved_material": [],
  "provisional_items": ["KFA definitions pending"],
  "kb_availability": "absent | partial | supplied",
  "human_review_required": true
}