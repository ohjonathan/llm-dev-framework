---
id: log_20260721_i124-fb
type: log
status: complete
event_type: feature
source: claude
branch: claude/i124-fb
created: 2026-07-21
---

# i124-fb implementation — per-seat provider/route state timeline (V2-I124 / #124)

## Goal

Ship the Move 6 slice-4 residual of issue #124: the operator recipe **plus** the
mechanical, deterministic derivation of provider/route state per phase / round /
seat for a substrate that dies or recovers mid-lifecycle. RP-3 already shipped the
dispatch-attempt state machine and the frozen S2 certifying-fallback semantics; a
docs-only recipe is insufficient, so this slice adds a read-only report that
derives the bookkeeping from the existing immutable records.

## Key decisions

- **Read-only advisory report, modelled on `scripts/dispatch-telemetry.py`.** A new
  `scripts/provider-fallback-state.py` reads the immutable
  `*-dispatch-result.yaml` records (like the i123 telemetry roll-up) and derives a
  per-seat state timeline. It reuses the proven telemetry idioms (sorted
  discovery, tz-aware timestamp parsing, presence-preserving identity signature,
  `sort_keys` no-timestamp emit, exit codes `0/2/64`) rather than building a
  parallel lifecycle-authority system. It does **not** touch the SQLite run-state
  store, `route_trust.py`, or any v1.8 surface.
- **Seat = `(deliverable, role, family, route-identity)`** where route-identity is
  `(execution_provider, execution_cli, serving_provider, wire_protocol, model_id)`
  (evidence_trust_tier is derived, NOT an identity axis). Deliverable comes from an
  explicit `deliverable_id` else the source path (subdir, or filename minus the
  phase token), so records from different deliverables never merge and distinct
  connectors/models never collapse. This is the unit that flips blocked/recovered
  across phases/rounds. Observations are keyed per `(phase, round, capture_id)` and
  ordered by `(canonical-phase-index, phase, round, started_at, capture_id)`.
- **`--head` is an explicit input; the core does no git/wall-clock read.** Last-good
  coverage compares a record's reviewed target against `--head`; absent → `unknown`
  (never claimed). This keeps output deterministic across checkouts.
- **Graceful on incompleteness; fail-closed on contradiction.** The command must be
  usable on the real default `review-board/` corpus (which has legacy rows missing
  `capture_id`/`round` and per-round snapshot files re-recording one `capture_id`).
  MISSING fields → explicit `unknown` + a diagnostic (a missing `capture_id` gets a
  deterministic synthetic per-row identity). CONTRADICTORY input fails closed
  (exit 65, nothing written): a present-but-non-integer `round`, a reversed
  timestamp, an ambiguous phase, a conflicting-duplicate `capture_id` (differing in
  an IMMUTABLE field — supersession-linkage fields are excluded so snapshot files
  collapse, not conflict), or a supersession-graph cycle (self- or multi-node).
  Conflict diagnostics cite source locations only, never the raw `capture_id`.
- **No provider-wide/slice-wide availability boolean.** Blockage is a per-seat enum
  (`declared` / `observed-failures` / `none`); consecutive failures are counted
  mechanically with no invented threshold; "blocked" is only declared when a record
  explicitly declares it.
- **The frozen S2 certifying-fallback rule is referenced, not reimplemented.** The
  report may explain/validate the flow but is never a route selector or
  certification adjudicator, and never retains certification.
- **Terminology reconciliation** (roadmap "last-good / not-covering-HEAD / per
  phase-round-seat / slice-wide boolean" vs the S2 event-spine vocabulary) is
  documented in the spec and mapped onto the immutable records mechanically.

## Impacts

**Changed paths** (12): `scripts/provider-fallback-state.py`, `scripts/llm-dev`,
`examples/i124-fb-provider-fallback-state-fixture.py`,
`examples/eh12-runner-order-fixture.sh`, `scripts/verify-all.sh`,
`manifests/i124-fb.yaml`, `docs/specs/i124-fb-spec.md`, `docs/trackers/i124-fb.md`,
`docs/logs/2026-07-21_i124-fb-implementation.md`, `docs/v2/trackers/implementation.md`,
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`,
`review-board/i124-fb/local-self-review.md`.

**Frozen (proven byte-identical vs base `90a73fc`):**
`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
`scripts/verify-lifecycle.sh`, `scripts/verify-p3.sh`, `scripts/dispatch-telemetry.py`,
`scripts/_lib/route_trust.py`, `scripts/_lib/route_resolver.py`,
`scripts/_lib/route_attestation.py`, `scripts/_lib/run_state_store.py`,
`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`,
`manifest/route-profile.schema.yaml`, `manifest/deliverable-manifest.schema.yaml`,
`manifest/lifecycle-receipt-inventory.schema.yaml`.

## Testing

Local, deterministic, network-free.

- `examples/i124-fb-provider-fallback-state-fixture.py` — **74 assertions** driving
  the real `scripts/llm-dev provider-fallback-state` entrypoint over synthetic
  review-board corpora AND the real default `review-board/` corpus: the kickoff's 13
  required behaviors (last-good preserved + not-covering-HEAD; repeated-timeout
  consecutive failures; blocked→recovered at a later phase;
  blocked→recovered→blocked→recovered on one seat; two same-family/provider seats
  with divergent state and no contamination; retry = new immutable attempt/lineage;
  recovery does not rewrite historical artifacts; fail-closed; input-order
  independence; source bytes unchanged; no availability boolean; old reviewed-target
  ≠ HEAD); the R1 hardening (**usability on the real `review-board/` corpus**;
  cross-deliverable non-merge; `execution_cli`+`model_id` seat separation with no
  false recovery; graceful missing `capture_id`/`round`; multi-node
  supersession-cycle fail-closed; identical-vs-conflicting duplicate); plus three
  **production-mutation controls** (collapsed seat grouping → 1 seat; forced
  HEAD-coverage true; disabled identity-conflict fail-closed) that must FAIL on a
  mutated copy of the real script, plus leakage / usage / empty / positive-control /
  registration checks. **PASS.**
- `bash examples/eh12-runner-order-fixture.sh` — order regression green after the new
  `i124-fb-...|I124` row. **PASS.**
- `bash scripts/verify-schema.sh --manifest manifests/i124-fb.yaml` — **OK.**
- `bash scripts/verify-p3.sh --manifest manifests/i124-fb.yaml` — **OK** (board
  declared for conformance; author `claude` excluded; adversarial provider differs).
- `bash scripts/review-seats.sh --check manifests/i124-fb.yaml` — no GAP; **exit 0.**
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i124-fb.yaml --base 90a73fc…` — in scope.
- Frozen-surface byte-diff (`git diff --quiet 90a73fc… -- <frozen files>`), `git diff --check`, `bash -n` + `py_compile` on changed shell/python — all clean.
- `bash scripts/verify-all.sh` — aggregate PASSED (baseline skips: `verify-shellcheck.sh` [shellcheck not installed], neuralwatt live-probe).
- ShellCheck: not installed in this environment (honest skip recorded); `bash -n` used instead.
- Ontos `link-check`: exit 1, but the branch and the unchanged-base checkout report the
  identical 25 findings (pre-existing invalid `status`/`type` enum values + one duplicate id
  + one YAML parse error, all in files this slice does not touch); **0 branch-introduced**,
  and none of the new i124-fb docs are flagged.

## Correction round (R1, maintainer PR review of PR #245)

The maintainer PR review (external rounds still `0`; this is a local PR-review
correction, not a lifecycle-board round — the i123-tele R1/R2 precedent) raised five
items; all fixed on a new immutable head:

- **P1 usability** — the documented default command exited 65 on the real
  `review-board/` (legacy rows lack `capture_id`), and lacked deliverable identity in
  grouping. Fixed: MISSING fields are now graceful (`unknown` + synthetic identity);
  the seat key now carries a **deliverable** dimension (explicit `deliverable_id` else
  path-derived), so records from different deliverables never merge. Verified: the real
  corpus now derives 61 deliverables / 271 seats at exit 0.
- **P1 route identity** — added `execution_cli` + `model_id` to the seat's
  route-identity and **removed** `evidence_trust_tier` from it (it is derived, surfaced
  per observation only). Distinct connectors/models no longer collapse into one seat.
- **P1 authority** — removed all "independent LIGHT slice" relabeling from the manifest,
  spec, tracker, and self-review; this is **Board C, held / not-run** pending
  authorization (not waived).
- **P2 duplicate/cycle** — reconciled the duplicate contract to the code: byte-identical
  / linkage-only-divergent duplicates collapse (per-round snapshot files), only a
  conflicting IMMUTABLE-field duplicate fails closed; added full older→newer
  supersession-graph cycle detection (catches multi-node cycles, not just self-cycles).
- **P2 auto-close** — the PR body's `Closes #124` was inside inline code and did not
  register; moved to ordinary text.

## Correction round (R2, maintainer PR review of PR #245)

The second maintainer review (external rounds still `0`) raised one remaining P1: the
revised duplicate/conflict signature was still an **allowlist** and therefore too
narrow — two rows sharing a `capture_id` but differing in `dispatch_id`,
`artifact_path`, reviewed target, and blockage state were treated as identical and
silently collapsed, and competing successor links could be selected arbitrarily.

- Fixed: the conflict signature is now the **complete normalized row MINUS exactly the
  four permitted supersession-linkage fields** (`superseded_by_capture_id`,
  `superseded_at`, `supersession_reason`, `supersedes_capture_ids`). Any disagreement
  in **any** other field between two rows sharing a `capture_id` is a conflict.
- Supersession linkage among collapsed duplicates is validated **monotonic**: ≥2
  distinct `superseded_by_capture_id` (competing successors) or divergent
  `superseded_at` / `supersession_reason` / `supersedes_capture_ids` fails closed
  (`non_monotonic_supersession`).
- Regressions added (fixture 47 → **50 assertions**): different `dispatch_id`,
  different `artifact_path`/reviewed target, and competing successor ids each fail
  closed; the identical / linkage-only-divergent collapse positive case is retained.
- Re-verified: the real `review-board/` corpus still derives 61 deliverables / 271
  seats at exit 0 (all real duplicates differ only in permitted linkage fields).

## Correction round (R3, maintainer PR review of PR #245)

The third maintainer review (external rounds still `0`) raised one remaining P1: a
present-but-**malformed** supersession-linkage value was not failing closed — a
wrong-type `superseded_by_capture_id` was silently dropped, and a `string`
`supersedes_capture_ids` was mis-iterated into individual characters.

- Fixed: linkage fields are validated at parse time. A present, non-null
  `superseded_by_capture_id` / `superseded_at` / `supersession_reason` must be a
  string, and `supersedes_capture_ids` must be a list of non-empty strings; any
  other shape fails closed (`malformed_linkage`, exit 65, nothing written). An
  explicit `null` still means "no linkage" and stays usable.
- Regressions added (fixture 50 → **56 assertions**): `superseded_by_capture_id`
  as a list and as an int, `supersedes_capture_ids` as a string and with a
  non-string element, and `superseded_at` as a non-string each fail closed; an
  explicit-null-linkage row stays exit 0.
- Re-verified: the real `review-board/` corpus is unaffected (its linkage values
  are all well-formed) — still 61 deliverables / 271 seats at exit 0.

## Advisory Board-C dispatch (B.1, provider-limited) + correction round R4

The maintainer authorized external Board-C transmission for target
`41b7d766…`. Route-readiness probes (minimal, 0 review rounds): **codex** returned
`gpt-5.5`; **glm/NeuralWatt** returned `ok` (`glm-5.2`); **gemini/AGY** hung >14 min
on a `say ok` probe (the substrate-death case #124 is about). With only 2 of the 3
non-author certifying families live and substitution default-denied, strict-P3 was
unreachable, so — per the maintainer's choice — an **advisory, provider-limited**
B.1 review was transmitted against `41b7d766…` (**external round 1 of 3**):

- **codex/peer completed** (real external review; 8 findings). **glm/adversarial
  timed out** on the full packet (~33 min, no output, stopped) — like gemini. So
  the advisory board itself degraded to one completed reviewer. Recorded honestly
  as provider-limited (`review-board/i124-fb/advisory/B.1-provider-limited-record.yaml`,
  with a `re_adjudication_queue`); NOT strict-P3; **certification HELD**.

**R4 — codex's advisory findings, all fixed** (each with a fixture regression
`[F1]`..`[F7]`; fixture 56 → **74 assertions**):

- **[F1] blocker** — flat filenames with the phase not the last token
  (`thing-B.1-gemini-…`) split the cross-phase seat. Fixed: deliverable derivation
  strips the phase token wherever it appears. (Real corpus: this correctly merges
  the `issue-201-…-<phase>-<family>` files per family across phases → 61→**55
  deliverables**, seats unchanged 271, 568 observations.)
- **[F2] blocker** — competing successors (`A.superseded_by=B` while another
  `supersedes:[A]`) were accepted. Fixed: each attempt may have ≤1 successor
  (`competing_successors` → fail closed).
- **[F3] major** — validated supersession edges were ignored when ordering on a
  timestamp tie. Fixed: a chain-rank tiebreak orders predecessor before successor.
- **[F4] major** — id-less rows tie-broke on row index (input-order-dependent).
  Fixed: synthetic identity is now **content-addressed** (order-independent).
- **[F5] major** — `default=str` let distinct non-JSON-native values collapse in
  the conflict signature. Fixed: type-tagged serialization.
- **[F6] major** — an empty-string `supersedes_capture_ids` element was silently
  dropped. Fixed: it now fails closed (spec: non-empty strings).
- **[F7] major** — an invalid-UTF-8 file produced a traceback (exit 1). Fixed:
  caught → `file_parse_error`, exit 65.
- **(doc)** reverted an unrelated i123-tele control-history drift (R1/R2 →
  "R1/R2/R3"), restoring its true two corrections.

Codex found **no** hidden write, provider-wide availability boolean,
route-selection behavior, certification/trust claim, or frozen-surface change.
Re-verified after R4: fixture 63/0, aggregate `verify-all.sh` green, real corpus
55 deliverables / 271 seats at exit 0.

## Round 2 (limited 2-family) + correction round R6

AGY remained unavailable, so the maintainer approved a **limited 2-family** advisory
B.1 review vs `07a0a40` (external round 2 of 3): codex/peer completed; glm/NeuralWatt
timed out on the full packet again. codex confirmed the R4 fixes hold narrowly and
found 9 more findings (7 major + 2 minor). #9 was a real regression (committed codex
raw files' markdown trailing whitespace broke `git diff --check` / `G-branch-1`),
fixed in R5. The maintainer then chose "fix, then merge-override (cert held)"; **R6
fixes ALL of them** with regressions `[G1]`..`[G8]`:

- **G1** id-less identity is unique-per-row again (two byte-identical failed rows are
  two attempts — no undercount of the "N timeouts"); input-order independence now
  comes from a content-hash tiebreak in the order key, not the identity.
- **G2** ordering is by the actual **instant** (POSIX timestamp), not lexical
  `isoformat()`; chain rank precedes the instant so a supersession predecessor (even
  with unknown time) is never ordered after its successor.
- **G3** the `supersedes` direction is time-checked too, and duplicate-snapshot
  linkage is **unioned** on collapse (a cycle spread across snapshots is caught).
- **G4** the conflict signature is a type-preserving, order-stable **canonical** form:
  int vs str dict keys no longer collapse; set-valued fields are deterministic across
  `PYTHONHASHSEED`.
- **G5** `round: null` (present-but-null) and duplicate YAML keys fail closed (a
  duplicate-key-rejecting loader).
- **G6** blockage reflects the **final** observation (`observed-failures` when the last
  trailing record declares no block).
- **G7** contradictory reviewed-target aliases fail closed.
- **G8** `model_used` dropped as a model-identity fallback (spec: `model_id`, then
  `resolved_model`).

Re-verified after R6: fixture **74/0**; real corpus unchanged (55 deliverables / 271
seats / 568 observations, exit 0, byte-identical across runs); aggregate
`verify-all.sh` green. R6 fixes are **local corrections (0 external rounds)**; still
provider-limited, NOT strict-P3, certification **HELD**.

## Review rounds

**2 external review rounds consumed (of 3).** Board tier = **Board C** (required; not
waived, not reclassified as a light slice). Round 1 = advisory provider-limited B.1
vs `41b7d76` (codex completed → R4 fixes). Round 2 = maintainer-approved **limited
2-family** advisory B.1 vs `07a0a40` (AGY unavailable): codex completed (9 robustness
findings — #9 committed-whitespace gate break fixed here; #2–#9 tracked, low practical
impact on the well-formed real corpus); glm/NeuralWatt stalled on the full packet
again. Both rounds NOT strict-P3, certification **HELD**. The PR-review corrections
R1/R2/R3/R4 are local corrections (not lifecycle-board rounds) and do not consume
rounds. **1 external round remained at merge**; a strict-P3 Board C (≥3 route-ready
non-author families) against a new immutable target is still required for any
certification.

## Post-merge closeout (2026-07-22)

**MERGED.** PR [#245](https://github.com/ohjonathan/llm-dev-framework/pull/245) was
merged to `main` via **squash commit `6746e256`** (2026-07-22T04:07:18Z, by
`ohjonathan`; final source head `f577264e`) under an **explicit maintainer
merge-override with strict-P3 certification HELD**; **issue #124 is CLOSED/COMPLETED**
(auto-closed by the merged `Closes #124` — not closed manually). The merged squash
collapsed the implementation commit plus the R1–R6 correction commits. `main` then
advanced to `1ed9b8f` with the docs-only Ontos merge archive
(`docs/logs/2026-07-22_i124-fb-v2-i124-124-move-6-slice-4-merged-via-pr-2.md`).

Authority / boundary facts (unchanged by this closeout):

- **Board C** (required; not waived, not reclassified as a light slice).
  **2 of 3 external review rounds consumed; 1 remained at merge.** Both were
  **advisory, provider-limited B.1 rounds** (round 1 vs `41b7d76`, round 2 =
  maintainer-approved limited 2-family vs `07a0a40`): codex/peer completed both;
  gemini/AGY unavailable and glm/NeuralWatt stalled on the full packet both rounds,
  so strict-P3 (≥3 route-ready non-author families) was **not reached** and **no
  strict-P3 Board C completed**.
- The merge was a **maintainer merge-override**, not a board result: **certification
  is HELD / not claimed**, and a strict-P3 re-adjudication remains queued for a new
  immutable target once gemini/AGY recovers and glm can complete a full packet.
- The derived state / advisory review is **never certification evidence**; the merged
  command changed no dispatch/timeout/lifecycle/run-state behavior and altered no
  historical receipt/review/route-attestation/evidence artifact. R1–R6 were **local
  PR-review / advisory-finding corrections**, NOT external lifecycle-board rounds; the
  3-round ceiling is untouched and no Round 4 was created.
- **Move 6: four of seven slices complete.** `i129-capture` is next in sequence but is
  **not started or authorized** by this closeout (as are `i87-lean`, `i125-eh15c`).

This docs-only closeout (branch `claude/i124-fb-closeout`) reconciled the current-state
trackers/logs/spec to the merged state; it introduces no production, script, fixture,
schema, manifest, template, receipt, review-board, route-attestation, evidence, or
certification change.
