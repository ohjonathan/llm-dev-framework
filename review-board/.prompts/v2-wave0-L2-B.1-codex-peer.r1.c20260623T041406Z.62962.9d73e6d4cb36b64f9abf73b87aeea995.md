# v2-wave0-L2 — B.1 codex peer review prompt
You are the **codex** family reviewer holding the **peer** lens for **v2-wave0-L2** (Board B — W0-L2 review-coverage-state contract). This is a **v2 Wave 0 CONTRACT-FREEZE design review** at phase **B.1**. Template: 03-review-board-peer v1.0.0.
The deliverable author family is `claude-opus` and is EXCLUDED from this review; you are a non-author family.
## Your lens — Peer Review (Lens: "Is this good?")
Your lens is QUALITY, COMPLETENESS, and IMPLEMENTABILITY. Core question: is this contract well-designed, complete, clear, and implementable for Wave 1 without follow-up questions? Mandatory stance: your job is to find problems; an artifact with zero peer findings is rare and demands scrutiny. Look for: missing sections or gaps in the schema/spec coverage; unclear interfaces or muddled responsibilities; whether a Wave-1 engineer can build the engine from this contract without asking questions; spec<->schema prose consistency; whether each new validation-layer rule has a citable end-to-end trigger (reachability). What is NOT your lens: spec<->doc compliance (that is Alignment) and how it fails under hostile input (that is Adversarial) — note cross-lens findings briefly and move on. Provide positive observations too.
## Board charter
CHARTER (Board B). Certify: (1) `coverage_complete` only ADDS strictness and NEVER relaxes, substitutes for, or promotes `strict_p3_core` — D.6 closure becomes `strict_p3_core AND coverage_complete`, strictly stronger than v1; `coverage_complete` carries no `strict_p3_core` value and is a separate conjunct; (2) coverage binds to the git TREE, not a commit SHA — the four tree-binding fields (`reviewed_tree_digest` / `review_scope_digest` / `base_tree_digest` / `pathspec_version`), per-path `reviewed_blob_digest`, and the diff-quiet endpoints recorded as `git_object_name` tree-ish names (not `sha256:` content digests, not commit identity); (3) the `sha_ack_override` can NEVER preserve strict certification while bypassing coverage — its `disposition` enum is exactly `{re-review, downgrade-from-strict-p3}` with no third bypass value; (4) NO `evidence_trust_tier` key at any level (additionalProperties:false everywhere).
## Contract files under review (inlined in full)

The COMPLETE byte content of every file you must review is inlined below. (Gemini alignment is static-inspection and cannot read files; all lenses review the inlined bytes so the review is reproducible regardless of file-system access. If you also have file access, you may cross-check, but the inlined bytes are authoritative.)

**FILE: `manifest/coverage-manifest.schema.yaml` (full text, inlined — this is the authoritative byte content under review):**

``````yaml
# Coverage-Manifest Schema — v2 Wave 0 L2 home (W0-T0 frozen home + FK to L1).
#
# A coverage manifest is the durable review-coverage state for ONE review round
# of ONE deliverable within a run. It binds a board's certification to the git
# TREE it actually reviewed (commit identity != code identity), via
# `reviewed_tree_digest` / `review_scope_digest` / `base_tree_digest` over a
# versioned pathspec. It is the `coverage_complete` closure input that lets
# `verify-d6-gate.sh` fail when reviewed code differs from shipped code.
#
# What this file is NOT:
#   - It is NOT run state. It does NOT duplicate run-state fields; it references
#     the run by `run_id` (FK to run-state-v1 / L1) and never re-defines the
#     identifier spine.
#   - It is NOT evidence and NOT a strict-P3 promotion surface. It carries NO
#     `evidence_trust_tier`. It adds strictness on top of strict_p3_core; it
#     never relaxes or substitutes for it.
#   - It does NOT edit the receipt inventory. The receipt inventory references
#     this manifest ADDITIVELY (W0-L2 adds an optional `coverage_manifest_path`/
#     ref to `manifest/lifecycle-receipt-inventory.schema.yaml`); that edit is
#     made ONLY by the receipt-inventory owner, never from here.
#
# FK to L1: a coverage manifest belongs to a run. It links to run-state via
# `run_id` (owned by run-state-v1) plus its own review-round/deliverable key.

$schema: "http://json-schema.org/draft-07/schema#"
$id: "coverage-manifest-v1"
type: object
required:
  - schema_version
  - run_id
  - review_round
  - deliverable_id
  - reviewed_tree_digest
  - review_scope_digest
  - base_tree_digest
  - pathspec_version
additionalProperties: false

definitions:
  # Shared scalar patterns (house style — mirror route-profile.schema.yaml).
  token:
    type: string
    pattern: "^[a-z][a-z0-9._-]*$"

  sha256:
    type: string
    pattern: "^sha256:[0-9a-f]{64}$"

  # ---- FK reference into L1 (run-state-v1). NOT owned here. ----
  run_id:
    description: |
      FK reference to the owning run (id owned by run-state-v1 / L1). This
      schema references it; it does not own or mint it. No orphan FK: this
      run_id MUST point at a run-state home record.
    $ref: "#/definitions/token"

  # ---- BODY definitions authored by W0-L2 (additive coverage detail) ----

  # git TREE object name (40-hex or 64-hex object id), recorded as data. This
  # is a raw tree-ish object name, DISTINCT from the `sha256:`-prefixed content
  # digests above. It exists so the diff-quiet predicate record can name the
  # exact tree-ish endpoints it would diff (commit identity != code identity:
  # a tree-ish names the code, a commit SHA names the commit).
  git_object_name:
    type: string
    pattern: "^[0-9a-f]{40}([0-9a-f]{24})?$"

  # A single code-only pathspec entry. The governed-code pathspec is the
  # code-only review scope: docs and review-board/ are EXCLUDED (mirrors the
  # `scripts/grep-code-only.sh` exclusions). Inclusions are plain pathspecs;
  # exclusions are git's `:(exclude)` / `:!` magic pathspecs, recorded so the
  # scope is reproducible and auditable, never inferred at gate time.
  pathspec_entry:
    type: string
    minLength: 1

  # The governed-code pathspec definition: the versioned, code-only scope over
  # which coverage is computed. `pathspec_version` (frozen home field) pins
  # WHICH version this is; this object records WHAT that version contains so
  # the scope is self-describing and docs/review-board exclusion is explicit
  # data, not implicit verifier behavior.
  governed_code_pathspec:
    type: object
    required:
      - pathspec_version
      - include
      - exclude
    additionalProperties: false
    properties:
      pathspec_version:
        description: |
          Echo of the top-level `pathspec_version` token this definition
          binds. MUST equal the manifest `pathspec_version` (cross-field
          consistency is enforced semantically by the verifier, not here).
        $ref: "#/definitions/token"
      include:
        description: Code-only inclusion pathspecs (the governed scope).
        type: array
        minItems: 1
        uniqueItems: true
        items:
          $ref: "#/definitions/pathspec_entry"
      exclude:
        description: |
          Exclusion pathspecs. MUST exclude docs and review-board/ so coverage
          is code-only; recorded as data (e.g. ":(exclude)docs/**",
          ":(exclude)review-board/**") rather than assumed by the gate.
        type: array
        minItems: 1
        uniqueItems: true
        items:
          $ref: "#/definitions/pathspec_entry"

  # Per-path coverage detail: one record per governed code path the board
  # reviewed this round. This is the per-path face of `reviewed_tree_digest`:
  # each governed path carries the blob/tree it was reviewed at, so coverage
  # is auditable path-by-path, not only as one aggregate tree digest.
  path_coverage_detail:
    type: object
    required:
      - path
      - reviewed
    additionalProperties: false
    properties:
      path:
        description: A governed code path (within the code-only pathspec).
        $ref: "#/definitions/pathspec_entry"
      reviewed:
        description: |
          Whether this governed path was covered by the board this round.
          Coverage ADDS strictness: an unreviewed governed path is a coverage
          gap, never a relaxation of strict_p3_core.
        type: boolean
      reviewed_blob_digest:
        description: |
          Content digest of the reviewed blob at this path (tree-bound, not
          commit-bound). Optional per-path detail.
        $ref: "#/definitions/sha256"

  # The diff-quiet predicate RECORD. This records the SHAPE of the governed-
  # path diff that the D.6 gate (Wave 1) will run; it is DATA here, NOT
  # executed by W0-L2. The predicate is:
  #   git diff --quiet <reviewed_commit> HEAD -- <code-only-pathspec>
  # which passes (exit 0 / `quiet: true`) iff the governed code paths are
  # UNCHANGED between the reviewed state and HEAD. This is `coverage_complete`'s
  # input. Binding endpoints are recorded as tree-ish object names (code
  # identity), with the commit SHA recorded only as an acknowledgment label —
  # never as the identity coverage binds to.
  diff_quiet_predicate:
    type: object
    required:
      - reviewed_treeish
      - target_treeish
      - pathspec_version
      - quiet
    additionalProperties: false
    properties:
      reviewed_treeish:
        description: |
          The reviewed-state tree-ish endpoint of the diff (LHS). Code
          identity, not commit identity. Mirrors `<reviewed_commit>` in the
          predicate shape but binds to the TREE the board reviewed.
        $ref: "#/definitions/git_object_name"
      target_treeish:
        description: |
          The target endpoint of the diff (RHS), normally HEAD's tree at gate
          time. Recorded so the predicate is reproducible.
        $ref: "#/definitions/git_object_name"
      pathspec_version:
        description: |
          The code-only pathspec version this diff is scoped to. MUST match
          the manifest `pathspec_version`.
        $ref: "#/definitions/token"
      quiet:
        description: |
          Recorded outcome of `git diff --quiet ... -- <code-only-pathspec>`:
          true iff the governed code paths are unchanged (exit 0). false means
          governed code changed since review -> coverage gap. RECORDED as data
          in W0-L2; the gate that COMPUTES and ENFORCES it is Wave 1.
        type: boolean
      changed_paths:
        description: |
          Optional list of governed code paths that differ between the
          reviewed tree and the target (populated when `quiet` is false).
        type: array
        uniqueItems: true
        items:
          $ref: "#/definitions/pathspec_entry"

  # The SHA-naming acknowledgment override RECORD (Section 13 / §9 SC-3 / §9).
  # Recorded as DATA: an operator may name a governed-code SHA difference as
  # benign, but the acknowledgment MUST resolve a coverage gap by EITHER
  # re-review OR downgrade out of strict-P3 — it can NEVER preserve strict
  # certification while bypassing coverage. The enum forbids a "preserve
  # strict + bypass coverage" disposition structurally: there is no value for
  # it. (The gate that consumes this is Wave 1; W0-L2 freezes the shape.)
  sha_ack_override:
    type: object
    required:
      - acknowledged_by
      - reason
      - acknowledged_at
      - disposition
    additionalProperties: false
    properties:
      acknowledged_by:
        description: The operator/actor id naming the SHA difference benign.
        type: string
        minLength: 1
      reason:
        type: string
        minLength: 1
      acknowledged_at:
        $ref: "#/definitions/timestamp"
      disposition:
        description: |
          How the acknowledgment resolves the coverage gap. There is NO value
          that preserves strict certification while bypassing coverage:
            - re-review            -> trigger another review of changed paths
            - downgrade-from-strict-p3 -> result drops out of strict-P3
          Either path closes the gap; an unverified assertion never does.
        type: string
        enum:
          - re-review
          - downgrade-from-strict-p3

  # ISO-8601 UTC timestamp (house style — mirror route-profile.schema.yaml).
  timestamp:
    type: string
    pattern: "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"

properties:
  schema_version:
    type: integer
    enum:
      - 1

  run_id:
    $ref: "#/definitions/run_id"

  review_round:
    description: The review-round key (per-round coverage binding within the run).
    type: integer
    minimum: 1

  deliverable_id:
    description: The deliverable this coverage round binds to (within the run).
    $ref: "#/definitions/token"

  reviewed_tree_digest:
    description: |
      git TREE digest of exactly what was reviewed this round. Coverage binds
      to the tree, not a commit SHA.
    $ref: "#/definitions/sha256"

  review_scope_digest:
    description: Digest of the review scope (the governed pathspec contents reviewed).
    $ref: "#/definitions/sha256"

  base_tree_digest:
    description: git TREE digest of the base the reviewed tree was diffed against.
    $ref: "#/definitions/sha256"

  pathspec_version:
    description: |
      Version of the code-only pathspec used to compute coverage (docs and
      review-board/ excluded). Pins the scope definition so coverage is
      reproducible.
    $ref: "#/definitions/token"

  # ---- BODY authored by W0-L2 (additive coverage detail; never relaxes) ----
  # The frozen home above ($id, required spine, run_id FK to L1, and the four
  # tree-binding fields) is byte-stable; W0-L2 only ADDS the optional coverage
  # detail below. GUARDRAIL: no `evidence_trust_tier` key at any level; no
  # receipt-inventory reference (that is applied by wt-c1-state, not here).

  governed_code_pathspec:
    description: |
      The versioned, code-only governed pathspec this round computed coverage
      over (docs and review-board/ EXCLUDED). Pins WHAT `pathspec_version`
      contains so coverage scope is self-describing and reproducible.
    $ref: "#/definitions/governed_code_pathspec"

  path_coverage:
    description: |
      Per-path coverage detail: which governed code paths the board reviewed
      this round, tree-bound (per-path blob digests), not commit-bound. An
      unreviewed governed path is a coverage GAP — coverage only adds
      strictness; it never relaxes strict_p3_core.
    type: array
    uniqueItems: true
    items:
      $ref: "#/definitions/path_coverage_detail"

  diff_quiet_predicate:
    description: |
      RECORD (data, not executed here) of the governed-path diff-quiet
      predicate against HEAD:
        git diff --quiet <reviewed_commit> HEAD -- <code-only-pathspec>
      `quiet: true` iff governed code is unchanged since review. This is the
      `coverage_complete` input. W0-L2 freezes the SHAPE; the D.6 GATE WIRING
      that computes/enforces it is Wave 1.
    $ref: "#/definitions/diff_quiet_predicate"

  coverage_complete:
    description: |
      ADDITIVE D.6 closure result for this round. coverage_complete is true
      iff the board reviewed the governed code being shipped (the diff-quiet
      predicate is `quiet`, modulo a SHA-ack override that re-reviews or
      downgrades). D.6 closure = `strict_p3_core AND coverage_complete`:
      strictly STRONGER than strict_p3_core alone. coverage_complete can only
      ADD strictness; it can NEVER relax, substitute for, or promote
      strict_p3_core. This field carries NO strict_p3_core value and is not a
      strict-P3 promotion surface.
    type: boolean

  sha_ack_override:
    description: |
      Optional SHA-naming acknowledgment override record. When governed code
      changed but the difference is named benign, the override MUST resolve
      the gap by re-review OR downgrade out of strict-P3 — it can NEVER
      preserve strict certification while bypassing coverage (the disposition
      enum has no value for that). Gate consumption is Wave 1.
    $ref: "#/definitions/sha_ack_override"

``````

**FILE: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (full text, inlined — this is the authoritative byte content under review):**

``````markdown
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

``````

**REQUIRED OUTPUT — verdict-shaped artifact.** Write ONLY the artifact (no
stdout commentary; the wrapper handles the output path it gave you). The
artifact MUST be:

1. YAML frontmatter delimited by `---` lines, carrying exactly these keys:
   - `phase: B.1`
   - `role: peer`
   - `family: codex`
   - `deliverable_id: v2-wave0-L2`
   - `status: completed`
2. A single top-level `# ` H1 heading (first Markdown line after the
   frontmatter MUST be an H1 — not a table, not `## Verdict`, not prose).
3. A `## Verdict` section whose FIRST non-blank line is exactly one of
   `Approve` or `Request changes` (no punctuation or commentary on that
   line). Reasoning follows on later lines.
4. Enumerated findings, each with a SEVERITY (Blocking / Should-fix /
   Minor). Blocking findings require a reproduction (adversarial/verifier)
   or a precise file:line citation.

Write the artifact to the single file path the dispatch wrapper told you to
write to, and write NOTHING to stdout.
