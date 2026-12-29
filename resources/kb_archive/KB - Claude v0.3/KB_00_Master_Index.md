# KB-00 — Master Index and Relationship Map

**Version:** 0.1 (Claude variant) · **Date:** 29 December 2026 · **Status:** Working draft for human review · **Organisation placeholder:** Company A

Read this file first. It holds the whole picture. KB-01 to KB-10 hold the detail.

## 0. Standing rules

1. **"KFA" has two meanings.** Official KFA 2.0 is a Sarawak Government initiative. The internal "KFA framework" is a supervisor-directed template. Always say which one is meant.
2. OSIT and FPPT are internal labels. SMART and PESTLE are published external frameworks. No source here establishes any of the four as an official KFA 2.0 pillar.
3. Never invent forms, thresholds, definitions, costs, approvals or policy. Report a gap as a gap.
4. A status travels with its claim. A PENDING claim must not be restated as fact.
5. Do not reconcile conflicts silently. See the variance register, KB-10 Part C.
6. The KB supplies knowledge. Skill Files 01–04 govern behaviour and are unchanged. No output is ever "approved".

## 1. File map

Each fact has one home. Other files point to it by ID.

| File | Holds | IDs defined there |
|---|---|---|
| KB-00 | Relationship map, lifecycle, themes, audit baseline, glossary | REL, LC, THM |
| KB-01 | Official KFA 2.0, ecosystem labels, report layouts | KFA, ECO, LAY |
| KB-02 | OSIT, FPPT, SMART, PESTLE | OSIT, FPPT, SMART, PESTLE |
| KB-03 | The ten proposal requirements | REQ |
| KB-04 | Regulatory Impact Analysis | RIA |
| KB-05 | Strategic alignment and outcomes | ALN, OUT |
| KB-06 | Financial and feasibility | FIN |
| KB-07 | GRP policy, governance, submission, approvals | GRP, GOV, SUB |
| KB-08 | Gate states, tags, verification, examples | VER, TST, CHK |
| KB-09 | Source register | SRC, EXT, NLM |
| KB-10 | Unresolved questions and variances | UQ, CON |

## 2. How to read a tag

`[STREAM · STATUS · SOURCE locator]`

**Streams:** OFFICIAL (Sarawak Government / STIU), SUPERVISOR (internal direction), EXTERNAL (published literature or guidance), PROJECT (this project's own instruments, drafts and decisions).

| Status | Meaning | May it be stated as fact? |
|---|---|---|
| VERIFIED-TEXT | Source text was supplied and reviewed | Yes, attributed to the source |
| VERIFIED-WEB | An official public page was inspected | Yes, noting when it was inspected |
| VERIFIED-INSTRUCTION | Direct instruction or decision from the user or supervisor | Yes, as internal direction only |
| PENDING | Recorded but not checked | No. Say it is unconfirmed |
| UNVERIFIED | Working material not matched to an authority | No |
| UNKNOWN | Insufficient evidence | No. Say it is unknown |
| SUPERSEDED | Authoritatively replaced | No |

**[DESIGN]** marks a link or handling rule added by this KB's author to aid navigation. It is not a source claim and is never a pass/fail basis.

**Limit of this build.** It read KB v2, the Framework Separation note and Skill Files 01–04. It did not read the circular, the GRP Policy, the ecosystem diagram or any external work. VERIFIED-TEXT and VERIFIED-WEB statuses are inherited from v2 and were not re-checked.

## 3. Relationship map

```
OFFICIAL STREAM                               INTERNAL STREAM
(Government of Sarawak)                       (this project)

PCDS 2030      development strategy           "KFA" framework / template
   ^ supports                                    |
KFA 2.0        initiative and platform           |- OSIT    internal label  (structure)*
   ^ uses                                        |- FPPT    internal label  (feasibility)*
GRP Sarawak    policy, method and tool           |- SMART   external        (objective quality)*
   |- RIA      seven elements [PENDING]          |- PESTLE  external        (outside factors)*
   |- BPI      not detailed in package
                                              REQ-01 to REQ-10
Subjects: legislation, policy,                Skill 01 -> 02 -> 03 -> (04)
          procedure, process                         |
      ^                                              |
      +------- only when a PERSON flags a proposal --+
               as a KFA 2.0 candidate

* the roles in brackets are PROVISIONAL (KB-02 §2)
```

| ID | Link | Tag |
|---|---|---|
| REL-1 | KFA 2.0 was introduced using GRP Sarawak to support more efficient, effective service delivery and the realisation of PCDS 2030 | [OFFICIAL · VERIFIED-TEXT · SRC-01 background] |
| REL-2 | GRP Sarawak was introduced as a method under KFA for developing new policies, ordinances and regulations, or reviewing existing regulations | [OFFICIAL · VERIFIED-TEXT · SRC-01 background] |
| REL-3 | KFA initiatives introduced in 2010 continue as the platform for GRP initiatives | [OFFICIAL · VERIFIED-TEXT · SRC-02] |
| REL-4 | From 2023, the Sarawak Civil Service focus is regulatory and/or internal process improvement, applying GRP as a tool to facilitate KFA through RIA and BPI | [OFFICIAL · VERIFIED-TEXT · SRC-02] |
| REL-5 | The internal KFA framework contains OSIT, FPPT, SMART and PESTLE | [SUPERVISOR · VERIFIED-INSTRUCTION · SRC-05] |
| REL-6 | Each of the four has a particular role inside a proposal | [PROJECT · PENDING · SRC-21, KB v2 KB-02 §6] |
| REL-7 | An internal proposal joins the GRP/RIA track only when a person flags it | [PROJECT · VERIFIED-INSTRUCTION · SRC-27] |
| REL-8 | The circular and GRP Policy do not establish the four internal components as official pillars | [PROJECT · VERIFIED-TEXT · SRC-01, SRC-02 as reviewed in v2] |

REL-2 and REL-3 look from opposite ends (GRP as a method under KFA; KFA as a platform for GRP). [DESIGN] Read them as: KFA is the initiative, GRP is the method.

**Not linked by any source:** no source maps an OSIT, FPPT, SMART or PESTLE element to a GRP principle or a RIA element.

## 4. Proposal lifecycle

| Stage | Actor | Work | Main KB | Output or state |
|---|---|---|---|---|
| LC-0 Need | Employee | Raw notes or description | — | — |
| LC-1 Intake | Employee with Skill 01, steps 1–2 | REQ-01 to REQ-10 and evidence; 3–5 clarifying questions for gaps | KB-03 | Requirement statuses (KB-03 §4) |
| LC-2 Draft | Skill 01, steps 3–4 | OSIT-structured draft with tags and Appendix A | KB-02, KB-06, KB-01 §8 | Draft for Human Review |
| LC-3 Critique | Skill 02 | MAJ and MIN findings | All | Readiness status |
| LC-4 Revision | Author | Address findings; keep a resolution log | — | New draft version |
| LC-5 Gate | Skill 03 | Reconcile, verify, format | KB-08 | Gate status |
| LC-6 Heavy pass (optional) | Director or ITDSM invokes Skill 04 | Challenge earlier findings | As needed | Heavy readiness status |
| LC-7 Verification and decision | People | Outside every skill | — | Human decision |
| LC-8 Delivery and review | Owners | Check results against REQ-10 | KB-03 | No skill covers this |

Gate states are defined in KB-08 §1. Skill 04 labels itself simulated, a prototype for training and demonstration only.

**If a person flags the proposal as a KFA 2.0 candidate** (at any stage), add the track in KB-04 §5 and the routes in KB-07 §6. The KB never decides eligibility.

The skills are workflow stages, not necessarily separate models. The stated plan is one main model (Gemini), with other models possibly helping to develop the Skill Set. [PROJECT · VERIFIED-INSTRUCTION · SRC-22]

## 5. Audit Baseline

Skill 01 §3 refers to a "Section 5 Audit Baseline". No v2 file has one. [DESIGN] This section is the landing point; it is not a recovered original.

| Component | Skill 01 label | Position in this KB | Operating rule |
|---|---|---|---|
| OSIT | Provisional | Component names: VERIFIED-INSTRUCTION. Descriptions and role: PENDING | Use as structure; label provisional |
| FPPT | Provisional | Component names: VERIFIED-INSTRUCTION. Criteria: PENDING | Apply selectively; no pass criteria |
| SMART | Partially Verified (CFI) | External framework; cited works not inspected | Refine goals; invent no KPI benchmarks |
| PESTLE | Partially Verified (OnStrategy) | External framework; cited works not inspected | Apply only where relevant |
| CBA and internal thresholds | Unverified / Incomplete | UNKNOWN | No ROI formulas; flag all figures |
| Gold-standard proposal corpus | Unverified / Incomplete | UNKNOWN (not ingested) | Neutral professional British English |

## 6. Theme crosswalk [DESIGN]

Use this to hold GRP, RIA, requirements and frameworks together. Links mean **shared subject matter only**. Satisfying one does not satisfy another.

| ID | Theme | GRP | RIA [PENDING] | Requirement | Internal lens | Where skills test it |
|---|---|---|---|---|---|---|
| THM-01 | Problem and need | GRP-P1, GRP-E1 | RIA-1 | REQ-01 | OSIT-O, SMART-R | S02 stage 1, §5A; S04 step 1 |
| THM-02 | Objective and target | — | RIA-2 | REQ-02 | OSIT-O, SMART all | S01 step 3; S02 §5E; S03 §5B |
| THM-03 | Options and choice | GRP-P1, GRP-E2 | RIA-3, RIA-6 | REQ-04 | OSIT-S | S02 §5D; S03 §5B |
| THM-04 | Cost, benefit, funding | GRP-P4, GRP-E2 | RIA-4 | REQ-07 | FPPT-F, PESTLE-EC | S01 step 3; S03 step 3 |
| THM-05 | Risk | GRP-P4, GRP-P5 | RIA-4 | REQ-04, REQ-09 | OSIT-I | S02 §5D; S04 step 5 |
| THM-06 | Law and outside factors | GRP-P2 | — | REQ-05 | PESTLE | S01 step 3; S03 §5B |
| THM-07 | People, consultation, approval | GRP-P2, GRP-P3, GRP-E3 | RIA-5 | REQ-08 | FPPT-POL | S03 §5A |
| THM-08 | Resources and capacity | — | — | REQ-03, REQ-06 | FPPT-PHY | S02 §5D |
| THM-09 | Delivery and time | GRP-E4 | RIA-7 | REQ-09 | OSIT-I, FPPT-T, SMART-T | S02 §5C; S04 steps 4–5 |
| THM-10 | Success, monitoring, review | GRP-E4 | RIA-7 | REQ-10 | OSIT-T, SMART-M | S03 §5A |
| THM-11 | Proportionality (all themes) | GRP-P5 | All | All | All | S01 rule 4; S03 step 4 |

## 7. Look-alike terms

| Term | Do not confuse |
|---|---|
| KFA | Official KFA 2.0 ≠ internal KFA framework |
| Political | FPPT: stakeholders and approvals. PESTLE: government policy and stability |
| Time | FPPT: schedule feasibility. SMART Time-bound: the objective's deadline |
| Testing / verification | OSIT Testing: did the delivered work succeed. Skill 03 verification: is the document grounded |
| Financial / Economic | FPPT: this proposal's cost and funding. PESTLE: prices, inflation, market |
| Physical / Environmental | FPPT: facilities and capacity. PESTLE: sustainability, disposal, climate |
| Verified | Source status (VERIFIED-*) ≠ requirement status "Verified" (set by a person, KB-03 §4) |
| RIA / RIS | Analysis versus statement or template |
| SME | In this KB: GRP Subject Matter Expert |
| S.E.C.S. / S.E.C.O.N.D.S. | S.E.C.S. appears in an STIU announcement. The longer v2 label is unsupported (CON-01) |
| KB-10 | A file in this set. v2 also used it for a notebook source, now NLM-10 |

## 8. Glossary

**Expanded in the package:** BPI Business Process Improvement · CBA Cost-Benefit Analysis · CTO Chief Transformation Officer · GRP Good Regulatory Practice · HoD Head of Department · IAWC Inter-Agencies Working Committee · KFA Key Focus Activities · MPC Malaysia Productivity Corporation · PCDS Post COVID-19 Development Strategy · RC Regulatory Coordinator · REQ proposal requirement · RIA Regulatory Impact Analysis · RIS Regulatory Impact Statement · SAGC State Attorney-General's Chambers · SCS Sarawak Civil Service · SME Subject Matter Expert · STIU Sarawak Transformation and Innovation Unit · TO Transformation Officer · TWC Technical Working Committee · TWG Technical Working Group.

**Not expanded anywhere in the package** (do not supply an expansion as if sourced): BCR, BJC, CFI, CIPD, ESG, FBC, IMD, ITDSM, MCA, MFA, NPV, OBC, PBC, RACI, SCM, SCS-II, SCSIQ, S.E.C.S., SOC, TELOS, UCOP, UTP.

## 9. Rules for future authors

1. Keep official material and supervisor instruction separate.
2. Record title, issuer, date or version, and location in KB-09.
3. Paraphrase only what the source supports.
4. Do not assume a circular, proposal form, report template, RIS template and assessment form are one document.
5. Add new facts to their home file; link to them elsewhere.
6. Record changes in the file's version history.

## 10. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 29 December 2026 | Claude variant built from KB v2, the Framework Separation note and Skill Files 01–04 |
