---
id: i123-tele-tracker
type: tracker
status: complete
source: claude
created: 2026-07-19
---

# i123-tele tracker (Move 6, slice 3 of 7)

**Issue:** [#123](https://github.com/ohjonathan/llm-dev-framework/issues/123) — per-dispatch wall-clock telemetry seeding `estimated_duration`. Handle `V2-I123`; addendum §7.
**Review tier:** registered independent **LIGHT** slice — **no strict-P3 board**, **no certification claim**, advisory-only. External review transmission NOT authorized; **0 review rounds consumed**; hard ceiling 3, never a Round 4.
**Author family:** Claude/Anthropic (self-authored; local self-review only). The manifest board is declared for schema/`verify-p3` conformance but **not dispatched**.
**Branch:** `claude/i123-tele`. **Worktree:** `../wt-i123-tele`. **Base:** `origin/main` `0dd73428c2b0fba0dd1da0c2afaec5a20f3b3aa4` (PR #241 `664998a6` + PR #242 `0ef3f076` + archive `0dd73428` are ancestors).
**Manifest:** [`manifests/i123-tele.yaml`](../../manifests/i123-tele.yaml). **Spec:** [`docs/specs/i123-tele-spec.md`](../specs/i123-tele-spec.md).

## Status

| Phase | State |
|---|---|
| A (spec) | complete — [`docs/specs/i123-tele-spec.md`](../specs/i123-tele-spec.md) |
| C (implementation) | complete — `scripts/dispatch-telemetry.py` + `scripts/llm-dev` wiring + fixture + EH-12 registration |
| verification (local) | green — dedicated fixture (**47 assertions**: 18 coverage points + mutation control + R1/R2 regressions [P1a]/[P1b]/[P2]/[R2]/[R2b]), `verify-schema --manifest`, `verify-p3 --manifest`, changed-path scope gate, frozen-surface byte-equality, `git diff --check`, aggregate `verify-all.sh` |
| correction (R1, maintainer review of PR #243) | applied — (P1a) two-pass conflict exclusion (ALL occurrences of a conflicting `capture_id` excluded, not just the later one); (P1b) genuine-integer `exit_code` guard so `false`/`0.0` cannot fabricate a success (→ `malformed_field`, `--strict` fail); (P2) conflict diagnostic cites source locations only, never the raw `capture_id`. **0 external review rounds consumed** (maintainer-directed local correction). |
| correction (R2, maintainer follow-up) | applied — presence-preserving, phase-binding signature: an absent field ≠ explicit `null` and `0`/`false`/`0.0`/`"0"` stay distinct, and the resolved grouping dims (phase/role/family) are part of the signature so the same `capture_id` under different phases is a conflict, not a silent collapse. Regressions [R2]/[R2b] added; fixture now 47 assertions. **0 external review rounds consumed.** |
| B.1 / D.2 / D.5 (board) | **not dispatched** — light advisory slice; no strict-P3 board required, none run. Rounds consumed: **0**. |
| D.6 / certification | **n/a** — no certification is claimed or permitted for this light slice; telemetry is never evidence |
| merge | **MERGED 2026-07-20** — PR [#243](https://github.com/ohjonathan/llm-dev-framework/pull/243) squash `a5bb81f8` under **explicit maintainer merge authority**; **#123 CLOSED/COMPLETED** (auto-closed by the merged PR). Light/advisory, **0 external review rounds**, not strict-P3 certified. Ontos merge archive: `docs/logs/2026-07-19_archive-i123-tele-move6-slice3-pr243-merge.md`; closeout: `docs/logs/2026-07-19_close-i123-tele-move6-slice3.md`. |

## Command

`scripts/llm-dev dispatch-telemetry [--root <path>] [--format table|json] [--strict]` — deterministic, read-only advisory roll-up of dispatch wall-clock timestamps grouped by phase / role / executed family. Exit codes: `0` ok, `2` PyYAML-missing skip, `64` usage error, `65` `--strict` data violation.

## Changed paths

- `scripts/dispatch-telemetry.py` — the advisory roll-up implementation (identity/dedup, phase/role/family derivation, wedged/failed/successful/invalid classification, exact median + nearest-rank p90 + max + seed, JSON envelope + table).
- `scripts/llm-dev` — `cmd_dispatch_telemetry()` handler + `main()` dispatch arm + `usage()` list/Note.
- `examples/i123-dispatch-telemetry-fixture.py` — deterministic, network-free fixture (18 points + mutation control) driving the real entrypoint.
- `scripts/verify-all.sh` — registers the fixture once via the EH-12 `python_fixtures=()` array.
- `examples/eh12-runner-order-fixture.sh` — companion mirror: the identical row in the `expected_order` assertion (keeps the order-regression green; not a second registration).
- `manifests/i123-tele.yaml` — schema-clean light-slice manifest.
- `docs/specs/i123-tele-spec.md`, `docs/trackers/i123-tele.md`, `docs/logs/2026-07-19_i123-tele-implementation.md` — spec/tracker/log.
- `docs/v2/trackers/implementation.md`, `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — truthful tracker reconciliation.
- `review-board/i123-tele/local-self-review.md` — local self-review note (no board dispatched).

## Frozen / out of scope

Byte-identical vs base: `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`, the run-state/route-resolution libs, and receipt/run-state schemas. No `duration_seconds` added to results/receipts; no historical artifact modified; no `run_event_log` write; no auto-update of `estimated_duration`; no timeout/retry/fallback/scheduling change; no route/trust/evidence/capability/certification touch; no daemon/db/cache/network. `i124-fb` and all later Move-6 slices remain unstarted.

## Watch item

The advisory p90 seed is a suggestion, **never certification evidence**, and must never auto-update `estimated_duration` or feed trust/evidence/capability/certification. A wedge is ONLY an explicit `timed_out: true` (#122 invariant); a natural exit 124 is a failure, not a wedge.
