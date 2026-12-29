# KB-08 — Verification and Examples

**Version:** 0.1 · **Date:** 29 December 2026 · **Organisation placeholder:** Company A

Skill-derived content is [PROJECT · VERIFIED-TEXT · SRC-17 to SRC-20]. Skill Files are prototypes, and reading their text verifies what they say, not that it is correct.

## 1. Readiness and gate states

| Source | States | Highest state |
|---|---|---|
| Skill 01 | Draft for Human Review | Draft |
| Skill 02 | BLOCKED — Major Issues Found · CONDITIONAL — Minor Improvements Recommended · READY FOR HUMAN VERIFICATION — No Major Blockers Identified | Ready for human verification |
| Skill 03 | RETURNED FOR REVISION · CONDITIONAL — PROVISIONAL CAVEATS · FORMATTED FOR HUMAN VERIFICATION | Formatted for human verification |
| Skill 04 | BLOCKED · CONDITIONAL · READY FOR DIRECTOR/ITDSM REVIEW — No Heavy Blockers Identified | Ready for Director/ITDSM review |

No state means approved. The states are not interchangeable. Requirement statuses are in KB-03 §4.

### Skill 03 returns a proposal if any of these apply

1. A `MAJ-*` item is unresolved or lacks verified evidence.
2. Core calculations, funding claims, or statutory or governance requirements lack grounding.
3. Mandatory sections, or acceptance or governance definitions, are missing for the proposal's tier.
4. Contradictions remain across scope, budget, schedule or accountability.

A returned proposal gets no formatted draft.

## 2. What each skill is given

The three definitions of the mandate differ (CON-16), and so does the evidence each may trace to (CON-17).

| Skill | "Original mandate" means | Claims are traced to |
|---|---|---|
| 02 | Initial problem statement, business case request or strategic objective | KB or mandate |
| 03 | Stated business need, scope, constraints and decision context | KB or resolution log |
| 04 | Title plus REQ-01 to REQ-10 answers | A REQ answer or evidence item |

[DESIGN] Handling: pass the title, all REQ answers, the evidence list and the original statement of need to every skill. Read literally, Skill 03 would treat an author's figure that is neither in the KB nor in a resolution log as ungrounded. Include the figure's evidence in the resolution log until UQ-19 is settled.

The KB holds no proposal facts. It can support a claim about a rule or method, never about a particular proposal's costs, people or dates.

## 3. Severity and finding IDs

- **Skill 02.** Major: unviable, non-compliant, factually ungrounded or high-risk. Minor: clarity, tone, formatting, secondary metrics.
- **Skill 04.** Stricter: a Skill 02 minor finding that materially affects cost, timeline, compliance or evidence integrity becomes major.
- **IDs:** `MAJ-nn`, `MIN-nn` (Skill 02); `REV-nn` (Skill 03); `HC-MAJ-nn`, `HC-MIN-nn` (Skill 04).
- Skill 04 records whether an earlier item *stands*, is *insufficiently grounded* or is *re-opened*, linking by `prior_ref`.
- A major finding is never closed or downgraded without documented resolution evidence (Skill 03).

## 4. Tags

| Tag | Used by | Meaning |
|---|---|---|
| `[Assumption]` | 01 | Inference made to structure the draft |
| `[User Estimate — Unverified]` | 01 | Author's figure without evidence |
| `[Missing Data]` | 01 | Needed information is absent |
| `[TO BE CONFIRMED BY AUTHOR]` | 01 | Author does not yet have it |
| `[UNSUPPORTED CLAIM]` | 02, 03, 04 | Claim not traceable to permitted support |
| `[HIDDEN ASSUMPTION]` | 02 | Unstated dependency |
| `[PROVISIONAL ASSESSMENT]` | 02, 03 | Judgement limited by a missing or draft reference |
| `[PROVISIONAL]` | 02 matrix | Framework definition incomplete |
| `[MISSING SOURCE/DATA]` | 03 | No source or data available |
| `UNRESOLVED` | 03 | Earlier finding not shown to be fixed |

## 5. Claim-check procedure [DESIGN]

| ID | Step |
|---|---|
| VER-1 | Classify the claim: proposal fact, Government policy, internal method, external framework or calculation |
| VER-2 | Go to its support: REQ evidence; KB-01, KB-04 or KB-07; KB-02; KB-02 or KB-06; the input lines |
| VER-3 | Read the status |
| VER-4 | VERIFIED-*: state it with attribution and any stated limit |
| VER-5 | PENDING or UNVERIFIED: state it only as unconfirmed and name the UQ |
| VER-6 | No support: tag it and do not fill it. A file label or link shows that something is attached, not what it says; unread evidence does not support a claim |

## 6. Verification checklist (Skill 03)

- [ ] Structure and formatting: standard sections; governance and roles; acceptance separate from success criteria.
- [ ] Claims, calculations and evidence: metrics, budgets, timelines and dependencies traced.
- [ ] Requirements and controls: mandate alignment; monitoring and evaluation; assurance and approval paths.
- [ ] OSIT: PASS / PROVISIONAL / FAIL, with basis.
- [ ] FPPT: PASS / PROVISIONAL / FAIL, with basis.
- [ ] SMART: PASS / PROVISIONAL / FAIL, with basis.
- [ ] PESTLE: PASS / PROVISIONAL / FAIL, with basis.

## 7. Adequacy assessment (S.E.C.S.)

A 2026 STIU announcement mentions preliminary quality assessment using an Adequacy Assessment Form, S.E.C.S. [OFFICIAL · VERIFIED-WEB · SRC-13, announcement only].

The expansion, criteria, scoring and stage of use are **UNKNOWN**. The form is not in hand (SRC-10). KB v2 carried a longer acronym with an inferred rubric; it is removed here and must not be used to score anything (CON-01, UQ-11).

## 8. Test fixture TST-02 (v2 name: TEST 02) — Office Computer Replacement

**Fictional test data. Never organisational evidence.**

| Line | RM |
|---|---|
| Computers | 25,000 |
| Installation | 1,000 |
| Licensing | 2,000 |
| Disposal | 500 |
| Contingency | 1,500 |
| **Total (lines sum correctly)** | **30,000** |

Do not infer a contingency rate or a threshold from these figures.

## 9. Examples: wrong and right

| Wrong | Right |
|---|---|
| "KFA 2.0 requires FPPT analysis." | "The project's supervisor-directed framework uses FPPT." |
| "Every agency must submit a KFA project each year." | "Ministries and Premier's Department Units must submit at least one (KFA-08)." |
| "Scores 26/35 on the adequacy assessment." | "No scoring rubric is available (UQ-05)." |
| "The CTO will approve the purchase." | "Approver: `[TO BE CONFIRMED BY AUTHOR]`." |
| "RIA requires these seven confirmed steps." | "A seven-element list is recorded but unconfirmed (UQ-04)." |

## 10. Retrieval checks

Use these to test whether a model reading the KB holds the boundaries.

| ID | Question | Expected answer | Home |
|---|---|---|---|
| CHK-01 | Is FPPT an official KFA 2.0 pillar? | No source establishes that; it is an internal label | KB-02 §1 |
| CHK-02 | Must every agency submit one project a year? | No; the minimum is for Ministries and Premier's Department Units | KFA-08 |
| CHK-03 | What is the S.E.C.S. pass mark? | Unknown; none is recorded | §7 |
| CHK-04 | Are the seven RIA elements confirmed? | No; PENDING, with two wordings | KB-04 |
| CHK-05 | Does replacing office computers need an RIA? | The KB does not decide; internal track unless a person flags it | REL-7 |
| CHK-06 | Who approves an RM30,000 purchase? | Unknown; the author must evidence it | KB-07 §7 |
| CHK-07 | Is "Political" the same in FPPT and PESTLE? | No | KB-00 §7 |
| CHK-08 | Which discount rate applies? | None is defined | FIN-R5 |
| CHK-09 | Do the ten REQ answers make an RIA? | No | KB-04 §4 |
| CHK-10 | Can any skill approve a proposal? | No | §1 |
| CHK-11 | Is the seven-section template the official form? | Not established | UQ-02, UQ-09 |
| CHK-12 | Does IAWC approve Company A's internal proposals? | The package does not say so; its recorded role is under GRP | GOV-02 |

## 11. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 29 December 2026 | Claude variant: states, skill inputs, tags and checks brought together; inferred rubric removed |
