---
id: i125-eh15c-spec
type: spec
status: active
source: claude
created: 2026-07-23
---

# i125-eh15c specification — raw-SQLite guard + defense-in-isolation convention (V2-I125 / #125, EH-15-C)

## Context / problem

Issue [#125](https://github.com/ohjonathan/llm-dev-framework/issues/125) records a
concrete failure: a security control was installed behind a **silently-swallowed
capability probe** (`expat = getattr(parser, "parser", None); if expat is not None:
<install refusal handlers>`). When the host runtime dropped the `.parser`
attribute, the control **degraded to a no-op with no signal**, an **adjacent**
defense layer masked it, the suite stayed green, and the review board certified a
two-layer story that production no longer had. #125 generalizes the fix into a
**defense-in-isolation** discipline and names the mechanical guard for the C1
raw-`sqlite3.connect` residual.

The **2026-07-18 maintainer scope ruling** narrowed the remaining #125 work: the
SC-4 vacuity fixture discharged **one application only**, not the general issue.
The remaining slice MUST ship **(1) a mechanical raw-`sqlite3.connect` guard** and
**(2) the general defense-in-isolation convention + executable fixtures**. A
**docs-only convention does not discharge the guard role** (Addendum-1 §7: "to
discharge the guard role it MUST ship at least the mechanical raw-connect lint —
docs-only does not discharge it"; `docs/v2/trackers/implementation.md` V2-I125).
This slice ships executable verifier behavior and non-vacuous fixtures.

## The defense-in-isolation convention (frozen)

> **A declared defense that no test exercises in isolation is treated as absent.**

For each layered / defense-in-depth control a deliverable **declares or relies on**,
the governed fixture must: disable/bypass the masking layers; exercise the selected
layer independently; prove that layer fails closed; **derive the witness
independently** (not by restating the production algorithm); include a
known-divergence / negative case; and include a **production mutation** that
disables the control and makes the fixture (or verifier) fail. It reuses and
extends the EH-15-B guard-class-scoped must-fire corpus; it does not duplicate the
whole corpus or require unrelated slices to exercise every defense in the repo.

## Deliverable 1 — the mechanical raw-`sqlite3.connect` guard (mandatory)

`scripts/verify-defense-in-isolation.sh` runs `scripts/_lib/raw_sqlite_scan.py`
over the repository and fails closed unless every detected raw connect is on an
exact-path, purpose-justified allowlist.

### Exact syntactic coverage (deterministic; NOT full dataflow analysis)

The scanner parses every tracked `*.py` — and the Python **embedded** in `*.sh`
here-docs (`python3 - <args> <<'PY' … PY`) and single-line `python3 -c '…'`/`"…"`
— to a Python **AST**. Because docstrings, string literals, and comments are never
`Call` nodes, and Markdown is not parsed at all, prose references never match. It
detects raw connection construction (both `connect(...)` and the `Connection(...)`
constructor) in these forms:

1. `sqlite3.connect(...)` / `sqlite3.Connection(...)`;
2. `import sqlite3 as A` then `A.connect(...)`;
3. `from sqlite3 import connect|Connection` then `connect(...)`;
4. `from sqlite3 import connect as C` then `C(...)`;
5. simple local aliases via **lexical scope- and order-aware** resolution:
   `x = sqlite3.connect` (or `x = <connect-name>`, plain or annotated `x: T = …`)
   then `x(...)`, including **forward** multi-hop chains.

Binding is scope- and order-aware (**not** full type/value dataflow): the `sqlite3`
module name is recognized **only from an actual `import sqlite3` / `import sqlite3
as A`** (including comma imports) in the enclosing lexical scope, and a name is
**killed** when rebound to a non-connect value, shadowed by a function parameter /
comprehension target, or reused as a def/class name. So a rebound name
(`sqlite3 = SomeClient(); sqlite3.connect()`), a parameter shadow
(`def f(sqlite3): sqlite3.connect()`), and a **backward/reordered** alias (`g = f`
before `f = sqlite3.connect`, where `g` captured the old `f`) do **not** fire —
preserving the zero-benign-hit bar. Cross-function `global`/`nonlocal` connect
bindings and comprehension first-generator-iter subtleties are documented
not-covered (rare; erring toward not-firing).

A tracked source file that cannot be **read or parsed** is a **blocking error
(fail closed)** — an unauthorized connect must not escape behind an
unreadable/unparseable file.

**Not covered (documented, no semantic guessing, no dataflow):** attribute chains
(`self.mod.connect`), `getattr`/`importlib`/`__import__("sqlite3").connect` dynamic
access, and connects built from runtime strings (`exec("… sqlite3.connect …")`);
`.connect`/`.Connection` on any object that is not the `sqlite3` module / a tracked
alias (`socket.connect`, `pool.connect` are intentionally NOT matched, keeping
false positives at zero); embedded Python assembled from shell variables or piped
into `python` without `python` on the here-doc opener line. When an extracted shell
snippet cannot be parsed, the scanner falls back to a comment-stripped textual match
on that snippet (fail-toward-firing for the here-doc bypass vector only).

The guard makes **no** semantic judgement about read vs write or `mode=ro` vs RW;
read-only sites are preserved simply by being allowlisted by exact path.

### The allowlist policy (fail closed)

`manifest/raw-sqlite-connect-allowlist.tsv` is a strict, dependency-free,
tab-separated policy — four fields:
`<class>\t<exact-path>\t<expected_connect_count>\t<justification>`. The scanner
fails closed (non-zero) on **any** malformed exception data — wrong arity, unknown
class, glob/`?`/trailing-slash path, non-integer/zero count, blank field,
duplicate — and on **allowlist rot**: a listed path that does not exist, has no
detected connect, or whose detected connect **count drifts** from the policy's
expected count. The count binding means an **added or removed** connect in an
already-allowlisted file (e.g. a second RW connect laundered into
`run_state_store.py`, count 1→2) fails closed rather than riding the existing
file-level justification. This is **count-drift only**: a same-count MOVE or
replacement *within* an already-authorized file is not distinguished (the guard
binds count, not per-site identity — a documented limitation exercised by
`test_count_move_limitation`). No directory-wide exemption is possible; **no
`production_authorized` entry may live under `review-board/`**. Classes:

- `production_authorized` — supported production connect site (exact path);
- `negative_fixture` — intentional-injection test fixture; **non-production**, may
  never be cited as a production precedent;
- `archived_excluded` — archived, non-shipping artifact (exact path).

### The boundary (smallest defensible set), derived from a current-`main` audit

The scanner detects **16 raw connects across 8 files**. The boundary:

| Path | Class | Site(s) | Justification |
|------|-------|---------|---------------|
| `scripts/_lib/run_state_store.py` | production_authorized | `:569` | Canonical run-state store: the single supported RW connection; `conn` is closure-captured, never stored; only gated methods write. |
| `scripts/_lib/run_state_posture.py` | production_authorized | `:110` | Fail-closed **read-only** openability probe: `mode=ro` URI, never creates a missing file. **Preserve.** |
| `scripts/verify-family-dispatch.sh` | production_authorized | `:516` (heredoc) | **Read-only** route-resolution lookup: `immutable=1` URI in embedded Python; no sidecar creation. **Preserve.** |
| `examples/v2-wave1-c1-run-state-store-fixture.py` | negative_fixture | `:162,758,1054` | Raw second connections prove the SQL-trigger wall / `__slots__` / CAS-race independently of the engine. |
| `examples/v2-wave3-c3-recovery-negative-fixtures.py` | negative_fixture | `:154,254,441,475` | Inject sequence gaps / tampered committed stores the live engine would reject. |
| `examples/v2-wave3-c3-recovery-posture-fixture.py` | negative_fixture | `:222` | Tamper `runs.next_sequence` to build an internally-inconsistent store the classifier must detect. |
| `examples/i94-route-fixture.sh` | negative_fixture | `:547,563,586` | Embedded-Python raw connects set up trigger-drop/WAL scenarios and assert read-only (`mode=ro`) trigger counts. |
| `review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py` | archived_excluded | `:25,93` | Archived D.2 adversarial repro (broken-FK stores); non-shipping adjudication artifact, never a production exception. |

The prior WIP `wip/preserve-v2i95-v2i125-move6@414d85d` was inspected as a parts-bin
only. Its grep-based approach was **discarded**: `grep-code-only.sh`/`strip_comments.py`
scan `*.py` only (missing the production heredoc connect) and force-count docstrings
/strings as code, forcing a **vacuous** allowlist entry
(`v2-wave2-rp2-eh4-run-state-gate-edges-fixture.py`, which has no real connect). The
AST approach removes that entry and covers shell heredocs.

## Deliverable 2 — EH-15-C promotion bar (settles review-harness-hardening §8 Q5)

The objective test for "crisp and low-false-positive" gating a class from tier-B
(per-deliverable fixture) to tier-C (global `verify-*` lint). A candidate is
promotable **iff all** hold: deterministic syntactic/structural predicate; catches
a clearly dangerous direction; **zero** benign-corpus hits (or an extremely narrow,
explicitly-justified exception); no directory-wide suppression; direct positive AND
negative controls; a non-vacuous production mutation; code/comment/string awareness;
stable diagnostics + exit behavior; acceptable `verify-all.sh` cost; **no semantic
guessing**.

- **PROMOTED — raw-`sqlite3.connect` guard.** Meets every criterion: AST predicate;
  the dangerous direction is a raw connection bypassing the gated store; zero benign
  hits (all 16 sites justified); exact-path allowlist, no directory suppression;
  positive (must-fire) + negative (prose) controls; a non-vacuous production
  mutation; AST code-awareness; stable `path:line: form` diagnostics + 0/1 exit;
  cheap (~a few hundred local AST parses); purely syntactic. **Mandatory** per the
  guard-role discharge requirement.
- **NOT PROMOTED — swallowed-capability-probe.** The candidate flags
  `getattr(x, "attr", None)` / bare `except (AttributeError, TypeError): pass`
  guarding a security-handler install. It **fails** "no semantic guessing" and
  "zero/low benign-corpus hits": both idioms are ubiquitous and legitimate, and
  deciding whether a given occurrence "guards the installation of a security
  handler" requires understanding intent. A syntactic grep would fire on benign
  uses and train reviewers to ignore it. It stays covered by the
  defense-in-isolation convention and per-deliverable fixtures. EH-15-C is not to
  grow into a catalog of speculative lints.

## Fixtures / non-vacuity / defense-in-isolation demonstration

`examples/defense-in-isolation/fixture.py` drives the **real** scanner in-process
and proves (see `examples/defense-in-isolation/README.md` for the per-test table):
every supported form fires at its hand-authored line; negative controls
(comment/docstring/string/Markdown/bare-import/heredoc-prose) do not fire; each
allowlisted production-style site passes; the policy fails closed on malformed
exception data and on allowlist rot; **neutering the detection lets an unauthorized
connect through while the real guard rejects it** (production mutation / non-vacuity);
and each of the guard's two detection layers (`.py` files vs shell-embedded Python)
**fires in isolation** with the masking layer disabled, against a hand-authored
witness, with benign `.py`/`.sh` files as the known-divergence controls. A test that
still passes after the detection is neutered would be vacuous and would not
discharge the slice. The corpus is extended — not duplicated — with one new
`defense-in-isolation` guard class in `examples/eh15b-must-fire-corpus/corpus.py`.

## External review (B.1, round 1) corrections

The B.1 advisory board (codex/OpenAI produced a countable `Request changes`;
gemini/AGY version-gated infeasible; glm/NeuralWatt route-ready but its agentic
tool calls were permission-limited in the read-only seat, so it emitted no
countable verdict) surfaced four sound findings, all addressed on a fresh
immutable target:

- **F1 (multi-hop alias evasion):** local-alias resolution covers forward
  multi-hop chains (must-fire `j.py`; annotated `l.py`). (Initially a module-wide
  fixpoint; later made scope- and order-aware under PR-review P3 below.)
- **F2 (`sqlite3` treated as module without import / no shadowing → false
  positive):** module names are now **import-derived only**; a rebound
  `sqlite3 = object(); sqlite3.connect()` is a negative control that does not fire.
- **F3 (parse/read failures did not fail closed):** an unreadable/unparseable
  tracked source file is now a **blocking** scan error; fixture proves it fails closed.
- **F4 (file-granular authorization enabled laundering):** the allowlist now binds
  an **expected connect count** per path; a count drift fails closed (fixture proves).

GLM's additional candidate vectors were triaged: the **`sqlite3.Connection(...)`
constructor** is now detected (must-fire `h.py`/`i.py`; `isinstance(x,
sqlite3.Connection)` is a negative control), while `exec(...)` / `__import__(...)`
dynamic construction is recorded as an explicit out-of-scope limitation (it would
require runtime/dataflow analysis the syntactic promotion bar forbids).

## PR-review falsification corrections (local; NOT a lifecycle round)

A maintainer falsification review of the pushed head reproduced five defects; all
were addressed as local PR-review corrections (the 3-round board ceiling stands —
this is not a Round 4):

- **P1 — shell extraction gaps.** A path-qualified interpreter
  (`/opt/homebrew/bin/python3 <<'PY'`) and **stacked** here-docs
  (`python3 <<'DECOY' <<'PY'`) bypassed detection. Fixed: the interpreter token is
  matched path-safely, and **all** here-docs opened on a python line are scanned in
  Bash order (must-fire `n.sh`, `o.sh`).
- **P2 — `<<-` under-count.** A `<<-` body's leading tabs were not stripped, so it
  failed AST parse and the regex fallback under-counted two connects on one line as
  one. Fixed: `<<-` body tabs are stripped (so it parses), and the fallback counts
  every match per line (must-fire `p.sh`).
- **P3 — unsound binding model.** The module-wide monotonic fixpoint false-positived
  on parameter shadowing, backward/reordered aliases, and post-import rebinding.
  Replaced with **lexical scope- and order-aware** binding resolution (see the
  coverage section); negative controls `param_shadow.py`, `backward_alias.py`,
  `reordered.py`, `rebound_after_import.py`. (The earlier `k.py` "reordered"
  must-fire was itself unsound — a backward alias does not actually call connect —
  and is reclassified as a negative control.)
- **P4 — count binding is count-drift only.** Narrowed the claim: an added/removed
  connect fails closed, but a same-count in-file move is not distinguished
  (documented limitation; `test_count_move_limitation`).
- **P5 — posture consistency.** Reconciled every active posture source (this spec,
  the manifest, `lifecycle-receipts.yaml`) to the truthful board-ran/HELD state.

**Round 2 (D.2)** ran two route-ready advisory families: glm/NeuralWatt (alignment)
returned a countable **Approve** (no findings; it cross-checked every B.1 fix against
this spec); codex/OpenAI (adversarial) returned one narrow **P2** — the alias fixpoint
ignored **annotated** assignments (`f: Callable = sqlite3.connect`). Fixed: the
fixpoint now covers `ast.AnnAssign` (must-fire `l.py`), plus a Connection-via-alias
must-fire (`m.py`) for witness symmetry (glm NB1) and a corrected shell double-quote
`-c` unescape (glm NB3). gemini/AGY remained version-gated (1.0.8 < 1.1.1). Quorum
(≥3 certifying families) stayed infeasible → certification **HELD**.

## Verification

Local, credential-free: the fixture; the guard over the repo (16 connects, all
allowlisted); `verify-eh15b-must-fire-corpus.sh`; `verify-schema.sh`, `verify-p3.sh`,
`review-seats.sh` on the manifest; `verify-frontmatter.sh`; `verify-portability.sh`;
`verify-changed-path-scope.sh` vs the base; the frozen-surface `git diff --quiet`;
`git diff --check`; `bash -n` / `py_compile`; `verify-shellcheck.sh` (or honest
skip); the full `verify-all.sh`; and Ontos validation vs the unchanged base.

## Frozen / out of scope

Byte-unchanged vs base `6ab43b8`: the run-state engine (`run_state_store.py`,
`run_state_posture.py`), `verify-family-dispatch.sh`, `strict_p3_core.py`, and the
run-state / receipt / capability / route schemas. NOT implemented: any run-state or
SQLite engine rewrite; a storage-API migration; a general security-policy framework;
a new `tests/` hierarchy or test-framework dependency; a generic anti-pattern
library; a God-file refactor; LCP/FSM; route/receipt/trust/evidence/certification/
schema-version changes; tags; releases; or any unrelated issue closure. No
family/provider/trust/board substitution outside the declared board plan.

## Review posture (HELD)

Full verifier board; author family Claude is excluded from every countable
certifying seat; candidate non-author families OpenAI/Codex, Google/Gemini via AGY
(certifying seat requires AGY ≥ 1.1.1 — a MacBook Pro at AGY 1.0.8 is advisory /
non-certifying), NeuralWatt/GLM via OpenCode. The maintainer **authorized external
transmission**; the advisory, provider-limited board ran the full lifecycle
**B.1 → D.2 → D.5 (3 of 3 rounds; ceiling reached, no Round 4)**, each against a
fresh immutable target. Only two route-ready non-author certifying families ever
completed (codex all three rounds; glm at D.2 + D.5) — gemini/AGY was version-gated
throughout — so strict-P3's ≥3-family quorum was **never reached**; strict-P3
certification is **HELD** and none is claimed (no `strict_p3_review_complete`). Both
completing families converged to **Approve/Approve at D.5**; a subsequent maintainer
PR-review falsification pass (P1–P5) was addressed as local corrections (not a
Round 4). #125 and EH-15-C are **not complete** until this PR merges and a separate
docs-only closeout reconciles them.
