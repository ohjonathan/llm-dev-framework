---
id: v1-9-2-fallback-hash-binding-D.2-codex-peer
deliverable_id: v1-9-2-fallback-hash-binding
phase: D.2
role: peer
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.2
---

# D.2 codex peer review — v1.9.2 fallback hash-binding

## Strengths
- The new `v1_9x_fallback_fixtures` loop in `verify-all.sh` exercises fallback verification without `--skip-dispatch-verification`, closing the previous coverage blind spot.
- The new artifact-mismatch fixture preserves a valid receipt artifact hash while mutating only the dispatch-result entry, which targets the intended binding path cleanly.
- The expected and covering hash-binding blocks reuse the existing diagnostic names and problem-append style instead of introducing fallback-specific aliases.
- The code uses existing helpers (`normalize_sha`, `Path`) and keeps the fallback status set explicit.

## Concerns
- F1 — scripts/verify-lifecycle.sh:1609 Missing/invalid dispatch-result binding fields are treated as “no comparison,” not failure. In both the expected block and covering block, `normalize_sha(...)` returning `None` for a missing, empty, malformed, or YAML-coerced dispatch-result hash causes the guarded comparisons (`if r_artifact_hash and e_artifact_hash ...`) to skip silently. A status-complete dispatch-result entry can therefore omit `artifact_sha256`, or carry an unquoted all-zero numeric value parsed by YAML as `int(0)`, and still pass if the path basename is unchanged. This leaves the fallback receipt not actually hash-bound to the dispatch result. Recommended fix: after status acceptance, require dispatch-result `prompt_sha256` and `artifact_sha256` to normalize successfully when the receipt has those fields, require a non-empty string `artifact_path`, and append existing `dispatch-*-hash-mismatch`, `dispatch-artifact-path-mismatch`, or `dispatch-entry-not-found` diagnostics when the dispatch-result side is missing or invalid. Apply the same helper at `scripts/verify-lifecycle.sh:2326`.
- F2 — scripts/verify-lifecycle.sh:1593 Non-string YAML scalars can raise uncaught `AttributeError` instead of producing diagnostics. `status_value = (matching_fp.get("status") or "").strip()` and similar `.strip()` calls on dispatch-result fields assume string values; a YAML scalar such as `status: 1` exits via traceback rather than the problem-append pattern. Recommended fix: add a small string-normalization helper for dispatch-result scalar reads and route non-string status values to the existing `dispatch-entry-not-found` diagnostic in both blocks.
- F3 — scripts/verify-lifecycle.sh:1552 Expected-loop matching is not consistent with the covering-loop selector. The covering loop does exact dispatch-id, then legacy prefix fallback, then family/role fallback; the expected fallback branch does exact dispatch-id, then immediately family/role fallback. In a multi-entry result file this can bind an expected fallback receipt to a less-specific family/role entry while a covering receipt would choose the longest prefix match. Recommended fix: factor the dispatch-result entry lookup and use the same exact/prefix/family-role order for strict, expected fallback, and covering fallback paths.

## Verdict
reject. The main binding check still accepts missing or YAML-coerced dispatch-result hashes, so the slice does not fully close the fallback hash-binding correctness gap.