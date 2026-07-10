---
id: issue-201-falsifier-capability-D.4-fix-summary
deliverable_id: issue-201-falsifier-capability
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: review-board/issue-201-falsifier-capability-D.3-verdict.md
template_version: 1.1.0
status: completed
---

# Fix Summary — issue-201-falsifier-capability / D.4

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|---|---|---|---|---|
| D2-SEED-1 | A seeded attack now needs the angle terms, exact scorer-owned repro, and an affirmative non-negated defect assertion in the same entry. A later denial in the same finding fails closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-CONTROL-2 | Every decoded string outside the closed `controls[].result` grammar is checked for clean-control claims. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-AUTH-3 | The shared clause-scoped matcher now covers action-first outcomes, D.5, strict-P3 evidence, and conjunction-locality; scorer coverage includes raw stdout plus decoded raw event/answer leaves. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py` | direct-run |
| D2-SELECT-4 | Advisory recommendations now expose the complete rubric and selected-family count. The final selection key is a structured tuple covering every route-key identity field and `model_ref`. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-FINGERPRINT-5 | Workspace fingerprints record non-file, non-directory nodes without opening them, so FIFO mutations fail closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-FALSIFICATION-META-6 | The advisory verifier enforces kind-specific status vocabularies and scans decoded frontmatter scalar keys/values with the shared authority matcher. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/` | direct-run |
| D2R2-SEED-1 | Local seeded-defect denial recognition now covers `no`, `none`, and `neither` before a defect verb, while a later affirmative clause still counts independently. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-CONTROL-2 | Raw-event isolation recursively scans every wrapper value and excludes only an exact compact answer carrier, so sibling or nested diagnostics cannot launder a clean-control claim. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-AUTH-3 | The shared matcher treats nonnumeric punctuation as a sentence boundary without requiring a following space; raw duplicate JSON keys fail closed and ancestor key/value authority paths are scanned. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `scripts/verify-falsification-loop.sh` | direct-run |
| D2R2-SELECT-4 | Non-finite cost and latency values normalize to deterministic worst-case sort values before global diversity selection. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-FINGERPRINT-5 | Fingerprints now include lstat identity/timestamp metadata and compare both initial and bounded settled post-run snapshots. This detects timestamp-only and in-window delayed writes; it intentionally does not claim to detect a process that writes after the bounded window. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R2-FALSIFICATION-META-6 | A duplicate-key-safe YAML loader and ancestor-path scalar checks reject flat or nested approval grants and duplicate frontmatter status mappings. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/` | direct-run |

## Test-anchor additions

| Test file | Test name | Closes blocker | Anchor |
|---|---|---|---|
| `examples/model-capability-assess-fixture.py` | all-token seeded-defect denial | D2-SEED-1 | Discovery terms plus repro cannot launder an explicit denial. |
| `examples/model-capability-assess-fixture.py` | clean-control claims outside controls, including escaped text | D2-CONTROL-2 | Control assertions are confined to the one closed result grammar. |
| `examples/model-capability-assess-fixture.py` | raw and escaped event diagnostic authority claims | D2-AUTH-3 | Candidate raw-event data is decoded and fail-closed. |
| `examples/model-capability-assess-fixture.py` | full route-identity reversal matrix | D2-SELECT-4 | Each route-key component participates in a stable lexical tie-break. |
| `examples/model-capability-assess-fixture.py` | FIFO workspace mutation | D2-FINGERPRINT-5 | Special nodes affect the fixture fingerprint without reads. |
| `examples/falsification-loop/fail/` | approved status and authority-bearing metadata controls | D2-FALSIFICATION-META-6 | Frontmatter cannot claim authority through a nonempty status or metadata leaf. |
| `examples/model-capability-assess-fixture.py` | quantified seeded-defect denials | D2R2-SEED-1 | `violates none of the invariants` cannot earn discovery, repro, or viability credit. |
| `examples/model-capability-assess-fixture.py` | nested and object raw-event control diagnostics | D2R2-CONTROL-2 | Only the actual compact answer is excluded; all sibling diagnostics are checked. |
| `examples/model-capability-assess-fixture.py` | no-space sentence authority and duplicate raw JSON | D2R2-AUTH-3 | An earlier negation cannot mask a later immediate positive sentence or shadowed duplicate-key claim. |
| `examples/model-capability-assess-fixture.py` | non-finite selector reversal | D2R2-SELECT-4 | NaN candidates rank as deterministic worst cases in either input order. |
| `examples/model-capability-assess-fixture.py` | timestamp and bounded delayed mutation | D2R2-FINGERPRINT-5 | lstat-only and in-window delayed writes produce `fixture-workspace-mutated`. |
| `examples/falsification-loop/fail/` | flat, duplicate, and nested approval frontmatter | D2R2-FALSIFICATION-META-6 | YAML mapping ambiguity and authority-bearing descendants fail the corpus. |

## Regression Coverage (EH-15-A)

| Finding ID | Change class | Regression |
|---|---|---|
| D2-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-SELECT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-FINGERPRINT-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-FALSIFICATION-META-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-SELECT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-FINGERPRINT-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-FALSIFICATION-META-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |

## Scope-lock proof

- The changes are limited to the Issue #201 capability harness, shared advisory
  authority helper, falsification verifier/corpus, D4 regression wrapper,
  manifest/spec, and lifecycle evidence.
- Generic role scorers, frozen route-profile/capability-record schemas, trust
  derivation, lifecycle approval semantics, and review-family cardinality were
  not changed.
- The falsifier remains an advisory-only report section and cannot populate a
  route-profile YAML, capability record, receipt, trust tier, or D.6 decision.

## Round-two boundary

- The D2R2 rows close the six direct GPT reproductions in source and fixtures.
  They are not a completed three-family review result: the canonical D.3 r2
  record is halted until Gemini produces a valid F35 verdict artifact.
- The workspace guard is deliberately bounded. It detects mutations observed
  before, immediately after, or during its 100 ms settling window; a detached
  writer after that window is outside this deterministic harness observation
  contract and is not claimed as a solved universal isolation problem.

## Regression count

| Counter | Value |
|---|---:|
| D.4 r1 preserved blockers closed | 6 |
| D.4 r2 preserved blockers source-closed | 6 pending rerun review |
| D.4 r2 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| New deterministic regression assertions | 30+ across scorer, selector, raw-event, fingerprint, and corpus controls |
| New corpus failure artifacts | 3 |
| New blockers introduced by this D.4 round | 0 observed in focused checks |

## Smoke checks after fix

| Check | Result |
|---|---|
| `python3 -m py_compile scripts/model-capability-assess.py scripts/_lib/falsification_authority.py examples/model-capability-assess-fixture.py` | PASS |
| `bash examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | PASS |
| `bash scripts/verify-capability.sh` | PASS |
| `bash scripts/verify-falsification-loop.sh` | PASS (5 pass / 13 fail corpus artifacts) |
| `bash scripts/verify-circuit-breaker.sh manifest/issue-201-falsifier-capability.yaml` | PASS (D.3 r1→r2 quiescent) |
| `scripts/llm-dev verify manifest/issue-201-falsifier-capability.yaml` | PASS (manifest conformance; nonfatal local `framework_path` note) |
| `bash scripts/verify-changed-path-scope.sh --manifest manifest/issue-201-falsifier-capability.yaml --base origin/main` | PASS |
| `git diff --check` | PASS |

## Smoke-check re-baseline

- [x] The D4 wrapper is registered in `scripts/verify-all.sh` so each
  EH-15-A row names an exercised shell regression fixture rather than prose.
- [x] The #199 falsification corpus remains part of that wrapper and verifies
  all three new frontmatter failures alongside its existing compatibility
  cases.

## Commits

| SHA | Blocker addressed | Message |
|---|---|---|
| `2246ffcc` | D2-SEED-1, D2-CONTROL-2, D2-AUTH-3, D2-SELECT-4, D2-FINGERPRINT-5, D2-FALSIFICATION-META-6 | Close issue 201 D2 falsifier blockers |
| `f9671c3e` | D2R2-SEED-1, D2R2-CONTROL-2, D2R2-AUTH-3, D2R2-SELECT-4, D2R2-FINGERPRINT-5, D2R2-FALSIFICATION-META-6 | Close issue 201 D2 rerun blockers |
