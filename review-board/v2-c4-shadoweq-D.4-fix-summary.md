---
id: v2-c4-shadoweq-D.4-fix-summary
deliverable_id: v2-c4-shadoweq
role: fix-summary
phase: D.4
family: claude-opus
status: completed
---

# D.4 Fix Summary - v2-c4-shadoweq (post-PR-#168 cross-provider review)

Board E (B.1+D.2+D.5) passed unanimously, but the PR #168 cross-provider review (codex + gemini + glm on GitHub) surfaced **one P1 the board missed** plus a claim-precision nit and a Unicode nit. This is the same class of "the board and I both missed it, the PR review caught it" event as the Wave-3 RP-3 Falsifier-B lesson. Fixes are fixture-/harness-quality only; **no frozen contract is touched.**

## [P1] `compare_projections` fail-closed bypass via `recovery_states={}`

**Found by:** codex PR review (reproduced independently).

**Defect:** `compare_projections` only failed closed when `recovery_states is None`. An explicit empty map `{}` passed the `is None` check, then `if recovery_states:` treated `{}` as falsy and skipped it, so `report.recovery_states` stayed empty. For a **non-empty** projection this bypassed the S5 §4.2 guarantee: a byte-equal `terminal-unrecoverable` store passed (`passed=True`, 0 blockers) and a `partial-store` reported `partial=False`. My own pre-board review had closed the `None` case but left this `{}` residual. Reproduced:
```
terminal-unrecoverable via {} -> passed=True partial=False blockers=0   (before)
partial-store          via {} -> passed=True partial=False blockers=0   (before)
```

**Fix** (`scripts/_lib/shadow_equivalence.py`): after normalizing both projections, collect every `run_id` present on either side and require `recovery_states` to cover each. An empty map is accepted **only** when the comparison names no runs; any missing coverage RAISES `ShadowEquivalenceError` (fail-closed, matching the `None` contract — a caller-contract violation, not an equivalence result). After the fix both cases RAISE.

**Tests** (`examples/v2-wave4-c4-shadow-equivalence-fixtures.py`): the `_cmp` unit shim now supplies a covering `clean-terminal` recovery map (instead of the unsafe `{}`), so unit tests no longer teach the bypass pattern. `test_recovery_states_mandatory_fail_closed` now asserts `{}`-over-non-empty RAISES, a map omitting a compared run RAISES, `{}` is permitted **only** for an empty (no-run) comparison, and adds regressions that `terminal-unrecoverable` and `partial-store` via `{}` RAISE. Suite green (209 checks).

## [nit] `verify_all: green` claim precision

**Raised by:** gemini + codex PR reviews. Bare `bash scripts/verify-all.sh` fails on the `model-routing-neuralwatt-opencode-live-probe.py` leg — the **documented local OpenCode data-dir fault**, not a C4 defect (`XDG_DATA_HOME=$(mktemp -d) bash scripts/verify-all.sh` passes; that is how the orchestrator ran it). The §9 report / PR body `verify_all: green` is amended to `verify_all: green (with a fresh XDG_DATA_HOME; the default-data-dir live-probe leg is the documented local OpenCode-state fault, not a provider/C4 failure)`. `verify-c4-shadow-equivalence.sh` itself is credential-free and passes bare.

## [nit] RFC-8785 NFC normalization

**Raised by:** gemini PR review. `canonical_bytes()` reuses the frozen L1 §4.1 JCS idiom, which omits RFC-8785 §3.2.2 NFC normalization. All projection strings are ASCII today, so it is not exercised; added a docstring note pointing at the `unicodedata.normalize("NFC", ...)` fix should non-ASCII identifiers ever be admitted. No behavior change.

## Not changed (reviewer-flagged as defensible)

- `duplicate-ordering-slot` fails to a **report** while other malformed inputs **raise** `ShadowEquivalenceError` — a documented contract (caller decides disposition; the duplicate is special-cased because it is only detectable post-indexing). Left as-is.
- `classify_divergences` Phase-2 greedy sequence-pairing is correct (every real divergence → blocker) though non-canonical for future batch use; C4 compares single runs. Left as-is.

## Re-certification

This fix edits the D.2-reviewed harness + test suite, so the prior strict-P3 cert no longer covers this tree. **D.2 (code) and D.5 (verify) are re-run 3-family on the fixed tree** to re-certify; **B.1 (design) stands** — the S5 binding is unchanged and the fix strengthens an existing §4.2 invariant all three D.2 reviewers already endorsed.
