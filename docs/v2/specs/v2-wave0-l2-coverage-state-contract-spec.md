---
id: v2-wave0-l2-coverage-state-contract-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - docs/v2/v2-proposal.md
  - manifest/coverage-manifest.schema.yaml
  - manifest/route-profile.schema.yaml
---

# v2 Wave 0 — L2 review-coverage-state contract (W0-L2)

This contract fills the **body** of the L2 review-coverage-state home,
`manifest/coverage-manifest.schema.yaml` (`$id: coverage-manifest-v1`), against
the frozen W0-T0 homes/FK spec
(`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md`). It is the
durable, tree-bound **review-coverage state** object behind issue #86 and the
additive `coverage_complete` D.6 closure gate (proposal §2.1, §7.3, §9 SC-3,
§13).

**Scope of this round (W0-L2 / Wave 0):** freeze the schema body **and the
fixture SHAPE only**. The D.6 **gate wiring** — the engine that COMPUTES the
diff-quiet predicate and ENFORCES `strict_p3_core AND coverage_complete` in
`scripts/verify-d6-gate.sh` — is **Wave 1**, not authored here. W0-L2 records
the predicate as data; it never executes it.

Source of truth for the homes/FK rules is the W0-T0 spec §5 (the L1↔L2 link).
This doc re-states only the decisions the L2 body must encode.

## 1. The coverage-manifest object

A `coverage-manifest-v1` is the durable review-coverage state for **one review
round of one deliverable within a run**. It binds a board's certification to the
git **tree** it actually reviewed, so a strict-P3 D.6 board can no longer certify
a tree it never covered (proposal §3.1 #86, §7.3, §9 rung 2).

Frozen home spine (W0-T0; NOT changed by L2):

| Field | Role |
|---|---|
| `schema_version` | `1`. |
| `run_id` | **FK to L1** (`run-state-v1`); referenced, never owned (§2). |
| `review_round` | Per-round coverage key within the run (`integer >= 1`). |
| `deliverable_id` | The deliverable this round binds to. |
| `reviewed_tree_digest` | git **tree** digest of exactly what was reviewed. |
| `review_scope_digest` | digest of the reviewed governed-pathspec contents. |
| `base_tree_digest` | git **tree** digest of the diffed base. |
| `pathspec_version` | version token pinning the code-only scope definition. |

Additive body fields (authored by W0-L2; all optional, never relax the spine):

| Field | Role |
|---|---|
| `governed_code_pathspec` | the versioned **code-only** scope (docs/review-board excluded) — §5. |
| `path_coverage[]` | per-path coverage detail, tree-bound (per-path blob digests) — §1.1. |
| `diff_quiet_predicate` | the **recorded shape** of the governed-path diff against HEAD — §4. |
| `coverage_complete` | the additive D.6 closure result — §3. |
| `sha_ack_override` | the constrained SHA-naming acknowledgment record — §6. |

`additionalProperties: false` holds at the top level and every nested object, so
no out-of-contract key (notably `evidence_trust_tier`) can validate anywhere.

### 1.1 Per-path coverage detail

`path_coverage[]` is the per-path face of `reviewed_tree_digest`: one
`path_coverage_detail` record per governed path the board reviewed, each carrying
`path`, a `reviewed` boolean, and an optional `reviewed_blob_digest` (tree-bound,
not commit-bound). An unreviewed governed path is a **coverage gap**, never a
relaxation — coverage only adds strictness (§3).

## 2. The `run_id` FK to L1 (no duplication, no orphan)

L2 belongs to a run. It links to L1 via `run_id` (owned by `run-state-v1`) plus
its own `review_round` / `deliverable_id` round key (W0-T0 §2, §5). L2:

- **references** `run_id` by id (`token` pattern `^[a-z][a-z0-9._-]*$`); it does
  not own, mint, or restamp it;
- **does not duplicate run-state fields** — none of the L1 spine
  (`dispatch_id` / `attempt_id` / `route_resolution_id`) is re-defined here;
- carries **no orphan FK**: this `run_id` MUST point at a run-state home record
  (W0-T0 §8 no-orphan-FK rule).

Naming-collision caveat (W0-T0 §7.1): this v2 `run_id` is **not** the legacy
freeform receipt-inventory `run_id`. They share a name only; the v2 id is
token-shaped and is a NEW lifecycle-run id. L2 never assumes string equality
between the two.

## 3. `coverage_complete` — additive strictness (never relaxes strict_p3_core)

`coverage_complete` is the **additive D.6 closure gate** for #86. Overall D.6
closure becomes:

```
D.6 closure = strict_p3_core AND coverage_complete
```

This is strictly **stronger** than v1 (proposal §2.1, §7.3, §9 SC-3):

- `coverage_complete` is true iff the board reviewed the governed code being
  shipped (the diff-quiet predicate is `quiet`, modulo a §6 override).
- It may **fail** a tree v1 would have passed (when reviewed code != shipped
  code) — that is **added closure strictness, not a meaning change** to
  `strict_p3_core`. SC-3 tests `coverage_complete`, NOT `strict_p3_core`, so it
  does not fire Falsifier B.
- It can **never relax, substitute for, or promote** `strict_p3_core`. The
  unchanged family/trust predicate stays exactly as v1 (proposal §2.1).

Schema encoding of additive-only strictness:

1. `coverage_complete` is a plain boolean that carries **no** `strict_p3_core`
   value — it is a separate closure conjunct, not a replacement.
2. The manifest is **not a strict-P3 promotion surface**: it has **no
   `evidence_trust_tier` key at any level** (guardrail; W0-T0 §6, §9, §10),
   enforced structurally by `additionalProperties: false` everywhere.
3. The only override (§6) is constrained so it can never preserve strict
   certification while bypassing coverage — i.e. the body has no shape that lets
   coverage *weaken* the result.

## 4. The diff-quiet predicate record (data, not executed here)

`diff_quiet_predicate` records the **shape** of the governed-path diff the D.6
gate will run (proposal §7.3, §9 SC-3, §13.2 rung 2):

```
git diff --quiet <reviewed_commit> HEAD -- <code-only-pathspec>
```

It passes (`quiet: true`) iff the governed code paths are **unchanged** between
the reviewed state and HEAD. This is the input to `coverage_complete`. The record
encodes:

- `reviewed_treeish` / `target_treeish` — the diff endpoints recorded as git
  **tree-ish object names** (code identity), not `sha256:` content digests and
  not commit identity (§7). `target_treeish` is normally HEAD's tree at gate
  time.
- `pathspec_version` — the code-only scope this diff is scoped to (matches the
  manifest `pathspec_version`).
- `quiet` — the recorded outcome (true = unchanged; false = governed code
  changed since review → coverage gap).
- `changed_paths[]` — optional governed paths that differ (populated when
  `quiet` is false).

**W0-L2 freezes this SHAPE only.** The `<reviewed_commit>` token in the canonical
predicate string is mirrored as `reviewed_treeish` because coverage binds to the
TREE, not the commit (§7). W0-L2 does NOT run `git diff`; the engine that
computes and enforces this predicate is Wave 1 (it lives in the C2/Wave-1 logic
of `scripts/verify-d6-gate.sh`, not in this contract).

## 5. The code-only governed pathspec (docs / review-board excluded)

`governed_code_pathspec` records the **versioned, code-only** scope coverage is
computed over (proposal §7.5, §9 SC-3, §13.6). It records:

- `pathspec_version` — echoes the manifest `pathspec_version` so the scope
  definition is self-describing and pinned (reproducible coverage).
- `include[]` — code-only inclusion pathspecs (the governed scope).
- `exclude[]` — exclusion pathspecs that **MUST exclude `docs/**` and
  `review-board/**`** so coverage is code-only, mirroring
  `scripts/grep-code-only.sh`'s exclusions.

Recording the exclusions as **data** (not implicit verifier behavior) is what
makes the SC-3 over-binding guard hold: the gate is scoped to code, so a
docs-only or review-board-only change cannot fail coverage, and no historical
receipt is re-hashed (proposal §13.5 over-binding rebuttal).

## 6. The SHA-naming acknowledgment override (constrained by construction)

When governed code has changed but an operator names the SHA difference benign,
the acknowledgment is recorded as `sha_ack_override`. Per proposal §7.3 #86, §13
rung-2 note, and §9 SC-3, the override **must EITHER trigger another review of
the changed paths OR downgrade the result out of strict-P3 — it must NEVER
preserve strict certification while bypassing coverage.**

The schema enforces this **structurally**: `sha_ack_override.disposition` is an
enum with exactly two values —

- `re-review`
- `downgrade-from-strict-p3`

— and **no third value** that preserves strict certification while bypassing
coverage. A coverage gap is therefore closed only by re-review or a lower
certification tier, never by an unverified assertion. The override carries
`acknowledged_by` / `reason` / `acknowledged_at` for auditability. The gate that
consumes this override is Wave 1.

## 7. Tree-binding rationale (commit identity ≠ code identity)

Coverage binds to the git **tree**, never to a commit SHA (proposal §13.1, §13.7,
§16 open-question-7-RESOLVED; W0-T0 §5):

- **Commit identity is not code identity.** Merges, rebases, and metadata-only
  commits change the SHA without changing the reviewed code; concurrent-session
  branch repositioning makes SHA equality unreliable (cf. the branch-hygiene
  caveat).
- The four frozen tree-binding fields (`reviewed_tree_digest` /
  `review_scope_digest` / `base_tree_digest` / `pathspec_version`) bind coverage
  to **code**, and per-path detail carries `reviewed_blob_digest` (also content,
  not commit).
- The diff-quiet endpoints (§4) are recorded as **tree-ish object names**
  (`git_object_name`), distinct from the `sha256:` content digests, precisely so
  the predicate names the code, not the commit. The commit SHA appears only as
  an acknowledgment label inside `sha_ack_override`, never as the identity
  coverage binds to.

## 8. What this contract does NOT do (Wave-0 boundaries + guardrails)

- It does **not** author the D.6 gate logic. The engine that computes the
  diff-quiet predicate and enforces `strict_p3_core AND coverage_complete`
  (`scripts/verify-d6-gate.sh`) is **Wave 1**; W0-L2 freezes the schema + the
  fixture SHAPE only.
- It does **not** edit `manifest/lifecycle-receipt-inventory.schema.yaml`. L2 is
  referenced **additively** by the receipt inventory (an optional
  `coverage_manifest_path`/ref), but that edit is applied by the inventory's
  sole writer (wt-c1-state), never from L2 (W0-T0 §2, §5, §10).
- It does **not** edit `manifest/run-state.schema.yaml` (L1) or
  `manifest/capability-record.schema.yaml` (L3), and does not duplicate L1
  run-state fields.
- It introduces **no `evidence_trust_tier`** field at any level; it changes no
  `route_trust.py` / `strict_p3_core` behavior. The coverage manifest is not
  evidence and not a strict-P3 promotion surface — it only adds closure
  strictness.
- It authors **no fixtures or verifiers this round** (Round 1 = schema + this
  contract doc only); only the fixture SHAPE is frozen by the schema.
