---
id: v2-v1-to-v2-run-id-migration-spec
type: atom
status: active
date: 2026-07-01
inputs:
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md
  - manifest/lifecycle-receipt-inventory.schema.yaml
---

# v2 — v1→v2 run-id coexistence and migration spec

This spec states the adopter-facing consequences of a decision the frozen
contracts already made: the v2 `run_id` space is **disjoint** from the legacy
freeform receipt-inventory `run_id` space (L1 contract spec §2; FK spec §7.1).
It authors **no new schema, no new verifier behavior, and no migration
tooling** — it forbids things, and names what "upgrading" means. Where this doc
disagrees with the L1/L4 contract specs, the contract specs win and this doc is
wrong.

## 1. The two id spaces

| Space | Shape | Where it lives | Minted by |
|---|---|---|---|
| **Legacy v1 `run_id`** | freeform string | `manifest/lifecycle-receipt-inventory.schema.yaml` receipt entries written before the C1 store existed | v1 dispatch/receipt tooling |
| **v2 `run_id`** | `token` (L1 §2), top of the FK spine `run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id` | the C1 run-state store (`runs` table) and any post-L4 receipt that binds a `route_resolution_sha256` | the run-state store |

Consumers MUST NOT assume the two are equal by string, MUST NOT join them by
string, and MUST NOT parse either to infer the other (the same
looked-up-never-parsed discipline as SC-9).

## 2. Rules (all of them prohibitions)

1. **No back-migration.** Legacy receipts are never rewritten to carry v2 ids.
   There is no backfill job, and none may be authored: a backfill is
   restamping, and restamping is a stated non-goal (proposal §10; SC-7).
2. **No restamping / re-tiering / re-hashing.** Identical to the SC-7
   grandfathering already proven at the Wave-0/Wave-1 gates: every pre-L4
   receipt validates unchanged, forever.
3. **No equivalence assertion.** No verifier, fixture, or query may claim a
   legacy `run_id` and a v2 `run_id` denote "the same run." The relationship is
   *temporal coexistence*, not identity. Cross-era queries ("all runs touching
   deliverable X") are UNION queries over two spaces, labeled per era — never a
   join on id.
4. **No dual-minting.** Once a repo's dispatches record v2 ids (i.e., the C1
   store is the id authority), new receipts MUST NOT invent legacy-style
   freeform run ids. The cutover is per-repo and forward-only.

## 3. What "upgrading" means for an adopter

Install the framework version that carries the C1 store; the store mints v2 ids
for every new run. That is the whole migration:

- **Existing receipt inventories:** untouched, valid, and queryable by their
  own ids forever. They simply predate run-state provenance, exactly as
  pre-coverage receipts predate coverage-tier provenance (proposal §9 ladder:
  forward-only).
- **New runs:** carry the v2 FK spine; post-L4 receipts MAY bind
  `route_resolution_sha256` (additive, backward-compatible — L4 spec).
- **Nothing to rewrite, no flag day, no dual-write period.** A repo where the
  two id spaces coexist in the same inventory file is the expected steady
  state, not an error.

## 4. What verifiers assert

- `verify-schema.sh` / receipt validation: both eras validate against the
  inventory schema (already true — grandfathering fixtures pin it).
- Run-state verification (`verify-run-state.sh`): asserts v2-spine integrity
  for v2-era records only; it is silent about legacy ids.
- **Coexistence, never equivalence:** no check may pass or fail based on a
  string relationship between a legacy id and a v2 id. A fixture asserting
  cross-era id equality is itself a defect.

## 5. What this spec does NOT do

- It does not author migration tooling (none is needed by construction).
- It does not change the receipt-inventory schema, the run-state schema, or
  any verifier.
- It does not define archival or retention for legacy receipts (see
  `docs/review-board-archival-policy.md` — unchanged).
