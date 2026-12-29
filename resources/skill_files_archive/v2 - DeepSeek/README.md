# KFA-Report-Format Proposal Ecosystem — README (v0.2, separate set)

## What these files are
Three **Skill Files = instructions** for DeepSeek. They are NOT the Knowledge Base.

## Framework status
**KFA is the supervisor-directed internal structure for this project**, containing OSIT, FPPT, SMART and PESTLE. It is **NOT** an official Sarawak Government or STIU-endorsed definition. Detailed KFA definitions pending the future Knowledge Base.

## Report format
The proposal report follows the **KFA report format** (the KFA 2.0 five-part structure):
1. Project Identification & Governance
2. Problem Statement & Baseline Data
3. Regulatory Impact Analysis (RIA) Elements
4. Action Plan & Implementation
5. Outcomes & Strategic Contributions

KFA elements (OSIT, FPPT, SMART, PESTLE) are applied inside the report. The summary paragraph is drawn from the KFA report.

## Files
| File | Role | Consumes | Produces |
| :--- | :--- | :--- | :--- |
| `01_Management_Proposal_Skill_v0.2_DeepSeek.md` | Drafts proposals in KFA report format | Employee notes + optional KB | DRAFT_PROPOSAL + Handover Block |
| `02_Proposal_Critique_Skill_v0.2_DeepSeek.md` | Critiques draft against KFA report format & elements | DRAFT + mandate + KB | CRITIQUE_REPORT + Handover Block |
| `03_Formatting_Verification_Skill_v0.2_DeepSeek.md` | Standardises, verifies KFA format/elements, gates | DRAFT + CRITIQUE + mandate + KB + optional Resolution Log | VERIFICATION_REPORT (+ formatted draft if gate allows) |
| `README.md` | This file | — | — |
| `WORKFLOW.md` | How the three skills work together | — | — |
| `CHANGELOG.md` | Changes from earlier versions | — | — |
| `TESTING_REPORT.md` | Simulated test evidence | — | — |

## Skill 02 vs Skill 03 ownership boundary
| Activity | Skill 02 (Critique) | Skill 03 (Formatting & Verification) |
|---|---|---|
| Logic, evidence, gaps, feasibility, KFA quality | **Owns** | Does not re-critique |
| Structural standardisation / formatting | Does not format | **Owns** |
| KFA report format presence/completeness | — | **Owns** |
| KFA elements presence/completeness | — | **Owns** |
| Resolution Log reconciliation | — | **Owns** |
| Deterministic gate decision | Recommends readiness only | **Owns** |
| New substantive findings | **Owns** | "Incidental Observations" only (non-blocking) |
| Approve | Never | Never |

## N/A scoring rule
- Present/substantiated → **PASS**
- Present but pending KB → **PROVISIONAL**
- Explicitly N/A **with justification** → **PASS (N/A — justified)**
- N/A **without justification** / silently absent → **FAIL**
- Present but inconsistent/ungrounded → **FAIL**

## Unified Handover Block schema (all skills)
| Field | Skill 01 | Skill 02 | Skill 03 |
|---|---|---|---|
| `skill` | ✓ | ✓ | ✓ |
| `version` | v0.2 | v0.2 | v0.2 |
| `proposal_id` | ✓ | ✓ (matches 01) | ✓ (matches 01/02) |
| `framework` | KFA | KFA | KFA |
| `framework_status` | supervisor-directed internal structure; no official endorsement | — | — |
| `report_format` | KFA 2.0 five-part report | KFA 2.0 five-part report | KFA 2.0 five-part report |
| `report_sections_present` | ✓ | — | — |
| `components_addressed` | OSIT/SMART: `full\|partial\|missing`; FPPT/PESTLE: `full\|partial\|not_applicable\|missing` | — | — |
| `kb_supplied` | ✓ | ✓ | — (uses `kb_availability`) |
| `kb_availability` | ✓ | ✓ | ✓ |
| `epistemic_tags_used` | bracketed form e.g. `"[ASSUMPTION]"` | — | — |
| `provisional_items` | ✓ | ✓ | ✓ |
| `readiness_status` | — | ✓ | — |
| `major_ids` / `minor_ids` | — | ✓ | — |
| `gate_status` | — | — | ✓ |
| `human_review_required` | — | — | ✓ (`true`) |

**Note:** `kb_supplied` is computed from whether `[KNOWLEDGE_BASE]` was present in context; never hardcoded.

## Resolution Log placeholder note
Sample dates/amounts (e.g. Company A, £9,850, 2025-01-15) are **placeholder examples only**.

## Version history
- **v0.1** — originals (untouched).
- **v0.2 (pre-KFA archive)** — earlier DeepSeek adaptation, archived separately as `v0.2_pre_kfa_archive`.
- **v0.2 (KFA-aligned consolidated)** — previous working set, kept separate.
- **v0.2 (this set)** — KFA report format set; separate; does not overwrite any earlier set.

## Folder
Recommended folder name: `KFA_Report_Format_v0.2/`

## Note on future Knowledge Base
The KFA 2.0 Malay draft form is **deliberately excluded** from these Skill Files and reserved for the future Knowledge Base. No KB work has started.