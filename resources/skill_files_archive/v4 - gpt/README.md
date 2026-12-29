# Management Proposal Ecosystem — Skill File System v1.0

## Purpose

This package defines a three-stage AI-assisted workflow for helping non-technical users prepare, critique, format and verify management proposal drafts for **Company A**. It is an independently developed skill design for evaluation, not a statement of organisational deployment or endorsement.

The AI supports preparation and quality assurance. **Human management retains final decision-making and approval authority.**

## Package contents

| File | Responsibility | Output |
|---|---|---|
| `01_Management_Proposal_Skill_v1.0.md` | Understand user input, clarify gaps, apply internal KFA and draft | Proposal draft plus source/gap handover |
| `02_Proposal_Critique_Skill_v1.0.md` | Independently test logic, evidence, feasibility, risks and omissions | Critique report with MAJ/MIN/OBS findings |
| `03_Formatting_Verification_Skill_v1.0.md` | Reconcile findings, standardise structure, verify traceability and apply return gate | Verification report and formatted draft where gate permits |
| `WORKFLOW.md` | Explains end-to-end operation, statuses, handovers and return loops | Operational guide |
| `CHANGELOG.md` | Records design changes against the available baseline | Change record |
| `TESTING_REPORT.md` | Documents simulated test scenarios, expected and actual results, and limitations | Simulation record |

## How the three skills relate

**Skill 01 → Skill 02 → Skill 03 → Human Verification**

- Skill 01 creates the draft and makes information gaps visible.
- Skill 02 critiques the draft without rewriting it.
- Skill 03 reconciles critique findings and prepares a controlled review package.
- Human management decides what happens next.

A proposal can return from Skill 02 or Skill 03 to the author/Skill 01 for revision. After revision, it must be re-critiqued and re-verified; the previous report must not be treated as current without checking the new version.

## Internal KFA framework

For this exercise, the supervisor-directed internal KFA framework comprises:
1. **OSIT** — Objective, Strategy, Implementation, Testing.
2. **FPPT** — Financial, Political, Physical, Time.
3. **SMART** — Objective quality framework.
4. **PESTLE** — External environment analysis.

This is an internal framework directed for the exercise. It is **not** represented as the official pillars or requirements of Sarawak Government KFA 2.0.

Official Sarawak KFA 2.0 requirements, circulars, GRP policies, RIA requirements and S.E.C.S. assessment are separate. The skills must not invent definitions, criteria or approval rules when source material is missing.

## Important source limitation

The user task referred to a reconstructed Knowledge Base v0.2 and three existing Skill Files v0.2. At the time this package was created, the only source files available for inspection were:
- `01_Management_Proposal_Skill_v0.1.md`
- `02_Critique_Skill_v0.1.md`
- `03_Formatting_Verification_Skill_v0.1.md`

The reconstructed KB v0.2 and the three v0.2 Skill Files were not present. Consequently:
- This design uses the available v0.1 files as baseline material, not as authoritative policy.
- The supervisor-directed instructions in the task control the internal KFA framework design.
- Missing KB definitions and official requirements remain unresolved.
- The evaluation cannot claim to be a complete comparison against v0.2.
- The simulated tests are design-level tests, not a live Gemini, Claude, GPT or Company A deployment test.

## How to use

1. Give Skill 01 the user's proposal idea and any available supporting materials.
2. Provide Skill 01's complete draft and handover record to Skill 02.
3. Provide Skill 02's report, unchanged proposal and any resolution evidence to Skill 03.
4. Send the Skill 03 review package to the competent human reviewer.
5. If returned, revise the proposal, preserve the finding IDs and repeat the required stages.

Use the full skill text as the instruction file for the relevant stage. Do not combine all three into one undifferentiated instruction prompt: their responsibilities and authority limits are deliberately separate.

## Status terminology

- **DRAFT — NOT APPROVED**
- **BLOCKED — MAJOR ISSUES FOUND**
- **CONDITIONAL — MINOR IMPROVEMENTS / OBSERVATIONS**
- **READY FOR SKILL 03 REVIEW — NO MAJOR BLOCKERS IDENTIFIED**
- **RETURNED FOR REVISION**
- **CONDITIONALLY FORMATTED — HUMAN REVIEW REQUIRED**
- **FORMATTED FOR HUMAN VERIFICATION**

None of these AI workflow statuses means management approval or official certification.

## Design principles

- No fabrication.
- Traceable evidence and explicit uncertainty.
- Proportionate analysis for non-technical users.
- Clear separation of internal framework and official requirements.
- No duplicated authority between skills.
- Stable issue identifiers and explicit revision loops.
- Human authority at the final decision point.
