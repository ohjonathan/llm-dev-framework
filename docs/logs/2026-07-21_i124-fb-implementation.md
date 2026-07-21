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
- **Seat = `(role, family, route-identity)`.** This is the unit that flips
  blocked/recovered across phases/rounds and preserves seat isolation (two seats
  of the same family/provider that differ by role/route are distinct). Observations
  are keyed per `(phase, round, capture_id)` and ordered by
  `(canonical-phase-index, phase, round, started_at, capture_id)`.
- **`--head` is an explicit input; the core does no git/wall-clock read.** Last-good
  coverage compares a record's reviewed target against `--head`; absent → `unknown`
  (never claimed). This keeps output deterministic across checkouts.
- **Fail-closed is the DEFAULT (exit 65, nothing written), not gated behind a flag.**
  #124 requires trustworthy mechanical bookkeeping, so malformed / contradictory /
  ambiguous / duplicate identity or round data yields a stderr diagnostic and no
  derived timeline. This is a documented, defensible strengthening over telemetry's
  `--strict`-gated model. Conflict diagnostics cite source locations only, never the
  raw `capture_id`.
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

- `examples/i124-fb-provider-fallback-state-fixture.py` — **42 assertions** driving
  the real `scripts/llm-dev provider-fallback-state` entrypoint over synthetic
  review-board corpora: the kickoff's 13 required behaviors (last-good preserved +
  not-covering-HEAD; repeated-timeout consecutive failures; blocked→recovered at a
  later phase; blocked→recovered→blocked→recovered on one seat; two same-family/
  provider seats with divergent state and no contamination; retry = new immutable
  attempt/lineage; recovery does not rewrite historical artifacts; fail-closed on
  malformed/duplicate/ambiguous input; input-order independence; source bytes
  unchanged; no availability boolean; old reviewed-target ≠ HEAD) plus three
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

## Review rounds

**0 external review rounds consumed.** This is the registered independent LIGHT
slice: no strict-P3 board was dispatched, external transmission is not authorized by
the kickoff, and no certification is claimed. Board tier for the (unrun) residual is
Board C.

## Post-merge closeout

Draft PR opened against `main` with `Closes #124` (effective only on merge). #124
remains OPEN until then; certification held; `i129-capture` and all later Move-6
slices remain unstarted. The single next maintainer decision is to authorize external
Board-C transmission or to make a later merge decision without fabricating
certification.
