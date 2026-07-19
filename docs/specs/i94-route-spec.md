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
optionally carry `route_resolution_sha256`. Validation is by **explicit key presence**,
not truthiness: the **key absent** is accepted legacy behavior; a **present** key must be
a string matching `^sha256:[0-9a-f]{64}$` (propagated verbatim); a present key with
**anything else** — including a falsey/non-string YAML value (`false`, `0`, `null`, `""`,
`[]`, `{}`), an integer, a list, or a wrong-shaped string (uppercase / missing-prefix /
short / long / whitespace) — **fails closed (exit 64) before any provider invocation** and
produces no provider call, result row, receipt, or review artifact. A present-but-falsey
value must never collapse to "absent". The value is **never** normalized, stripped,
stringified, or derived from `run_id`, model strings, provider identity, capability data,
or worker output — it is read verbatim from the intent row.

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

**D. Verification & consistency** (`scripts/verify-family-dispatch.sh`). Presence is checked
**explicitly** (a helper classifies each object's field as absent / valid / malformed by key
presence, never inferred from a `.get()` value). Hard failures: a present-but-invalid value
(malformed or falsey non-string) on intent, result, or receipt; **incomplete propagation** —
if the intent declares a valid hash, every persisted result **must** carry the exact same
hash, and when a lifecycle receipt exists it **must** too (omission fails); intent/result and
result/receipt mismatch; result-only or receipt-only invention when the bound intent omits
the field. Accepted: **absent throughout** (legacy/grandfathered); the identical valid value
present through intent → result → receipt. The field has **no effect** on `strict_p3_core`,
family/provider cardinality, evidence trust tier, route-trust derivation, certification,
capability scoring, or merge/release authority.

**E. W0-L4 resolution warning** (genuinely read-only). Via an **optional**
`--run-state-store` flag, the verifier opens the store through an **immutable** read-only
SQLite URI (`immutable=1`, stdlib `sqlite3`): SQLite reads the main database file directly
and bypasses locking and the WAL/`-shm` mechanism, so **no `-wal`/`-shm`/`-journal` sidecar
is ever created or consulted — even for a WAL-journal-mode database** (a plain `mode=ro`
open of a WAL database *does* create `-shm`/`-wal`, which this deliberately avoids). It runs
exactly one narrow `SELECT` on `route_resolutions` by `route_resolution_sha256` and closes
the handle deterministically. It **never** constructs `RunStateStore` (whose constructor
opens writable and re-applies triggers), applies DDL/triggers, commits, repairs,
initializes, migrates, or creates the database or any file, and it does not touch the frozen
run-state writer/engine. Because an immutable read only sees data already
committed to the main file, a **pre-existing `-wal`/`-shm` (WAL) or `-journal` (hot rollback
journal) sidecar** — checked beside **both** the lexical path **and** the symlink-resolved
real target (a symlinked store path otherwise hides sidecars beside its target) — is treated
as **unavailable/unchecked**: the store is not read (avoiding a stale read) and is never
touched. Dispositions: matching committed record → **resolved** (silent); well-formed
hash with no matching record in an available store → `route-resolution-binding-dangling`
warning; hash present but store absent/unavailable/unopenable/live-WAL →
`route-resolution-binding-unchecked` warning (never a false "resolved", no file created);
malformed hash → hard failure (from D). Warnings are **non-gating**; a dangling / forged /
unavailable binding can never change a strict-P3 verdict, and the verifier never rewrites or
drops the receipt field. Legacy verification retains **no mandatory store dependency**.

**F. Identifier separation.** The canonical binding is by `route_resolution_sha256`
**content only**. Legacy receipt `run_id` and v2 run-state `run_id` are never compared for
equality; a matching-looking `run_id` never substitutes for the hash; a mismatching
`run_id` never invalidates an otherwise-valid content-hash binding.

## Verification

`examples/i94-route-fixture.sh` drives the real dispatch + verify entrypoints and a real
run-state store across acceptance points [P1]–[P19] (**45 assertions**), registered in
`scripts/verify-all.sh`. Coverage added by the PR #239 correction rounds: present-but-falsey
intent values (`false`/`0`/`null`/`""`/`[]`/`{}`) rejected pre-provider with no side
effects [P3]; a present falsey value in a committed result rejected [P3f]; **complete
propagation** enforced — intent-valid + result-omits [PB1] and intent+result-valid +
receipt-omits [PB2] both hard-fail; the mutation test is caught **by the verifier**
(intent declares a hash, mutant result omits it → verification fails), not merely observed
as an absent output field [P15b]; a genuinely read-only store proof under DELETE-journal
mode [P16] (removes a trigger from a copy; verification leaves the DB byte-identical, the
trigger count unchanged/not restored, and no new file); and a **WAL-journal** proof [P17]
that the immutable read resolves silently while creating **no `-wal`/`-shm`/`-journal`
sidecar**, [P17b] that a pre-existing WAL sidecar is treated unavailable/unchecked and left
untouched, [P18] that a pre-existing rollback `-journal` is likewise unavailable/unchecked,
and [P19] that a **symlinked** store path resolves target-side sidecars (no stale-read
bypass). Confirmed non-vacuous: a bare immutable read silently resolves the `-journal` and
symlink-hidden-WAL stores that the guard now reports unavailable.

## Frozen / out of scope

`templates/02-phase-dispatch-handoff.md`, `templates/24-meta-orchestrator-kickoff.md`,
both `manifest/*.schema.yaml`, the completed Wave-2 I94 fixture/manifest,
`strict_p3_core`, route-trust derivation, and resolver selection/ranking are untouched.
