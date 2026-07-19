---
id: eh9-eh12-spec
type: spec
status: active
source: claude
created: 2026-07-18
---

# eh9-eh12 — first-party producer round-trip fixture (EH-9) + table-driven verify-all runner (EH-12)

## Context

Move 6 slice 2 of 7. This slice welds two engineering-health items into one
sequential deliverable:

- **EH-9** (issue #138, CLOSED/COMPLETED via PR #241): the plain **first-party** producer round-trip is
  not separately pinned. Its spike (2026-07-01, recorded in
  `docs/trackers/engineering-health.md`) concluded **ZERO-EDIT-FEASIBLE** — the
  designed `--cli-binary`/`--test-mode` test path already exposes everything the
  round-trip needs; no wrapper/verifier hook is required. Tier: fixture review,
  **no board**.
- **EH-12**: convert the compatible standalone Python-fixture registrations in
  `scripts/verify-all.sh` into an ordered, sequential, table-driven runner in
  the existing `lifecycle_fixtures=()` style, and register EH-9 through it.
  Tier: **lifecycle board** (gate infrastructure).

Because the combined slice contains EH-12 (gate infrastructure), the controlling
review tier is a **lifecycle board — NOT strict-P3 certification**. EH-9's
"no board" floor is subsumed. Author family = Claude/Anthropic (excluded from
every certifying seat; any Claude self-review is advisory-only). This slice
never claims strict-P3 certification.

## Scope

Allowed: `examples/eh9-first-party-round-trip-fixture.py`,
`examples/eh12-runner-order-fixture.sh`, `scripts/verify-all.sh`,
`manifests/eh9-eh12.yaml`, this spec, `docs/trackers/eh9-eh12.md`, the three
reconciled trackers, one implementation log, `review-board/eh9-eh12/`.

Forbidden (frozen): `scripts/dispatch-family-review.sh`,
`scripts/verify-lifecycle.sh`, `scripts/verify-family-dispatch.sh`, receipt
schemas, `scripts/_lib/route_trust.py` / `route_attestation.py` /
`route_redaction.py`, templates, historical receipts/review evidence,
release/version/tag surfaces, and any later Move 6 slice.

## EH-9 — mechanism (decided: fallback-mode, literal contract)

`--cli-binary <stub>` REQUIRES `--test-mode` (R-8 guard). `--test-mode` tags the
appended receipt `strict_p3_candidate: false` / `provider_limited_fallback:
true` and creates a `schema_version: 1` inventory (so no `fallback_disclosure`
block is required). The receipt carries no attested-third-party/router metadata,
so it is a **plain first-party** receipt. `verify-lifecycle.sh` therefore accepts
it only in **`--mode provider-limited-fallback`** (strict-p3 mode rejects a
non-strict receipt), with a small fixture-authored `provider_limited_review_exception`
manifest anchored at the adopter root. Both production scripts stay unedited.

### EH-9 acceptance matrix

| # | Contract requirement | How the fixture proves it | Result |
|---|---|---|---|
| 1 | Real production dispatch + lifecycle-verifier entrypoints | shells out to `scripts/dispatch-family-review.sh` and `scripts/verify-lifecycle.sh` | PASS |
| 2 | Synthetic/local only — no live provider/credential/network | local synthetic `claude` stub via `--cli-binary`; `--test-mode` | PASS |
| 3 | Exercise the designed `--cli-binary`/`--test-mode` path | dispatch run with both flags + `--append-receipt` | PASS (rc=0) |
| 4 | Plain first-party route (not attested third-party/router) | asserts receipt has none of `evidence_trust_tier`/`serving_provider`/`wire_protocol`/`route_attestation_profile_id`/`opencode_*` | PASS |
| 5 | Artifact/result/receipt mutually bound | receipt `output_artifact_sha256` == sha256(artifact) == result `artifact_sha256`; prompt sha256 match; `dispatch_result_path` resolves | PASS |
| 6 | Appended receipt actually consumed by lifecycle verification | `verify-lifecycle --mode provider-limited-fallback` → rc=0, `status=provider_limited_fallback_complete` | PASS |
| 7 | Non-vacuous negative control (remove or corrupt) | (A) remove appended receipt → rc=1 `review_pending`; (B) corrupt `output_artifact_sha256` → rc=1 `hash-mismatch` | PASS |
| 8 | Preserve the fixture-bypass production guard | `--skip-dispatch-verification` without `LLM_DEV_TEST_FIXTURE=1` → rc=64 (refused) | PASS |

Command: `python3 examples/eh9-first-party-round-trip-fixture.py` → exit 0.

## EH-12 — table-driven runner (decided: conservative contiguous migration)

A single ordered `python_fixtures=()` array + sequential loop replaces the
previously hand-unrolled contiguous EH-1/EH-2/EH-5/EH-6/EH-7 block in place; the
new EH-9 fixture registers as one declarative line in the same array.

### EH-12 acceptance matrix

| Requirement | How satisfied |
|---|---|
| Simple ordered array, `lifecycle_fixtures=()` style | `python_fixtures=()` pipe-delimited `name\|label` rows, `IFS='\|' read` loop |
| Compatible fixture registers in one declarative line | one `"name.py\|EH-n"` row per fixture |
| Sequential — no background/concurrency/batching/reorder | plain `for` loop; regression asserts no `&`/xargs/parallel |
| Preserve existing fixture order + operator headings | 5 migrated headings byte-identical + in order; loop emits `::: <name> (<label>) :::` |
| Preserve exit handling (0=pass / 2=skip / other=fail) | loop maps `py_rc` 0→pass, 2→`skipped+=`, else→`failed+=` |
| Preserve failure aggregation + final verify-all result | per-fixture names roll into shared `failed`/`skipped` ledgers (unchanged names) |
| Migrate only homogeneous standalone Python invocations | only the 5 plain `python3 examples/<f>.py` EH fixtures migrated |
| Leave specialized blocks in place | see inventory below |
| Not a test-runner redesign | one array + one loop, scoped to the contiguous EH block |
| Register the new EH-9 fixture via the new mechanism | `eh9-first-party-round-trip-fixture.py\|EH-9` row |

Command: `bash examples/eh12-runner-order-fixture.sh` → exit 0 (8 assertions).

### Migrated vs specialized inventory

Migrated (homogeneous, contiguous, all always-pass plain `python3 examples/<f>.py`):

| Fixture | Label | Prior exit-2 path? |
|---|---|---|
| route-trust-derivation-fixture.py | EH-1 | none |
| route-attestation-profile-fixture.py | EH-2 | none |
| strip-comments-invariant-fixture.py | EH-5 | none |
| fallback-enum-drift-fixture.py | EH-6 | none |
| lib-common-helpers-fixture.py | EH-7 | none |
| eh9-first-party-round-trip-fixture.py | EH-9 | yes (skip on missing pyyaml) — NEW |

Deliberately **not** migrated (specialized; left in place): the two Pattern-A
exit-2 fixtures (`provider-limited-exception`, `redispatch-evidence-repair`),
`model-routing-neuralwatt-opencode-live-probe.py` (live-probe env gate), the
`_v2w2_rp2_fx` rp2 loop (absent-file skip), the `-live-probe` variants, and
every glob/bash/env-prefixed/custom-arg/expected-failure block. The other
non-contiguous homogeneous Pattern-B fixtures are intentionally left in place to
avoid relocating them past interleaved non-migrated neighbors (which would break
"preserve existing fixture order"); EH-12 is scoped to the contiguous EH block
plus EH-9, not a global runner redesign.

### Mechanical before/after order-preservation proof

Operator-visible headings for the migrated region, extracted mechanically
(BEFORE = `git show main:scripts/verify-all.sh`; AFTER = derived from the
`python_fixtures=()` array the loop iterates):

```
BEFORE (main)                                        AFTER (branch)
::: route-trust-derivation-fixture.py (EH-1) :::     ::: route-trust-derivation-fixture.py (EH-1) :::
::: route-attestation-profile-fixture.py (EH-2) :::  ::: route-attestation-profile-fixture.py (EH-2) :::
::: strip-comments-invariant-fixture.py (EH-5) :::   ::: strip-comments-invariant-fixture.py (EH-5) :::
::: fallback-enum-drift-fixture.py (EH-6) :::        ::: fallback-enum-drift-fixture.py (EH-6) :::
::: lib-common-helpers-fixture.py (EH-7) :::         ::: lib-common-helpers-fixture.py (EH-7) :::
                                                     ::: eh9-first-party-round-trip-fixture.py (EH-9) :::  <- NEW
```

The 5 migrated headings are byte-identical and in identical order; EH-9 is the
only new fixture heading, appended after EH-7. `git diff main --
scripts/verify-all.sh` is confined to a single contiguous hunk (`@@ -1679,56
+1679,65 @@`), proving no other block moved and global fixture order is
preserved. The only additions in that hunk beyond the migrated rows are the
EH-9 row and one adjacent standalone bash block registering the EH-12 focused
regression (`::: eh12-runner-order-fixture.sh :::`) immediately after the loop.

Exit-2 semantics: the migrated EH-1/2/5/6/7 fixtures never emit exit 2 (verified
by inspection), so the runner's `2 = honest skip` branch is **dormant** for them
— zero observable behavior change. It correctly honest-skips only the newly
registered EH-9 fixture when python3/pyyaml is unavailable. This aligns the
migrated fixtures with the contract's stated `2 = honest skip` at no behavior
cost, and the final verify-all result is unchanged when dependencies are present.

## Verification

See `docs/logs/2026-07-18_eh9-eh12.md` for the full focused + aggregate
verification results and honest environment skips.
