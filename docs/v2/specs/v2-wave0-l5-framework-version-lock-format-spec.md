---
id: v2-wave0-l5-framework-version-lock-format-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
---

# v2 Wave 0 — L5 `.framework-version` lock-file FORMAT (W0-L5)

This is the **W0-L5 contract**: the repo-root `.framework-version` lock-FILE
FORMAT and the per-slice **check contract** (what a slice must verify against
the lock). It freezes the **FORMAT only**.

> **This spec deliberately does NOT commit a live root `.framework-version`
> file.** A committed lock file would be consumed by downstream slices as
> engine/run state and would couple every slice to a specific frozen value
> before the format is even reviewed. W0-L5 freezes the SHAPE so slices can
> author their checks against a stable contract; the live root lock is
> introduced (and maintained) by a later wave/release step, not here.

## 1. Purpose

The `.framework-version` lock pins the framework bundle version (and a small
set of contract fingerprints) that a working tree is operating against, so a
per-slice check can fail closed when a slice runs against a bundle it was not
authored for. It is the single, repo-root source of truth for "which framework
bundle is this tree." It is NOT run state, NOT evidence, NOT a strict-P3
surface, and carries NO `evidence_trust_tier`.

## 2. File format

- **Location:** repo root, filename `.framework-version`.
- **Encoding:** YAML (parses as YAML; a strict superset-of-JSON document is
  also valid YAML), UTF-8, LF line endings.
- **Top-level type:** object.

### 2.1 Fields

| Field | Required | Type / shape | Meaning |
|---|---|---|---|
| `lock_format_version` | required | integer, `1` | Version of THIS lock-file format. Bump only when the lock shape itself changes. |
| `framework_version` | required | string, semver `^\d+\.\d+\.\d+$` | The framework bundle version this tree is locked to (e.g. `1.14.0`). |
| `manifest_schema_max` | optional | string, semver | Highest `manifest_version` / schema value the bundle supports. |
| `contract_fingerprints` | optional | object | Map of contract-home id → `sha256:` content hash of the frozen schema/home file, so a slice can detect a drifted home. |
| `generated_at` | optional | string, ISO-8601 UTC `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$` | When the lock was written. Informational. |
| `notes` | optional | string | Free text. |

`contract_fingerprints` keys are the home `$id`s (e.g. `run-state-v1`,
`coverage-manifest-v1`, `capability-record-v1`,
`lifecycle-receipt-inventory-v1`); values are `^sha256:[0-9a-f]{64}$`.

No other top-level keys are permitted (`additionalProperties: false` is the
intended discipline when this format is later given a JSON Schema home).

### 2.2 Example (illustrative — NOT a committed live lock)

```yaml
# .framework-version — illustrative example only (FORMAT spec).
lock_format_version: 1
framework_version: "1.14.0"
manifest_schema_max: "1.14.0"
generated_at: "2026-06-22T00:00:00Z"
contract_fingerprints:
  run-state-v1: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
  lifecycle-receipt-inventory-v1: "sha256:1111111111111111111111111111111111111111111111111111111111111111"
notes: "Illustrative; real fingerprints are computed at lock-generation time."
```

## 3. Per-slice check contract

A slice that wants version-lock enforcement MUST verify the following against
the repo-root `.framework-version` (when present):

1. **Lock format understood.** `lock_format_version` is a value this slice's
   check knows (currently `1`). An unknown `lock_format_version` → fail closed
   (the slice was authored before this lock shape).
2. **Bundle in range.** `framework_version` is within the slice's
   supported range (the slice declares the min/max bundle it was authored for).
   Out of range → fail closed with a clear "authored for bundle X, tree locked
   to Y" diagnostic.
3. **Schema ceiling honored.** If the slice stamps a `manifest_version` /
   schema value, it MUST be `<= manifest_schema_max` (when that field is
   present). Stamping above the ceiling → fail closed.
4. **Fingerprint integrity (optional, when present).** If
   `contract_fingerprints` carries a home the slice depends on, the slice MAY
   recompute that home's `sha256` and compare; a mismatch means a frozen home
   drifted and the slice → fail closed (or emits a hard warning per the
   slice's policy).
5. **Absent-lock behavior.** A slice MUST define its behavior when
   `.framework-version` is absent. The recommended default is a
   non-blocking informational note (so adopters who never adopt the lock are
   not broken) — but a slice MAY opt into fail-closed for environments that
   require the lock. The default is NOT silent-skip.

The check is read-only: a per-slice check never writes or mutates
`.framework-version`.

## 4. What this contract does NOT do

- It does NOT commit a live root `.framework-version` file (FORMAT freeze
  only — §intro).
- It does NOT author the lock generator or the check implementation (those are
  later engine/tooling work).
- It introduces NO `evidence_trust_tier` and changes NO `route_trust.py`
  behavior.
- It does NOT redefine any of the three schema homes or their `$id`s.
