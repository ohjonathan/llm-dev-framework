---
id: log_20260713_i198-remediation-implementation-handback
type: log
status: complete
event_type: fix
source: codex
branch: main
created: 2026-07-13
---

# i198-remediation-implementation-handback

## Summary

Authored and linted the `i198-remediation` kickoff, routed one fresh Claude
implementation session in the dedicated `wt-i198-remediation` worktree based
directly on `origin/main@5bdace4d`, adjudicated the implementation, corrected
one vacuous negative fixture through the same Claude session, and returned
draft PR #223 at `ff20eb900e08370999d4a1b383134a98293335b2`.

The implementation is ready, but it is neither certified nor merge-authorized.
No board was dispatched because the maintainer's substrate ruling records the
Codex/GPT seat as quota-exhausted until 2026-07-19. The strict-sequential gate
remains occupied pending the maintainer's explicit advisory-merge versus
post-quota strict-board choice.

## Goal

Repair the shipped AGY input-provenance defect without weakening genuine
startup-auth detection, add both mandatory regression directions, reject
nonexistent full target-SHA citations for new lifecycle evidence, and return a
truthful draft PR under the current three-seat constraint.

## Root Cause

The AGY health classifier admitted every completed dispatch stdout into
startup-auth vocabulary matching. For an AGY review, stdout is the completed
review prose, so a valid response discussing `auth unavailable` or
`auth-unavailable` could classify itself as an auth failure even with empty
stderr, ordered log recovery, and a completed response stream.

Separately, the lifecycle verifier did not validate a present
`review_target_commit`. The earlier i198-readj wave therefore preserved a
40-hex value that did not identify an existing commit.

## Fix Applied

- `agy_classify_streams` now accepts explicit stdout provenance. Only the
  wrapper-proven literal `completed-response` removes stdout from startup-auth
  matching; default and unknown provenance stay fail-closed and all existing
  vocabulary remains unchanged.
- The dispatch wrapper derives completed-response provenance from its own exit
  and substantive-output boundary and applies it consistently to both AGY auth
  classification paths.
- Production-entry fixtures prove a real stdout-only startup auth failure still
  yields `auth-unavailable` and a completed review containing both auth terms
  does not.
- `verify-family-dispatch.sh` now requires a present target citation to be an
  exact 40-hex commit that resolves in the adopter repository. Omission remains
  valid for legacy evidence; historical receipts and intents were not edited.

## Key Decisions

- Fixed diagnostic input provenance, not the true-positive auth patterns.
- Kept default/unknown provenance eligible so older callers fail closed.
- Used wrapper-owned completion facts rather than a model-authored claim or an
  environment override.
- Corrected the initial stdout-only fixture after Meta showed its log also
  carried auth vocabulary. The final fixture has empty stderr and an auth-free,
  nonempty log, directly compares eligible versus completed-response behavior,
  and fails under a mutation that drops stdout eligibility unconditionally.
- Withheld B.1, D.2, D.5, post-board falsification, and D.6 rather than create a
  partial wave or claim strict P3 without three real countable seats.

## Alternatives Considered

- Weaken or delete auth-vocabulary patterns: rejected because it would regress
  real startup failure detection and violate the no-silent-no-op rule.
- Treat every exit-zero stdout as completed response: rejected because
  non-substantive/error-shaped output must remain startup-diagnostic input.
- Dispatch only AGY and GLM while Codex is exhausted: rejected because it cannot
  certify strict P3 and would create a knowingly partial board.
- Merge now under the #205/#219 advisory precedent: left to the maintainer; no
  merge authorization was supplied for PR #223.
- Wait to author any fix until quota recovery: rejected by the maintainer's
  instruction to implement now and choose the certification path at handback.

## Impacts

- Draft PR #223 is open, draft, mergeable, and pinned to the pushed head
  `ff20eb90`; its 11 changed paths are all within the kickoff scope.
- Genuine AGY startup auth failures remain detectable while completed review
  prose no longer self-classifies through the auth vocabulary path.
- New verification can mechanically refuse nonexistent target commits without
  restamping historical evidence.
- Issue #198 remains open. Move 3 has not started. The next action requires an
  explicit maintainer choice between advisory merge with D.6 withheld and a
  held three-seat board after quota and provider health recover.
- Exact status:
  `HALTED: capability-mismatch — i198-remediation implementation ready; certifying board held for maintainer path selection and three-seat availability; strict P3 not certified; B.1/D.2/D.5/post-board falsification/D.6 withheld; #198 remains open`

## Testing

- Kickoff Worktree Isolation + 10/10 lint: passed.
- Shell syntax for all three changed shell surfaces and Python compilation:
  passed.
- AGY provenance fixture, exact-target-commit fixture, schema validation,
  11-path scope check, historical-byte checks, and `git diff --check`: passed.
- The corrected stdout-only fixture was mutation-tested and failed when stdout
  auth eligibility was removed unconditionally.
- Independent final `bash scripts/verify-all.sh`: passed; only the normal opt-in
  NeuralWatt/OpenCode live probe skipped.
- At this implementation-handback checkpoint, the branch and remote both
  resolved to `ff20eb900e08370999d4a1b383134a98293335b2`; the dedicated
  worktree was clean.
