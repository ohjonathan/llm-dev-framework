---
id: log_20260705_v2-wave-4-c4-shadow-equivalence-spine-built-c1-c3
type: log
status: active
event_type: feature
source: claude-code
branch: chore/ontos-archive-wave4
created: 2026-07-05
---

# v2 Wave-4 C4 shadow-equivalence — spine built (C1+C3+C4); Board-E strict-P3 + PR-168 D.4 fix

## Summary

Per-wave Orchestrator session for v2 Wave 4 (shadow-equivalence capstone, V2-C4). Built the SC-4 comparison harness proving the emitter's shadow projection **==** artifact reconstruction over a fixture corpus, bound exactly to the frozen S5 protocol; drove it through Board E (strict-P3, 3-family) and the D.6 gate; then handled a post-merge-review P1 and a re-certification. **On merge of #168 the spine is built: C1 (#118) + C3 (#160) + C4 (#168).** Merge order: #167 (Wave-4 orchestrator prompt + Q6 addendum-2) then #168 (C4). Reconstruction stays scheduling-authoritative — C5 remains deferred and was never pre-blessed.

## Implementation

**Deliverable (bound to frozen S5):** `scripts/_lib/shadow_equivalence.py` — field-equal-over-JCS-canonical comparator (S5 §4.1, re-implemented idiom, not `canonical_preimage_bytes`), fail-closed divergence classifier (§4.3), SC-2 read-only report wall (§4.4), harness-owned `compare_run` deriving `shadow_projection` + `classify_run`. Corpus `examples/v2-wave4-c4-shadow-equivalence-fixtures/` — 9 S5 §4.2 rows with **hand-authored independent golden projections** (all four S1 recovery classes; `route_resolution_id` exercised on a passing fixture). Test suite + credential-free `scripts/verify-c4-shadow-equivalence.sh` (registered in `verify-all.sh`).

**Key decisions / learnings:**
- **Reconstruction-source spec-defect gate:** no artifact-reconstruction engine exists and S5 forbids building one; adopted the fixture-supplies-reconstruction reading (each fixture = store-seed → real `shadow_projection`; independent hand-authored golden), with the S5 §3 spec-defect halt as the fallback (not triggered — the compared field subset is trivially constructible).
- **Pre-board adversarial review earned its keep:** caught a same-source vacuity (reconstruction re-derived from store-seed events via a transform mirroring the projection — the RP-3 Falsifier-B class), a `route_resolution_id` coverage hole, and a `recovery_states`-omission fail-closed gap, all fixed before Board E.
- **Board E:** B.1 (design-vs-S5) + D.2 (code) + D.5 (verify), 3-family (codex + gemini-AGY + attested-glm; anthropic excluded), unanimous 9/9 Approve, no D.4 round.
- **Two attested-GLM Board gotchas** (saved to memory): long deliverable_id → GLM `dispatch_id` ≥32 chars trips route-redaction at cert (re-keyed `v2-wave4-c4-shadow-equivalence` → `v2-c4-shadoweq`); GLM narrates on multi-read/D.2 dispatches + pastes long identifiers (hardened prompts: preflight facts + silent minimal reads + no-token->24-chars).
- **Post-merge-review P1 (the headline lesson):** the PR #168 cross-provider review (codex) caught a `recovery_states={}` fail-closed bypass the board AND my pre-board pass both missed — `{}` is falsy so `if recovery_states:` silently skipped coverage, letting a byte-equal terminal-unrecoverable store pass. Fixed by enforcing per-run recovery coverage (raise on any missing run; `{}` only for a no-run comparison), then **re-ran D.2 + D.5 3-family on the fixed tree** to re-certify (B.1 stood). Durable lesson: the board is necessary but not sufficient — unstructured, un-preflighted, adversarial PR review catches what the leading/confirm-framed board misses; promote every catch into a permanent regression fixture.

## Testing

Full strict-P3 chain, re-verified from the committed tree after the D.4 fix: `verify-family-dispatch --require-complete --manifest` on B.1/D.2/D.5 (exit 0 each); `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`; `verify-d6-gate --strict-p3 --manifest` exit 0 (8 gate rows PASSED). Fixture suite 209 checks green; `verify-c4-shadow-equivalence.sh` exit 0 (deterministic, credential-free). Frozen contracts byte-unchanged (`route_trust.py`, `strict_p3_core`, run-state store/schema/recovery, S1–S5 specs). `verify-all` note: the C4 leg is deterministic-green; two live/local-state legs (neuralwatt live-probe, strict-p3-attestation-fixture) are environment-dependent and fail on origin/main too, untouched by C4 → no regression; the attestation-fixture cross-env non-determinism spun out as a separate triage task.

## Documentation

Board E artifacts under `review-board/v2-c4-shadoweq-*` (manifest, B.1/D.2/D.5 intents, 9 prompts, 9 family verdicts + 3 canonical consolidations, D.6 final-approval, 9-receipt inventory, committed `.raw`/`.route-attestation`/`.prompts` sidecars, D.4 fix-summary). Tracker `docs/v2/trackers/implementation.md` V2-C4 row records the re-certified verdict. Runbook `docs/v2/orchestrator-prompts/wave-4-shadow-equivalence.md` + Q6 ruling `docs/v2/v2-addendum-2-q6-vsm-ownership-ruling.md` landed via #167. **Merged: #167 then #168 → origin/main `23ed1636`. Spine built.**
