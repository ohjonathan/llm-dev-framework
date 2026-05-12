---
id: issue-5-lifecycle-receipts-D.2-claude-sonnet-peer
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: peer
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
provider_limited_fallback: true
strict_p3_gap: "Agent-tool subagent dispatch on this host (claude CLI realpath basename 2.1.138 fails the wrapper allowlist). No wrapper intent/result pair exists; cited dispatch_intent_path and dispatch_result_path on the eventual receipt are placeholders for the warning-only branch."
---

# Peer review — issue-5-lifecycle-receipts D.2 (claude-sonnet)

## Summary

The implementation is substantive and architecturally coherent. The core invariants (author-family exclusion, adversarial provider-distinct, hash binding, strict/fallback consistency, dispatch-bundle attestation) are wired correctly, and the fixture suite covers the meaningful error paths. Three craft issues warrant a send-back: one is a logic bug that causes hollow field values to silently pass validation, one is an ordering bug in the `--append-receipt` lock block that breaks new inventory paths in a new directory, and one is a test-coverage gap where the `verify-d6-gate.sh --strict-p3` fixture in `verify-all.sh` never exercises the full lifecycle delegation path. The remaining findings are should-fix polish items.

## Findings

### F-1 — BLOCKER: Hollow field values bypass validation in `verify-lifecycle.sh` (lines 494-498)

The field-presence check at line 495 has a Python operator-precedence bug. The intended logic is "flag field if it is absent OR (is hollow AND not a special type)." The actual expression is:

```python
if field not in r or is_hollow(r.get(field)) and field not in ("exit_code", ...):
```

Python binds `and` tighter than `or`, so this parses as:

```python
if (field not in r) or (is_hollow(r.get(field)) and field not in ("exit_code", ...)):
```

When the outer condition is true because of the `is_hollow` branch (field IS in the receipt but has value `"tbd"`, `"none"`, `None`, etc.), control falls into the `if` body where the inner guard `if field not in r` is False. No diagnostic is appended. Fields like `run_id: none`, `output_artifact_path: tbd`, `transcript_or_log_path: n/a` would all silently pass the hollow check — exactly the kind of placeholder value that a partially-generated receipt might contain. This partially voids the purpose of `is_hollow`. The fix: either flatten the two `if` levels into a single condition, or append the `missing-field` diagnostic unconditionally when the outer if fires (with a clearer message for the hollow case).

### F-2 — BLOCKER: `mkdir -p` occurs after lock acquisition in the `--append-receipt` block (lines 1833-1856)

The lock file is written to `$append_receipt.lock`, which sits in the same directory as the inventory file. The `acquire_inv_lock` function (lines 1834-1849) tries `echo "$$" > "$inventory_lock"` with `set -C` (noclobber) and `2>/dev/null`. If the parent directory does not yet exist, this write fails silently — the function spins 50 times at 0.1 s each, then returns 1, and the script exits with "could not acquire receipt-inventory lock." The `mkdir -p "$(dirname "$append_receipt")"` on line 1856 comes after lock acquisition. For any new inventory path whose parent directory doesn't pre-exist, the first `--append-receipt` call fails. The fix: move the `mkdir -p` call to before `acquire_inv_lock`.

### F-3 — BLOCKER: `verify-all.sh` `--strict-p3` fixture never exercises the lifecycle delegation path

The `d6_strict_fixtures` array in `verify-all.sh` (lines 203-227) passes `--strict-p3` to `verify-d6-gate.sh` without `--manifest`, and the fixture file `d6-strict-fixture-passing.md` contains no `deliverable_manifest_path` frontmatter field. This means `verify-d6-gate.sh` takes the soft-pass branch (line 306: advisory echo, then implicit exit 0) and the lifecycle delegation (`bash "$lifecycle_script" ...`) is never reached. The `verify-all.sh` test records PASS for `--strict-p3` mode, but zero of the receipt-validation invariants in `verify-lifecycle.sh` are exercised through this path. The fix: either add `deliverable_manifest_path` to `d6-strict-fixture-passing.md` and pass `--skip-dispatch-verification` in the `verify-all.sh` invocation, or add a dedicated fixture entry that uses `--manifest` explicitly.

### F-4 — Should-fix: `verify-d6-gate.sh --strict-p3` soft-pass without manifest exits 0 with no signal

When `--strict-p3` is given but neither `--manifest` nor `deliverable_manifest_path` in frontmatter is present, the script prints an advisory and exits 0 (implicit at EOF, line 307). This is a footgun: a user who runs `verify-d6-gate.sh --strict-p3 <file>` and gets exit 0 reasonably concludes the strict-P3 check passed. The script comment and the `--help` text don't surface this limitation. The soft-pass makes sense as a progressive-adoption affordance, but it should: (a) emit the advisory to stderr, not stdout, (b) exit with a dedicated non-zero code (e.g., 3 = "partial check only") or document exit-2 (SKIP) as the appropriate signal, and (c) make the `--help` text describe the manifest-required constraint explicitly.

### F-5 — Should-fix: `--append-receipt` hardcodes `round: 1` with no `--round` flag

The dispatch append block writes `"round": 1` unconditionally (line 1898) and refuses to append if a `(phase, role, family, round=1)` tuple already exists ("bump round or remove the prior entry"). There is no `--round <n>` flag. For deliverables that go through multiple review rounds (the spec's own `framework-integrity-remediation r1..r9` example), a user running round-2 dispatches with `--append-receipt` will get a hard refusal with no mechanical path to supply the correct round. The fix: add `--round <n>` to the flag set and pass it through to the Python receipt writer (defaulting to 1 for backward compatibility).

### F-6 — Should-fix: `is_hollow` shadow on `prompt_sha256` / `input_artifact_sha256`

These fields are in `REQUIRED_RECEIPT_FIELDS` and validated for presence. The `normalize_sha` function exists and is applied to `output_artifact_sha256`, but `prompt_sha256` and `input_artifact_sha256` are not normalized or format-validated. A value of `0000...0001` (not 64 hex chars) passes presence, the hollow check is broken (F-1), and no further validation fires. A placeholder 1-digit value appears in `receipts-fallback-as-strict.yaml` (line 13: `prompt_sha256: 1`). While the spec explicitly notes these fields are not verified against files, the format should at least be validated via `normalize_sha` to catch clearly synthetic values. The `receipts-fallback-as-strict.yaml` fixture itself is testing a different invariant (strict_p3_candidate inconsistency), so the 1-digit SHA doesn't mask the intended test, but it can set a bad pattern for production receipts.

### F-7 — Observation: `fallback_seen` and `p3_exc_problems` diverge in the `if problems:` branch

When receipt validation finds non-fallback problems (e.g., a hash mismatch) AND some receipts are also marked `provider_limited_fallback=true` with an invalid `p3_exception`, the `if problems:` branch (line 751) emits `review_pending` and exits without mentioning the `p3_exc_problems`. The operator gets one set of diagnostics and has to re-run to discover the p3_exception defects. This is not a correctness issue (the exit code is correct: 1), but the error output is incomplete. Should-fix: when `problems` is non-empty and `p3_exc_problems` is also non-empty, append the p3_exception diagnostics to the problems list before emitting.

### F-8 — Observation: `set -uo pipefail` (no `-e`) in `verify-lifecycle.sh` vs `-euo pipefail` in siblings

`verify-lifecycle.sh` deliberately omits `-e` (all exits are handled explicitly via `sys.exit` from Python). This is internally consistent, but it means an unexpected bash error before the `python3 - ...` heredoc invocation (e.g., `here=` path resolution failing) would silently continue. Low probability but worth a brief comment explaining the omission is intentional.

## Blockers

1. **F-1** — `is_hollow` hollow-field detection never fires for fields that are present but hollow. Any receipt with `run_id: none`, `output_artifact_path: tbd`, etc. passes validation.
2. **F-2** — `mkdir -p` happens after `acquire_inv_lock`; new inventory directories cause lock failure and exit 1 on the first `--append-receipt` call.
3. **F-3** — `verify-all.sh` `--strict-p3` fixture exercises only the row-presence check in Python; the full `verify-lifecycle.sh` delegation path is never reached in CI.

## Should-fix

- **F-4** — `verify-d6-gate.sh --strict-p3` without `--manifest` exits 0 with advisory on stdout; should exit a non-zero "partial check" code and document the behavior in `--help`.
- **F-5** — No `--round <n>` flag in `--append-receipt`; second-round dispatches fail hard with a manual-edit requirement and no path forward.
- **F-6** — `prompt_sha256` / `input_artifact_sha256` are not format-validated via `normalize_sha`; placeholder 1-digit values in fixtures normalize as valid.
- **F-7** — When `problems` and `p3_exc_problems` are both non-empty, `p3_exc_problems` are silently dropped from the error output.
- **F-8** — Deliberate omission of `-e` in `verify-lifecycle.sh` should be documented with a brief inline comment.
