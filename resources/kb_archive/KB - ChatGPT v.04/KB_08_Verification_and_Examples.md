# KB-08 — Verification, Decision Gates and Examples

**Version:** 2.0 | **Status:** Workflow controls; provisional assessment artefacts are not official

## 1. Purpose

This file turns the four skills' checks into a repeatable gate sequence. It preserves the original Skill 03 gate states and the Skill 04 second-pass limit.

## 2. Evidence states

| State / tag | Meaning | Permitted use |
|---|---|---|
| Supported | Traceable to an identified source or author input | State with attribution and source |
| User-provided — unverified | Author supplied; corroboration not established | Label; do not present as independently verified |
| Evidence pending | Claim exists but supporting evidence is absent | Keep open; request evidence |
| `[MISSING DATA]` | Required input absent | Ask author / identify owner |
| `[UNSUPPORTED CLAIM]` | Claim has no adequate trace | Remove, qualify or require evidence; do not silently retain |
| `[HIDDEN ASSUMPTION]` | Necessary dependency is unstated | Expose and test |
| `[PROVISIONAL ASSESSMENT]` | Evaluation limited by incomplete framework/source | State limitation and missing reference |
| Contradiction | Two statements cannot both hold as written | Reconcile with evidence; preserve both until resolved |

## 3. Standard pipeline gates

### Gate 1 — Skill 01 intake/draft readiness

Check: original mandate captured; REQ-01..REQ-10 mapped; critical gaps identified; draft claims trace to author input/evidence; framework hierarchy correct. Output is a draft for human review, never an approved proposal.

### Gate 2 — Skill 02 critique readiness

Check: mandate alignment, reasoning, evidence, assumptions, contradictions, feasibility, alternatives, risks and KFA component coverage. Major blockers must be explicit, anchored to a proposal location and accompanied by corrective action. Skill 02 does not rewrite.

### Gate 3 — Skill 03 verification

Allowed gate states:
- `RETURNED FOR REVISION`
- `CONDITIONAL — PROVISIONAL CAVEATS`
- `FORMATTED FOR HUMAN VERIFICATION`

Return for revision if any MAJ finding remains unresolved or lacks verified evidence; core calculations/funding/statutory/governance claims lack grounding; required sections/acceptance/governance definitions are missing for the applicable tier; or contradictions persist across scope, budget, schedule or accountability. Never mark Approved or Final Sign-Off. Highest state is FORMATTED FOR HUMAN VERIFICATION.

### Gate 4 — Skill 04 heavy critique

Invoked only by Director/ITDSM accounts after Skill 01 → Skill 02 → Skill 03. It independently re-audits the mandate, REQs and evidence; challenges prior findings; tests quantitative claims and second-order risks. It does not rewrite or approve, and does not overwrite Skill 02/03 records. Highest readiness wording: `READY FOR DIRECTOR/ITDSM REVIEW — No Heavy Blockers Identified`.

## 4. Verification matrix

| Check | Evidence / action | Pass condition | Failure handling |
|---|---|---|---|
| Mandate | Original mandate vs draft | Proposal addresses actual requested problem | Major finding if materially misaligned |
| REQ coverage | KB-03 map | Required REQs addressed or explicitly gapped | Return/clarify according to criticality |
| Claim trace | Claim → REQ → evidence → source/status | Every material claim traceable | `[UNSUPPORTED CLAIM]` |
| Arithmetic | Source line items and reproducible calculation | Inputs and method visible | Do not calculate/retain unsupported total |
| Schedule | Dates, milestones, dependencies and owners | Internally consistent and sourced | Contradiction / missing data |
| Funding | Funding source and confirmation status | Status accurately represented | No claim of approval without evidence |
| Governance | Roles, approvals, legal/finance checks | Supported by applicable policy/evidence | Return if core requirement ungrounded |
| OSIT | Objective/Strategy/Implementation/Testing | Coverage coherent | Provisional where detailed rubric absent |
| FPPT | Financial/Political/Physical/Time | Relevant dimensions addressed | Provisional where detailed rubric absent |
| SMART | Specific/Measurable/Achievable/Relevant/Time-bound | Objective supported, not fabricated | Missing baseline/target/date flagged |
| PESTLE | Relevant external dimensions | Proportionate evidence-based scan | Generic or unsupported factors challenged |
| Acceptance vs success | Pre-release tests vs post-release metrics | Distinct and measurable where evidence exists | Correct distinction / request data |

## 5. S.E.C.S. / S.E.C.O.N.D.S. conflict

The source KB-08 contains a provisional S.E.C.O.N.D.S. seven-dimension expansion and an example score/threshold explicitly labelled not official. KB-10 UQ-05 instead asks what the S.E.C.S. adequacy assessment is and says its form/criteria are pending. These labels must not be silently reconciled. Do not use the provisional expansion, 1–5 scoring or example threshold as an official rubric. Treat the actual assessment form and acronym expansion as unresolved until source evidence is supplied.

## 6. Test fixture controls

The source KB-08's “TEST 02 — Office Computer Replacement” and RM30,000 breakdown are fictional simulation data. They may be used only as a clearly labelled test fixture for checking arithmetic/format behaviour. Never cite as actual organisational evidence, a benchmark or a recommended budget.

## 7. Reconciliation table template

| Finding ID | Original finding | Prior status | New evidence | Current status | Resolution owner | Skill-stage reference |
|---|---|---|---|---|---|---|
| [ID] | [Finding] | [Open/other] | [Source or none] | [Resolved/Unresolved/Provisional] | [Role/unknown] | [Skill 02/03/04] |

No finding may be closed solely because revised prose sounds more persuasive. Resolution requires evidence and traceable rationale.
