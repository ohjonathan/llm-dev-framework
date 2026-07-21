---
id: log_20260719_i123-tele
type: log
status: complete
event_type: feature
source: claude
branch: claude/i123-tele
created: 2026-07-19
---

# i123-tele implementation — advisory dispatch-duration telemetry (V2-I123 / #123)

## Goal

Move 6 slice 3 of 7. Add a deterministic, read-only, **advisory**
`scripts/llm-dev dispatch-telemetry` command that rolls up existing
dispatch-result wall-clock timestamps grouped by phase / review role / executed
family, reporting count, median, p90 (nearest-rank), max, an advisory p90
`estimated_duration_seed_seconds`, and separate failed/wedged counts. Registered
independent **light** slice: no strict-P3 board, no certification, advisory-only,
**never evidence**. Base `origin/main` `0dd73428`.

## Key decisions

- **Single self-contained `scripts/dispatch-telemetry.py`** (modeled on
  `scripts/emit-goal-card.py` / `model-capability-assess.py`), delegated to by a
  thin `cmd_dispatch_telemetry()` in `scripts/llm-dev` (mirrors `cmd_capability`,
  passing `--repo-root "$repo_root"`). Analytics stay out of the shell dispatcher.
- **Exit codes:** `0` ok, `2` PyYAML-missing skip, `64` usage (argparse `error()`
  overridden to `EX_USAGE`, since argparse defaults to 2), `65` (`EX_DATAERR`)
  for `--strict` data violations.
- **P90 nearest-rank uses exact integer arithmetic** `ceil(9n/10) = (9n+9)//10`
  — `math.ceil(0.9*n)` is unsafe (`0.9*10` floats to `9.0000000000000018` →
  would pick index 10 instead of 9).
- **#122 timeout invariant preserved:** a wedge is ONLY an explicit
  `timed_out: true`; a natural exit 124 is a failure, not a wedge.
- **Identity/dedup on the immutable row's content signature** (not path-derived
  phase), so `_baselines/`/`_invalidated/` mirrors sharing a `capture_id` with
  identical content collapse to one count; a differing signature is a conflict
  (diagnosed + `--strict` fail).
- **Result discovery** includes both `*-dispatch-result.yaml` and the
  round-suffixed `*-dispatch-result.rN.yaml` variant (both carry real per-round
  attempts); no directory is excluded.
- **Manifest modeled on `eh9-eh12.yaml`, not `i94-route.yaml`** — the schema is
  `additionalProperties: false`; `i94-route.yaml` fails `check-jsonschema` (uses
  `board`/`review_budget`/etc.). The full B.1/D.2/D.5 board is declared purely
  for `verify-p3.sh` conformance (it unconditionally requires ≥3 non-author
  families on those phases) and was **not dispatched**. Light-track classification
  and the 3-round ceiling live in the spec/tracker/log + a manifest comment,
  since no legal manifest root field exists for them.

## Impacts

Changed paths:
- `scripts/dispatch-telemetry.py` (new) — advisory roll-up.
- `scripts/llm-dev` — subcommand handler + dispatch arm + usage/Note.
- `examples/i123-dispatch-telemetry-fixture.py` (new) — 18-point + mutation fixture.
- `scripts/verify-all.sh` — one row in the EH-12 `python_fixtures=()` array.
- `examples/eh12-runner-order-fixture.sh` — identical row in the `expected_order` mirror.
- `manifests/i123-tele.yaml` (new) — schema-clean light-slice manifest.
- `docs/specs/i123-tele-spec.md`, `docs/trackers/i123-tele.md`, this log (new).
- `docs/v2/trackers/implementation.md`, `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — truthful reconciliation.
- `review-board/i123-tele/local-self-review.md` (new) — local self-review note.

Frozen (byte-identical vs base): dispatch/verify/lifecycle scripts, run-state &
route-resolution libs, receipt/run-state schemas.

## Testing

(Results recorded at implementation time on branch `claude/i123-tele`,
base `0dd73428`.)

- `bash -n scripts/llm-dev` → OK; `bash -n scripts/verify-all.sh` → OK.
- `python3 -m py_compile scripts/dispatch-telemetry.py examples/i123-dispatch-telemetry-fixture.py` → OK.
- `python3 examples/i123-dispatch-telemetry-fixture.py` → **PASS** (all 18 coverage points + mutation control; exit 0).
- `bash examples/eh12-runner-order-fixture.sh` → PASS (order regression green after the new row; exit 0).
- CLI smoke on live `review-board/`: `--format json` and `--format table` → exit 0; 138 files, 722 rows, 447 successful / 121 failed / 0 wedged / 0 invalid / 0 excluded_test; 54 groups; 1 diagnostic (154 identical duplicates collapsed, 0 conflicts).
- Determinism: two JSON runs over unchanged input → byte-identical.
- Exit-code paths: bad `--format`, unknown flag, missing root → 64; empty root → stable no-data report, exit 0; `--strict` over conflict+invalid input → 65.
- `bash scripts/verify-schema.sh --manifest manifests/i123-tele.yaml` → OK.
- `bash scripts/verify-p3.sh --manifest manifests/i123-tele.yaml` → OK.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i123-tele.yaml --base 0dd73428…`, frozen-surface `git diff --quiet`, `git diff --check`, `verify-frontmatter.sh`, `verify-portability.sh`, full `verify-all.sh`, and Ontos `activate`/`link-check` — recorded in the final report (Ontos baseline: `usable_with_warnings`, 10 validation_errors, `link-check` exit 1, all pre-existing).

## Correction round (R1) — maintainer review of draft PR #243

Maintainer review of PR #243 at head `789a769` returned three actionable items;
all fixed on branch (no external reviewer dispatched — this is a
maintainer-directed local correction, so the light-slice external review count
stays **0/3**):

- **P1a — conflicting attempts still affected statistics.** The old single-pass
  code aggregated the first occurrence and only dropped the later conflicting
  row. Fixed with **two-pass** identity resolution in `build_report`: resolve
  every identity first, then exclude **all** occurrences of any `capture_id`
  with more than one distinct signature. Regression: fixture now expects
  `successful_count == 17` (was 18) and asserts the conflict creates no group.
- **P1b — YAML type confusion could fabricate a success.** `exit_code: false`
  and `0.0` satisfied `exit_code == 0` (Python `False == 0`, `0.0 == 0`). Added a
  genuine-integer guard (`_valid_int`, excludes bool) in `_classify`; such rows
  are now `invalid` (`malformed_field`) + `--strict` fail. Regression: two
  malformed rows asserted excluded (`invalid_count == 6`).
- **P2 — conflict diagnostic disclosed the raw `capture_id`.** The diagnostic
  now cites source locations (`<path>#<index>`) only. Regression: a conflicting
  `capture_id` carrying a canary is asserted absent from JSON and table output.

Focused fixture after fixes: **PASS** (44 assertions; adds [P1a]/[P1b]/[P2]).
Re-ran the aggregate + governed gates (below) — all green; live-data output
unchanged (byte-identical; 447 successful / 138 files).

## Correction round (R2) — maintainer follow-up review

A further P1-equivalence bug was flagged in the R1 signature and fixed (again a
maintainer-directed local correction; external review count stays **0/3**):

- **Signature erased field presence + omitted phase.** `_signature` used
  `row.get()`, so an absent `exit_code` and an explicit `exit_code: null`
  produced the same signature (the malformed row vanished as an "identical
  duplicate" and `--strict` wrongly passed); and the signature omitted `phase`,
  so the same `capture_id` under `B.1` vs `D.5` collapsed into one sample under
  whichever filename sorted first. Fixed: the signature now tags each field
  **absent** vs **present** (with JSON-native value + type — `0`/`false`/`0.0`/
  `"0"` stay distinct) and binds the **resolved grouping dimensions**
  (phase/role/family). `_derive_*` gained an optional `diagnostics` arg so PASS 1
  resolves dims purely for the signature while PASS 2 emits each diagnostic once
  for the counted occurrence.

Regressions added: `[R2]` three distinct conflicts detected (content /
absent-vs-null exit_code / differing-phase); `[R2b]` the differing-phase pair
does not collapse (no `D.5/peer/gemini` group; `B.1/peer/gemini` stays at 5).
Focused fixture: **PASS** (47 assertions). Live-data output unchanged
(byte-identical; only `duplicate_capture_id_collapsed`, no spurious conflicts).

## Review rounds

**0 external.** Local self-review + deterministic tests only; the R1 and R2
corrections were maintainer-directed local PR reviews and dispatched no external
reviewer, so no lifecycle receipt or certification was manufactured.

## Post-merge closeout (2026-07-20)

**MERGED.** PR [#243](https://github.com/ohjonathan/llm-dev-framework/pull/243)
was merged to `main` via **squash commit `a5bb81f8`** (2026-07-20T02:12:45Z,
by `ohjonathan`) under **explicit maintainer merge authority**; **issue #123 is
CLOSED/COMPLETED** (auto-closed by the merged PR — not closed manually). The
merged squash collapsed the implementation commit plus the R1 and R2 correction
commits. `main` then advanced to `00c1fcd8` with the docs-only Ontos merge
archive (`docs/logs/2026-07-19_archive-i123-tele-move6-slice3-pr243-merge.md`).

Authority / boundary facts (unchanged by this closeout):

- Registered independent **light** slice. **0/3 external lifecycle review rounds
  consumed.** No B.1/D.2/D.5/D.6, no strict-P3 board, no certification occurred.
- R1 and R2 were **local PR-review corrections**, NOT external lifecycle-board
  rounds; the 3-round ceiling is untouched and no Round 4 was ever created.
- Telemetry is advisory-only and **never certification evidence**; the merged
  command changed no dispatch/timeout/lifecycle/run-state behavior and altered no
  historical receipt/review/route-attestation/evidence artifact.
- **Move 6: three of seven slices complete.** `i124-fb` is next in sequence but
  is **not started or authorized** by this closeout.

This docs-only closeout (branch `claude/i123-tele-closeout`) reconciled the
current-state trackers/logs to the merged state; it introduces no production,
script, fixture, schema, manifest, template, receipt, or evidence change.
