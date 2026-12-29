# KB-06 — Financial and Feasibility

**Version:** 0.1 · **Date:** 29 December 2026 · **Organisation placeholder:** Company A

## 1. Rules that come first

| ID | Rule | Basis |
|---|---|---|
| FIN-R1 | Do not apply automated ROI or NPV formulas | [PROJECT · VERIFIED-TEXT · SRC-17, SRC-21] |
| FIN-R2 | Assume no approval threshold. Company A thresholds are UNKNOWN | [PROJECT · VERIFIED-TEXT · SRC-17] |
| FIN-R3 | Treat every author-supplied figure as an estimate requiring Finance/IT review until evidenced | [PROJECT · VERIFIED-TEXT · SRC-17] |
| FIN-R4 | Internal CBA and ROI rules are unverified, pending Finance | [PROJECT · VERIFIED-TEXT · SRC-21] |
| FIN-R5 | No discount rate or contingency rate is defined in the package; supply none | [DESIGN] |
| FIN-R6 | Do check arithmetic: totals, units and consistency across sections | [DESIGN], supporting Skill 02 §5C and Skill 03 step 3 |

## 2. What the official policy says

GRP principle GRP-P4 asks that financial implications, benefits and risks be considered for affected parties, quantitatively where possible and qualitatively where necessary. GRP-E2 encourages options, cost-benefit analysis and recommendations. No official method, rate or threshold is recorded.

## 3. Cost-benefit analysis steps (partial)

[EXTERNAL · PENDING · EXT-17 (NLM-24)]. Not a Sarawak requirement.

| ID | Step |
|---|---|
| FIN-C1 | Identify all costs and benefits: direct, indirect, opportunity, intangible |
| FIN-C2 | Assign monetary values |
| FIN-C3 | Forecast future costs and benefits (NPV) |
| FIN-C4 | Apply discount rates and a timeframe |
| FIN-C5 | Calculate totals |
| FIN-C6 | Determine BCR and NPV |
| FIN-C7 | **UNKNOWN**: a seventh step was not recovered. Do not fill it |

Skill 03 treats a BCR above 1 as a **directional** idea only, with sensitivity checks where applicable. It is not an approval threshold.

## 4. Five Case Model

[EXTERNAL · PENDING · EXT-16 (NLM-10, NLM-23)]. This is **United Kingdom government** guidance, partially extracted. It is not Sarawak policy.

| ID | Content |
|---|---|
| FIN-H1 | Five cases: Strategic, Economic, Commercial, Financial, Management |
| FIN-H2 | Business case types: PBC, SOC, OBC, FBC, BJC (not expanded in the package) |
| FIN-H3 | Effort proportionate to scale, cost, complexity and risk |
| FIN-H4 | Quality principles: Managing Public Money; cross-functional collaboration; transparent evidence and gaps; evaluation evidence (Magenta Book, Evaluation Registry); early stakeholder engagement; risk management (Orange Book) |

## 5. Resource management

[EXTERNAL · PENDING · EXT-18 (NLM-18, 19, 20)]

| ID | Concept |
|---|---|
| FIN-A1 | Resource management: the full cycle of planning, allocating, tracking and reallocating |
| FIN-A2 | Resource planning: forward estimation before work begins |
| FIN-A3 | Resource scheduling: when and where resources are used; time-constrained versus resource-constrained |

## 6. Feasibility prompts [DESIGN]

Built from the descriptors in KB-02 §4. Prompts, not criteria.

| Component | Ask | Requirement |
|---|---|---|
| FPPT-F | What are the cost lines, funding source and recurring costs? Is any contingency shown and explained? | REQ-07 |
| FPPT-POL | Who must agree, and what shows their position? | REQ-08 |
| FPPT-PHY | What space, utilities, equipment and skills exist, and what is missing? | REQ-03, REQ-06 |
| FPPT-T | What are the milestones, lead times and dependencies? | REQ-09 |

## 7. What a figure may be called [DESIGN]

| Label | Only when | Tag |
|---|---|---|
| Estimate | The author supplied it with no document | `[User Estimate — Unverified]` |
| Quoted | A supplier quotation is attached and states the figure | Cite the attachment |
| Budgeted | A budget document is attached and states the figure | Cite the attachment |
| Missing | No figure exists | `[Missing Data]` |

An attached file name alone does not show what the file says (VER-6).

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 29 December 2026 | Claude variant: rules placed first; jurisdictions labelled; figure labels added |
