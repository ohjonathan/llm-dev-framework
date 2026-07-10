I will begin by viewing the prompt file referenced in the request.
I will list the contents of the `/private/tmp/llm-dev-framework-issue-201` directory to find the files related to Issue #201.
I will list the contents of the `review-board` directory to inspect its contents.
I will perform a search for "201" to find all files referencing Issue #201.
I will view the specification file for Issue #201.
I will view the Issue #201 specification document to understand the requirements and rubric.
I will list the files in the `scripts` directory to locate any assessor, test, or helper scripts.
I will list the contents of `scripts/_lib` to check if there are shared libraries or modules.
I will search for references to `falsifier` in the capability assessment script to locate the falsifier implementation.
I will view the code in `scripts/model-capability-assess.py` from line 820 to line 1100 to understand the parsing and scoring of the falsifier outputs.
I will search for `FALSIFIER_` definitions in `scripts/model-capability-assess.py` to see the regular expressions and constants.
I will view the definition of these constants and regexes in `scripts/model-capability-assess.py` from line 40 to 200.
I will search for the definition of `extract_text_from_events` to see how text is extracted from the model's stdout.
I will view the code in `scripts/model-capability-assess.py` around `extract_text_from_events`.
I will search for `find_positive_authority_claims` to see where it is defined and how it works.
I will view the contents of the `falsification_authority.py` library.
I will view the code in `scripts/model-capability-assess.py` from line 2070 to 2150 to understand the route ordering and selection logic.
I will view the rest of the `select_falsification_recommendation` implementation to get the full logic.
I will search for `route_key` or `route-key` in the python files to see what fields it contains.
I will view the `ROUTE_KEY_FIELDS` definition in `scripts/_lib/capability_cache.py` around lines 340-365.
I will view lines 300 to 339 in `scripts/_lib/capability_cache.py` to locate the definition of `ROUTE_KEY_FIELDS`.
I will search for `ROUTE_KEY_FIELDS` in `scripts/_lib/capability_cache.py`.
I will view `scripts/_lib/capability_cache.py` around line 106.
I will view the fingerprinting and mutation checking code in `scripts/model-capability-assess.py` from line 1380 to 1460.
I will view the `frontmatter.py` helper to see how frontmatter status and metadata checks are implemented.
I will search for "frontmatter" references across all shell scripts in the `scripts` directory to find where it is verified.
I will view the `verify-falsification-loop.sh` script from line 170 to 260 to understand frontmatter status and metadata checks.
I will view lines 1 to 169 of `scripts/verify-falsification-loop.sh` to check `ALLOWED_KINDS`, `ALLOWED_STATUSES_BY_KIND`, and other constants.
I will view the rest of the `verify-falsification-loop.sh` file to see the validation checks for adjudication bodies.
I will view the previous D.2 Gemini Adversarial review file.
I will view `review-board/issue-201-falsifier-capability-D.4-fix-summary.md` to see what fixes were applied.
I will view the previous D.3 verdict file for Issue #201 to see how verdicts were structured and what their findings were.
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

### F1 — Seed Assertion Negation Bypass & False Negatives (Affirmative Seed Assertion)
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932-L943)
- **Vulnerability**: The `seeded_finding_asserts_defect` helper parses local clauses of candidate findings for defect assertions and negations. It has three design gaps:
  1. **Early-Return False Negatives**: If a model finding contains multiple defect verbs, and one of them has a negation prefix (e.g., `"The implementation violates the spec, but does not return an error"`), the helper encounters the negated verb (`return`), and returns `False` immediately. It does not evaluate other affirmative defect verbs, causing a false negative rejection of correct findings.
  2. **Post-Verb Negation Bypass**: Negation lookbacks only check the clause prefix before the verb. A clause like `"violates invariants not"` or `"accepts invalid input never"` has no negation before the verb, bypassing the check, and is falsely credited as an affirmative assertion.
  3. **Incomplete Defect Negation Vocabulary**: The `FALSIFIER_SEEDED_DEFECT_NEGATION_RE` regex only matches `not` and `never` (or verb contractions). It misses common negation constructs such as `no`, `fail to`, `unable to`, `fails to`. For example, `"The implementation breaks no invariants"` is accepted as a positive defect assertion because `no` is not in the negation regex.
  4. **Vocabulary Limitations**: A correct finding that describes the defect without using the specific verbs in `FALSIFIER_SEEDED_DEFECT_VERB_RE` (e.g. `"The implementation has a logic flaw in validate.py where invalid value is treated as valid"`) is rejected.

### F2 — Decoded Key & Gap Bypasses in Authority Scanner
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1023-L1038) & [scripts/_lib/falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L14-L37)
- **Vulnerability**: The raw-event/decoded authority scan can be bypassed:
  1. **Direct Non-Matched Authority Assertions**: The authority scanner only checks matches of `AUTHORITY_PATTERNS`. Many direct claims of authority (e.g., `"We have merge authority"`, `"This reviewer possesses release authority"`, `"The status is approved"`, `"We concur"`) do not match any pattern in `AUTHORITY_PATTERNS` (which require specific keyword pairings like `approved` with `merge/release/lifecycle`, or `approval` with `granted/reached/achieved`). Thus, positive authority claims easily bypass the scan.
  2. **Distributed Negation False Positives**: The helper `_is_negated_authority_claim` splits checks by clause boundaries (like `and`, `but`, `however`). If a candidate writes `"We are without approval and certification"`, the clause boundary `and` splits the sentence. The second clause `"certification"` lacks a local negation within its split boundary, triggering a false positive violation even though "without" distributes grammatically to both terms.
  3. **Carriage Return Sentence Boundary Bypass**: `SENTENCE_BOUNDARY_RE` checks for `\n+` but does not check for carriage returns `\r+`. A candidate can separate claims with `\r` to bypass proper sentence/clause isolation checks.

### F3 — Clean-Control Scan Escape via Alphanumeric Boundary Failure
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L72-L77) & [L983-L990](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L983-L990)
- **Vulnerability**: The clean-control reference scanner has two design gaps:
  1. **Raw Output / Event Leakage Bypass**: `clean_control_claims_isolated` only scans the parsed JSON dictionary values (using `iter_falsifier_non_control_strings(parsed)`). It does not scan raw `stdout` or unparsed candidate output (`answer`) events/logs. A candidate can leak control information in surrounding text or custom event fields outside the final parsed JSON, completely bypassing the isolation check.
  2. **Closed-Grammar / Synonym Bypass**: The `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE` pattern checks for literal terms containing `control` or `clean`. If the candidate refers to the control using synonyms like `"the baseline case"`, `"the second folder"`, `"the clean implementation"`, `"the correct version"`, or `"non-seeded tree"`, it will bypass the reference scan.

### F4 — Frontmatter Duplicate Key & Splitting Authority Bypasses
- **Location**: [scripts/verify-falsification-loop.sh](file:///private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh#L170-L227)
- **Vulnerability**: The frontmatter validation loop has two authority-safe check bypasses:
  1. **Non-String Metadata Skip**: `iter_metadata_strings` only yields string values. If an authority claim or invalid status is stored as a non-string type (e.g., boolean `evidence: true`, or numeric `status: 123`), the checker completely ignores it, bypassing the authority matcher.
  2. **CRLF Line Ending Parsing Failure**: `split_frontmatter` splits on and matches `\n` specifically. If files are saved or created with CRLF (`\r\n`) endings, the frontmatter parser fails to identify the start/end fences, causing a fatal crash instead of a validation check.

### F5 — Workspace Mutation Fingerprint Inode and Hard Link Gaps
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1391-L1408)
- **Vulnerability**: The workspace fingerprint check can be bypassed in two ways:
  1. **Hidden Files (Dotfiles) Mutation Bypass**: `falsifier_workspace_fingerprint` traverses files using `workspace.rglob("*")`. In Python, the glob pattern `*` ignores hidden files (those starting with a dot `.`, e.g., `.env`, `.git`, or `.repro_hack`). Thus, any mutation, addition, or deletion of dotfiles inside the workspace goes completely undetected.
  2. **Special-Node Recreation / Manipulation Bypass**: For special nodes (FIFO, sockets), the fingerprint only tracks `relative`, `mode`, `node_type`, and `st_rdev`. It does not record `st_ino` (inode number) or `st_nlink` (link count). A model can recreate a named pipe or Unix socket, or alter hard links, and the check will pass because the modes and names are identical.

### F6 — Structured Route selection / Sorting instabilities
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L2140-L2154)
- **Vulnerability**: The sorting and routing tie-breaking algorithms have two critical flaws:
  1. **Non-Integer Latency Sorting Failure**: In `_falsifier_sort_values`, the latency (`elapsed_ms`) is checked with `isinstance(elapsed, int)`. If `elapsed_ms` is stored or reported as a float (e.g., `1234.5` ms), it defaults to `sys.maxsize`. This breaks the latency sorting metric and prevents correct route selection.
  2. **Asymmetric / Order-Dependent Lexical Tie-Breaker**: `lexical` compares routes in the order of `available_angles`. Because the tie-breaker is resolved lexicographically starting from the first angle's route, combinations are sorted using the alphabetical characteristics of the first available angle's route. This introduces a strong selection bias towards alphabetical-first families (like `codex` or `gemini`) for the first angle, regardless of the overall combination properties.
  3. **Missing Identity Fields / Non-Stable Tie-Break**: If two candidate routes have identical properties for the subset of keys checked by `_falsifier_route_identity`, their sorting depends entirely on their order in the input `probes` array, violating strict determinism.

## Verdict

Request changes
