# KB-02 — Frameworks: OSIT, FPPT, SMART, PESTLE

**Version:** 0.1 · **Date:** 29 December 2026 · **Organisation placeholder:** Company A

## 1. What kind of thing each one is

| Framework | Kind | Component names | Descriptions | Official KFA 2.0 pillar? |
|---|---|---|---|---|
| OSIT | Internal supervisor label | VERIFIED-INSTRUCTION | PENDING | Not established |
| FPPT | Internal supervisor label | VERIFIED-INSTRUCTION | PENDING | Not established |
| SMART | External published framework | Established | PENDING (works not inspected) | Not established |
| PESTLE | External published framework | Established | PENDING (works not inspected) | Not established |

OSIT and FPPT have no single canonical academic source. Do not present them as published standards.

## 2. How they fit together

### 2.1 What the supervisor directed

KFA is the overall internal framework or template, containing four components: OSIT, FPPT, SMART and PESTLE. [SUPERVISOR · VERIFIED-INSTRUCTION · SRC-05]

The direction does not record how the four relate to one another.

### 2.2 Working relationship model — PROVISIONAL

[PROJECT · PENDING · KB v2 KB-02 §6; see UQ-08]

```
              O Objective     S Strategy       I Implementation     T Testing
SMART         refines         .                .                    refines (Skill 01 only)
FPPT          .               feasibility      feasibility          .
PESTLE        .               external scan    .                    .
```

OSIT is the spine; the other three are applied inside it.

Placement of FPPT varies slightly: KB v2 puts it mainly in Strategy and Implementation; LAY-A assesses it in the Strategy section and reuses Time and Physical in Implementation; the REQ list attaches it to Implementation rows (CON-10).

### 2.3 Which lens answers which question [DESIGN]

| Question | Lens |
|---|---|
| Does the proposal run from goal to proof? | OSIT |
| Is the goal well formed? | SMART |
| Can this actually be done? | FPPT |
| What outside us could affect it? | PESTLE |

## 3. OSIT — Objective, Strategy, Implementation, Testing

The descriptions below are **working descriptors** from three project documents. None is confirmed as the supervisor's. Use them as prompts, never as pass/fail criteria.

| ID | Component | KB v2 (SRC-21) | Skill 01 (SRC-17) | Skill 03 (SRC-19) |
|---|---|---|---|---|
| OSIT-O | Objective | What is to be achieved and why it matters | Problem or opportunity; specific results and by when | Objectives present |
| OSIT-S | Strategy | Approach and options considered | How it will be achieved; why better than doing nothing or an obvious alternative | Option and strategy rationale |
| OSIT-I | Implementation | Delivery, roles, resources, timeline | Main steps, people, estimated timeline | Implementation and governance controls |
| OSIT-T | Testing (Skill 03: "Test") | Acceptance criteria and post-implementation success checks | How management will know it succeeded | Test and evaluation checks |

**Analogous literature, not the origin of OSIT:** EXT-07, EXT-08, EXT-09.

## 4. FPPT — Financial, Political, Physical, Time

The project uses **four** components [PROJECT · VERIFIED-INSTRUCTION · SRC-27]. Canonical names are the supervisor's: Financial, Political, Physical, Time. "Physical readiness", "Physical/Technical", "Political/Organisational" and "Time-bound" are variants in project documents (CON-09).

The supervisor's exact definitions and criteria have **not** been captured (UQ-07, SRC-06). KB v2 printed detailed sub-criteria under "Definition (internal)"; they are shown here as unconfirmed descriptors (CON-08).

| ID | Component | KB v2 (SRC-21) | Skill 01 (SRC-17) | Skill 03 (SRC-19) |
|---|---|---|---|---|
| FPPT-F | Financial | CapEx/OpEx estimates, CBA, NPV/BCR, funding source, contingency | Estimated costs and budget impact | Funding and budget basis |
| FPPT-POL | Political | Stakeholder interest, influence, impact; RACI roles; statutory duties; approval authorities | Stakeholder alignment, approvals, cross-team dependencies | Stakeholder, regulatory, governance alignment |
| FPPT-PHY | Physical | Facilities, utilities, equipment, staffing and skills capacity | Equipment, workspace, IT infrastructure | Readiness and resource dependencies |
| FPPT-T | Time | Milestones, supplier lead times, gate review windows, completion dates | Overall duration and schedule constraints | Milestones and review dates |

**Omission rule (Skill 01):** where a component does not apply, say so briefly; do not force analysis.

**Analogous literature, not the origin of FPPT:** EXT-10, EXT-11, EXT-12.

## 5. SMART — Specific, Measurable, Achievable, Relevant, Time-bound

[EXTERNAL · PENDING · EXT-01, EXT-02; definitions as worded in KB v2]

| ID | Letter | Definition | Question to ask [DESIGN] |
|---|---|---|---|
| SMART-S | Specific | Clear outcome, who is involved, what is needed | Could two readers picture the same result? |
| SMART-M | Measurable | Concrete criteria or metrics for progress and completion | What is the baseline and the target? |
| SMART-A | Achievable | Realistic given resources, skills and control | What shows capacity exists? |
| SMART-R | Relevant | Aligned with organisational or department goals | Which stated need or mandate does it serve? |
| SMART-T | Time-bound | Specific timeframe or deadline | By what date? |

- KB v2 reports that Doran's 1981 original used "Assignable" and "Realistic". The paper was not attached (PENDING).
- Skill 01 applies SMART to the Objective and Testing sections.
- Never invent internal KPI benchmarks.

## 6. PESTLE — Political, Economic, Sociological/Social, Technological, Legal, Environmental

[EXTERNAL · PENDING · EXT-03 to EXT-06; definitions as worded in KB v2]

| ID | Dimension | Definition |
|---|---|---|
| PESTLE-P | Political | Government policy, stability, direction of regulation |
| PESTLE-EC | Economic | Prices, inflation, funding, market conditions |
| PESTLE-S | Sociological / Social | Demographics, user behaviour, workforce |
| PESTLE-TE | Technological | New technology, compatibility, digital change |
| PESTLE-L | Legal | Statutes, compliance, procurement rules |
| PESTLE-EN | Environmental | Sustainability, disposal, climate and ESG factors |

**When to apply (Skill 01):** where the proposal involves external vendors, regulatory compliance, public-facing impact or major technological change. Do not pad routine internal requests with macro commentary.

**How to apply (Skill 03):** in proportion, with risk ranking and monitoring triggers, not a dump of all six.

REQ-05 is conditional: N/A is acceptable with a stated reason.

## 7. Rules for evaluating against these frameworks

1. Assess only documented components.
2. Mark OSIT and FPPT judgements `[PROVISIONAL ASSESSMENT]` and name the missing reference (SRC-06, UQ-07, UQ-08).
3. Set no numeric cut-offs, weights or scores.
4. Do not turn a working descriptor into a requirement.
5. Do not merge a framework component with a GRP principle or RIA element.

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 29 December 2026 | Claude variant: three descriptor sets shown side by side; relationship model marked PROVISIONAL; component IDs added |
