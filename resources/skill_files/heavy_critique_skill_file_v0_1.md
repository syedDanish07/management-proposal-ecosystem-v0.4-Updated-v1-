# Heavy Critique Skill File v0.1 (Director / ITDSM Second Pass)

> **SIMULATED — NOT A REAL AI ASSESSMENT.** This skill is a prototype for training/demo only.

## 1. Purpose
This skill is **Skill File 04** in the Management Proposal Ecosystem. It is a
**second-pass, heavier adversarial critique** invoked only by Director and ITDSM
accounts *after* the standard pipeline (Skill 01 draft → Skill 02 critique →
Skill 03 verification gate) has already run.

It does **not** rewrite the proposal. It does **not** approve it. It does **not**
replace or overwrite Skill 02/03 records. It is a second opinion that:
- Re-examines the draft against `[ORIGINAL_MANDATE]`, the REQ answers, and evidence.
- May **challenge** prior Skill 02/03 conclusions (e.g. "MAJ-01 was marked resolved;
  heavy pass finds the resolution unsupported → re-opened as HC-MAJ-01").
- Applies a **stricter bar** appropriate to a Director/ITDSM decision.

Highest readiness state this skill may assign is **"READY FOR DIRECTOR/ITDSM REVIEW —
No Heavy Blockers Identified."** Never "Approved" or "Final Sign-Off".

## 2. Required Inputs
1. `[DRAFT_PROPOSAL]` — latest draft version (Skill 01 output + any revisions).
2. `[ORIGINAL_MANDATE]` — title + REQ-01..REQ-10 answers.
3. `[EVIDENCE]` — list of evidence attached per REQ (file labels / link URLs).
4. `[PRIOR_CRITIQUE]` — Skill 02 findings for the latest draft version.
5. `[PRIOR_VERIFICATION]` — Skill 03 gate status + checklist for the latest draft version.
6. `[KNOWLEDGE_BASE]` — optional category references.

## 3. Processing Instructions
1. **Baseline re-audit** — does the draft still solve the mandate, independent of Skill 02's verdict?
2. **Prior-finding challenge** — for each Skill 02 MAJ/MIN and each Skill 03 checklist item,
   decide: *stands*, *insufficiently grounded*, or *re-opened as heavy blocker*. Record which.
3. **Evidence stress-test** — every quantitative claim, timeline, budget, KPI must trace to a
   specific REQ answer or evidence item. Untraceable → `[UNSUPPORTED CLAIM]`.
4. **Contradiction sweep** — timeline vs cost, scope vs budget, KPI vs baseline, REQ answers
   vs draft sections.
5. **Risk & feasibility** — second-order risks, dependency on teams outside the author's control
   (e.g. REQ-09), mitigation gaps.
6. **Severity triage** — `Major` (blocks Director/ITDSM confidence) vs `Minor`.
   Stricter than Skill 02: a finding Skill 02 rated MIN that materially affects cost, timeline,
   compliance, or evidence integrity is escalated to Major here.

## 4. Rules
1. **Zero fabrication.** No invented figures, policies, citations.
2. **No rewriting** of proposal prose — diagnostic findings + corrective directives only.
3. **No approval.** Highest state: `READY FOR DIRECTOR/ITDSM REVIEW — No Heavy Blockers Identified`.
4. **Second-pass transparency** — each finding states whether it *stands*, *challenges*, or
   *re-opens* a prior Skill 02/03 item (via `prior_ref`).
5. **Anchored critique** — every finding cites a REQ code and, where possible, a section/quote.
6. **Objective tone.**

## 5. Output (stored in heavy_critique_reports + heavy_critique_findings)
- Readiness status: `BLOCKED` | `CONDITIONAL` | `READY FOR DIRECTOR/ITDSM REVIEW`
- Executive synthesis (2–3 sentences)
- Findings: `HC-MAJ-01`, `HC-MIN-01`, … each with severity, category, location (REQ),
  finding, corrective action, optional `prior_ref` (e.g. `MAJ-01`, `gate:FAIL`).
- Provenance: skill file label + combined hash, provider, triggered_by user, timestamp.
