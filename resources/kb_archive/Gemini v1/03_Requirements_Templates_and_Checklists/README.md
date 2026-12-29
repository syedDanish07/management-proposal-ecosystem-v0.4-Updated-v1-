# Directory 03: Requirements, Templates, and Checklists

## Contents Overview
* **`Management_Proposal_Ecosystem_v0.1.xlsx`**: Master Excel workbook containing intake requirement definitions, form submission logs, template mappings, and verification status registers.
* **`README.md`**: This documentation file.

---

## Excel Workbook Structure (`Management_Proposal_Ecosystem_v0.1.xlsx`)

1. **`Requirements_Register` Sheet:**
   * Maps requirements **REQ-01 through REQ-10** for project proposals.
   * Tracks target framework alignments (OSIT, FPPT, SMART, PESTLE).
   * Logs verification status for sample test case **TEST 02 — Office Computer Replacement**.
   * Note: All 10 requirements currently hold **"Evidence Pending / Not reviewed"** status due to unattached sign-off documents.

2. **`Form_Responses_TEST02` Sheet:**
   * Details user-submitted inputs for the TEST 02 sample project.
   * Connects submitted proposal fields to corresponding intake requirements REQ-01 through REQ-10.

3. **`Template_Mappings` Sheet:**
   * Documents structural routing logic connecting OSIT, FPPT, SMART, and PESTLE intake rules.

---

## Technical Extraction Limitations
* **Formulas & Macros:** Text extraction from NotebookLM preserves cell text and grid data but cannot export underlying Excel VBA macros, dynamic array formulas, or cell validation dropdown rules.
* **Live Interactivity:** This workbook serves as an audited static snapshot of the ecosystem checklist state.
