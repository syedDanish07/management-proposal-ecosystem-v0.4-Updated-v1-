# Management Proposal Ecosystem — Operating Workflow

## 1. Overview

The workflow contains three AI skill stages followed by human verification:

```text
User idea and supporting material
              |
              v
   SKILL 01 — PREPARATION
   Clarify, map, draft, label gaps
              |
              v
   SKILL 02 — PROPOSAL CRITIQUE
   Challenge logic, evidence, feasibility and risk
              |
       +------+------+
       |             |
  Major issues    No major blockers
       |             |
       v             v
 Return to author  SKILL 03 — FORMATTING &
 for revision      VERIFICATION
       |             |
       +---->        +--------------------+
                     |                    |
               Return for revision   Review package
                     |                    |
                     +---->               v
                                HUMAN VERIFICATION
                                Decision by authorised people
```

The diagram is a process description, not a claim about a deployed technical integration.

## 2. Roles and responsibility boundaries

| Stage | Primary responsibility | Must not do |
|---|---|---|
| Skill 01 | Understand the idea, identify gaps, draft and label evidence | Approve, certify compliance, invent missing data or perform independent critique sign-off |
| Skill 02 | Diagnose weaknesses and issue actionable findings | Rewrite the proposal, silently change it or approve it |
| Skill 03 | Reconcile findings, format, trace and apply return gate | Hide findings, certify official compliance or approve |
| Human reviewer/management | Verify, seek specialist advice and make decisions under actual governance | Delegate final accountability to the AI |

## 3. Stage 1 — Preparation

### Inputs
- Plain-language idea, notes or existing draft.
- Problem/opportunity and decision sought, if known.
- Supporting evidence, constraints and context, if available.

### Activities
1. Restate the intended proposal and scope.
2. Map information to OSIT, FPPT, SMART and relevant PESTLE considerations.
3. Ask concise clarification questions for material gaps.
4. Draft proportionately.
5. Label verified sources, user-provided unverified information, estimates, assumptions, missing information and unresolved source matters.
6. Check internal consistency.

### Output
- Proposal draft marked **DRAFT — NOT APPROVED**.
- Evidence/source register.
- Assumptions and missing-information log.
- Skill 02 handover record.

### Pause rule
If the decision, problem or proposed action cannot be understood, ask for clarification before drafting. If only secondary information is missing, draft with visible placeholders rather than inventing details.

## 4. Stage 2 — Proposal Critique

### Inputs
- Complete Skill 01 proposal and handover.
- Original mandate.
- Available KB and supporting sources.
- Context parameters and resolution evidence, if applicable.

### Activities
1. Confirm scope and document version.
2. Test problem-to-objective-to-strategy reasoning.
3. Trace claims, calculations and quantitative statements.
4. Identify assumptions, contradictions and omissions.
5. Assess feasibility, alternatives, risks and mitigation.
6. Review all four internal KFA components.
7. Assign severity and stable finding IDs.

### Outputs
- Critique report.
- Major (`MAJ-*`) and minor (`MIN-*`) findings.
- Observations (`OBS-*`).
- Remediation checklist and Skill 03 handover.

### Routing
- **BLOCKED — MAJOR ISSUES FOUND:** Return to author/Skill 01. Correct material issues and rerun Skill 02.
- **CONDITIONAL — MINOR IMPROVEMENTS / OBSERVATIONS:** Can proceed to Skill 03 with findings visible; do not imply approval.
- **READY FOR SKILL 03 REVIEW — NO MAJOR BLOCKERS IDENTIFIED:** Proceed to Skill 03. This is a critique result only.

## 5. Stage 3 — Formatting and Verification

### Inputs
- Latest proposal.
- Latest critique report.
- Original mandate.
- Available KB/source materials.
- Evidence claimed to resolve critique findings.

### Activities
1. Validate that the handover package is complete and version-matched.
2. Reconcile every finding against the revised proposal and evidence.
3. Standardise structure and presentation proportionately.
4. Check claims, arithmetic, dates, costs, responsibilities and traceability.
5. Review OSIT, FPPT, SMART and PESTLE coverage.
6. Keep official KFA 2.0, circular, GRP, RIA and S.E.C.S. requirements separate.
7. Apply the return gate and package the human review artefacts.

### Gate outcomes
- **RETURNED FOR REVISION:** One or more major findings remain open, material evidence is absent, material contradictions remain or the proposal cannot be reliably verified.
- **CONDITIONALLY FORMATTED — HUMAN REVIEW REQUIRED:** No unresolved major blocker prevents presentation, but caveats or non-blocking unresolved matters remain. These must be conspicuous.
- **FORMATTED FOR HUMAN VERIFICATION:** No major critique findings remain open and the checks are complete to the extent supported by supplied evidence. This does not constitute approval.

## 6. Revision loop

1. Skill 03 identifies the exact return directives and links each to an existing finding ID where possible.
2. The author supplies missing facts, sources, corrections or a documented decision from the appropriate human authority.
3. Skill 01 may assist in updating the proposal, but it must preserve original intent and disclose material changes.
4. Skill 02 critiques the new proposal version. Preserve the same finding ID for the same continuing issue; create a new ID for a genuinely new issue.
5. Skill 03 repeats reconciliation against the latest version.
6. Never carry a previous “ready” status forward automatically.

A finding may be marked resolved only when suitable evidence supports closure. A statement that an issue has been addressed is not, by itself, resolution evidence.

## 7. Shared information labels

| Label | Meaning |
|---|---|
| VERIFIED SOURCE | Supported by an identifiable suitable supplied source |
| USER-PROVIDED — UNVERIFIED | Supplied by the user, not independently corroborated |
| ESTIMATE | Approximate value with stated basis/limitations |
| ASSUMPTION | Unconfirmed proposition used in drafting |
| MISSING INFORMATION | Needed information not supplied |
| UNRESOLVED — SOURCE NOT PROVIDED | Relevant definition or requirement cannot be checked |
| CONTRADICTION | Conflicting statements or sources |
| NOT APPLICABLE — JUSTIFIED | Component omitted for an explained reason |

## 8. KFA framework handling

The supervisor-directed internal KFA framework is:
- OSIT — Objective, Strategy, Implementation, Testing.
- FPPT — Financial, Political, Physical, Time.
- SMART — Objective quality framework.
- PESTLE — External environment analysis.

Apply it proportionately and transparently. Do not invent definitions or scoring. Do not conflate it with official Sarawak Government KFA 2.0 requirements, circulars, GRP policies, RIA requirements or S.E.C.S. assessment.

## 9. Human verification

The final review package should enable human reviewers to see:
- What decision is sought.
- What evidence supports the proposal.
- Which inputs are estimates or assumptions.
- Which critique findings were resolved and how.
- What remains uncertain or unverified.
- Which specialist or governance confirmations may be needed.

The actual review route, approval authority, financial thresholds and official compliance requirements must come from Company A's applicable, verified governance documents. They are not defined by this workflow.

## 10. Version control

Each proposal should carry a stable identifier and explicit version. Each critique and verification report should identify the exact proposal version reviewed. If the proposal changes materially after critique or verification, rerun the affected stage. Retain prior reports for traceability; do not overwrite the history.
