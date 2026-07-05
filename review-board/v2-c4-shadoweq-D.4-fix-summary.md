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

## [nit] `verify_all: green` claim precision — corrected to environment-dependent

**Raised by:** gemini + codex PR reviews, plus a maintainer follow-up. The blanket `verify_all: green` was imprecise. Precise statement:

- **`verify-c4-shadow-equivalence.sh` (the C4 leg) is deterministic and passes bare** — it is the only verify-all leg C4 adds/owns.
- **Two other legs are live / local-state-sensitive and NOT deterministic across environments:** `model-routing-neuralwatt-opencode-live-probe.py` (needs a fresh `XDG_DATA_HOME` — the documented local OpenCode data-dir fault) and `model-routing-strict-p3-attestation-fixture.py`. In the orchestrator's environment `XDG_DATA_HOME=$(mktemp -d) bash scripts/verify-all.sh` is fully green (both legs pass, exit 0); a maintainer reproduced the attestation-fixture leg **failing** in their environment **and on `origin/main`**.
- **C4 introduces no verify-all regression:** both legs are byte-identical to `origin/main` and untouched by C4 (`git diff origin/main..HEAD` on those paths is empty).

The attestation-fixture leg's cross-environment non-determinism is a **pre-existing baseline / engineering-health item for separate triage**, not a C4 blocker. Corrected claim: `verify_all: C4 leg deterministic-green; two live/local-state legs (live-probe, attestation-fixture) are env-dependent and fail on origin/main too — no C4 regression`.

## [nit] RFC-8785 NFC normalization

**Raised by:** gemini PR review. `canonical_bytes()` reuses the frozen L1 §4.1 JCS idiom, which omits RFC-8785 §3.2.2 NFC normalization. All projection strings are ASCII today, so it is not exercised; added a docstring note pointing at the `unicodedata.normalize("NFC", ...)` fix should non-ASCII identifiers ever be admitted. No behavior change.

## Not changed (reviewer-flagged as defensible)

- `duplicate-ordering-slot` fails to a **report** while other malformed inputs **raise** `ShadowEquivalenceError` — a documented contract (caller decides disposition; the duplicate is special-cased because it is only detectable post-indexing). Left as-is.
- `classify_divergences` Phase-2 greedy sequence-pairing is correct (every real divergence → blocker) though non-canonical for future batch use; C4 compares single runs. Left as-is.

## Re-certification

This fix edits the D.2-reviewed harness + test suite, so the prior strict-P3 cert no longer covers this tree. **D.2 (code) and D.5 (verify) are re-run 3-family on the fixed tree** to re-certify; **B.1 (design) stands** — the S5 binding is unchanged and the fix strengthens an existing §4.2 invariant all three D.2 reviewers already endorsed.
