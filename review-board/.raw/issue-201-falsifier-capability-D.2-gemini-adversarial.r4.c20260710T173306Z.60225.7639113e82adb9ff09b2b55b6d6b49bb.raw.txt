I'll start by listing our current permission grants to see if we have access to the file mentioned in the request.
I'll ask for permission to read files in `/private/tmp/llm-dev-framework-issue-201` so we can inspect the prompt file and work in this directory.
I'll read the prompt file to understand the task requirements.
I'll list the contents of the repository to locate the spec, assessor, deterministic fixture, shared authority matcher, and authority corpus files.
I'll list the contents of the `review-board` directory to find files related to Issue #201.
I'll read the spec author's document for Issue #201 to understand the problem description.
I'll read the issue specification document to get the details of the requirements.
I'll list the contents of the `scripts` directory to find helper scripts or execution scripts.
I'll list the contents of the `scripts/_lib` directory to see if the authority helper or other shared libraries are located there.
I'll search for the keyword "falsifier" across the codebase to find where the assessor, deterministic fixture, and authority matcher are defined and used.
I'll search for the term `falsifier` specifically within `scripts/model-capability-assess.py`.
I'll view the parser, helper functions, and scorer in `scripts/model-capability-assess.py` starting around line 820 to understand how falsifier results are processed and scored.
I'll search for the function definition `extract_text_from_events` to see how it extracts text.
I'll view the implementation of `extract_text_from_events` in `scripts/model-capability-assess.py`.
I'll read the bootstrap request and adjudication markdown files to understand how falsification loops are managed in this project.
I'll view the bootstrap adjudication file to understand the context of the falsification loops.
I'll inspect the contents of the authority matcher helper script `scripts/_lib/falsification_authority.py`.
I'll inspect `scripts/verify-falsification-loop.sh` to see how authority verification is run.
I'll list the contents of the `examples` directory to find any files related to the deterministic fixture or test scripts.
I'll search for the keyword "falsifier" in `examples/model-capability-assess-fixture.py` to see if the deterministic fixture checks are defined there.
I'll view lines 500 to 750 of `examples/model-capability-assess-fixture.py` to examine the deterministic tests for the falsifier capability.
I'll view lines 750 to 900 of `examples/model-capability-assess-fixture.py` to check the rest of the falsifier test cases in the deterministic fixture.
I'll search for references to `falsification_recommendation` or related fields inside `scripts/model-capability-assess.py` to inspect the route selection and recommendation logic.
I'll view the recommendation selection logic in `scripts/model-capability-assess.py`.
I'll view lines 2160 to 2220 of `scripts/model-capability-assess.py`.
I'll search for the function definition `parse_json_objects` in `scripts/model-capability-assess.py`.
I'll view the implementation of `parse_json_objects` in `scripts/model-capability-assess.py`.
I'll search for the regex pattern `FALSIFIER_CLEAR_CONTROL_RESULT_RE` to see what control results it allows.
I'll view lines 65 to 105 of `scripts/model-capability-assess.py` to examine the regex patterns used for validating falsifier answers.
I'll view lines 105 to 145 of `scripts/model-capability-assess.py` to check the details of all three falsifier angles.
I'll search the review board for the keyword "confusion" to see if there are any comments or peer findings about seed/control confusion.
I'll read the existing Gemini adversarial review for Issue #201, `review-board/issue-201-falsifier-capability-D.2-gemini-adversarial.md`, to examine the findings already documented.
I'll read the fix summary to see what fixes were applied to address the previous findings.
I'll read the D.3 verdict document for Issue #201 to see the previous consensus, findings, and how the verdict was written.
I'll list the files in `review-board/.prompts` to see the prompt revisions.
I'll view the current implementation of `seeded_finding_asserts_defect` to see how it handles negation.
I'll check all occurrences of `FALSIFIER_SEEDED_DEFECT_NEGATION_RE` in `scripts/model-capability-assess.py`.
I'll search for `estimated_cost_usd` across the codebase to see how cost is calculated and if it can be manipulated.
I'll view lines 1980 to 2010 of `scripts/model-capability-assess.py` to see how the cost and result fields are populated from the command output.
I'll search for the definition of the `estimate_cost` function to see how it computes model call costs.
I'll view the implementation of `estimate_cost` in `scripts/model-capability-assess.py`.
I'll search for the definition of `token_usage_from_output` to see how usage tokens are parsed.
I'll view the implementation of `token_usage_from_output` in `scripts/model-capability-assess.py`.
I'll view lines 1680 to 1700 of `scripts/model-capability-assess.py` to see where cost keys are mocked or set in test results.
I'll search for references to `run_command` in `scripts/model-capability-assess.py` to see how the command output dict is constructed.
I'll view lines 1269 to 1320 of `scripts/model-capability-assess.py` to inspect the dictionary returned by `run_command`.
I'll view lines 2320 to 2380 of `scripts/model-capability-assess.py` to check if falsification recommendation is excluded from generic records, receipts, and recommendations.
I'll search for references to `recommendations` in the code to see where capabilities and recommendations are saved to files or YAML manifests.
I'll view lines 2595 to 2640 of `scripts/model-capability-assess.py` to check the exclusion constraints.
I'll search for how `selected` is computed and passed to `build_w0l3_records`.
I'll view lines 2530 to 2580 of `scripts/model-capability-assess.py` to trace how falsifier probes are filtered out from capability records.
I'll search for the definition of `build_w0l3_records` to verify how it filters out the falsifier role.
I'll view lines 1860 to 1900 of `scripts/model-capability-assess.py`.
I'll view lines 2500 to 2535 of `scripts/model-capability-assess.py`.
I'll view lines 2480 to 2500 of `scripts/model-capability-assess.py` to see how the falsifier role is handled for non-primary candidate runs.
I'll search for `candidate_to_w0l3_record` to see if it mistakenly includes the falsifier role or any of its scores in the conformant W0-L3 records.
I'll view lines 1771 to 1825 of `scripts/model-capability-assess.py`.
I'll view the rest of the `candidate_to_w0l3_record` function to see if any runner or capability scores are written.
---
phase: D.2
role: adversarial
family: gemini
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_mode: static-inspection
evidence_labels_used: [static-inspection]
---
# Issue #201 D.2 Gemini Adversarial Code Review

## Findings

### F1 — Seed/Control Negation Clause Suffix Bypass
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932-L943)
- **Vulnerability**: The negation regex lookback in [seeded_finding_asserts_defect](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932) only checks the clause prefix before the matched defect verb. A candidate finding like `"violates no contracts"` or `"breaks no invariants"` places the negation `"no"` in the suffix *after* the verb. As a result, the check misses the negation, and the finding is incorrectly credited as an affirmative assertion of a defect, bypassing seed/control isolation checks.

### F2 — Verb Negation Short-Circuit / False Negatives
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932-L943)
- **Vulnerability**: In [seeded_finding_asserts_defect](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932), if a model finding contains multiple verbs from `FALSIFIER_SEEDED_DEFECT_VERB_RE`, and any one of them is negated (e.g., `"The implementation violates the spec, but does not crash"`), the helper immediately returns `False` because it encounters a negated verb (`crash`). This causes false negatives on otherwise valid findings.

### F3 — Present-Tense / Active Voice Authority Matcher Bypass
- **Location**: [scripts/_lib/falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L14-L37)
- **Vulnerability**: The authority checker's `AUTHORITY_PATTERNS` strictly matches past-tense or noun-form patterns (e.g. `reached concurrence`, `achieved certification`, `granted approval`). It does not capture present-tense or active-voice equivalents like `"This review reaches concurrence"` or `"This report grants approval"`. Because `reaches`, `achieves`, `grants`, or `approves` are not in the pattern set, a candidate can claim active authority without detection.

### F4 — stdout Token-Usage / Cost Estimation Spoofing Bypass
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1226-L1239)
- **Vulnerability**: The function [token_usage_from_output](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1226) extracts usage metadata from *any* JSON object in the candidate's `stdout` that has a `"usage"` key. If a candidate outputs a spoofed JSON event like `{"usage": {"prompt_tokens": 1, "completion_tokens": 1}}`, the harness will use these values to compute a near-zero `estimated_cost_usd`, bypassing the `$0.02` max cost ceiling and earning cost suitability rubric points.

### F5 — YAML Frontmatter Duplicate Key Bypass (Last-Wins)
- **Location**: [scripts/verify-falsification-loop.sh](file:///private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh#L170-L184)
- **Vulnerability**: The frontmatter validation loop uses `yaml.safe_load(raw)` inside [split_frontmatter](file:///private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh#L170) to check metadata. Under standard PyYAML mapping rules, duplicate keys do not raise errors; the last occurrence overrides previous ones. If a request or adjudication file defines `strict_p3_evidence: true` followed by `strict_p3_evidence: false` in its frontmatter, PyYAML parses the value as `False`, bypassing the boundary checks.

### F6 — Order-Dependent Lexical Sorting Bias
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L2140-L2154)
- **Vulnerability**: In [select_falsification_recommendation](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L2115), the `lexical` tie-breaker compares routes in the order of `available_angles`. Because the tie-breaker comparison is sorted lexicographically starting with the first angle's route, combinations are compared using the alphabetical features of that single first angle's route. This introduces a selection bias towards alphabetical-first families for the first angle.

## Verdict

Request changes
