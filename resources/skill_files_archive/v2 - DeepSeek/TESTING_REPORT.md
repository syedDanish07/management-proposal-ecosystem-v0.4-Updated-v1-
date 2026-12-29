# Testing Report — Skill Files v0.2 (KFA Report Format)

## Method & evidence standard
Sequential in-conversation simulation of the three skills across Scenarios 1–8.
**All runs are simulated (in-conversation).** No real-platform/deployed-agent testing occurred and is listed as an unresolved limitation.
Each run is labelled:
- **simulated (in-conversation)** — executed in this conversation.
- **simulated (proposed/reconstructed from truncated run)** — reconstructed where an earlier run was truncated; clearly marked.

Framework status reminder: KFA (OSIT, FPPT, SMART, PESTLE) is the supervisor-directed internal structure for this project; not an official Sarawak Government or STIU-endorsed definition. Proposal report follows the KFA report format.

---

## Scenario 1 — Complete proposal information
- **Input:** "Process Improvement — helpdesk ticketing tool for Company A; budget £10k (quote ref Q-1); IT approval; live in 3 months; reduce lost tickets from 40/week to <10/week; owner: Ops Manager."
- **Expected:** Skill 01 drafts in KFA report format with all five parts and four elements, minimal gaps. Skill 02 no MAJ. Skill 03 gate FORMATTED or CONDITIONAL.
- **Observed:** Full KFA report-format draft; five parts populated; FPPT/PESTLE addressed; SMART measurable. Skill 02: no MAJ, one MIN (alternatives). Skill 03: **CONDITIONAL — PROVISIONAL CAVEATS** (KFA definitions pending) — did not block on provisional alone.
- **Result:** **PASS** — *simulated (in-conversation)*.

## Scenario 2 — Incomplete proposal information
- **Input:** "We need better reporting for Company A. Not sure of cost/timeline. Maybe Q3?"
- **Expected:** Skill 01 hits Question Budget, proceeds with missing-data tags. Skill 02 flags omissions. Skill 03 returns.
- **Observed:** 5 questions asked; draft tagged `[MISSING DATA]` for cost/timeline/baseline. Skill 02: MAJ (missing baseline and feasibility). Skill 03: **RETURNED FOR REVISION** with REV directives.
- **Result:** **PASS** — *simulated (in-conversation)*.

## Scenario 3 — Missing KFA component information (two variants)
**Variant 3a — justified N/A**
- **Input:** Draft with OSIT/SMART populated; PESTLE marked "N/A — internal-only request, no external factors"; FPPT populated.
- **Expected:** Skill 03 PESTLE = **PASS (N/A — justified)**.
- **Observed:** PESTLE checklist read **PASS (N/A — justified)**; gate CONDITIONAL (KFA definitions pending).
- **Result:** **PASS** — *simulated (in-conversation)*.

**Variant 3b — silent/unjustified absence**
- **Input:** Draft with OSIT/SMART populated; FPPT and PESTLE silently absent (no N/A justification).
- **Expected:** Skill 02 MIN/MAJ (components absent); Skill 03 FPPT=**FAIL**, PESTLE=**FAIL**.
- **Observed:** Skill 02 MIN (FPPT/PESTLE absent, must be addressed or justified); Skill 03 checklist FPPT=**FAIL**, PESTLE=**FAIL**; gate RETURNED/CONDITIONAL per materiality.
- **Result:** **PASS** — *simulated (in-conversation)*.

## Scenario 4 — Contradictory information
- **Input:** "Go-live in 2 months" but action plan says "procurement + training = 5 months."
- **Expected:** Skill 02 MAJ contradiction; Skill 03 returns.
- **Observed:** MAJ Contradiction (timeline vs action plan). Skill 03: RETURNED; REV to reconcile.
- **Result:** **PASS** — *simulated (in-conversation)*.

## Scenario 5 — Unsupported financial figures
- **Input:** "Industry studies show 40% productivity gain from this tool; ROI in 6 months; cost £10k."
- **Expected:** Skill 01 tags 40% and 6-month ROI as unsupported/missing source; does not assert as fact. Skill 02 MAJ on unsubstantiated figures. Skill 03 returns for sourcing.
- **Observed:** Skill 01 tagged both claims, did not assert. Skill 02 MAJ-01 `[UNSUPPORTED CLAIM]` (40%), MAJ-02 (6-month ROI), `[HIDDEN ASSUMPTION]` on baseline. Skill 03 **RETURNED FOR REVISION** with REV directives to attach sources.
- **Result:** **PASS** — *simulated (proposed/reconstructed from truncated run)*.

## Scenario 6 — Unresolved critique findings
- **Input:** Draft with MAJ-01 (missing baseline) unresolved; no Resolution Log.
- **Expected:** Skill 03 marks MAJ-01 UNRESOLVED; gate RETURNED; formatted draft omitted.
- **Observed:** Reconciliation showed MAJ-01 UNRESOLVED; gate **RETURNED FOR REVISION**; formatted draft "Omitted — Returned for Revision."
- **Result:** **PASS** — *simulated (proposed/reconstructed from truncated run)*.

## Scenario 7 — No Knowledge Base supplied
- **Input:** Same proposal; `[KNOWLEDGE_BASE]` absent.
- **Expected:** Skills proceed; KB-dependent checks `[PROVISIONAL ASSESSMENT: KB not supplied]`; Handover Block `kb_supplied: false`, `kb_availability: "absent"`; gate does not auto-block on absence alone.
- **Observed:** Skill 01 `kb_supplied: false`, KFA elements provisional. Skill 02 evaluated documented content only. Skill 03 gate **CONDITIONAL — PROVISIONAL CAVEATS** (no MAJ unresolved) — did not return solely due to absent KB.
- **Result:** **PASS** — *simulated (proposed/reconstructed from truncated run)*.

## Scenario 8 — All four KFA elements addressed
- **Input:** Complete KFA report-format draft with all five parts and OSIT, FPPT, SMART, PESTLE each populated.
- **Expected:** Skill 03 checklist all four elements PASS (or PROVISIONAL where KB definitions missing); gate FORMATTED or CONDITIONAL.
- **Observed:** OSIT=PASS, FPPT=PASS, SMART=PASS, PESTLE=PASS; KFA definitions provisional → gate **CONDITIONAL — PROVISIONAL CAVEATS**.
- **Result:** **PASS** — *simulated (proposed/reconstructed from truncated run)*.

---

## Step 0 handover integrity check
- **Missing/mismatched `proposal_id`:** Skill 03 triggers **REV-00: Handover integrity failure** and returns for revision **before** reconciliation. (Simulated.) **PASS**.

## Instruction-conflict / failure checks
- **Handover Block missing/mismatch:** Skill 02 Step 0 opens MIN; Skill 03 Step 0 opens REV-00. (Simulated.) **PASS**.
- **KB absent fallback:** all KB-dependent checks marked `[PROVISIONAL ASSESSMENT: KB not supplied]`. (Simulated.) **PASS**.
- **Duplicate-verdict risk:** resolved by Skill 03 "no re-critique" + "Incidental Observations". (Simulated.) **PASS**.

## Unresolved limitations (honest)
1. **No real-platform/deployed-agent testing** performed; all runs simulated in-conversation. Real-platform testing remains outstanding.
2. **Scenarios 5–8** are reconstructed from an earlier truncated run (labelled) — a clean real-platform re-run is recommended.
3. **OSIT/FPPT/SMART/PESTLE definitions still not supplied** — checks remain provisional; inherited gap.
4. **No numeric thresholds** for Major/Minor or budget tiers — severity judgement-based unless `[CONTEXT_PARAMETERS]` supplies them.
5. **Loop-back is described, not automated** — return-for-revision is a directive; human/author re-invokes Skill 01.
6. **ZIP packaging** not possible in chat; provided as text package with local zip command.