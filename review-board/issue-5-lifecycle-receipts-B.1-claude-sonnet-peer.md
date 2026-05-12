---
id: issue-5-lifecycle-receipts-B.1-claude-sonnet-peer
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: peer
family: claude-sonnet
status: completed
evidence_labels: [direct-run]
provider_limited_fallback: true
strict_p3_gap: "Agent-tool subagent dispatch on this host (claude CLI realpath basename 2.1.138 fails the wrapper allowlist). No wrapper intent/result pair exists; cited dispatch_intent_path and dispatch_result_path on the eventual receipt are placeholders for the warning-only branch."
---

# Peer review — issue-5-lifecycle-receipts B.1 (claude-sonnet)

## Summary

**Needs Fixes.** The implementation is structurally faithful to the spec's seven solution components, ships a complete fixture suite that passes `verify-all.sh` (lifecycle-receipt and strict-p3-d6 blocks), and correctly propagates the security invariants (no shell eval of Reproduction cells, no `--force`/`--confirm` bypass, traversal-safe path checks). The core logic — receipt indexing, hash recomputation, author-family exclusion, adversarial-provider distinction, p3_exception validation, and D.6 row check — reads correctly. However one craft defect qualifies as a blocker: the hollow-field detection predicate in `verify-lifecycle.sh` has an operator-precedence bug that silently passes receipt entries with hollow but present fields (e.g., `run_id: tbd`). Three additional should-fix items relate to `--append-receipt` always hardcoding `round: 1`, `input_artifact_sha256` being aliased to `prompt_sha256` in conflict with the schema description, and the `verify-all.sh` suite finishing with a pre-existing `verify-family-dispatch.sh` failure (three gemini dispatches in the live issue-5 review-board artifacts recorded `status: failed`) which makes the overall gate red on an unrelated axis.

## Findings

### verify-lifecycle.sh

**F-1 (BLOCKER): Hollow-field detection predicate is silently broken for present-but-hollow fields.**

Lines 494–498 (Python payload inside the heredoc):

```python
for field in REQUIRED_RECEIPT_FIELDS:
    if field not in r or is_hollow(r.get(field)) and field not in ("exit_code", "strict_p3_candidate", "provider_limited_fallback"):
        # Booleans + ints are not hollow; check existence only.
        if field not in r:
            problems.append(f"missing-field: receipt {key} round={rnd} field={field}")
```

Python operator precedence binds `and` tighter than `or`, so the outer condition evaluates as:

```
(field not in r) OR (is_hollow(r.get(field)) AND field not in special_set)
```

When a non-special field is *present* but *hollow* (e.g., `run_id: tbd` or `deliverable_id: none`), the outer condition is `True` (the hollow branch fires), but the inner guard `if field not in r` is `False` — so nothing is appended to `problems`. A receipt with every required field set to `"tbd"` will pass the field-presence gate entirely. Verified empirically:

```
r = {"run_id": "tbd", ..., "exit_code": 0, "strict_p3_candidate": True, "provider_limited_fallback": False}
check_fields(r) -> []  # should be ["missing-field: ... run_id"]
```

The correct structure is:

```python
for field in REQUIRED_RECEIPT_FIELDS:
    if field not in r:
        problems.append(f"missing-field: receipt {key} round={rnd} field={field}")
    elif field not in ("exit_code", "strict_p3_candidate", "provider_limited_fallback") and is_hollow(r.get(field)):
        problems.append(f"hollow-field: receipt {key} round={rnd} field={field}")
```

The issue is masked in the current fixture suite because no fixture uses hollow-but-present string fields; all fixtures either omit fields or use real values.

**F-2 (OBSERVE): `input_artifact_sha256` is not recomputed — it is a receipt-declaration-only field.**

The verifier recomputes `output_artifact_sha256` against the on-disk file. It does not recompute `input_artifact_sha256`. This is internally consistent: the verifier cannot know which input artifact the dispatch consumed. However, `dispatch-family-review.sh --append-receipt` (lines 1906–1909) writes `input_artifact_sha256: strip_sha_prefix(prompt_sha256)` — that is, the sha256 of the prompt body, not the "artifact under review (e.g., spec at B.1, implementation diff at D.2)" as the schema description states. This creates a semantic mismatch: adopters reading the schema expect the sha256 to bind to the spec/diff, but the auto-appender writes the prompt hash. Since the verifier does not check this value (only presence), the inconsistency is silent. Classified observe because the hash is still a meaningful consistency anchor (it binds the prompt bytes); however, the schema description should either be updated to say "sha256 of the full prompt as sent to the CLI" or the appender should accept an explicit `--input-artifact <path>` flag.

**F-3 (OBSERVE): `candidate_bases()` fallback to `cwd` may silently resolve the wrong inventory in multi-repo setups.**

`resolve_relative()` at line 289 falls through to `Path.cwd()` as a third candidate base if neither the manifest's directory nor the manifest's parent resolve the path. In a typical adopter layout this is benign, but if an orchestrator invokes `verify-lifecycle.sh` from an unexpected working directory, the inventory may resolve against the wrong tree without an error — only if neither of the first two candidates have the file does cwd get tried. Acceptable for local use, but worth a comment noting CI should invoke from the repo root.

**F-4 (OBSERVE): `--skip-dispatch-verification` warning is on stderr but is not suppressed by `>/dev/null 2>&1` in `verify-all.sh`.**

`verify-all.sh` runs lifecycle fixtures with `>/dev/null 2>&1`, so the `WARNING — --skip-dispatch-verification` message that `verify-lifecycle.sh` emits to stderr is silently discarded in the test run. This is a CI hygiene issue: the warning is intentional (it's telling operators not to use the flag in production CI), but `verify-all.sh` swallows it. If an operator checks `verify-all.sh` output for warnings, they won't see it. Not a correctness issue.

### dispatch-family-review.sh --append-receipt

**F-5 (SHOULD-FIX): `--append-receipt` always writes `round: 1`.**

Line 1898 of the receipt appender hardcodes `"round": 1`. The uniqueness check at line 1946 uses `key = (phase, role, family, 1)`, so a second dispatch for the same `(phase, role, family)` — which happens in multi-round review deliverables — is rejected with "receipt already exists; bump round or remove the prior entry." There is no `--round` flag on `dispatch-family-review.sh`. An orchestrator running a round-2 B.1 review cannot append the round-2 receipt without manually editing the inventory. The spec's round-handling section says "Strict-P3 requires a receipt for the LATEST round per `(phase, role, family)`. Earlier-round absence is non-fatal." For this to work naturally, the appender needs an `--round <n>` flag (optional, defaulting to 1). The current design forces hand-edits for multi-round deliverables, which undermines the automation story.

**F-6 (OBSERVE): Receipt `run_id` is `dispatch_id + "-" + lens`.**

Line 1803: `receipt_run_id="${dispatch_id}-${lens}"`. This produces run IDs like `issue-5-lifecycle-receipts-B.1-codex-alignment-alignment`. The double `-alignment` suffix is redundant and slightly noisy in diagnostic output. A minor naming issue — the uniqueness constraint is on the YAML key, not on `run_id`, so it is not a correctness defect.

### verify-d6-gate.sh

**F-7 (OBSERVE): `allow_warn` variable type is integer but compared as string `"1"` at line 298.**

```bash
allow_warn=0
...
if [[ "$allow_warn" == "1" ]]; then
```

In bash, `[[ 1 == "1" ]]` is true (no quoting difference), so this works. It is, however, inconsistent with the `strict_p3=0` / `"$strict_p3" == "1"` pattern used elsewhere in the same file. Harmless but slightly confusing.

**F-8 (OBSERVE): Python sub-process for `strict_p3` check does not receive `allow_warn`.**

The Python payload embedded in `verify-d6-gate.sh` at line 88 receives `$strict_p3` as `sys.argv[2]` but `allow_warn` is never passed to it. The Python payload handles the strict-P3 row presence check; the bash wrapper (lines 259–307) handles lifecycle delegation and passes `--allow-warn` to `verify-lifecycle.sh` correctly. This is architecturally correct (allow_warn does not affect the row-presence check), but a comment noting this intentional omission would improve readability.

### verify-all.sh

**F-9 (SHOULD-FIX): `verify-all.sh` exits non-zero due to pre-committed `status: failed` dispatch results.**

`verify-family-dispatch.sh` fails on three issue-5 dispatch result entries (`issue-5-lifecycle-receipts-B.1-gemini-adversarial`, `D.2-gemini-adversarial`, `D.5-gemini-verifier`) that are already committed to the branch with `result.status: failed`. These are real provider failures (gemini dispatch returned non-zero during the live review session). The spec's Acceptance Criterion 1 says "`bash scripts/verify-all.sh` passes." It does not currently pass. The failing entries are untracked (in `git status`) so they are from the current review session rather than the committed tree — but they are read by the verifier via the intent/result yaml files which ARE committed. This means any clone of the branch will see `verify-all.sh` fail on the dispatch check, which is a gate criterion violation regardless of whether the gemini failures are expected.

### llm-dev wrapper

The `verify-lifecycle` command implementation is clean: it delegates to `verify-lifecycle.sh --mode strict-p3` with optional `--allow-warn`, resolves the manifest path through `abs_path`, and the help text correctly distinguishes `verify` (manifest conformance) from `verify-lifecycle` (lifecycle execution proof). No issues.

### Manifest schema (deliverable-manifest.schema.yaml)

The `lifecycle_receipt_inventory_path` field is correctly typed, optional, and backward-compatible. The `p3_exception` schema is coherent. The v1.6.0 enum entry is properly added. No issues.

### Inventory schema (lifecycle-receipt-inventory.schema.yaml)

The schema is clean and additionalProperties: false closes the injection surface. `round` is optional with default 1. The `phase` pattern `^(B\.1|B\.2|D\.2|D\.5)$` is correct. The `role` enum correctly includes `verifier`. No issues.

### Doctrine / forbiddance (Template 07, README, framework.md, playbook.md)

All four documents have been updated to:
- Forbid D.6/merge/issue-closure/`llm-dev complete` claims without `strict_p3_review_complete` or named `provider-limited-review-exception`.
- Explicitly recast `verify-adopter.sh` as manifest-conformance-only with prominent caveat text.
- Add an honest provenance disclaimer (consistency-bound, not tamper-proof).

Template 07 correctly includes the machine-readable `Strict-P3 lifecycle receipts verified` row example at the bottom of the gate table. The `Strict-P3 lifecycle receipts (v1.6+, issue #5)` section correctly states the Reproduction column is NEVER executed via shell. The doctrine updates are precise and non-marketing.

## Blockers

- **PEER-1:** Hollow-field detection in `verify-lifecycle.sh` silently passes receipt entries with hollow-but-present required fields (e.g., `run_id: tbd`). The outer `if` condition enters on hollow, but the inner `if` only appends when the field is absent — so hollow-but-present fields generate no diagnostic. A receipt crafted with every required string field set to `"tbd"` passes the field-presence gate entirely. Fix: split into separate `missing-field` and `hollow-field` branches. See F-1 for corrected structure.

## Should-fix

- **PEER-SF-1:** `--append-receipt` hardcodes `round: 1` with no `--round` flag, making multi-round receipt automation impossible without manual inventory edits. For multi-round deliverables (the very case strict-P3 is meant to address), this undercuts the tool's usability. Add `--round <n>` with default 1. (F-5)
- **PEER-SF-2:** `input_artifact_sha256` in `--append-receipt` is silently aliased to `prompt_sha256`. The schema description says it is "sha256 of the artifact under review (e.g., spec at B.1, implementation diff at D.2)". Either update the schema description to match the implementation ("sha256 of the full prompt as sent to the CLI") or add `--input-artifact <path>` to compute the correct hash. Silent aliasing misleads adopters who consult the schema. (F-2)
- **PEER-SF-3:** `verify-all.sh` currently exits non-zero due to committed `status: failed` gemini dispatch results in the issue-5 review artifacts. The spec's AC-1 requires `verify-all.sh` to pass. The failing dispatch results should either be removed from the committed tree or the dispatch intent/result files updated to use allow-pending mode, so the suite is green for any clone of the branch. (F-9)
