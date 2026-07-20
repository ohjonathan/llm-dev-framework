---
id: i123-tele-spec
type: spec
status: active
source: claude
created: 2026-07-19
---

# i123-tele — advisory dispatch-duration telemetry roll-up

## Context

Issue [#123](https://github.com/ohjonathan/llm-dev-framework/issues/123)
("Emit per-dispatch wall-clock telemetry to seed `estimated_duration`") is
`V2-I123` and Move 6 slice 3 of 7. Every dispatch-result row already carries
`started_at` / `ended_at`; this slice adds a **deterministic, read-only,
advisory** roll-up over those timestamps so an operator can eyeball how long
dispatches actually take, grouped by lifecycle phase, review role, and executed
model family. The advisory p90 it reports is a *seed suggestion* for
`estimated_duration` and is **never certification evidence**.

The slice is **observational only**. It never writes, normalizes, or mutates a
source file, and it changes nothing about dispatch execution, timeout behavior,
scheduling authority, lifecycle decisions, certification, trust, evidence,
receipts, or run-state.

## Lifecycle classification (recorded here — no legal manifest field exists)

- **Registered independent LIGHT slice.** No strict-P3 board is required; no
  certification claim is permitted. External review transmission is **not**
  authorized by the kickoff — no Codex/Gemini/GLM/Claude reviewer was dispatched.
- **Review rounds consumed: 0.** Hard review-round ceiling = **3** across the
  slice; a Round 4 is never created. Local self-review + the deterministic
  fixture are the evidence and manufacture no lifecycle receipt or certification.
- The manifest `model_assignments` board is **declared for schema + `verify-p3.sh`
  conformance only** (verify-p3 unconditionally requires ≥3 non-author families on
  B.1/D.2/D.5) and was **not dispatched**.

## Command surface

```
scripts/llm-dev dispatch-telemetry [--root <path>] [--format table|json] [--strict]
```

- Default `--root` is the repository's `review-board/`.
- Recursively reads canonical `*-dispatch-result.yaml` files (and the
  round-suffixed `*-dispatch-result.rN.yaml` variant — both carry real,
  distinct per-round attempts) under the selected root. No directory is
  excluded; identity/dedup handling (below) makes baseline/invalidated mirrors
  safe.
- Default format is a concise human-readable table; `--format json` emits a
  stable, versioned envelope.
- `--strict` returns nonzero if malformed/ambiguous input rows are encountered.
- The command is read-only: it never creates, updates, or normalizes any source
  file, and emits no generated-at timestamp or other nondeterministic output.
  Discovered paths, parsed attempts, groups, and diagnostics are all sorted.

### Exit codes

| Code | Meaning |
|---|---|
| `0`  | success (including a stable, valid no-data report) |
| `2`  | PyYAML unavailable (honest skip; matches `scripts/emit-goal-card.py`) |
| `64` | invalid arguments / usage error (`EX_USAGE`) |
| `65` | `--strict` **and** malformed/ambiguous input rows were encountered (`EX_DATAERR`) |

`--strict` violations are: invalid-timestamp rows, malformed-scalar rows
(e.g. a non-integer `exit_code`), conflicting-`capture_id` rows, and structurally
malformed files/rows. Unknown phase/role/family buckets and an ambiguous-phase
filename are truthful diagnostics, **not** strict violations.

## Input & identity rules

Each `results[]` row is an immutable attempt. Identity is a non-empty
`capture_id`, else a deterministic `<relative-source-path>#<row-index>`.

- Identical repeated `capture_id` rows are counted **once**
  (`duplicate_capture_id_collapsed` diagnostic). The content signature is
  **presence-preserving**: it records, for each of
  family/actual_executed_family/role/status/exit_code/timed_out/started_at/
  ended_at/test_mode, whether the field is **absent** or **present** (with its
  JSON-native value + type) — so an absent field and an explicit `null` are
  distinct (`exit_code` missing ≠ `exit_code: null`), as are `0` / `false` /
  `0.0` / `"0"`. The signature also binds the **resolved grouping dimensions**
  (phase, role, family), so the same `capture_id` declared under different
  phases (e.g. `B.1` vs `D.5`) is a conflict, not a silent collapse.
- Conflicting rows sharing a `capture_id` (differing signature) are
  malformed/ambiguous. Identity resolution is **two-pass**: every occurrence is
  gathered first, then any `capture_id` carrying more than one distinct
  signature has **all** of its occurrences excluded from every statistic — never
  just the later one. The `conflicting_capture_id` diagnostic cites source
  locations only; it never echoes the raw `capture_id` (which may be
  attacker-controlled or accidentally secret-bearing). Conflicts fail under
  `--strict`.
- Distinct attempts from every round — including superseded attempts — are all
  included; a lifecycle is never collapsed to its latest round.
- `test_mode: true` rows are excluded from operational statistics and counted as
  `excluded_test_count`.

Historical result rows are never modified to add telemetry fields.

## Dimension derivation

- **Phase** — an explicit valid row `phase` field when present; otherwise the
  single distinct canonical dotted token (`B.1`/`B.2`/`B.3`/`D.1`..`D.6`) in the
  result's relative path/filename; zero matches → the literal bucket `unknown`;
  ≥2 distinct → `unknown` + a diagnostic. Never guessed from prose; an
  unknown-phase attempt is never dropped.
- **Role** — the row `role`; missing/malformed → `unknown` + a diagnostic.
- **Family** — a non-empty `actual_executed_family`, else `family`;
  missing/malformed → `unknown`. No grouping by provider, account, model,
  connector, trust tier, capability score, or evidence class.

## Outcome classification (preserves the #122 timeout invariant)

Each distinct, non-`test_mode` attempt falls into exactly one bucket, evaluated
in this order:

1. **wedged** — **only** when `timed_out: true` is explicitly present. A wedge is
   never inferred from `exit_code: 124` or a long duration; a natural provider
   exit 124 without `timed_out` is a *failure*. Wedged attempts increment
   `wedged_count` and are excluded from median/p90/max/seed.
2. **successful** — `status: completed` **and** `exit_code: 0` **and** valid
   `started_at`/`ended_at` **and** nonnegative elapsed. `exit_code` must be a
   **genuine integer** — a bool or float (`false`, `0.0`) is rejected, since
   Python evaluates `False == 0` and `0.0 == 0` and would otherwise let a
   malformed row fabricate a success. Only successful samples feed `count`,
   median, p90, max, and the seed.
3. **invalid** — reported via `invalid_count` + a stable diagnostic (source
   location only, never a raw row), excluded from all timing distributions, and a
   `--strict` violation. Two cases: (a) a would-be successful row whose
   timestamps are missing/malformed/timezone-naive/reversed (`invalid_timestamp`);
   and (b) a row whose `exit_code` is present but not a genuine integer — e.g. a
   bool or float (`malformed_field`). Not coerced.
4. **failed** — everything else (nonzero exit, non-`completed` status, or an
   indeterminate row). Increments `failed_count`; excluded from successful-duration
   statistics.

## Deterministic statistics

- Timestamps are parsed as RFC-3339/ISO-8601 with `Z` or an explicit UTC offset;
  timezone-naive values are invalid. Elapsed seconds are computed from
  timezone-aware datetimes.
- **Median** — odd count: the middle sorted value; even count: the arithmetic
  mean of the two middle values (a half-integer is possible and exact in binary
  float).
- **P90** — nearest-rank: sort ascending; select one-based index
  `ceil(0.90 × n)`, computed with **exact integer arithmetic**
  (`ceil(9n/10) == (9·n + 9) // 10`) so no floating-point rounding can shift the
  index.
- **Maximum** — the largest successful duration.
- `estimated_duration_seed_seconds = p90_seconds`.
- With zero successful samples, median/p90/max/seed are `null` (`—` in the
  table) while `failed_count`/`wedged_count` still appear.
- **Numeric rendering** — durations are whole seconds; a value is rendered as a
  JSON integer when integral, else as its exact float (e.g. an even-count median
  `55.5`). Combined with `sort_keys=True` and no timestamp, two runs over
  unchanged inputs produce byte-identical JSON.

## Machine-readable envelope

```
{
  "format_version": 1,
  "summary": { files_scanned, rows_seen, successful_count, failed_count,
               wedged_count, invalid_count, excluded_test_count },
  "groups": [ { phase, role, family, count, failed_count, wedged_count,
                median_seconds, p90_seconds, max_seconds,
                estimated_duration_seed_seconds } ],   // sorted by (phase,role,family)
  "diagnostics": [ { code, message } ]                 // sorted; no raw rows/secrets
}
```

The output never emits prompt/artifact content, credentials or environment
variables, endpoint URLs, raw command arguments, model IDs, file contents,
evidence/trust/certification fields, or capability scores. Telemetry is never
certification evidence.

## Verification

Local, deterministic, network-free:
`examples/i123-dispatch-telemetry-fixture.py` drives the real
`scripts/llm-dev dispatch-telemetry` entrypoint over synthetic inputs and proves
all 18 required coverage points plus a mutation/non-vacuity control; it is
registered exactly once via the EH-12 table-driven runner in
`scripts/verify-all.sh` (mirrored in `examples/eh12-runner-order-fixture.sh`).
See `docs/logs/2026-07-19_i123-tele-implementation.md` for the full run log.

## Frozen / out of scope

`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
`scripts/verify-lifecycle.sh`, the run-state/route-resolution libraries, and the
receipt/run-state schemas remain byte-identical. This slice does not add
`duration_seconds` to results/receipts, modify historical artifacts, write to
`run_event_log`, auto-update `estimated_duration`, change timeout/retry/fallback/
scheduling, touch route/trust/evidence/capability/certification, or add a
daemon/database/cache/network/background process.
