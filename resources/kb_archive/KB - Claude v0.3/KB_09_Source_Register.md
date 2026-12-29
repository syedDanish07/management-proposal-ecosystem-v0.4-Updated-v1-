# KB-09 — Source Register

**Version:** 0.1 · **Date:** 29 December 2026 · **Organisation placeholder:** Company A

## 1. Status definitions

| Register status | Short tag used elsewhere | Meaning |
|---|---|---|
| VERIFIED — TEXT INSPECTED | VERIFIED-TEXT | Source text supplied and reviewed. Authenticity and latest version may still need confirmation |
| VERIFIED — OFFICIAL WEB SOURCE | VERIFIED-WEB | An official public source was inspected |
| VERIFIED — USER INSTRUCTION | VERIFIED-INSTRUCTION | Direct instruction or decision. Shows what was directed, not that it is official policy |
| PENDING | PENDING | Source or claim needs further inspection |
| UNVERIFIED WORKING REFERENCE | UNVERIFIED | Working material not matched to an authoritative source |
| UNKNOWN | UNKNOWN | Insufficient evidence |
| SUPERSEDED | SUPERSEDED | Authoritative evidence confirms replacement |

**"Read now"** says whether this build saw the source itself. "No" means the status, if verified, is inherited from v2.

SRC-01 to SRC-13 keep their v2 numbers.

## 2. Official and STIU sources

| ID | Source | Issuer | Date or version | Status | Read now | Notes |
|---|---|---|---|---|---|---|
| SRC-01 | Surat Pekeliling Transformasi dan Inovasi Perkhidmatan Awam Sarawak Bil. 3 Tahun 2023 (KFA 2.0) | Setiausaha Kerajaan Sarawak / Jabatan Premier Sarawak (STIU) | 25 July 2023; JPS/STIU/600-4/2/1.01 JLD.1 (34) | VERIFIED — TEXT INSPECTED | No | User-supplied transcription. Cancels the 2010 circular. Confirm current status before reliance |
| SRC-02 | Policy for Good Regulatory Practice Sarawak, Third Edition | STIU, Department of the Premier of Sarawak | December 2023 | VERIFIED — TEXT INSPECTED | No | User-supplied transcription |
| SRC-03 | KFA 2.0 New Ecosystem Framework diagram | STIU / Sarawak Government, as identified by user | Not visible | VERIFIED — TEXT INSPECTED | No | Converted text; layout lost |
| SRC-07 | STIU "Rujukan Terkini KFA" reference folder | STIU webpage link | Contents not inspected | PENDING | No | May need login; do not assume restriction without testing |
| SRC-08 | Current KFA 2.0 proposal form (*Borang Cadangan Projek KFA 2.0*) | STIU / agency channel | Not confirmed | PENDING | No | Not the same as SRC-04 |
| SRC-09 | RIS template and detailed RIA guidance | STIU / GRP Sarawak | Not confirmed | PENDING | No | Separate from proposal form and report |
| SRC-10 | S.E.C.S. Adequacy Assessment Form and guidance | STIU / GRP Sarawak | Mentioned 2026; version unavailable | PENDING | No | Fields and meanings need inspection |
| SRC-11 | Official KFA 2.0 / PCDS 2030 alignment attachment | STIU website | To confirm | PENDING — content review required | No | Extract text and layout before adding claims |
| SRC-12 | Official STIU KFA webpage | STIU | Page showed last update 16 June 2026 at earlier review | VERIFIED — OFFICIAL WEB SOURCE | No | Links labelled "SCSIQ KFA" and "Rujukan Terkini KFA" |
| SRC-13 | 2026 STIU KFA refinement workshop announcements | STIU | 2026 | VERIFIED — OFFICIAL WEB SOURCE (announcement only) | No | Mentions S.E.C.S.; does not show the circular or form was replaced |
| SRC-26 | "7 element of RIA" page, `grp.mpc.gov.my/7-element-of-ria` | MPC | Unknown | PENDING | No | v2 records the body as not fetched |

## 3. Project, supervisor and unresolved sources

| ID | Source | Origin | Date or version | Status | Read now | Notes |
|---|---|---|---|---|---|---|
| SRC-04 | KFA 2.0 seven-section English report template | Supplied in earlier conversation | Not confirmed | UNVERIFIED WORKING REFERENCE | No | Not shown to be an official form |
| SRC-05 | Supervisor's internal KFA framework instructions | Relayed by user | Not recorded | VERIFIED — USER INSTRUCTION | Via SRC-21, SRC-22 | Four components; not established as official KFA 2.0 structure |
| SRC-06 | FPPT original workshop or explanatory material | Expected from supervisor or user | Not available | PENDING | No | Needed for exact definitions and criteria |
| SRC-14 | "KFA 2.0 Proposal and Reporting Package" | Cited by v2 KB-04 | Unknown | PENDING | No | Had no v2 register entry (UQ-12) |
| SRC-16 | "No public STIU pack" note | Cited by v2 KB-04 | Unknown | PENDING | No | Had no v2 register entry (UQ-12) |
| SRC-17 | Skill 01, Management Proposal v0.1 | Project | v0.1; pending Head of IT sign-off | VERIFIED — TEXT INSPECTED | Yes | Prototype |
| SRC-18 | Skill 02, Critique v0.1 | Project | v0.1 | VERIFIED — TEXT INSPECTED | Yes | Prototype |
| SRC-19 | Skill 03, Formatting and Verification v0.1 | Project | v0.1 | VERIFIED — TEXT INSPECTED | Yes | Prototype |
| SRC-20 | Skill 04, Heavy Critique v0.1 | Project | v0.1 | VERIFIED — TEXT INSPECTED | Yes | Labels itself simulated |
| SRC-21 | Knowledge Base v2, KB-00 to KB-10 | Project | 25 and 28 December 2026 | VERIFIED — TEXT INSPECTED | Yes | Working drafts. Reading them does not verify their claims |
| SRC-22 | Framework Separation and KFA Reference Note | Project | Not recorded | VERIFIED — TEXT INSPECTED | Yes | Structured project record |
| SRC-23 | Management Proposal Input Checklist v0.2 (v2 "Source 9") | Gemini/NotebookLM extraction | v0.2 | PENDING | No | Basis of the REQ list |
| SRC-24 | Proposal Input Template v0.1 (v2 "Source 7") | Project | v0.1 | PENDING | No | |
| SRC-25 | DeepSeek KB-00 / KB-01 boundary rules | Cited by v2 KB-03 | Unknown | PENDING | No | |
| SRC-27 | User decisions on this variant | User | 29 December 2026 | VERIFIED — USER INSTRUCTION | Yes | See §5 |

SRC-15 is not used; no citation of it was found in the package.

## 4. External literature and guidance

All are **PENDING**: cited by project documents, not inspected in this build. None is Sarawak policy.

| ID | Source | v2 notebook ID | Supports | Cited by | Note |
|---|---|---|---|---|---|
| EXT-01 | Doran, G. T. (1981). *There's a S.M.A.R.T. way to write management's goals and objectives.* Management Review 70(11), 35–36 | — | SMART | v2 KB-02 | Not attached |
| EXT-02 | Meyer, P. J. (2003). *Attitude is everything.* Meyer Resource Group | — | SMART | v2 KB-02 | |
| EXT-03 | Aguilar, F. J. (1967). *Scanning the business environment.* Macmillan | — | PESTLE | v2 KB-02 | |
| EXT-04 | Johnson et al. (2017). *Exploring strategy*, 11th ed. Pearson | — | PESTLE | v2 KB-02 | |
| EXT-05 | Perera, R. (2017). *The PESTLE analysis.* Nerdynaut | — | PESTLE | v2 KB-02 | |
| EXT-06 | CIPD PESTLE analysis factsheet | NLM-21, NLM-22 | PESTLE | v2 KB-02, Skill 03 | Earlier extraction returned no body text |
| EXT-07 | Kaplan & Norton (2008). *The execution premium.* Harvard Business Press | — | OSIT analogue | v2 KB-02 | Not OSIT's origin |
| EXT-08 | PMI (2021). *PMBOK Guide*, 7th ed. | — | OSIT analogue | v2 KB-02 | Not OSIT's origin |
| EXT-09 | Deming, W. E. (1986). *Out of the crisis.* MIT Press | — | OSIT analogue | v2 KB-02 | Not OSIT's origin |
| EXT-10 | Hall, J. A. (2015). *Accounting information systems*, 9th ed. Cengage | — | FPPT analogue (TELOS) | v2 KB-02 | Not FPPT's origin |
| EXT-11 | Weiner, B. J. (2009). *A theory of organizational readiness for change.* Implementation Science 4(1), 67 | — | FPPT analogue | v2 KB-02 | Not FPPT's origin |
| EXT-12 | World Bank (2014). *Public-private partnerships: Reference guide 2.0* | — | FPPT analogue | v2 KB-02 | Not FPPT's origin |
| EXT-13 | CFI web resource | — | SMART | Skill 01 | |
| EXT-14 | OnStrategy web resource | — | PESTLE | Skill 01 | |
| EXT-15 | UCOP / University of Illinois goal criteria | — | SMART | Skill 03 | |
| EXT-16 | HM Treasury business case guidance (UK) | NLM-10, NLM-23 | Five Case Model | v2 KB-06, Skill 03 | Partial extraction |
| EXT-17 | IMD cost-benefit analysis material | NLM-24 | CBA | v2 KB-06, Skill 03 | Partial; step 7 missing |
| EXT-18 | Atlassian resource management pages | NLM-18, NLM-19, NLM-20 | Resource concepts | v2 KB-06 | |
| EXT-19 | `WritingSMARTGoals.pdf` | NLM-11 | SMART | v2 KB-02 | v2 says fully extracted |
| EXT-20 | `setting-smart-goals.pdf` | NLM-13 | SMART | v2 KB-02 | |
| EXT-21 | SFSU goal-setting page | NLM-14 | SMART | v2 KB-02 | |
| EXT-22 | Bahrami, Heidari & Cranney (2022). SMART goal intervention study, TechScience IJMHP | NLM-25 | SMART | v2 KB-02 | |
| EXT-23 | `blank-pestle-template-2025.pdf` | NLM-12 | PESTLE | v2 KB-02 | Earlier extraction returned no body text |

NLM numbers keep the original notebook numbers. v2 wrote them as "KB-nn", which collided with KB file names (CON-12).

## 5. User decisions recorded under SRC-27

1. Twelve files: the eleven v2 KB filenames and `Design_Rationale.md`.
2. Remove the inferred adequacy-assessment rubric.
3. Mark the RIA element list, the operational submission route and the PCDS 2030 structure PENDING.
4. Work from the package only, with no web research.
5. The GRP/RIA track applies only when a person flags a KFA 2.0 candidate.
6. Label the framework relationship model PROVISIONAL.
7. Use four-component FPPT; record both named confirmers as written.

These are decisions about how to build this KB. They are not supervisor confirmation of any open question.

## 6. Handling rules

1. Keep original titles and dates.
2. Record the issuing authority, not only the hosting website.
3. An announcement shows that it was made, not that a policy or form changed.
4. A listed-active status holds only for when it was checked.
5. Transcriptions can lose tables, diagrams, footnotes, layout and labels.
6. Do not call a document "latest" without checking version and supersession.
7. Keep supervisor instructions separate from official sources.
8. Mark replaced sources SUPERSEDED; do not delete them.

## 7. Review log

| Date | Action | Result |
|---|---|---|
| 25 December 2026 | Reviewed circular transcription (v2) | Purpose, scope, subjects, applicability recorded |
| 25 December 2026 | Reviewed GRP Policy transcription (v2) | Purpose, scope, principles, governance, review recorded |
| 25 December 2026 | Reviewed ecosystem diagram transcription (v2) | Tool and output labels recorded |
| 29 December 2026 | Built Claude variant from SRC-17 to SRC-22 | Claims re-homed and tagged; missing citations registered; variances logged. No original source re-checked |
