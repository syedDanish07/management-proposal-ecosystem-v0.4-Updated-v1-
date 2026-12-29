# Extraction Status and Gap Register

## Executive Overview
This register documents all structural gaps, unextracted binary elements, web text truncations, URL variants/duplicates, missing skill files, and unverified parameters identified during the audit of the **Management Proposal Knowledge Base v0.1** notebook.

---

## 1. Inaccessible & Unexported Binary Assets

| Asset / Source | Format | Extraction Limitation | Impact |
|---|---|---|---|
| `Guidance_on_Developing_Business_Cases.pdf` | PDF Binary | Raw PDF binary stream, vector charts, embedded fonts unexported | Text prose recovered; raw binary container unavailable. |
| `WritingSMARTGoals.pdf` | PDF Binary | Raw PDF binary stream unexported | Text prose recovered; raw binary container unavailable. |
| `blank-pestle-template-2025.pdf` | PDF Binary | Raw PDF binary stream unexported | Matrix layout recovered in text; raw PDF unavailable. |
| `setting-smart-goals.pdf` | PDF Binary | Raw PDF binary stream unexported | Text prose recovered; raw binary container unavailable. |
| `Management Proposal Input Checklist v0.2` | Google Sheet | Live Excel/Google Sheets VBA macros, cell formulas (`=SUM`, `=VLOOKUP`), and dropdown validation rules unexported | Cell grid values recovered; interactive logic unavailable. |

---

## 2. Partially Extracted Sources (Truncation Log)

| Source ID | Title | Extraction Status | Truncation / Gap Detail |
|---|---|---|---|
| **Source 01** | `01 — Knowledge Base Audit` | Partially Extracted | Interactive chat session multi-turn debug log truncated by context window limits. |
| **Source 02** | `02 — Skill Development Requirements` | Partially Extracted | Intermediate draft prompt iterations truncated. |
| **Source 05** | `Management Proposal Export` | Partially Extracted | Secondary export transcript logs truncated. |
| **Source 08** | `Resource Access Verification` | Partially Extracted | Extended access control appendix notes truncated. |
| **Source 10** | `Guidance_on_Developing_Business_Cases.pdf` | Partially Extracted | Detailed annexes and numerical case tables partially truncated in text dump. |
| **Source 21** | `CIPD PESTLE Factsheet (/en/)` | Partially Extracted | Bottom web page navigation links and related resource footers truncated. |
| **Source 22** | `CIPD PESTLE Factsheet (/uk/)` | Partially Extracted | Bottom web page navigation links and related resource footers truncated. |

---

## 3. Duplicate and Variant Relationship Register

1. **Atlassian Acceptance Criteria Pair (Sources 16 & 17):**
   - `Source 16`: `.../acceptance-criteria/?utm_source=chatgpt.com` (With trailing slash)
   - `Source 17`: `.../acceptance-criteria?utm_source=chatgpt.com` (Without trailing slash)
   - *Status:* Preserved both as separate records per non-reconciliation rules. Marked as exact duplicate URL pair.

2. **CIPD PESTLE Regional Pair (Sources 21 & 22):**
   - `Source 21`: `.../en/knowledge/factsheets/pestle-analysis-factsheet/...`
   - `Source 22`: `.../uk/knowledge/factsheets/pestle-analysis-factsheet/...`
   - *Status:* Preserved both. Content is near-identical regional variants; exact line-by-line duplication unverified.

3. **HM Treasury Business Case Pair (Sources 10 & 23):**
   - `Source 10`: `Guidance_on_Developing_Business_Cases.pdf` (PDF Version)
   - `Source 23`: `GOV.UK Guidance on Developing Business Cases` (Web HTML Version)
   - *Status:* Related format variants of the UK Green Book guidance. Both retained as complementary sources.

4. **Atlassian Resource Management Series (Sources 18, 19, 20):**
   - `Source 18`: Resource Management
   - `Source 19`: Resource Planning
   - `Source 20`: Resource Scheduling
   - *Status:* Distinct articles covering separate lifecycle stages. Retained as independent sources without merging.

5. **`setting-smart-goals.pdf` Duplicate Listing (Sources 13 & 26):**
   - `Source 13`: Active notebook PDF listing
   - `Source 26`: Active notebook duplicate PDF listing
   - *Status:* Preserved both to reflect exact 26 active source selection state.

---

## 4. Missing Skill Files & Version Boundaries

* **Historical Skill Files Present (v0.1):**
  - `management_proposal_v0_1.md` (Drafting Skill 01)
  - `critique_skill_file_v0_1.md` (Critique Skill 02)
  - `formatting_verification_skill_file_v0_1.md` (Verification Skill 03)
* **Missing Skill Files (v0.2+):**
  - **`Skill File v0.2`**: Not attached as a notebook source.
  - **`heavy critique v0.2`**: Not attached as a notebook source.
  - **`Skill 04`**: Not attached as a notebook source.
* *Audit Conclusion:* The intake checklist operates at **v0.2**, but all available skill definitions remain at **v0.1**.

---

## 5. Unverified Parameters & Test Case Gaps

1. **OSIT & FPPT Status:** OSIT and FPPT are internal ecosystem intake labels (supervisor-directed), not published external standards.
2. **Physical Readiness Rubric:** Physical Readiness (FPPT - Physical) lacks a standalone published evaluation rubric in the recovered sources.
3. **Unverified Financial Rules:** Organizational CapEx/OpEx approval thresholds, discount rates, Net Present Value (NPV) benchmark hurdles, contingency percentages, and procurement sign-off limits are NOT defined in the sources and remain unverified gaps.
4. **TEST 02 Evidence Status:** Project test case **TEST 02 — Office Computer Replacement** has NO supporting evidence, vendor quotes, or sign-off attachments provided. All 10 requirements (REQ-01 through REQ-10) remain strictly marked as **"Evidence Pending / Not reviewed"**.
5. **Official State Framework Separation:** Official Sarawak State Government KFA 2.0 statutory documents, Regulatory Impact Analysis (RIA) circulars, and S.E.C.O.N.D.S. guidelines are NOT attached in the notebook sources and are kept separate.
