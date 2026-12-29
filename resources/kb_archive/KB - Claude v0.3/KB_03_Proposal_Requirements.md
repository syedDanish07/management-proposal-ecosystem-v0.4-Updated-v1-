# KB-03 — Proposal Requirements

**Version:** 0.1 · **Date:** 29 December 2026 · **Organisation placeholder:** Company A

The ten inputs used across the ecosystem. [PROJECT · PENDING · SRC-23, SRC-24 as recorded in KB v2]. The list is in working use; PENDING means the original checklist and template were not read in this build.

## 1. The ten at a glance

| ID | Guiding question | Framework mapping | Type |
|---|---|---|---|
| REQ-01 | What problem are you trying to solve? | OSIT Objective + SMART | Mandatory |
| REQ-02 | What do you want to achieve, and by when? | OSIT Objective + SMART | Mandatory |
| REQ-03 | What resources do you have and need? | OSIT Objective + SMART | Mandatory |
| REQ-04 | What alternative solutions have you considered, and why did you choose your preferred solution? | OSIT Strategy | Mandatory |
| REQ-05 | Are there any external factors or rules that could affect your proposal? | OSIT Strategy + PESTLE | Conditional (justified N/A acceptable) |
| REQ-06 | Who will carry out the work, and what equipment or facilities are needed? | OSIT Implementation + FPPT Physical | Mandatory |
| REQ-07 | How much will it cost, and where will the funding come from? | OSIT Implementation + FPPT Financial | Mandatory |
| REQ-08 | Who will be affected, and whose approval is needed? | OSIT Implementation + FPPT Political | Mandatory |
| REQ-09 | What is your proposed timeline? | OSIT Implementation + FPPT Time | Mandatory |
| REQ-10 | How will you check whether the proposal is successful? | OSIT Testing | Mandatory |

## 2. Requirement cards

"Evidence" is from KB v2. "Skill 01 input" refers to Skill 01 §2. "Watch for" and "Related" are [DESIGN] reading aids, not extra requirements.

### REQ-01 — Problem
- **Evidence:** asset inventory; incident or downtime log; problem report.
- **Skill 01 input:** 2, Problem or Opportunity (mandatory).
- **Watch for:** a problem asserted without evidence; a draft that solves a different problem from the mandate.
- **Related:** THM-01; RIA-1; GRP-P1, GRP-E1.

### REQ-02 — Objective and date
- **Evidence:** baseline and target measures; agreed completion date; success criteria.
- **Skill 01 input:** 3, Desired Outcomes (mandatory).
- **Watch for:** no baseline, target or date; an invented KPI benchmark.
- **Related:** THM-02; RIA-2; SMART-S to SMART-T.

### REQ-03 — Resources held and needed
- **Evidence:** resource or capacity assessment; scope and constraints; budget limits.
- **Skill 01 input:** 7, Resource and Cost Estimates (conditional in Skill 01).
- **Watch for:** capacity assumed, not assessed; constraints left unstated.
- **Related:** THM-08; FPPT-PHY. The mapping to Objective + SMART is recorded as given (UQ-17).

### REQ-04 — Alternatives and choice
- **Evidence:** option comparison; cost/benefit comparison; specifications; risk assessment.
- **Skill 01 input:** 4, Proposed Approach (mandatory), including why it beats doing nothing or an obvious alternative.
- **Watch for:** no do-nothing baseline; alternatives set up only to be rejected (Skill 02 §5D).
- **Related:** THM-03, THM-05; RIA-3, RIA-6; GRP-P1, GRP-E2.

### REQ-05 — External factors and rules
- **Evidence:** relevant policy, market or technology evidence; justified N/A if not applicable.
- **Skill 01 input:** 8, Organisational and External Context (conditional).
- **Watch for:** N/A with no reason; macro commentary added as padding.
- **Related:** THM-06; PESTLE; GRP-P2.

### REQ-06 — People, equipment, facilities
- **Evidence:** site survey; asset inventory; staff availability; resource or readiness checklist.
- **Skill 01 input:** 5, Execution Plan (mandatory) for people; 7 (conditional) for equipment.
- **Watch for:** unnamed owners; readiness assumed.
- **Related:** THM-08; FPPT-PHY.

### REQ-07 — Cost and funding
- **Evidence:** itemised quotations; budget breakdown; funding source; recurring costs.
- **Skill 01 input:** 7 (conditional in Skill 01).
- **Watch for:** total not equal to its lines; no funding source; an estimate presented as a quotation.
- **Related:** THM-04; FPPT-F; RIA-4; GRP-P4; KB-06.

### REQ-08 — Affected people and approvals
- **Evidence:** stakeholder list; consultation notes; approval or procurement policy.
- **Skill 01 input:** 8 (conditional in Skill 01).
- **Watch for:** a guessed approver; consultation claimed with no notes. The KB holds no approval matrix (KB-07 §7).
- **Related:** THM-07; FPPT-POL; RIA-5; GRP-P3.

### REQ-09 — Timeline
- **Evidence:** milestone schedule; supplier lead times; dependencies; deadlines.
- **Skill 01 input:** 5 (mandatory).
- **Watch for:** dependencies on teams outside the author's control (Skill 04 step 5).
- **Related:** THM-09; FPPT-T; RIA-7.

### REQ-10 — Success check
- **Evidence:** acceptance checklist; test results; monitoring plan and success metrics.
- **Skill 01 input:** 6, Success Criteria and Handover (mandatory).
- **Watch for:** acceptance criteria and success metrics merged.
- **Related:** THM-10; OSIT-T; RIA-7; GRP-E4.

## 3. Where Skill 01 and the REQ types differ

Skill 01 input 1 (Title and Summary, mandatory) has no REQ number.

Skill 01 treats inputs 7 and 8 as **conditional on relevance**, while REQ-03, REQ-06, REQ-07 and REQ-08, which they feed, are **Mandatory** (CON-15, UQ-16).

[DESIGN] Handling: Skill 01 may draft with the gap marked `[TO BE CONFIRMED BY AUTHOR]`. The requirement stays unmet until answered. Skill 03 can return a proposal for missing mandatory sections.

Skill 03 refers to a proposal's "tier". No tiers are defined anywhere in the package (UNKNOWN).

## 4. Requirement statuses

| Status | Meaning |
|---|---|
| Pending | No input yet |
| Evidence Pending | Input supplied, supporting evidence missing |
| Ready for Review | Input and evidence supplied |
| Needs Correction | Returned for fix |
| N/A for review | Conditional requirement justified as not applicable |
| Verified | Human-verified |

[DESIGN] Usual path: Pending → Evidence Pending → Ready for Review → Verified, with Needs Correction looping back. KB v2 defines the statuses, not the transitions. Only a person sets "Verified".

## 5. Rules

- A filled field is not verified evidence.
- Never invent facts, figures, quotations or approvals.
- Only REQ-05 may be marked N/A, and only with a reason.
- Scale depth to cost, complexity and risk.
- Keep pre-release acceptance criteria separate from post-release success metrics.

## 6. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 29 December 2026 | Claude variant: requirement cards, Skill 01 comparison, crosslinks |
