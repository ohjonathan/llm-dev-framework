---
id: v1-9-2-fallback-hash-binding-D.4-fix-summary
deliverable_id: v1-9-2-fallback-hash-binding
phase: D.4
role: implementation-author
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.2
---

# D.4 fix summary — v1.9.2 fallback hash-binding

## Scope (per D.3 verdict)

D.4 closed three D.2 blockers and one organic should-fix, and deferred two should-fixes to v1.9.3 with retro note.

| Finding | Source | Severity | D.4 disposition | Evidence |
|---|---|---|---|---|
| F1-PEER / F1-ADV | peer + adversarial (same root) | blocker | **FIXED** | new fixture pins regression; vector (d) flips EXIT 0→1 |
| F2-PEER (AttributeError) | peer | should-fix | **FIXED** organically via F1 fix | `isinstance(..., str)` gates now in place |
| F1-ALIGN (stale grep) | alignment | blocker | **FIXED** | new grep pattern matches `FALLBACK_STATUSES` constant |
| F2-ALIGN (doc typo) | alignment | blocker | **FIXED** | `v1.9.x_fallback_fixtures` renamed to `v1_9x_fallback_fixtures` across 4 docs |
| F3-PEER (lookup consistency) | peer | should-fix | DEFERRED to v1.9.3 | retro note added |
| F2-ADV (extra-entry order) | adversarial | should-fix | DEFERRED to v1.9.3 | retro note added |

## Per-finding fix detail

### F1-PEER + F1-ADV (BLOCKER → FIXED)

**Diagnosis.** The v1.9.2 first cut used the guard pattern

```python
if r_artifact_hash and e_artifact_hash and r_artifact_hash != e_artifact_hash:
    problems.append("dispatch-artifact-hash-mismatch: ...")
```

which silently short-circuits when `normalize_sha(matching_fp.get("artifact_sha256"))` returns `None`. `normalize_sha` returns `None` for: missing fields, empty strings, non-string YAML scalars, values that don't match `SHA_RE`. Same shape for the prompt-hash check. The `.strip()` calls on `status` and `artifact_path` had a parallel silent-string-only assumption.

**Fix (`scripts/verify-lifecycle.sh`, both expected loop ~:1563 and covering loop ~:2290).** Inverted the guard. When the receipt has a binding field, the dispatch-result side MUST present a normalizable counterpart; otherwise surface `dispatch-entry-not-found` (existing diagnostic, no new name per v1.9.1 D.2 F5). Replaced `(value or "").strip()` with `value.strip() if isinstance(value, str) else ""` for `status`, `artifact_path`. The expected-loop and covering-loop blocks are identical in shape modulo variable naming (`_k` suffix on covering).

**Regression pin.** New fixture `examples/v1_8-fallback-fixtures/manifest-v18-fallback-missing-artifact-sha.yaml` exercises the D.5 verifier dispatch result with `artifact_sha256` removed entirely. The receipt's `output_artifact_sha256` is still the real hash. Pre-D.4 the fixture would have certified `provider_limited_fallback_complete`; post-D.4 it exits 1 with:

```
↳ dispatch-entry-not-found: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt has output_artifact_sha256 but matched entry's artifact_sha256 is missing, empty, or non-string/non-hex: None
verify-lifecycle: status=provider_limited_fallback_incomplete
```

Wired into the `v1_9x_fallback_fixtures` loop in `scripts/verify-all.sh`, so any future regression of this binding surfaces in bundle conformance.

**Builder change (`examples/v1_8-fallback-fixtures/_build_fixtures.py`).** `v191_dispatch_pair` gained an `omit_dispatch_artifact_sha: bool = False` parameter. When True, the dispatch-result entry is emitted without `artifact_sha256`. Deterministic emission, no network, sha256 in one pass.

### F2-PEER (SHOULD-FIX → FIXED organically)

The F1 fix introduced `isinstance(..., str)` gates on `status_raw`, `artifact_path_raw`, and used `if isinstance(value, str) else ""` in place of `(value or "").strip()`. Non-string YAML scalars (int, float, None, bool) now route to the `dispatch-entry-not-found` diagnostic instead of raising `AttributeError`. F2-PEER closes as a side effect with no separate fix needed.

### F1-ALIGN (BLOCKER → FIXED)

The manifest's first `cardinality_assertion` greps the implementation for strings that the implementation deliberately doesn't contain (`fallback-dispatch-artifact-hash-mismatch` / `fallback hash-binding (v1.9.2)`) per v1.9.1 D.2 F5 "no new diagnostic names." Updated the grep to `FALLBACK_STATUSES\|hash-binding for` — both strings DO appear in the v1.9.2 implementation. Added a new cardinality_assertion for the missing-artifact-sha fixture. Bumped `G-cardinality-1` from `eq:6` to `eq:7` to account for the new fixture. Added `G-test-5` gate prerequisite that asserts the missing-sha fixture fires its dispatch-entry-not-found diagnostic.

### F2-ALIGN (BLOCKER → FIXED)

Renamed `v1.9.x_fallback_fixtures` to `v1_9x_fallback_fixtures` (matching the bash array name in `scripts/verify-all.sh`) in:

- `CHANGELOG.md:53`
- `ROADMAP.md:60`
- `framework.md:1744`, `:1776`
- `docs/specs/v1.8-provider-limited-fallback-spec.md:417`

### F3-PEER (DEFERRED → v1.9.3)

Lookup-order inconsistency between expected and covering loops. The expected loop does `exact → family/role`; the covering loop does `exact → legacy-prefix → family/role`. Real but low-impact: for v1.9.x fixtures both selectors return the same entry. Refactoring to a shared `_match_dispatch_entry()` helper is queued for v1.9.3 (also subsumes F2-ADV). Retro note added.

### F2-ADV (DEFERRED → v1.9.3)

Extra-entry ordering: appending a wrong (family, role) entry after the correct one is harmless because first-match wins, but the behavior is fragile. Resolution depends on the F3-PEER refactor — the shared helper should prefer hash-matching entries when multiple `(family, role)` candidates exist. Retro note added.

## Post-fix adversarial matrix

Re-ran the full adversarial vector matrix against v1.9.2 D.4 HEAD. Vector (d) is the regression target.

| Vector | Mutation | Exit | Diagnostic | Status |
|---|---|---:|---|---|
| P1 | wrong artifact_sha256 + wrong artifact_path | 1 | dispatch-artifact-hash-mismatch + dispatch-artifact-path-mismatch | caught (unchanged from C) |
| (a) | wrong prompt_sha256 | 1 | dispatch-prompt-hash-mismatch | caught |
| (b) | status=unknown-completion | 1 | dispatch-entry-not-found (status not in allowed set) | caught |
| (c) | duplicate entry with wrong hash appended | 0 | none | deferred (F2-ADV → v1.9.3) |
| **(d) regression** | **artifact_sha256 removed entirely** | **1** | **dispatch-entry-not-found (receipt has output_artifact_sha256 but matched entry's artifact_sha256 is missing, empty, or non-string/non-hex: None)** | **FIXED — flipped from EXIT 0 → EXIT 1** |
| (e) | shipped artifact-mismatch fixture | 1 | dispatch-artifact-hash-mismatch + dispatch-artifact-path-mismatch | caught (unchanged from C) |

## Verification

- `bash scripts/verify-all.sh` → `verify-all: PASSED`. v1.9.x loop runs end-to-end against 7 fallback fixtures (1 positive + 6 negatives) without `--skip-dispatch-verification`; all pass with expected exit codes.
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-fallback-missing-artifact-sha.yaml --mode provider-limited-fallback` → exit 1, `dispatch-entry-not-found` fires.
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` → exit 0, `provider_limited_fallback_complete` (positive case still passes).
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-fallback-dispatch-artifact-mismatch.yaml --mode provider-limited-fallback` → exit 1, both hash + path mismatch diagnostics fire.
- `grep -c 'FALLBACK_STATUSES\|hash-binding for' scripts/verify-lifecycle.sh` → ≥1 (manifest cardinality_assertion passes).
- `grep -c 'v1.9.x_fallback_fixtures' CHANGELOG.md ROADMAP.md framework.md docs/specs/v1.8-provider-limited-fallback-spec.md` → 0 (typo eliminated).

## Files touched in D.4

- `scripts/verify-lifecycle.sh` (expected + covering loop fixes; net ~+60 lines of stricter checks)
- `examples/v1_8-fallback-fixtures/_build_fixtures.py` (omit_dispatch_artifact_sha parameter + new fixture)
- `scripts/verify-all.sh` (added new fixture to `v1_9x_fallback_fixtures` loop)
- `manifest/v1.9.2-fallback-hash-binding.yaml` (cardinality_assertion grep + new G-test-5 + G-cardinality-1 bumped to eq:7)
- `CHANGELOG.md`, `ROADMAP.md`, `framework.md`, `docs/specs/v1.8-provider-limited-fallback-spec.md` (alignment F2 doc typo)
- `examples/v1_8-fallback-fixtures/manifest-v18-fallback-missing-artifact-sha.yaml` (new fixture, generated)
- `examples/v1_8-fallback-fixtures/receipts-v191-issue-28-fallback-fixture-missing-artifact-sha.yaml` (new receipts, generated)
- `examples/v1_8-fallback-fixtures/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier-missing-artifact-sha-dispatch-{intent,result}.yaml` (new dispatch pair, generated)

## Verdict

D.4 closes all D.2 blockers. F3-PEER and F2-ADV deferred to v1.9.3 with retro note. Ready for D.5 verifier with explicit reproduce-pre-fix (vector (d) on v1.9.2 Phase C `67bc259` HEAD) and regression-post-fix (vector (d) on D.4 HEAD).
