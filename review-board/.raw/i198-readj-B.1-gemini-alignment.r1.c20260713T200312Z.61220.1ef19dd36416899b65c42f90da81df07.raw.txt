---
id: i198-readj-B.1-gemini-alignment
deliverable_id: i198-readj
phase: B.1
role: alignment
family: gemini
evidence_labels_used:
  - static-inspection
status: completed
---

# Alignment Review — i198-readj / B.1 / Gemini

## Source binding

I bound to Git objects and conducted static inspection only. I did not reuse any historical or sibling review conclusion, and I read no claims packet. My reads and reasoning are identified under the `static-inspection` evidence cap.

The frozen target SHA cited in the dispatch prompt, `75a37e3fa5c3e73168758bc3a9e0901c82df6d84`, does not exist in the repository tree. The abbreviation `75a37e3f` uniquely resolves to `75a37e3f891e1595b8f86714754a14b291d7e06a` ("docs(i198): freeze re-adjudication charter"), which is the Phase-A charter commit. I therefore bound to `75a37e3f891e1595b8f86714754a14b291d7e06a` for the purpose of static inspection.

Sources read and analyzed:
- [i198-readj-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/specs/i198-readj-spec.md)
- [i198-readj.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/manifests/i198-readj.yaml)
- [2026-07-13_i198-readj-kickoff.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/v2/handoffs/2026-07-13_i198-readj-kickoff.md)
- [issue-198-agy-health-classification-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/specs/issue-198-agy-health-classification-spec.md)
- [issue-198-agy-health-classification.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/trackers/issue-198-agy-health-classification.md)
- [issue-198-agy-health-classification-D.6-final-approval.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/reviews/issue-198-agy-health-classification-D.6-final-approval.md)
- the fourteen governed product, doc, and fixture paths specified in the charter.

## Eight-invariant audit

| # | Invariant | Shipped mechanism | Non-vacuous static proof | Result |
|---|---|---|---|---|
| 1 | **Exact long flags** | `agy_help_has_flag` in [agy-health.sh:L42-L47](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L42-L47) uses a regex boundary pattern to prevent substring matches. | The regex `(^|[^A-Za-z0-9_-])--print($|[^A-Za-z0-9_-])` successfully rejects `--print-timeout` when checking for the bare `--print` flag. | PASS |
| 2 | **Advertised auth-status only** | `agy_help_advertises_auth_status` in [agy-health.sh:L49-L52](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L49-L52) gates invocation. | Probes in [cli-probe.sh:L917](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/cli-probe.sh#L917) and [dispatch-family-review.sh:L1589](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/dispatch-family-review.sh#L1589) fall back to `UNOBSERVABLE_NO_STATUS_COMMAND` and do not execute the CLI subcommand if it is not advertised. | PASS |
| 3 | **Wrapper-owned logs** | `agy_help_advertises_log_file` in [agy-health.sh:L54-L56](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L54-L56). | When advertised, `agy_log_file_supported` is set to `1` and `--log-file` is passed in [dispatch-family-review.sh:L3277](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/dispatch-family-review.sh#L3277) to capture output under `review-board/.raw/`. | PASS |
| 4 | **Startup-class precedence** | `agy_classify_streams` in [agy-health.sh:L137-L177](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L137-L177) ranks classes. | Listener bind check is evaluated first, sandbox filesystem denial second, and auth unavailable third. Unmatched lines return `1` (unclassified). | PASS |
| 5 | **Remediation precision** | `agy_status_requires_auth_login` in [agy-health.sh:L179-L181](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L179-L181). | Evaluates to true only when the classified fatal status is exactly `auth-unavailable`. Non-matching classes skip the `agy auth login` hint. | PASS |
| 6 | **Ordered log-only recovery** | `agy_log_auth_recovered_after_failure` in [agy-health.sh:L79-L100](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/_lib/agy-health.sh#L79-L100) uses an awk rule. | Evaluates line ordering: keyring auth and silent auth success markers must succeed the final failure line. Also, recovery is strictly restricted to wrapper logs; direct stdout/stderr failures skip recovery and stay fatal. | PASS |
| 7 | **Canonical prompt delivery** | Detached stdin (`</dev/null`) and version floor checks in [dispatch-family-review.sh:L1568](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/dispatch-family-review.sh#L1568). | `agy_version_supports_print_file_reference` enforces a floor version of `1.1.1` and blocks unversioned or prerelease versions. The command uses `@file` reference. | PASS |
| 8 | **Retirement remains closed** | CLI validation rejects fallback policies in [dispatch-family-review.sh:L637](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/scripts/dispatch-family-review.sh#L637). | Active `execution_cli_fallback.allowed: true` and direct Gemini CLI overrides are blocked at arg-parse time. | PASS |

## Maintenance-delta audit

The charter states that eleven governed paths changed in the delta `ec6674b9..3868777b`. Static inspection of the paths shows:
- Exactly eleven paths changed; [v1.10.0-agy-fallback-contract-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/specs/v1.10.0-agy-fallback-contract-spec.md), `examples/f36-wrapper-integration-fixture.py`, and `examples/gemini-wrapper-maintenance-fixture.py` are unchanged (proving the table's count is correct).
- Commit `60551f4b` directly refines Invariant 6 (ordered recovery).
- Commit `d7f3dbdc` directly refines Invariant 7 (canonical prompt delivery).
- Shared OpenCode / i205 commits (`88426b58`, `71f509d6`, `76a1951a`, `2d7442b5`) are correctly isolated from AGY classification logic and do not weaken any invariants.
- **Under-inclusive delta table:** Two commits that touched the governed files are omitted from the spec's table: `20270846` and `7525c6cd`. Inspection of these commits shows that they only affect the `gpt` execution CLI arm and do not impact the AGY logic. Thus, the charter's substantive boundary remains intact, though the table is technically incomplete.

## History, scope, and authority audit

- **Historical Record description:** Truthful. The PR #200 history shows that Claude and Gemini evidence were missing/gated, GLM completed, and D.6 remained gated with `strict_p3_certified: false`. No `provider_limited_fallback_complete` was claimed.
- **Record Immutability:** Enforced. Allowed path specifications in [i198-readj.yaml:L11-L23](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/manifests/i198-readj.yaml#L11-L23) restrict edits to the new `i198-readj` namespace. `G-history-1` and `G-target-1` checksum matches guard historical logs and governed files against modification.
- **Roster & Capability constraints:** Codex is excluded from counted review boards. Gemini's capabilities are restricted to static inspection, and no fallback or family substitutions are permitted. Stop dispositions and maintainer roles are coherent.

## Findings

### Finding 1 — Incorrect target commit SHA in prompt and tracker (Blocker)
- **Citations:** [i198-readj.md:L28-L29](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/trackers/i198-readj.md#L28-L29) and B.1 prompt files.
- **Deterministic static proof:** The commit SHA `75a37e3fa5c3e73168758bc3a9e0901c82df6d84` does not exist in the git history. The actual Phase-A charter commit is `75a37e3f891e1595b8f86714754a14b291d7e06a`. The two SHAs share only the first 8 characters.
- **Required action:** Correct the SHA reference to `75a37e3f891e1595b8f86714754a14b291d7e06a` in the tracker, manifest, and prompt files, and rerun the B.1 wave seats against the corrected commit.

### Finding 2 — Maintenance-delta table is under-inclusive (Non-blocking)
- **Citation:** [i198-readj-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/docs/specs/i198-readj-spec.md) § "Maintenance delta since PR #200" table.
- **Deterministic static proof:** Commits `20270846` and `7525c6cd` touched the governed files `scripts/dispatch-family-review.sh` and `scripts/cli-probe.sh` but are missing from the table.
- **Required action:** Add a row or footnote clarifying that these commits are confined to the GPT codepaths and have no effect on AGY health classification.

### Finding 3 — Optional defense-in-depth path limits (Nit)
- **Citation:** [i198-readj.yaml:L24-L39](file:///Users/jonathanoh/Developer/workspaces/wt-i198-readj/manifests/i198-readj.yaml#L24-L39) `scope.forbidden_paths`.
- **Deterministic static proof:** The forbidden paths block omits several governed read-only paths (e.g. `README.md`, specs, fixtures).
- **Required action:** Explicitly append the remaining ten governed paths to `scope.forbidden_paths` for completeness, even though they are already protected by target blob checksum gates.

## Positive observations

- Concatenating all outputs to a single stream inside `agy_classify_streams` ensures that precedence order (listener → sandbox → auth) is evaluated globally rather than being masked by file or stream read order.
- The recovery awk script enforces strict recovery marker sequencing, ensuring that a later recovery succeeds a failure, and prevents recovery logic from being applied to standard output or standard error streams.
- The `partial_drift` test case in the substrate fixture provides an active, non-vacuous guard testing regex flag boundaries.

## No product blocker

No blockers were reproduced in the shipped product surface. All invariants are satisfied by the current product blobs. The delta commits refine the invariants, and all findings are confined to the new lifecycle artifacts and spec metadata.

## Verdict

Request changes

The charter is substantively sound, and the eight invariants hold on the shipped code. I request changes to correct the target commit SHA citation (Finding 1) and to refine the completeness of the maintenance-delta table (Finding 2), followed by a fresh rerun of the B.1 wave.
