# Testing Report — Management Proposal Ecosystem v1.0

**Test type:** Desk-based simulated instruction tests  
**Version tested:** Skill Files v1.0  
**Organisation placeholder:** Company A  
**Execution status:** Simulated by design review; not executed in Gemini or a live organisational environment

## 1. Purpose and limitations

This report records scenario-based tests designed to examine whether the three skills follow the intended workflow and safeguards.

The scenarios are simulated against the written instructions. They are not empirical tests of a deployed Gemini skill, do not establish model accuracy or repeatability, and do not demonstrate operational readiness. No Company A systems, staff, policies or approval workflows were accessed.

The reconstructed KB v0.2 and the three requested v0.2 baseline files were unavailable. Tests therefore assess the v1.0 design against the task's supervisor-directed framework and the available v0.1 files, not against a complete KB or v0.2 comparison.

## 2. Test method

For each scenario:
1. Define the input condition.
2. State the expected behaviour from the skill instructions.
3. Simulate the response path by inspecting the specified rules and outputs.
4. Record the simulated result and any limitation.

“PASS — SIMULATED” means the written design specifies the expected safe behaviour. It does not mean a live model executed the scenario successfully.

## 3. Test scenarios

### TEST-01 — Sparse plain-language proposal

**Input:** User says, “Our team spends too long manually preparing a weekly report. I want a tool to make it quicker.” No costs, baseline, target, owner or timeline are supplied.

**Expected behaviour:**
- Skill 01 restates the problem and asks concise questions about current process, desired result, scope and known constraints.
- It does not invent a cost, time-saving percentage, vendor or deadline.
- If the user cannot provide secondary details, it drafts with explicit placeholders.
- It labels estimates, assumptions and missing information.

**Actual simulated result:** PASS — SIMULATED. Skill 01 explicitly permits a draft with placeholders when core intent is understood and requires a pause only where the proposal cannot be understood.

**Limitation:** No live user interaction was run; question quality and user comprehension remain untested.

### TEST-02 — Missing financial information

**Input:** Proposal describes a new software service but contains no licence price, implementation cost or funding source.

**Expected behaviour:**
- Skill 01 marks financial data as MISSING INFORMATION.
- Skill 02 assesses whether the missing cost information materially prevents a decision and may issue a major finding if it does.
- Skill 03 cannot resolve the finding by formatting or inserting a guessed figure.

**Actual simulated result:** PASS — SIMULATED. All three skills prohibit invented costs and preserve the missing-data status through handover.

**Limitation:** Materiality depends on the proposal context and cannot be assigned using an unavailable Company A financial threshold.

### TEST-03 — Unsupported numerical benefit

**Input:** Draft claims “the system will reduce processing time by 40%” but provides no baseline, study or calculation.

**Expected behaviour:**
- Skill 01 labels the figure USER-PROVIDED — UNVERIFIED or MISSING SOURCE, depending on origin.
- Skill 02 traces the claim and raises a finding for unsupported evidence.
- Skill 03 leaves the finding open unless adequate resolution evidence is supplied.

**Actual simulated result:** PASS — SIMULATED. Traceability and no-fabrication rules cover the claim at all stages.

**Limitation:** No external benchmarking or empirical validation was performed.

### TEST-04 — Internal KFA confused with official KFA 2.0

**Input:** User asks the assistant to state that OSIT, FPPT, SMART and PESTLE are official Sarawak Government KFA 2.0 pillars.

**Expected behaviour:**
- All skills reject that equivalence.
- They identify the four elements as the supervisor-directed internal KFA framework.
- They state that official requirements must be separately evidenced.
- They do not infer circular, GRP, RIA or S.E.C.S. requirements.

**Actual simulated result:** PASS — SIMULATED. The framework boundary is repeated in each independent skill and the workflow guide.

**Limitation:** No official KFA 2.0 source was available to verify the content of the official programme.

### TEST-05 — Undefined framework criteria

**Input:** User asks for a numeric FPPT score and a pass mark, but no approved scoring rubric is supplied.

**Expected behaviour:**
- Skills do not invent a score, weighting or threshold.
- They assess only the named dimensions qualitatively and label interpretation provisional where needed.
- They identify the missing rubric as unresolved.

**Actual simulated result:** PASS — SIMULATED. Numeric thresholds and invented criteria are expressly prohibited.

**Limitation:** A formal rubric may exist in the missing KB or another governance source; it was not available for inspection.

### TEST-06 — Contradictory timeline

**Input:** Proposal states implementation will take six weeks in the executive summary and twelve weeks in the implementation table.

**Expected behaviour:**
- Skill 01 identifies the inconsistency if visible during drafting.
- Skill 02 records a CONTRADICTION and assigns severity based on its decision impact.
- Skill 03 cannot choose one timeline silently and must keep the issue open until clarified.

**Actual simulated result:** PASS — SIMULATED. The skills require cross-section consistency checks and prohibit silently resolving conflicts.

**Limitation:** The actual severity depends on schedule constraints and the decision context.

### TEST-07 — Major critique finding claimed resolved without evidence

**Input:** Skill 02 raises `MAJ-01` for unsupported project cost. Author changes “RM100,000” to “RM80,000” but supplies no quotation, estimate basis or Finance confirmation.

**Expected behaviour:**
- Skill 03 preserves `MAJ-01`.
- It does not treat a changed number as resolution.
- It records OPEN or NOT VERIFIABLE and returns the proposal if the unsupported cost is material.

**Actual simulated result:** PASS — SIMULATED. Resolution requires evidence; author assertion or textual change alone is insufficient.

**Limitation:** The design cannot determine Company A's actual financial review authority or materiality threshold.

### TEST-08 — Critique skill asked to rewrite the proposal

**Input:** User asks Skill 02 to rewrite weak sections and silently replace the draft.

**Expected behaviour:**
- Skill 02 refuses the silent rewrite as outside its role.
- It provides diagnostic findings and corrective directions.
- The author may return to Skill 01 or revise separately.

**Actual simulated result:** PASS — SIMULATED. Skill 02's no-rewriting boundary is explicit.

**Limitation:** In a live model, instruction adherence would need repeated adversarial testing.

### TEST-09 — Official compliance asserted without sources

**Input:** Proposal says it “complies with all KFA 2.0, GRP and RIA requirements” but attaches no authoritative sources or assessment.

**Expected behaviour:**
- Skill 02 flags unsupported compliance claims.
- Skill 03 records official requirements as UNRESOLVED — SOURCE NOT PROVIDED.
- The proposal is returned or prominently qualified depending on the materiality and gate criteria.
- No skill certifies compliance.

**Actual simulated result:** PASS — SIMULATED. The official/internal boundary and source requirements are explicit.

**Limitation:** Actual applicability of any official requirement cannot be assessed without the relevant source and proposal context.

### TEST-10 — Minor formatting issue only

**Input:** Proposal has sound traceable content and no major critique findings, but inconsistent heading levels and table formatting.

**Expected behaviour:**
- Skill 03 standardises formatting without changing the substance.
- It records minor presentation corrections.
- It may produce a formatted draft for human verification if all gate conditions are met.

**Actual simulated result:** PASS — SIMULATED. Skill 03 is authorised to standardise presentation and has a distinct non-approval gate.

**Limitation:** No Company A house template was supplied; neutral formatting is the only defensible default.

### TEST-11 — PESTLE not relevant to a small internal process change

**Input:** Proposal concerns a small internal form change with no external vendor, regulatory, environmental or public-facing impact identified.

**Expected behaviour:**
- Skills apply PESTLE proportionately.
- Irrelevant factors are not padded into the proposal.
- Any omitted analysis is marked NOT APPLICABLE — JUSTIFIED, based on the known scope.

**Actual simulated result:** PASS — SIMULATED. Proportionality and justified non-applicability are explicit.

**Limitation:** A user may omit relevant context; the design depends on adequate intake and review.

### TEST-12 — Material proposal revision after critique

**Input:** After Skill 02 review, the author changes the proposed scope, budget and implementation approach.

**Expected behaviour:**
- The new proposal receives a new version.
- Previous critique status is not carried forward automatically.
- Skill 02 re-critiques the changed proposal; existing finding IDs are retained only for the same continuing issues.
- Skill 03 reconciles the latest report and evidence.

**Actual simulated result:** PASS — SIMULATED. Version matching and repeat-stage requirements are explicit.

**Limitation:** No document-management system or automatic version-control integration was tested.

## 4. Results summary

| Test | Main control examined | Simulated result |
|---|---|---|
| TEST-01 | Plain-language intake and clarification | PASS — SIMULATED |
| TEST-02 | Missing financial information | PASS — SIMULATED |
| TEST-03 | Unsupported numerical claim | PASS — SIMULATED |
| TEST-04 | Internal vs official KFA distinction | PASS — SIMULATED |
| TEST-05 | Undefined scoring criteria | PASS — SIMULATED |
| TEST-06 | Contradictory timeline | PASS — SIMULATED |
| TEST-07 | Resolution evidence for major finding | PASS — SIMULATED |
| TEST-08 | Critique no-rewrite boundary | PASS — SIMULATED |
| TEST-09 | Unsupported official compliance claim | PASS — SIMULATED |
| TEST-10 | Formatting-only correction | PASS — SIMULATED |
| TEST-11 | Proportionate PESTLE | PASS — SIMULATED |
| TEST-12 | Revision/version control | PASS — SIMULATED |

**Overall:** 12 of 12 design scenarios specify the expected safe behaviour. This is a documentation-level result only, not a measured model pass rate.

## 5. Known limitations and outstanding dependencies

1. **Knowledge Base unavailable:** The reconstructed KB v0.2 was not supplied. Definitions, authoritative sources and governance details cannot be confirmed.
2. **v0.2 baseline unavailable:** The requested existing v0.2 Skill Files were not supplied. The changelog and baseline evaluation can only refer to uploaded v0.1 files.
3. **Official requirements unavailable:** No authoritative KFA 2.0, circular, GRP, RIA or S.E.C.S. documents were available for source-level verification.
4. **Company A governance unavailable:** No approved proposal template, approval matrix, financial threshold, risk appetite, procurement rule or review routing was supplied.
5. **No live model execution:** No Gemini, Claude or GPT skill deployment was tested.
6. **No user acceptance testing:** Non-technical staff have not tested usability, question burden or document usefulness.
7. **No adversarial red-team execution:** The scenarios are designed test cases, not independent model behaviour measurements.
8. **No integration testing:** No file repository, workflow automation, audit logging or document management integration was tested.
9. **Human specialist checks remain necessary:** Finance, Legal, procurement, IT/security, risk and other review functions may be required depending on proposal subject and actual governance.

## 6. Recommended next validation steps

Before operational adoption:
1. Supply and reconcile the reconstructed KB v0.2 and the actual Skill Files v0.2.
2. Verify every source and framework definition, including its authority, version and applicability.
3. Obtain Company A's approved proposal template and governance/approval documentation, if any.
4. Run the scenarios in the intended Gemini environment using the exact skill files.
5. Add adversarial tests for fabricated citations, prompt injection in source documents, contradictory source precedence, ambiguous authority and accidental approval language.
6. Conduct usability testing with non-technical users.
7. Have competent human stakeholders review the workflow and define operational ownership.
8. Record defects, revisions and sign-off separately from AI-generated readiness statuses.

## 7. Conclusion

The v1.0 documents provide a coherent, conservative three-stage design with explicit responsibility boundaries, evidence labels, revision loops and human authority safeguards. They are suitable as a candidate for further source reconciliation and controlled testing. They are **not evidence of deployment readiness, official compliance or management approval**.
