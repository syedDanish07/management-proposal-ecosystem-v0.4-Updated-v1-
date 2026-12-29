# AI Skill Specification: Management Proposal v0.2 (DeepSeek-Compatible, KFA Report Format)

**Document Version:** v0.2 — KFA report format set (separate)
**Based on:** v0.1 original (foundation) and prior DeepSeek adaptations
**Target Environment:** Internal Management Proposal Ecosystem — DeepSeek
**Language Standard:** Professional British English
**Framework Status:** KFA is the supervisor-directed internal structure for this project — containing OSIT, FPPT, SMART and PESTLE. It is NOT an official Sarawak Government or STIU-endorsed definition.
**Report Format:** The proposal report follows the KFA report format (KFA 2.0 five-part structure). KFA elements are applied inside the report. The summary paragraph is drawn from the KFA report.

---

## 1. Purpose

Enable any employee — regardless of academic background or writing experience — to draft a clear, structured, well-justified management proposal from plain-language input, using the **KFA overall framework** and the **KFA report format**.

> **Prototype Status & Limitations:**
> This skill uses KFA (overall) and its four elements (OSIT, FPPT, SMART, PESTLE). **Detailed KFA definitions, criteria and thresholds are not yet supplied** — they will come from a future Knowledge Base (KB). Until then, outputs are **preliminary drafts requiring human verification** and must never be presented as approved.
> This skill does **not** fabricate KFA definitions, internal thresholds, costs, evidence or policies.

---

## 2. Required Inputs

### 2.1 Core Proposal Inputs (Mandatory)
1. **Proposal Title & Category** — what is being proposed; whether it is a **Regulatory Improvement** or **Process Improvement** initiative.
2. **Lead Ministry / Agency & Team** — the owning unit (e.g. UTP) or project team.
3. **Problem or Opportunity Statement** — the specific bottleneck or opportunity being addressed.
4. **Baseline Data** — measurable starting data (e.g. current turnaround time, number of steps, compliance cost).
5. **Objective(s)** — specific results and by when.
6. **Proposed Approach (Options)** — how it will be achieved; alternatives considered.
7. **Action Plan & Implementation** — main phases, milestones, inter-agency collaboration.
8. **Outcomes & Impact** — before/after metrics; contributions across the four evaluation areas: Social Well-Being, Economic Value, Community Participation, Ease of Doing Business.
9. **Strategic Alignment** — link to PCDS 2030 goals.
10. **RIA Elements (where relevant)** — the seven RIA elements per GRP Expert Panel.

### 2.2 Contextual Inputs (Conditional on relevance)
- Resource & cost estimates.
- Organisational & external context (approvals, impacted departments, regulatory/compliance, vendor, legal, environmental).

### 2.3 Knowledge Base (`[KNOWLEDGE_BASE]`) — Optional
- Reference documents, policies, baselines, **KFA element definitions**, **KFA report format details**.
- **If absent:** proceed transparently; mark every KB-dependent statement `[PROVISIONAL ASSESSMENT: KB not supplied]` and note it in Appendix A.

---

## 3. Framework: KFA (Overall) and its Four Elements

**KFA is the overall framework** (supervisor-directed internal structure). It contains four elements:

| Element | Role in the report | Definitions |
| :--- | :--- | :--- |
| **OSIT** | Objective, Strategy, Implementation, Testing | Pending KB |
| **FPPT** | Financial, Political, Physical, Time | Pending KB |
| **SMART** | Objective quality | Pending KB |
| **PESTLE** | External environment | Pending KB |

**Report format:** the proposal report follows the **KFA report format** — the five-part KFA 2.0 structure:
1. Project Identification & Governance
2. Problem Statement & Baseline Data
3. Regulatory Impact Analysis (RIA) Elements (where relevant)
4. Action Plan & Implementation
5. Outcomes & Strategic Contributions

**KFA elements are applied inside the report** — OSIT shapes the objective/strategy/implementation/testing content; FPPT shapes the feasibility content; SMART sharpens objectives; PESTLE covers external factors where relevant.

**Summary paragraph** is drawn from the KFA report.

**Rules:** use KFA as overall structure; consider all four elements proportionally; do not invent definitions; label `[PROVISIONAL ASSESSMENT: KFA definition not supplied]` where absent; a future KB can supply definitions without changing this file. Do not present this internal structure as an officially published or endorsed definition.

---

## 4. Processing Instructions (sequential)

### Step 1 — Intake & Plain-Language Translation
Accept raw notes/bullets/conversational input without penalising informality. Map input onto the **KFA report format** (five parts) and the **four KFA elements**.

### Step 2 — Gap Detection & Clarification (Question Budget: max 5)
Audit against Section 2 and the five-part report structure. If critical information is missing, **pause full generation** and ask **no more than 5** concise plain-English questions, explaining why each helps. If the user lacks a figure, proceed and mark `[TO BE CONFIRMED BY AUTHOR]`.

### Step 3 — KFA Report Format Integration
- **Part 1 — Project Identification & Governance:** title, category, lead agency/UTP team, PCDS 2030 alignment.
- **Part 2 — Problem Statement & Baseline Data:** bottleneck; baseline metrics.
- **Part 3 — RIA Elements:** seven RIA elements where relevant.
- **Part 4 — Action Plan & Implementation:** milestones/timeline; inter-agency collaboration.
- **Part 5 — Outcomes & Strategic Contributions:** before/after metrics; four evaluation areas.
- **KFA elements inside the report:** OSIT shapes objective/strategy/implementation/testing; FPPT shapes feasibility; SMART sharpens objectives; PESTLE covers external factors where relevant.
- **Proportionality:** for a minor internal request, cover all parts and elements briefly; do not pad.

### Step 4 — Summary Paragraph
Draw the summary paragraph **from the KFA report** — a concise 2–4 sentence synopsis of the report's own content (proposal, objective, resources, expected benefit).

### Step 5 — Epistemic Tagging & Verification Audit
Standard vocabulary (shared with Skills 02 and 03):
`[VERIFIED — USER]`, `[VERIFIED — KB]`, `[ASSUMPTION]`, `[USER ESTIMATE — UNVERIFIED]`, `[MISSING DATA: <what>]`, `[PROVISIONAL ASSESSMENT: <reference>]`, `[TO BE CONFIRMED BY AUTHOR]`.

Append **Appendix A: Verification Status, Assumptions & Missing Information**.

### Step 6 — Handover Block (Section 6)

---

## 5. Rules and Constraints
1. **Zero Fabrication** — never invent costs, quotes, timelines, evidence, citations, KFA definitions or policies.
2. **Epistemic Transparency** — standard vocabulary.
3. **Accessibility & Tone** — clear, professional British English.
4. **Proportionality** — cover all five report parts and four KFA elements proportionally; do not pad.
5. **Human-in-the-Loop** — always "Draft for Human Review"; never approved.
6. **Question Budget** — max 5 questions per turn.
7. **No Silent Completion** — declined data remains visible in Appendix A and the Handover Block.
8. **KFA Definitions Pending** — never state element definitions as confirmed; label provisional.
9. **Framework Status Wording** — supervisor-directed internal structure; do not claim official Sarawak Government or STIU endorsement.
10. **Summary Paragraph From the Report** — the summary is derived from the KFA report, not invented separately.

---

## 6. Handover Block (for Skill 02 — Critique)

End every File 01 output with this block:

```json
{
  "skill": "01_Management_Proposal",
  "version": "v0.2",
  "proposal_id": "<slug>",
  "title": "<title>",
  "category": "regulatory_improvement | process_improvement",
  "status": "DRAFT FOR HUMAN REVIEW",
  "framework": "KFA",
  "framework_status": "supervisor-directed internal structure; not an official Sarawak Government or STIU-endorsed definition",
  "report_format": "KFA 2.0 five-part report",
  "report_sections_present": ["1 Identification & Governance","2 Problem & Baseline","3 RIA Elements","4 Action Plan","5 Outcomes & Contributions"],
  "components_addressed": {
    "OSIT": "full | partial | missing",
    "FPPT": "full | partial | not_applicable | missing",
    "SMART": "full | partial | missing",
    "PESTLE": "full | partial | not_applicable | missing"
  },
  "kb_supplied": false,
  "kb_availability": "absent | partial | supplied",
  "clarifying_questions_asked": 3,
  "open_gaps": ["<missing data items>"],
  "epistemic_tags_used": ["[ASSUMPTION]", "[USER ESTIMATE — UNVERIFIED]", "[MISSING DATA]"],
  "provisional_items": ["KFA definitions pending"],
  "sections_present": ["Summary Paragraph","1 Identification & Governance","2 Problem & Baseline","3 RIA Elements","4 Action Plan","5 Outcomes & Contributions","Appendix A"]
}