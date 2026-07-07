---
id: eh15b-corpus-D.4-fix-summary
deliverable_id: eh15b-corpus
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: review-board/eh15b-corpus-B.1-verdict.md
template_version: 1.1.0
status: completed
---

# Fix Summary - eh15b-corpus / D.4

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| none | B.1 preserved no blockers. Implementation is the planned EH-15-B corpus plus additive C4 validation. | `scripts/verify-eh15b-must-fire-corpus.sh` | `examples/eh15b-must-fire-corpus/fixture.py`; `scripts/_lib/shadow_equivalence.py` | direct-run |
| M1 | Added `registered_verifier` metadata for each referenced corpus control and fixture assertions that owning verifiers are registered in `scripts/verify-all.sh`. | `scripts/verify-eh15b-must-fire-corpus.sh` | `examples/eh15b-must-fire-corpus/corpus.py`; `examples/eh15b-must-fire-corpus/fixture.py` | direct-run |
| PR182-C1 | PR feedback found that selected fields other than `run_id` could carry non-string, non-JSON-serializable values and leak bare `TypeError` during canonical serialization. `_validate_event_shape` now requires `event_type`, `emitted_at`, and each present optional selected field to be `str`. | `scripts/verify-eh15b-must-fire-corpus.sh` | `scripts/_lib/shadow_equivalence.py`; `examples/eh15b-must-fire-corpus/fixture.py` | direct-run |
| PR182-C2 | GLM feedback found that malformed `extra_deltas` elements could leak bare `AttributeError` before the recorded-delta check. `compare_projections` now validates the extra-delta container and each element before appending caller-supplied deltas. | `scripts/verify-eh15b-must-fire-corpus.sh` | `scripts/_lib/shadow_equivalence.py`; `examples/eh15b-must-fire-corpus/fixture.py` | direct-run |
| PR182-C3 | GLM feedback found that `compare_run` validated `run_id` but not `store`, so a store missing `shadow_projection` leaked bare `AttributeError` before the harness-owned read path. `compare_run` now validates the read-only store surface (`shadow_projection`, `events`, and `read_only_query`) before any store dereference. | `scripts/verify-eh15b-must-fire-corpus.sh` | `scripts/_lib/shadow_equivalence.py`; `examples/eh15b-must-fire-corpus/fixture.py` | direct-run |

## Test-anchor additions (v1.4+ S4)

| Test file:line | Test name | Closes blocker | Satisfies spec anchor | Evidence |
|----------------|-----------|----------------|-----------------------|----------|
| scripts/verify-eh15b-must-fire-corpus.sh | EH-15-B corpus verifier | EH15B-CORPUS, EH15B-C4, M1 | EH-15-B must-fire corpus and folded-in C4 type/orderability fail-closed controls | direct-run |
| examples/eh15b-must-fire-corpus/fixture.py | `test_shadow_equivalence_type_orderability_guards` | EH15B-C4 | C4 public entry validation fails closed before hash/sort/set/dict operations | direct-run |
| examples/eh15b-must-fire-corpus/fixture.py | `compare_projections rejects non-string selected field` | PR182-C1 | C4 public entry validation fails closed before canonical JSON serialization | direct-run |
| examples/eh15b-must-fire-corpus/fixture.py | `compare_projections rejects malformed extra_delta` | PR182-C2 | C4 public entry validation fails closed before extra-delta append | direct-run |
| examples/eh15b-must-fire-corpus/fixture.py | `compare_run rejects store missing shadow_projection` | PR182-C3 | C4 harness-owned entry validation fails closed before compare_run store-surface reads | direct-run |
| examples/eh15b-must-fire-corpus/fixture.py | `test_corpus_metadata` | EH15B-CORPUS, M1 | Guard-class scope and owning-verifier registration are mechanically asserted | direct-run |

## Regression Coverage (EH-15-A)

| Finding ID | Change class | Regression |
|------------|--------------|------------|
| EH15B-CORPUS | code | scripts/verify-eh15b-must-fire-corpus.sh |
| EH15B-C4 | code | scripts/verify-eh15b-must-fire-corpus.sh |
| PR182-C1 | code | scripts/verify-eh15b-must-fire-corpus.sh |
| PR182-C2 | code | scripts/verify-eh15b-must-fire-corpus.sh |
| PR182-C3 | code | scripts/verify-eh15b-must-fire-corpus.sh |
| EH15B-VERIFY-ALL | code | scripts/verify-eh15b-must-fire-corpus.sh |
| M1 | code | scripts/verify-eh15b-must-fire-corpus.sh |

## Should-fix disposition

| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| M1 | addressed | Corpus metadata now proves owning verifier registration in addition to path and needle presence. |
| M2 | not changed | The kickoff made recovery-class enum membership ideal, not mandatory; unknown string classes retain the existing blocker behavior. |

## Spec deviations declared

None.

## Scope-lock proof

- `strict_p3_core`, receipt schemas, deliverable manifest schema, Template 14,
  trust-tier/evidence machinery, historical receipts, merge state, and tags are
  untouched.
- C4 comparison semantics are unchanged: no `==`, JCS, selected-field subset,
  or S5 contract change. Selected-field type validation is now complete before
  canonical serialization, and caller-supplied extra deltas are validated before
  append. The `compare_run` store surface is validated before the helper touches
  `shadow_projection`, `events`, or `read_only_query`.
- EH-15-C linting remains proposed and out of scope.

## Regression count (v1.4+ S4)

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 0 |
| Preserved blockers REMAINING (re-deferred or not addressed) | 0 |
| New tests added | 1 verifier script plus 3 fixture/corpus files |
| Lines changed (git diff --shortstat summary) | See branch diff |
| Commits in this D.4 round | 1 planned implementation commit plus 3 PR-feedback refinement commits |
| New blockers INTRODUCED by this D.4 round (surfaced at D.5 r2) | 0 pending board |

## Smoke checks after fix

| Check | Result | Evidence |
|-------|--------|----------|
| EH-15-B corpus verifier | PASSED | `bash scripts/verify-eh15b-must-fire-corpus.sh` |
| C4 verifier | PASSED | `bash scripts/verify-c4-shadow-equivalence.sh` |
| EH-15-A positive fixture | PASSED | `bash scripts/verify-fix-summary-regressions.sh examples/fix-summary-regression-fixtures/pass-D.4-fix-summary.md` |
| EH-15-A absent/unrun negative | PASSED | nonzero exit from `bash scripts/verify-fix-summary-regressions.sh examples/fix-summary-regression-fixtures/absent-unrun-D.4-fix-summary.md` |
| Frontmatter | PASSED | `bash scripts/verify-frontmatter.sh` |
| Portability | PASSED | `bash scripts/verify-portability.sh` |
| Full suite | PASSED | `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` |

## Smoke-check re-baseline (v1.3+)

- [x] At least one fix changes artifact shape. Manifest smoke checks and
  `verify-all.sh` registrations include the EH-15-B corpus verifier and the
  EH-15-A registry entry needed by D.4/D.6 regression-row verification.

## Commits

| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| pending-final-commit | EH15B-CORPUS, EH15B-C4, EH15B-VERIFY-ALL, M1 | feat(v2): add EH-15-B must-fire corpus |
| pending-pr182-feedback-commit | PR182-C1 | fix(v2): close EH-15-B selected-field validation gap |
| pending-pr182-glm-feedback-commit | PR182-C2 | fix(v2): close EH-15-B extra-delta validation gap |
| pending-pr182-glm-store-feedback-commit | PR182-C3 | fix(v2): close EH-15-B compare-run store validation gap |
