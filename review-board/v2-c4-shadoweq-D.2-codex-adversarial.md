---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-c4-shadoweq
status: completed
---

## Findings

No blocking findings.

- S5 §4.1 is satisfied: comparator uses exactly `run_id`, `sequence`, `event_type`, `emitted_at`, plus optional `dispatch_id`, `attempt_id`, `route_resolution_id`; rejects null optionals and extra fields; sorts by `(run_id, sequence)` before canonical JSON comparison. See [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:95) and [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:432).

- S5 §4.5 non-vacuity is satisfied. Passing fixture goldens are hand-authored literals, not a shared `events -> projection` transform; the only loop over `store_seed["events"]` is store seeding. The live negative control differs in `route_resolution_id`: store has `rr0`, reconstruction has `rr-DIVERGENT`. The comparator reports that selected-field mismatch as a `blocker`, and the tests assert it is the sole named blocker.

- S5 §4.3 fail-closed behavior is present: selected fields cannot be recorded deltas, unknown recovery classes block, malformed projection inputs raise, and byte divergence without a classified blocker is converted to `unclassified-byte-divergence` with `blocker`.

- S5 §4.4 wall is intact: the comparator only reads `shadow_projection` / `classify_run`, emits a plain `ComparisonReport`, carries no `evidence_trust_tier`, creates no receipt evidence, and keeps reconstruction scheduling-authoritative until C4 pass plus separate C5 approval.

- Scope check: no frozen trust/store/recovery/schema module appears in `git diff --name-only`; current diffs are review-board prompt/receipt files only.

## Verification

- `python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py` passed.
- `bash scripts/verify-c4-shadow-equivalence.sh` passed.

## Verdict

Approve

C4 is correct against frozen S5 §§4.1-4.5 and is non-vacuous.
