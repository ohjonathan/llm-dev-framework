---
id: i198-remediation-B.1-codex-peer-r1
deliverable_id: i198-remediation
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review

## Scope Checked

Reviewed frozen target `4fdca00411f35fea1c1a2f801fefdf8b9e05076c` against routed base `5bdace4daf36ddb510cca20c65209dafc80f41fd` using commit-scoped `git show`, `git diff`, and `git grep`. Packet-child changes were excluded.

Inspected every requested document, implementation branch, fixture, schema, and registration. All 17 target-changed paths are manifest-allowed and none intersects a forbidden path.

After proving the focused implementation and fixture worktree bytes matched the target, directly ran:

- `examples/v1_10_0-agy-substrate-fixture.py` — passed
- `examples/i198-remediation-target-commit-fixture.py` — passed
- `examples/lifecycle-receipt-artifact-source-fixture.py` — passed

## Completeness and Quality

The direct F35-shaped stdout path is coherent: only exit-zero, verdict-shaped output receives `completed-response`; default and unknown provenance remain fail-closed; stderr, unrecovered logs, preflight, and unchanged three-argument callers remain auth-eligible. The existing stdout-only, stderr, log, precedence, and preflight cases passed.

Commit resolution correctly uses `rev-parse --verify --quiet <sha>^{commit}` plus equality checking. Receipt parity adds exactly the two authorized values, with both positives and unknown/case-variant negatives passing as intended.

The passing fixtures do not cover the blockers below.

## Issues Found

1. **Blocking — multiplexed AGY completions retain the original false positive.** `agy_stdout_provenance` recognizes only raw stdout that is already F35-shaped (`scripts/dispatch-family-review.sh:2943`). The supported transcript-final route deliberately has planner prose before its valid terminal response (`examples/v1_10_0-agy-substrate-fixture.py:432`, `:1560`). Fatal classification runs at `scripts/dispatch-family-review.sh:3524` before transcript recovery, while recovery requires exit zero at `:3798`. Therefore auth vocabulary in a valid multiplexed terminal review sets `auth-unavailable`, changes the exit to nonzero, and prevents recovery. Add an end-to-end transcript-final/auth-prose case and classify against the securely separated terminal/startup channels.

2. **Blocking — the exact target guard has present-value bypasses.** At `scripts/verify-family-dispatch.sh:1680`, `intent.get(...)` conflates an omitted key with an explicitly present YAML null, so `review_target_commit: null` bypasses validation. Validation of `.strip()` at `:1682-1689` also accepts quoted surrounding whitespace despite the exact-40-hex contract. Distinguish key absence from a present value, validate the raw string with full matching, and add null and whitespace negatives.

3. **Test gap — generic matcher protection is not mutation-sensitive.** The completed-response fixture contains `auth unavailable`, `auth-unavailable`, and “auth failure” (`examples/v1_10_0-agy-substrate-fixture.py:340`), none of which matches the generic `AGY_AUTH_PATTERN` at `scripts/dispatch-family-review.sh:2925`. Removing the generic stdout suppression at `:2961-2966` would leave this fixture green. Add a generic-only phrase such as `login required` and a production-bound counterfactual assertion.

4. **Contract inconsistency — the kickoff contradicts the target.** `docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md:235-252` still calls itself byte-identical to routed commit `89b98067` and limits scope to an “exact” surface that omits the receipt schema and parity fixtures. The target modifies that handoff, while the manifest allows those omitted paths. The amendment at `:41-56` says every other scope boundary remains binding. Update the exact path lists and remove or qualify the stale byte-identity rule.

## Watch-item re-attestation

BREACHED

Auth vocabulary, precedence, ordered recovery, auth-login guidance, three-argument preflight behavior, strict roster, historical evidence, no-fallback policy, narrow two-value schema addition, and open issue status remain intact. However, the watch item’s exact full-commit guard is bypassable by a present null or whitespace-normalized value, and the completed-response repair does not cover the supported multiplexed transcript-final channel.

## Verdict

Request changes

Close the multiplexed-response hole, make present `review_target_commit` values strictly canonical, add mutation-sensitive coverage, and reconcile the kickoff scope contract before B.1 approval.
