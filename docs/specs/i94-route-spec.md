---
id: i94-route-spec
type: spec
status: active
source: claude
created: 2026-07-18
---

# i94-route — route-resolution binding carryover (Move 6, W0-L4)

## Context

Issue #94's original handoff-template scope shipped in Wave 2 (PR #146 `0c40e0c0`)
and is **frozen** — this slice does not reopen it. The only authorized residual is
the **route-state carryover** the canonical tracker names:

> Carry optional `route_resolution_sha256` from dispatch intent → dispatch result →
> lifecycle receipt; validate shape and binding consistency; warn when its referenced
> L1 route-resolution record cannot be resolved under W0-L4. Never equate legacy
> receipt `run_id` with a v2 run-state identifier.

Before this slice, the dispatch/verify shell layer and the run-state `_lib` layer were
disconnected: lifecycle receipts carried no `route_resolution_sha256`, and
`resolution_by_hash` / `retrieve_chain` had **zero** production callers. W0-L4
(`docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`) defines an
**additive, optional** content-addressed binding from a receipt to the immutable L1
`route_resolution` record. This slice wires that binding through the three shell
writers and makes the verifier the first read-only consumer of the run-state resolver.

This is a **Board-C runtime/verifier** slice. It is **not** route-selection, fallback,
lifecycle-governance, or schema-redesign work. The W0-L4 schemas and hash recipe are
**frozen inputs**, not implementation targets.

## Behavior

**A. Intent intake** (`scripts/dispatch-family-review.sh`). A dispatch-intent row may
optionally carry `route_resolution_sha256`. When present it must match
`^sha256:[0-9a-f]{64}$` exactly; a malformed value **fails closed (exit 64) before any
provider invocation** and never reaches the provider. Absence preserves legacy behavior
byte-for-byte. The value is **never** derived from `run_id`, model strings, provider
identity, capability data, or worker output — it is read verbatim from the intent row.

**B. Result propagation.** The validated value is copied **verbatim** into the
dispatch-result row by *every* production writer that persists a row: the main writer
(ordinary completion plus all in-band failure/fallback/supersession layering) **and** the
separate timeout/unstable failure writer inside `opencode_fail_closed_if_unstable()`. It
is never recomputed, normalized, truncated, or replaced by a worker-supplied value, and
its presence never turns a failed dispatch into a success.

**C. Receipt propagation.** When the existing receipt-append predicate already permits a
lifecycle receipt (`--append-receipt` + `completed` + `exit_code == 0`), the exact hash is
copied into the new receipt. The `sha256:` prefix is **preserved** — this is the frozen
L4 content address, not a legacy digest field, so it is deliberately **not** routed
through `strip_sha_prefix()`. No append predicate is loosened; no receipt is created merely
because the hash exists; historical receipts are never edited, restamped, re-tiered, or
backfilled. Missing hashes stay valid (grandfathered + new legacy-compatible flows).

**D. Verification & consistency** (`scripts/verify-family-dispatch.sh`). Hard failures:
malformed hash (intent or result); intent/result mismatch; result/receipt mismatch when a
receipt exists; result or receipt inventing the field when the bound intent omitted it.
Accepted: absent throughout; identical valid value through intent/result/receipt. The
field has **no effect** on `strict_p3_core`, family/provider cardinality, evidence trust
tier, route-trust derivation, certification, capability scoring, or merge/release authority.

**E. W0-L4 resolution warning** (read-only). Reuses `run_state_posture.
_assert_openable_store_path` (fail-closed preflight, never creates a store) +
`RunStateStore.resolution_by_hash` (SELECT-only) via an **optional** `--run-state-store`
flag. Dispositions: matching committed record → **resolved** (silent); well-formed hash
with no matching record in an available store → `route-resolution-binding-dangling`
warning; hash present but store absent/unavailable → `route-resolution-binding-unchecked`
warning (never a false "resolved"); malformed hash → hard failure (from D). Warnings are
**non-gating**; a dangling / forged / unavailable binding can never change a strict-P3
verdict, and the verifier never rewrites or drops the receipt field. Legacy verification
retains **no mandatory store dependency**.

**F. Identifier separation.** The canonical binding is by `route_resolution_sha256`
**content only**. Legacy receipt `run_id` and v2 run-state `run_id` are never compared for
equality; a matching-looking `run_id` never substitutes for the hash; a mismatching
`run_id` never invalidates an otherwise-valid content-hash binding.

## Verification

`examples/i94-route-fixture.sh` drives the real dispatch + verify entrypoints and a real
run-state store across all 15 acceptance points (prompt §6), including a non-vacuous
mutation test that removes propagation from a production writer and is caught. Registered
in `scripts/verify-all.sh`.

## Frozen / out of scope

`templates/02-phase-dispatch-handoff.md`, `templates/24-meta-orchestrator-kickoff.md`,
both `manifest/*.schema.yaml`, the completed Wave-2 I94 fixture/manifest,
`strict_p3_core`, route-trust derivation, and resolver selection/ranking are untouched.
