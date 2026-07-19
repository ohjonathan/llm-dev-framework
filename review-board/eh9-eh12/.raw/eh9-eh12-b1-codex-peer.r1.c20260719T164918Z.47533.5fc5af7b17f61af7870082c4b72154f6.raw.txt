---
id: eh9-eh12-B.1-codex-peer
deliverable_id: eh9-eh12
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review

## Scope Checked

- Inspected the EH-9/EH-12 spec acceptance matrices and before/after proof, the deliverable manifest and gate prerequisites, both focused fixtures, the real `python_fixtures=()` block in `scripts/verify-all.sh`, the slice tracker, and issue #138.
- `python3 examples/eh9-first-party-round-trip-fixture.py` passed all eight assertions. It invokes the real `scripts/dispatch-family-review.sh` with `--cli-binary`, `--test-mode`, and `--append-receipt`, then invokes the real `scripts/verify-lifecycle.sh --mode provider-limited-fallback`. The produced receipt is plain first-party, its artifact hash matches both the actual artifact and dispatch result, the positive lifecycle verdict is `provider_limited_fallback_complete`, removing the receipt flips verification to exit 1, corrupting its artifact hash flips verification to exit 1 with `hash-mismatch`, and the fixture-only bypass remains guarded by exit 64 without `LLM_DEV_TEST_FIXTURE=1`.
- `bash examples/eh12-runner-order-fixture.sh` passed all eight assertions. The production loop retains the prior EH-1, EH-2, EH-5, EH-6, and EH-7 order and byte-identical headings, appends only EH-9, runs serially, and maps exit 0 to pass, exit 2 to `skipped[]`, and every other exit to `failed[]`. The regression extracts and executes the real loop body rather than maintaining a copy.
- Manifest schema validation and the exact-base changed-path scope gate both passed. The diff against `d0119453c30a8a395d7ea26e89d8e6581c2f2165` stays within declared allowed paths; dispatch, lifecycle/family verifiers, receipt and deliverable schemas, route trust/attestation/redaction helpers, templates, certification surfaces, and release surfaces are byte-unchanged. Shell/Python syntax checks and the seat-plan check also passed.
- The working tree has no tracked modifications; only review-local `.prompts/` and `.raw/` directories are untracked under the allowed `review-board/eh9-eh12/**` scope.

## Issues Found

1. The provider-limited board state is not internally consistent. `manifests/eh9-eh12.yaml` says the Gemini-harness-blocked composition was maintainer-authorized on 2026-07-19 and cites `review-board/eh9-eh12/lifecycle-review-held.md`, but that cited record still says the composition change is unauthorized, no reviewer was dispatched, and the board remains held. `docs/trackers/eh9-eh12.md`, `docs/logs/2026-07-18_eh9-eh12.md`, and `review-board/eh9-eh12/route-feasibility.md` repeat the obsolete held/unauthorized state. The held packet also pins the manifest blob as `73ab70ef...`, while the reviewed HEAD manifest is `23d79659...` after the fallback-composition commit. Reconcile these records and refresh the content anchor so the authorization reference actually supports the current warning-only board.
2. The blocked-seat metadata is not phase/role accurate. The manifest assigns Gemini `alignment` at B.1, `peer` at D.2, and `verifier` at D.5, but its single `harness_blocked_families[]` entry labels all three phases with `affected_role: alignment`. In addition, `provider_limited_review_exception.fallback_roles_used` claims alignment/peer/verifier were actually used even though `fallback_route` says the Gemini seats are left uncovered pending re-adjudication and no such fallback artifacts exist yet. Split or omit the misleading singular role and describe only fallback roles actually supplied; keep the uncovered seats explicitly warning-only.

## Verdict

Request changes

The EH-9 and EH-12 implementation itself is focused, mechanically non-vacuous, and green, with no frozen-surface scope creep. The lifecycle metadata must be reconciled before approval because its current authorization, role-coverage, and content-address claims contradict the board being run.
