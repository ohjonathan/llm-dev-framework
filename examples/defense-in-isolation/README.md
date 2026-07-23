# defense-in-isolation must-fire fixtures (V2-I125 / EH-15-C)

The **defense-in-isolation convention** (issue #125):

> A declared defense that no test exercises **in isolation** is treated as absent.

For any layered / defense-in-depth control a deliverable declares or relies on,
the governed fixture must disable the masking layers, exercise the selected
layer independently, prove it fails closed, derive the witness independently,
include a known-divergence/negative case, and include a production mutation
that disables the control and makes the fixture (or verifier) fail. The
convention applies to defenses a deliverable **declares or relies on** — it does
not require every unrelated slice to exercise every defense in the repository.

## What ships here

`fixture.py` is the runnable, non-vacuous must-fire fixture for the mandatory
EH-15-C lint — the raw-SQLite connect guard (`scripts/_lib/raw_sqlite_scan.py`,
run by `scripts/verify-defense-in-isolation.sh` and registered in
`scripts/verify-all.sh`). It drives the guard's **real** detection code
in-process and proves:

| Test | Proves |
|------|--------|
| `test_must_fire` | Every supported form fires at the exact hand-authored line: `sqlite3.connect`, the `sqlite3.Connection(...)` constructor, `import sqlite3 as A` → `A.connect`, `from sqlite3 import connect\|Connection` → `connect`, `from sqlite3 import connect as C` → `C`, a local alias `x = sqlite3.connect` → `x`, **forward** multi-hop and annotated alias chains, plus shell-embedded Python in a here-doc, `python3 -c`, a **path-qualified interpreter** (`/usr/bin/python3`), **stacked here-docs** (`<<'DECOY' <<'PY'`), and a **`<<-`** tab-stripped body with two connects on one line. |
| `test_negative_controls` | A comment, a docstring, an ordinary string literal, Markdown prose, a bare `import sqlite3`, a here-doc whose embedded Python mentions the call only in a comment/string, a **rebound `sqlite3` name** (with or without a prior import), a **parameter shadow** (`def f(sqlite3): …`), a **backward/reordered alias** (`g` captured the old `f`), and `isinstance(x, sqlite3.Connection)` never fire (AST code-awareness + import-derived, scope- and order-aware binding). |
| `test_allowed_boundary` | Each exact allowlisted production-style site (a `.py` connect and a shell-heredoc connect) passes. |
| `test_malformed_policy` | The policy fails closed on malformed exception data: wrong arity, unknown class, glob path, trailing-slash directory, non-integer count, zero count. |
| `test_allowlist_rot` | A missing allowlisted path, one with no detected connect, or one whose detected **count drifts** (added/removed) from the policy's expected count fails closed. |
| `test_count_move_limitation` | Documents the **count-drift-only** boundary: an added/removed connect fails closed, but a same-count MOVE within an already-authorized file passes (the guard binds count, not per-site identity). |
| `test_parse_failure_fail_closed` | An unreadable/unparseable tracked source file is a blocking scan error — an unauthorized connect cannot escape behind it. |
| `test_non_vacuity_mutation` | **Production mutation:** neutering the guard's detection lets an unauthorized connect through, while the real guard rejects the same input — so a neutered guard makes this fixture (and the governed suite) fail. A guard that still passes after its detection is removed would be vacuous and would NOT discharge V2-I125. |
| `test_defense_in_isolation` | The two detection layers fire **in isolation**: with the shell layer disabled the `.py` layer alone still catches a `.py` connect; with the `.py` layer disabled the shell layer alone still catches a here-doc connect. The expected witness is **hand-authored** (derived by construction, not by re-running the scanner), and benign `.py`/`.sh` files that mention the call only in comments are the known-divergence controls. |

## Exit codes

`0` all checks passed · `1` a check failed · `2` the scanner module could not be
imported (SKIP).

## Relationship to the EH-15-B corpus

This fixture is registered as the `defense-in-isolation` guard class in
`examples/eh15b-must-fire-corpus/corpus.py`; the EH-15-B corpus verifier
cross-checks that its path, needles, and owning verifier
(`verify-defense-in-isolation.sh`) are present and registered. It extends —
rather than duplicates — the shared must-fire corpus.
