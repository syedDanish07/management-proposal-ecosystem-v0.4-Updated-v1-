# Design Rationale — Claude Variant of the Knowledge Base

**Version:** 0.1 · **Date:** 29 December 2026

## 1. Aim

Same objectives, KFA boundary, supervisor instructions and limits as v2, arranged for a model or reader that loads the whole set and must keep relationships straight while following detailed rules.

## 2. Design choices

| Choice | Why | Cost |
|---|---|---|
| The whole picture in KB-00: relationship map, lifecycle, theme crosswalk | A reader can hold KFA, GRP, the four frameworks and the lifecycle before any detail | KB-00 is the longest file |
| One home per fact, referenced by ID | Repeated facts drift apart; v2's two RIA wordings are an example | Following IDs needs the other files loaded |
| Two-part provenance: who says it, and how well checked | "Official" and "checked" are different questions | Longer tags |
| `[DESIGN]` on every link or rule I added | Stops a navigation aid being read as policy | Some visual noise |
| Look-alike terms table | KFA, Political, Time, Verified and KB-10 each carry two meanings | — |
| Competing versions shown side by side | No silent reconciliation | The reader sees unresolved material |
| Variance register | Conflicts stay visible until someone decides them | Needs upkeep |

## 3. Main changes from v2

- The inferred adequacy-assessment rubric is removed (CON-01).
- The RIA list, operational submission route and PCDS 2030 structure are PENDING (CON-02, CON-05, CON-07).
- OSIT and FPPT sub-criteria are working descriptors, not definitions (CON-08). This changes how Skills 02 and 03 should judge them.
- Missing citations are registered and notebook IDs renamed (CON-04, CON-12).
- Differences between the Skill Files are written down, including three evidence standards (CON-15 to CON-17).
- A gap list shows why the ten REQ answers do not make an RIA (KB-04 §4).

## 4. Limits

- **No deeper extraction from originals.** I did not have the circular, GRP Policy, diagram or any external work. Official statements here are v2's account, reorganised.
- **No web research.** Current status of every source is unchecked.
- **The crosswalks are my judgement** about shared subject matter. A supervisor may draw them differently.
- **Whole-set loading is assumed.** If the application retrieves one file at a time, send KB-00 with every retrieval, or cross-references will not resolve.
- **Not tested on Gemini or any model.**
- **Skill Files are unchanged**, so their internal differences remain until someone revises them.

## 5. Comparing this with another variant

Give each variant the same questions and score: boundary errors (official versus internal), PENDING claims stated as fact, unsupported statements, correct source tracing, and total size.

KB-08 §10 has twelve starter questions. I wrote them alongside this KB, so they favour it. Use questions written by someone else for a fair comparison.

## 6. Most useful next inputs

1. The circular and GRP Policy transcriptions, for section-level extraction.
2. The supervisor's FPPT material (SRC-06).
3. A supervisor answer on UQ-13 and UQ-15.
4. A decision on UQ-19 before Skill 03 is relied on.
