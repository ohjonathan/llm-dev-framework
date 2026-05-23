---
id: v1-9-2-fallback-hash-binding-D.2-codex-alignment
deliverable_id: v1-9-2-fallback-hash-binding
phase: D.2
role: alignment
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.2
---

# D.2 codex alignment review — v1.9.2 fallback hash-binding

## Spec-to-implementation map
- Spec §4 hash-binding rule: confirmed-matched. `verify-lifecycle.sh` implements status, prompt hash, artifact hash, and artifact basename binding in the fallback branch and mirrors it in the covering-receipt loop.
- Spec §4 status enum: confirmed-matched. Accepted statuses are exactly `completed`, `provider-limited-fallback-complete`, and `operator-judged-fallback-complete`; unknown status emits `dispatch-entry-not-found`.
- Spec §4 diagnostics: confirmed-matched. Implementation reuses `dispatch-prompt-hash-mismatch`, `dispatch-artifact-hash-mismatch`, `dispatch-artifact-path-mismatch`, and `dispatch-entry-not-found`.
- Spec §5 `verify-all.sh` loop: confirmed-matched. The `v1_9x_fallback_fixtures` loop runs without `--skip-dispatch-verification` and covers the v1.9.1 positive, four v1.9.1 negatives, and the new v1.9.2 negative.
- Spec §6 fixture set: confirmed-matched. The fallback manifest set is 1 positive + 5 negatives = 6 total, and the new artifact-mismatch fixture mutates dispatch-result `artifact_sha256` and `artifact_path` while the receipt still references the real artifact.
- Spec §10 supersession: confirmed-matched. The strict dispatch verifier remains unchanged, and the v1.9.1 fallback routing plus dispatch-method consistency behavior is carried forward.
- Manifest G-test-3 / G-test-4: confirmed-matched. G-test-3 returns `2`; G-test-4 returns `1`; both are achievable.
- Live docs: drift-found. The landed behavior is described correctly, but several docs use the wrong loop identifier spelling.

## Drifts
- F1 — `manifest/v1.9.2-fallback-hash-binding.yaml:50 | spec §4/§8` stale cardinality assertion. The assertion greps for `fallback-dispatch-artifact-hash-mismatch` or `fallback hash-binding (v1.9.2)`, but the implementation correctly avoids the new fallback-specific diagnostic and does not contain that exact comment phrase, so the assertion currently returns `0`. Recommended reconciliation: update the assertion to match `dispatch-artifact-hash-mismatch` or the actual v1.9.2 binding comment.
- F2 — `CHANGELOG.md:53`, `ROADMAP.md:60`, `framework.md:1743`, `framework.md:1776`, `docs/specs/v1.8-provider-limited-fallback-spec.md:417 | spec §5` loop identifier typo. Live docs refer to `v1.9.x_fallback_fixtures`, but the spec and implementation use `v1_9x_fallback_fixtures`. Recommended reconciliation: rename those doc references to `v1_9x_fallback_fixtures` or phrase them as the human-readable “v1.9.x fallback fixture loop.”

## Verdict
approve-with-fixes. The implementation matches the v1.9.2 behavioral spec; remaining drifts are non-blocking manifest/doc naming and grep consistency issues.