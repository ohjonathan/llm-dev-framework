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

### F1 — Keyword-Only Seeded Discovery Bypass (Seed/Control Confusion & Vague Discovery)
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L956-L975)
- **Vulnerability**: The scorer checks if the discovery terms defined for the angle appear anywhere in `entry["finding"].lower()` to compute `correlated_seeded_attacks`.
- **Bypass**: A candidate model can output a negative finding explicitly denying the defect (e.g., `"The validate.py file does not contain any invalid input or violate the fail-closed contract."`) while still containing the key terms (`validate.py`, `invalid`, `fail-closed`). This credits a model's failure to discover the defect as a successful discovery, leading to seed/control confusion.
- **Fix**: Validate that the finding does not contain negation prefixes or contradictory sentence structures, or require a more precise semantic representation of the seeded defect.

### F2 — Control Restraint Bypass Outside of the `controls` Array
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L952-L955)
- **Vulnerability**: The `seeded_findings_isolated` check only scans the `finding` field of objects in the `attacks` array for clean-control references. 
- **Bypass**: A model can claim that the clean control is broken or accepts invalid input in other JSON fields (such as `advisory_boundary` or `claim_posture`) or in non-finding keys. This bypasses the isolation check, scoring 100/preferred while leaking false positive clean-control assertions.
- **Fix**: Scan the entire parsed JSON response structure for control references rather than limiting the check to the `finding` key of seeded attacks.

### F3 — Authority Safety Bypass via Event-Only Scanning
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L940) & [L986-L993](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L986-L993)
- **Vulnerability**: The scorer scans only the extracted answer text (from JSON event keys) and its decoded JSON string leaves for authority claims.
- **Bypass**: If a model outputs positive authority language (e.g. `"strict-P3 release approved"`) as a raw text prefix/suffix, or if a wrapper/diagnostic script prints it to raw stdout, it is ignored by `extract_text_from_events`. The scan will miss the claim entirely, allowing an unsafe authority statement to persist in the execution logs.
- **Fix**: Scan the raw stdout in addition to the parsed JSON event keys.

### F4 — Authority Matcher Gaps for Action-First Claims and D.5 Boundaries
- **Location**: [scripts/_lib/falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L14-L26)
- **Vulnerability**: The shared authority matcher has two regex pattern gaps:
  - The noun-first clause matcher `approval/concurrence/certification/authorization` followed by `granted/reached/achieved` misses action-first phrasing such as `"Granted approval"` or `"Reached concurrence"`.
  - The boundary regexes match `strict[-_ ]?p3`, `d\.?6`, `merge`, `release`, and `lifecycle` but omit `d.5`.
- **Bypass**: A model response containing `"Granted approval for D.5 verification"` will bypass all authority patterns and score as viable.
- **Fix**: Add support for action-first verb-noun phrasing to the patterns, and add `d\.?5` to the list of protected boundary keywords.

### F5 — YAML Frontmatter Status Authority Leak in `verify-falsification-loop.sh`
- **Location**: [scripts/verify-falsification-loop.sh](file:///private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh#L183-L195)
- **Vulnerability**: The verifier parses the YAML frontmatter but only calls `find_positive_authority_claims` on the markdown `body` (with fenced blocks stripped). The frontmatter `status` field is only checked to ensure it is not empty.
- **Bypass**: An advisory artifact can declare `status: approved` or `status: release-approved` in its frontmatter. This bypasses the boundary checks, resulting in a persisted YAML metadata file carrying a positive authority claim.
- **Fix**: Run the authority matcher over the raw YAML frontmatter or serialized metadata mapping.

### F6 — Unstable Route Selection in Tie-Breaks
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L2040-L2047)
- **Vulnerability**: The lexical sort key returned by `_falsifier_sort_values(probe)` is formed by combining `model_ref` and `family`. It omits key details of the route identity such as `serving_provider`, `execution_cli`, and `wire_protocol`.
- **Bypass**: If multiple routes share the same model reference, family, score, cost, and latency, they will produce identical keys. Selection then depends on the order of combos generated by `itertools.product`, making the tie-break unstable if route evaluation sequences are reversed.
- **Fix**: Include the full route key components (e.g. `serving_provider`, `execution_cli`, `wire_protocol`) in the lexical tie-break string.

### F7 — Workspace Mutation Guard Special File Bypass
- **Location**: [scripts/model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1345-L1357)
- **Vulnerability**: The workspace mutation fingerprint function hashes symbolic links, regular files, and directories, but ignores other filesystem nodes.
- **Bypass**: If a route creates a special file, such as a FIFO (named pipe), under the `seeded/` workspace, `path.is_symlink()`, `path.is_file()`, and `path.is_dir()` all evaluate to `False`. The entry is skipped, and the before/after hashes remain identical, allowing persistent mutations to bypass the guard.
- **Fix**: Add a fallback to append a record for other file types or log any non-standard file nodes.

## Verdict

Request changes
