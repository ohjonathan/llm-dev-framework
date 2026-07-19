---
id: eh9-eh12-D.2-claude-peer
deliverable_id: eh9-eh12
phase: D.2
role: peer
family: claude
evidence_labels_used: [static-inspection]
self_review: true
advisory_only: true
covers_blocked_family: gemini
status: completed
---

# D.2 Claude Advisory Peer Review (covering blocked Gemini)

## Peer Assessment

Ran both fixtures live; both pass cleanly (exit 0):

- `python3 examples/eh9-first-party-round-trip-fixture.py` — all 8 assertions PASS, including both negative controls (missing-receipt, corrupted-hash) and the `LLM_DEV_TEST_FIXTURE=1` bypass-guard check.
- `bash examples/eh12-runner-order-fixture.sh` — all 8 assertions PASS (static array order/labels, exit-2 skip branch, no-concurrency check; dynamic heading-order and exit-code routing over synthetic 0/2/5 fixtures).

Fixture exercises real entrypoints, not a mock: EH-9 shells out to `scripts/dispatch-family-review.sh` (via `--cli-binary`+`--test-mode`, the R-8-designed path) and `scripts/verify-lifecycle.sh` (`--mode provider-limited-fallback`), asserting mutual sha256 binding across artifact/result/receipt rather than trusting return codes alone. The plain-first-party claim is checked structurally (absence of the 7 router/attestation keys), not asserted.

EH-12 regression extracts the loop body verbatim from `scripts/verify-all.sh` (via `awk`/literal-substring match) and executes it, rather than hand-copying a replica — so it can't drift silently from the real runner. Order/label assertion against the actual `python_fixtures=()` array confirms EH-1/2/5/6/7 migrated byte-identical and EH-9 appended after EH-7, matching the spec's before/after table.

Scope check against `docs/specs/eh9-eh12-spec.md`'s frozen list: `git diff main` is empty for `dispatch-family-review.sh`, `verify-lifecycle.sh`, `verify-family-dispatch.sh`, and all three `_lib/route_*.py` files — no frozen-surface edits. `verify-all.sh` diff is confined to exactly one contiguous hunk (56 additions / 47 deletions), consistent with the spec's mechanical before/after proof. Other changes fall within allowed paths (`examples/`, `docs/`, `review-board/eh9-eh12/`).

`verify-all.sh` loop correctly treats `provider-limited-fallback` as warning-only: the EH-9 fixture's own manifest sets `strict_p3_certified: false` and carries an explicit caveat that this can't be marketed as strict closure; nothing in the runner or fixture elevates it beyond that.

## Issues (if any)

None blocking. One observation, non-blocking: the exit-2 (honest skip) branch in the migrated loop is dormant for EH-1/2/5/6/7 by design (spec states this explicitly as a zero-behavior-change side effect of unification) — confirmed consistent with spec intent, not a defect.

## Verdict

Approve

Advisory-only, non-countable: stands in for the harness-blocked Gemini D.2 peer seat pending re-adjudication when AGY ≥1.1.1 is restored.
