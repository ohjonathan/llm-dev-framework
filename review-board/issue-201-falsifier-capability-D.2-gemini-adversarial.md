I will list the current permissions to see if I have access to read the requested file.
I will ask for permission to read and write files within the `/private/tmp/llm-dev-framework-issue-201` directory to examine the file and work on the issue.
I will read the contents of the adversarial prompt file to understand the task.
I will list the directory contents of `/private/tmp/llm-dev-framework-issue-201` to locate the files related to Issue #201.
I will list the contents of the `review-board` subdirectory to find any related verification or dispatch files.
I will search for files containing "issue-201" or related to the falsifier capability in the repository.
I will search the repository for files containing "assessor", "fixture", or "matcher" to locate all the relevant test files, specification components, and implementations.
I will view the existing adversarial review file to see the previous output or baseline.
I will list the contents of the `scripts` directory to identify the relevant code files.
I will list the contents of `scripts/_lib` to check the libraries related to falsification authority or helper functions.
I will read the Issue #201 specification file to understand the requirements, expected behaviors, and components.
I will read the Issue #201 specification of record to understand the exact rubric, synthetic probes, and rules.
I will search `scripts/model-capability-assess.py` for mentions of "fingerprint", "special", "control", "affirmative", or "sort" to find where the key logic resides.
I will view `scripts/model-capability-assess.py` around line 880 to 1050 to inspect the parsing, seed/control checks, and authority validation logic.
I will view lines 1051 to 1200 of `scripts/model-capability-assess.py` to see the rest of the scoring rubric and the recommendation selection process.
I will grep for the definitions of these `FALSIFIER_SEEDED_` regexes in `scripts/model-capability-assess.py`.
I will view the regex definitions for falsification checks in `scripts/model-capability-assess.py`.
I will search for the definition of `FALSIFIER_CONTROL_ENTRY_KEYS` and `FALSIFIER_ATTACK_ENTRY_KEYS`.
I will search for the definition of `parse_falsifier_answer` to see how keys are parsed and validated.
I will view `parse_falsifier_answer` definition in `scripts/model-capability-assess.py`.
I will search for the definition of `parse_json_objects` and see how JSON parsing is performed on the raw model output.
I will view the `parse_json_objects` helper function in `scripts/model-capability-assess.py`.
I will check the definition of `FALSIFIER_ATTACK_ENTRY_KEYS` in `scripts/model-capability-assess.py`.
I will run `git log -n 5` to see the recent commits and understand what changes were introduced in D.2 round 2.
I will run `git show` on the commit that closed the issue 201 D2 blockers to see what changes were made.
I will check the changes in `scripts/model-capability-assess.py` in that commit to see how the blockers were addressed.
I will view `scripts/_lib/falsification_authority.py` to see the exact pattern matching logic for authority claims.
I will search for the definition of `select_falsification_recommendation` in `scripts/model-capability-assess.py` to see if the combo elements are sorted before sorting the combos.
I will view the `select_falsification_recommendation` logic in `scripts/model-capability-assess.py`.
I will search for occurrences of `route_key` keys or definition to see what components the route key dictionary can contain.
I will search for `ROUTE_KEY_FIELDS` in `scripts/_lib/capability_cache.py`.
I will view the definition of `ROUTE_KEY_FIELDS` in `scripts/_lib/capability_cache.py`.
I will view the definition of `falsifier_workspace_fingerprint` in `scripts/model-capability-assess.py` to see the traversal and sorting logic.
I will view `scripts/verify-falsification-loop.sh` around line 210 to 260 to see how `kind` is determined and validated.
I will search for `ALLOWED_KINDS` in `scripts/verify-falsification-loop.sh`.
I will view lines 85 to 110 of `scripts/verify-falsification-loop.sh` to check the allowed artifact kinds.
I will search for `split_frontmatter` in `verify-falsification-loop.sh` to see how it extracts YAML frontmatter.
I will view the `split_frontmatter` implementation in `scripts/verify-falsification-loop.sh`.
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

### F1 — Seed/Control Negation Boundary Confusion (Affirmative Seed Assertion)
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L932-L943)
- **Vulnerability**: The `seeded_finding_asserts_defect` helper parses local clauses of candidate findings for defect assertions and negations. It has three distinct vulnerabilities:
  1. **Missing Negation Words**: The `FALSIFIER_SEEDED_DEFECT_NEGATION_RE` regex only matches `not` and `never` (or verb contractions). It misses the word `no`. A model outputting `"The implementation violates no invariants"` is credited with an affirmative defect assertion, bypassing the seed/control confusion protection.
  2. **Early-Return False Negatives**: If a model finding contains multiple clauses (e.g., `"The code does not violate spec A, but it breaks spec B"`), the checker returns `False` immediately upon encountering the first negated defect verb (`violate`). It never inspects subsequent clauses, leading to a false negative where correct findings are rejected.
  3. **Post-Verb Negation Bypass**: Negation lookbacks only check the clause prefix before the verb. A clause like `"breaks invariants never"` or `"accepts invalid input not"` has no negation before the verb, bypasses the check, and is falsely credited as an affirmative assertion.

### F2 — Decoded Key & Gap Bypasses in Authority Scanner
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1023-L1038) & [scripts/_lib/falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L14-L37)
- **Vulnerability**: The raw-event/decoded authority scan can be bypassed in three ways:
  1. **Ignored Keys & JSON Escapes**: `iter_decoded_json_strings` only yields values of dictionaries, completely ignoring keys. If a model injects a positive authority claim as a JSON key and encodes it with standard JSON Unicode escapes (e.g. `{"\u0073\u0074...": "yes"}`), it will bypass the raw stdout regex checks (due to escapes) and the decoded checker (because keys are skipped).
  2. **Character-Gap Distance**: The distance between boundary keywords and approval verbs in patterns 2 & 3 is capped at 80 characters (`.{0,80}`). A model separating them by more than 80 characters (using spacing, padding, or comments) will bypass detection.
  3. **Hyphen/Underscore Gaps**: The patterns look for `d\.?5` which misses variations like `d-5` or `d_5`.

### F3 — Clean-Control Scan Escape via Alphanumeric Boundary Failure
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L72-L77) & [L983-L990](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L983-L990)
- **Vulnerability**: The clean-control reference scanner has two design gaps:
  1. **Alphanumeric Boundary Bypass**: The `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE` pattern relies on `\bcontrol\b` word boundaries. Since underscores `_` are word characters, references to filenames like `repro_fail_closed_contracts_control.py` or compound terms like `control_repro` do not have a word boundary before/after `control` and are completely missed.
  2. **No Raw Output Scan**: The isolation scan `clean_control_claims_isolated` only checks `parsed` JSON values. It does not scan raw `stdout` or unparsed `answer` prose, allowing models to leak control details in surrounding markdown text.

### F4 — Frontmatter Duplicate Key & Splitting Authority Bypasses
- **Location**: [scripts/verify-falsification-loop.sh](file:///private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh#L170-L227)
- **Vulnerability**: The frontmatter validation loop has two authority-safe check bypasses:
  1. **Duplicate Key Override**: `split_frontmatter` uses `yaml.safe_load(raw)` to parse frontmatter, which overrides duplicate keys and only keeps the last occurrence. Since the raw frontmatter block `raw` is never scanned directly, a model can include an unsafe authority claim under a duplicate key (e.g. `status: strict-P3 release approved` followed by `status: ready`) and bypass the check.
  2. **Cross-Field Splitting**: `iter_metadata_strings` yields each field value as an independent string leaf. Splitting an authority phrase across fields (e.g., `part1: "strict-P3 release"`, `part2: "approved"`) prevents the matcher from detecting the combined phrase.

### F5 — Workspace Mutation Fingerprint Inode and Hard Link Gaps
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1391-L1408)
- **Vulnerability**: The updated `falsifier_workspace_fingerprint` logs special file types to detect changes. However, it does not include the inode number (`st_ino`) or link count (`st_nlink`) in the recorded string. If a model creates hard links or alters link configurations inside the seeded/control directories, the mutation will be undetected.

### F6 — Lexical Route Selection Tie-Break Instability
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L2140-L2154)
- **Vulnerability**: The final tie-break selection using `combo_key` is unstable when duplicate or identical route candidate configurations are present. Because Python's `min()` function is stable and keeps the first encountered item, any identical lexical evaluation keys default to the ordering in `itertools.product`, making selection dependent on the input sequence array ordering of the `probes` array.

## Verdict

Request changes
