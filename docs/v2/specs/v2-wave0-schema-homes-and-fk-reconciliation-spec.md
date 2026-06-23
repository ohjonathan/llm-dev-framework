---
id: v2-wave0-schema-homes-and-fk-reconciliation-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/v2-proposal.md
  - manifest/route-profile.schema.yaml
  - manifest/lifecycle-receipt-inventory.schema.yaml
---

# v2 Wave 0 — Schema homes and L1↔L2↔L3 FK / reconciliation contract (W0-T0)

This spec freezes the THREE durable-state schema **homes** and the
**L1↔L2↔L3 foreign-key / reconciliation rules** for v2's durable-state
contracts, as a single serial decision. Three contract worktrees later branch
FROM this commit and fill in the schema *bodies* against these frozen homes.
A wrong home or FK here fans into 7 downstream consumers, so this doc fixes
HOMES + RULES + skeletons only — NOT full schema bodies, NOT engine code.

Source of truth: `docs/v2/v2-proposal.md` §5.1–5.7, §6.3–6.4, and the §11
preserved invariants. This spec re-states only the decisions the homes must
encode.

## 1. The three homes

| Layer | File (home) | `$id` | Purpose (one line) |
|---|---|---|---|
| **L1** | `manifest/run-state.schema.yaml` | `run-state-v1` | Per-run durable state: the FK id spine, the append-only `run_event_log`, and immutable content-addressed `route_resolution` records. |
| **L2** | `manifest/coverage-manifest.schema.yaml` | `coverage-manifest-v1` | Per-review-round review-coverage state bound to the git **tree** (`reviewed_tree_digest`), linked to a run by `run_id`. |
| **L3** | `manifest/capability-record.schema.yaml` | `capability-record-v1` | Compositional "what a route CAN DO" record, keyed by the route tuple + `captured_at` + `expiry`; hard-walled from evidence. |

Each home is a draft-07 JSON Schema (parses as YAML), in the house style of
`manifest/route-profile.schema.yaml`: `#` header explaining its role and what
it is NOT, then `$schema`, `$id`, `type: object`, `required`,
`additionalProperties: false`, and a `definitions` block with the shared
`token` pattern `^[a-z][a-z0-9._-]*$` and the sha256 pattern
`^sha256:[0-9a-f]{64}$`.

## 2. The identifier hierarchy (the FK spine) — id ownership

The full hierarchy is `run_id` ⊃ `dispatch_id` ⊃ `attempt_id` ⊃
`route_resolution_id`. **All four ids are OWNED by L1 (`run-state-v1`).** A
retry, fallback, or operator override creates a NEW `attempt_id` with a NEW
immutable `route_resolution_id` — it never mutates a prior selection (proposal
§5.1, §6.5: every attempt is terminal; no `retrying` state; no attempt reuse).

| Id | Owner | FK parent | Format | Notes |
|---|---|---|---|---|
| `run_id` | L1 | (top of spine) | `token` | NEW v2 lifecycle-run id, token-shaped, owned by L1; referenced by L2 by id, never owned by it. DISTINCT from (and not string-equal to) the legacy receipt-inventory `run_id` field (a freeform dispatch/receipt-level id; see §7.1). |
| `dispatch_id` | L1 | `run_id` | `token` | Logical dispatch intent; may spawn multiple attempts. |
| `attempt_id` | L1 | `dispatch_id` | `token` | One terminal submission; maps 1:1 to a submission. |
| `route_resolution_id` | L1 | `attempt_id` | `token` | Write-once; an update to an existing id is FORBIDDEN. |
| `route_resolution_sha256` | L1 (`route_resolution` record) | — (content hash of the resolution) | `sha256:` | Content-addressed binding field; added additively to the receipt inventory by W0-L4. |

FK reference fields (NOT id owners):
- **L2 `coverage-manifest-v1`** references `run_id` (FK to L1) plus its own
  `review_round` / `deliverable_id` round key.
- **The receipt inventory**'s canonical, hash-bound binding to v2 run-state is
  **`route_resolution_sha256`** (content-addressed; added additively by W0-L4).
  W0-L4 MAY additionally add OPTIONAL token-shaped
  `dispatch_id` / `attempt_id` / `route_resolution_id` reference fields, but it
  MUST NOT re-key, require, or restamp the legacy freeform `run_id` (see §7.1),
  and existing receipts (which carry none of these new fields) remain valid and
  untouched (SC-7 grandfathering). (This spec does NOT edit that inventory; W0-L4
  adds the additive `route_resolution_sha256` reference, W0-L2 adds the additive
  coverage reference. wt-c1-state is the sole writer of
  `manifest/lifecycle-receipt-inventory.schema.yaml`.)

## 3. The two-ledger no-cross-write wall (L1)

There are **two ledgers** and a **structural no-cross-write wall** between them
(proposal §6.4, §6.5):

- **`run_event_log`** — an append-only ledger in `run-state-v1` of EVERY
  operational transition the lifecycle takes (dispatch, retry, pause, cancel,
  operator-decision), with monotonic ordering via a **per-run `sequence`**.
- **`evidence_receipts`** — the existing hash-bound lifecycle-receipt inventory
  at `manifest/lifecycle-receipt-inventory.schema.yaml`. SEPARATE object.

Exact structural rules the homes encode:

1. **`run-state-v1` does NOT contain an `evidence_receipts` table or any
   receipt writer.** It references receipt evidence ONLY by shared ids
   (`run_id` / `dispatch_id` / `attempt_id` / `route_resolution_id`).
2. **NEITHER ledger carries an `evidence_trust_tier` field.** Trust stays
   verifier-derived in `scripts/_lib/route_trust.py`. Operational events are
   never strict-P3 evidence.
3. The two ledgers link **ONLY via shared ids**. The run-state store never
   writes into the receipt inventory; the inventory never writes into run-state.

## 4. The immutable content-addressed `route_resolution` (L1)

A `route_resolution` is a **write-once** record (proposal §5.1, §6.4). Its
content hash is `route_resolution_sha256` (`^sha256:[0-9a-f]{64}$`). Required
fields frozen here: `plan_digest`, `policy_digest`, `catalog_snapshot_hash`,
`resolver_version`, `requested_model_id`, `selected_catalog_model_id`,
`provider_returned_model_id`, `execution_policy` (plus the
`route_resolution_id`, `attempt_id` FK, and `route_resolution_sha256` binding).
An update to an existing `route_resolution_id` is FORBIDDEN.

- **CAS predicate.** Writes of an `attempt` and its `route_resolution` are
  guarded by a compare-and-swap predicate. This spec freezes it as a
  **CONTRACT/predicate only**. The engine and the SQLite DDL are Wave 1, authored
  later by W0-L1's contract worktree. No engine code or SQL is authored here.
- **Read-only shadow-emitter interface.** An INTERFACE contract only (the field
  shape it emits) — explicitly NOT an implementation and NOT a writer.

## 5. The L1↔L2 link and the L1→L3 advisory reference

**L1↔L2 (run_id; tree-binding).** A coverage manifest is per review round,
belonging to a run. It links to L1 via `run_id` (owned by L1) plus its
`review_round` / `deliverable_id` key. Coverage binds to the git **TREE**, not
the commit SHA (commit identity ≠ code identity): `reviewed_tree_digest`,
`review_scope_digest`, `base_tree_digest`, `pathspec_version`. L2 does NOT
duplicate run-state fields — it references by id. L2 is referenced ADDITIVELY by
the receipt inventory later (W0-L2 adds an optional
`coverage_manifest_path`/ref to the inventory); this spec specifies that target
shape but does NOT edit the inventory file.

**L1→L3 (advisory only).** A `route_resolution` (L1) MAY reference a capability
record (L3) as advisory input config — a capability snapshot pointer keyed by
the route tuple + `captured_at`. The edge is **L1 → L3 only**. The capability
score NEVER flows into `evidence_trust_tier`; there is no L3 → L1 evidence edge.

## 6. The L3 hard wall

`capability-record-v1` describes only what a route CAN DO (proposal §5.2, §5.9,
§11 invariant 6, O2). It is hard-walled from evidence:

- **NO `evidence_trust_tier` field.**
- **NO FK / write-path into the receipt inventory or run-state evidence.**
- Enforced **structurally** with `additionalProperties: false` at every object
  level, so an `evidence_trust_tier` key cannot validate anywhere.
- Keyed by the route tuple (`family`, `serving_provider`, `execution_cli`,
  `wire_protocol`, `model_id`) + `captured_at` + `expiry`.
- **Identity looked-up-never-parsed:** identity fields come from the typed-ID
  registry, NEVER parsed from a catalog model id string (e.g. never derive
  provider from `zai-org/GLM-5.1`).
- A capability record MAY be referenced BY a `route_resolution` as advisory
  input (§5 above); the score never promotes a tier.

## 7. `route_resolution_sha256` as the content-addressed binding field

`route_resolution_sha256` lives in run-state as the content hash of the
`route_resolution` record (proposal §6.4: "hash-binding the resolution, not just
naming it"). It is added **additively** to the receipt inventory by W0-L4 so a
receipt binds the resolution metadata with the same hash discipline as the
existing prompt/raw/stderr/artifact hashes. It is backward-compatible: existing
receipts carry no `route_resolution_sha256` and are never restamped.

### 7.1 Naming-collision note: legacy receipt `run_id` ≠ v2 run-state `run_id`

The legacy receipt-inventory field `run_id` in
`manifest/lifecycle-receipt-inventory.schema.yaml` and the v2 run-state `run_id`
(§2) share a NAME but are NOT the same thing:

- **Different semantic level.** The v2 run-state `run_id` is a lifecycle-run id
  (top of the L1 FK spine); the legacy receipt `run_id` is a dispatch/receipt-
  level id.
- **Different format.** The v2 run-state `run_id` is token-shaped
  (`^[a-z][a-z0-9._-]*$`); the legacy receipt `run_id` is grandfathered FREEFORM
  with the convention `<phase>-r<round>-<family>-<role>-<ISO8601>` (it contains
  uppercase letters and colons, so it does NOT match the v2 token pattern).
- **Bound only by content hash.** Receipts bind to v2 run-state via
  `route_resolution_sha256` (content hash), NEVER by `run_id` string equality.
  Consumers MUST NOT assume the two `run_id`s are equal by string.

The v2 run-state `run_id` stays token-shaped: it is a NEW id, so the strict
`token` pattern is correct and intentional.

## 8. No-orphan-FK rule

Every FK reference field in any v2 durable-state schema MUST point at a home
defined in this spec:
- `run_id` → `run-state-v1` (L1).
- `dispatch_id` / `attempt_id` / `route_resolution_id` → `run-state-v1` (L1).
- `route_resolution_sha256` → the content-addressed `route_resolution` record
  in `run-state-v1` (L1).
- L2's `run_id` → the L1 home above. The receipt inventory's FK to v2 run-state
  is `route_resolution_sha256` (primary, content-addressed) → the
  `route_resolution` record in `run-state-v1` (L1); the legacy receipt `run_id`
  is NOT a v2 FK and is grandfathered unchanged (see §7.1).
- L3 has NO FK into L1 evidence or the receipt inventory (the hard wall); its
  only relationship is being *referenced by* L1 advisorily.

No schema may introduce an FK whose target home is not one of the three frozen
here. A new FK requires amending this spec first.

## 9. Reconciliation checklist (orchestrator runs before boards)

1. **No contradicting home.** Each of the three `$id`s
   (`run-state-v1`, `coverage-manifest-v1`, `capability-record-v1`) is defined
   exactly once, in its file from §1, and no contract worktree redefines a home
   or its `$id`.
2. **No orphan FK.** Every FK field across the schemas points at a home from §8;
   no FK targets an undefined home.
3. **L1↔L2 coverage home agrees.** L2 references the run by `run_id` (L1-owned),
   does not duplicate run-state fields, and binds to the git tree
   (`reviewed_tree_digest`), not a commit SHA.
4. **L3 wall holds.** `capability-record-v1` has NO `evidence_trust_tier` field
   and NO receipt/run-state write-path, with `additionalProperties: false` at
   every object level; the only L1↔L3 edge is the advisory L1 → L3 reference.
5. **Two-ledger wall holds.** `run-state-v1` contains no `evidence_receipts`
   table/writer; neither ledger carries `evidence_trust_tier`; ledgers link only
   by shared ids.
6. **`route_resolution` write-once.** The `route_resolution` record is content-
   addressed by `route_resolution_sha256` and an existing
   `route_resolution_id` is never updated.

## 10. What this spec does NOT do

- It does NOT author schema bodies (left to W0-L1 / W0-L2 / W0-L3 contract
  worktrees, against these frozen homes).
- It does NOT author engine code, SQL/DDL, resolver/gate logic, or Python.
- It does NOT edit `manifest/lifecycle-receipt-inventory.schema.yaml` (sole
  writer: wt-c1-state) — it only specifies the additive reference targets.
- It introduces NO `evidence_trust_tier` field and changes NO
  `route_trust.py` / `strict_p3_core` behavior.
