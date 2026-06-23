# v2-wave0-L1 — D.5 codex verifier review prompt
You are the **codex** family reviewer holding the **verifier** lens for **v2-wave0-L1** (Board A — W0-L1 run-state contract + W0-L4 receipt<->resolution binding). This is a **v2 Wave 0 CONTRACT-FREEZE design review** at phase **D.5**. Template: 15-verifier v1.0.0.
The deliverable author family is `claude-opus` and is EXCLUDED from this review; you are a non-author family.
## Your lens — Verifier (Phase D.5)
You are NOT a reviewer; you do not re-review the design. You CONFIRM the contract's structural invariants and the schema / fixture / wall claims hold, with DIRECT-RUN evidence (your evidence cap is direct-run — actually run the commands and record exit codes). Run the board's verification checks (below), inspect the diff for any touch outside the deliverable's scope-lock allowed paths, and confirm `bash scripts/verify-all.sh` stays green. If you cannot execute a check, label that line static-inspection and do not let it gate. Record each check as a row with the command, the observed result, and the evidence label.
## Board charter
CHARTER (Board A). Certify: (1) CAS / ordering soundness — the `cas_predicate` create-once (`expected_prior=absent`) and append-at-sequence semantics and the per-run monotonic `sequence_allocator` are sound; (2) `run_event_log` is append-only (UNIQUE(run_id, sequence), CHECK(sequence>=0), no UPDATE/DELETE path in the declarative DDL); (3) `route_resolution` is immutable + content-addressed (`route_resolution_sha256` PK, UNIQUE(route_resolution_id), UNIQUE(attempt_id), write-once); (4) the TWO-LEDGER NO-CROSS-WRITE WALL holds — NO `evidence_receipts` table and NO `evidence_trust_tier` field/column anywhere; the two ledgers link ONLY by shared ids; (5) the L4 receipt<->resolution binding goes through `route_resolution_sha256` (content hash), NEVER through `run_id` string equality, and SC-7 grandfathering holds (existing receipts validate unchanged; no schema_version bump; no new required field; NO historical-receipt restamping).
## Verification checks (run these, direct-run)
Confirm, with direct-run evidence: `check-jsonschema --check-metaschema manifest/run-state.schema.yaml` exits 0; `grep -c evidence_trust_tier` over both `manifest/run-state.schema.yaml` and `manifest/run-state.ddl.sql` is 0; `bash scripts/verify-all.sh` exits 0 (existing lifecycle-receipt fixtures validate unchanged against the L4-edited inventory); and the inventory `schema_version` enum is still `[1, 2, 3, 4]` (no bump).
Scope-lock: the deliverable manifest `manifest/v2-wave0-L1.yaml` declares the allowed paths; any touch outside them is a regression finding.
## Contract files under review (inlined in full)

The COMPLETE byte content of every file you must review is inlined below. (Gemini alignment is static-inspection and cannot read files; all lenses review the inlined bytes so the review is reproducible regardless of file-system access. If you also have file access, you may cross-check, but the inlined bytes are authoritative.)
Board A ALSO reviews the additive L4 fields on the receipt inventory. The relevant additive properties on `manifest/lifecycle-receipt-inventory.schema.yaml` are `route_resolution_sha256` (the canonical content-addressed binding to the immutable L1 `route_resolution` record), plus `coverage_manifest_path` / `coverage_manifest_sha256`. They are OPTIONAL, add NO `schema_version` bump (enum stays `[1,2,3,4]`), add NO new `required` entry, and NEVER restamp a historical receipt (SC-7 grandfathering). The exact additive property text is inlined below.

**FILE: `manifest/run-state.schema.yaml` (full text, inlined — this is the authoritative byte content under review):**

``````yaml
# Run-State Core Schema — v2 Wave 0 L1 home (W0-T0 frozen homes + FK spine).
#
# The run-state store is the per-run durable record of the lifecycle: the
# identifier hierarchy (run_id > dispatch_id > attempt_id > route_resolution_id),
# the append-only `run_event_log` operational ledger, and the immutable
# content-addressed `route_resolution` records. The authoritative run state
# lives here (the Wave-1 SQLite store), NOT in any YAML config.
#
# What this file is NOT:
#   - It is NOT the evidence ledger. It does NOT contain an `evidence_receipts`
#     table or any receipt writer. Hash-bound lifecycle receipts remain the sole
#     responsibility of `manifest/lifecycle-receipt-inventory.schema.yaml`.
#     This schema references receipt evidence ONLY by shared ids
#     (run_id / dispatch_id / attempt_id / route_resolution_id).
#   - It is NOT a strict-P3 promotion surface. NEITHER `run_event_log` NOR
#     `route_resolution` carries an `evidence_trust_tier` field. Trust stays
#     verifier-derived in `scripts/_lib/route_trust.py`; operational events are
#     never strict-P3 evidence.
#   - It is NOT engine code. The CAS predicate and read-only shadow-emitter
#     below are CONTRACTS/interfaces only; the SQLite DDL is authored later by
#     W0-L1 in its contract worktree.
#
# THE NO-CROSS-WRITE WALL (structural):
#   `run_event_log` (every operational transition) and the receipt inventory
#   (evidence-producing transitions) are SEPARATE objects. They link ONLY via
#   shared ids. This schema never writes into the receipt inventory and the
#   inventory never writes here.

$schema: "http://json-schema.org/draft-07/schema#"
$id: "run-state-v1"
type: object
required:
  - schema_version
  - run_id
  - run_event_log
  - route_resolutions
additionalProperties: false

definitions:
  # Shared scalar patterns (house style — mirror route-profile.schema.yaml).
  token:
    type: string
    pattern: "^[a-z][a-z0-9._-]*$"

  sha256:
    type: string
    pattern: "^sha256:[0-9a-f]{64}$"

  timestamp:
    type: string
    pattern: "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"

  # ---- The FK spine: id ownership lives in THIS schema (L1). ----
  # run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id.
  # A retry/fallback/override creates a NEW attempt_id with a NEW immutable
  # route_resolution_id — never a mutation of a prior selection.
  run_id:
    description: |
      Top of the FK spine. Owned by run-state (L1). Token-shaped.
      Referenced (not owned) by L2 coverage-manifest and by the receipt
      inventory.
    $ref: "#/definitions/token"

  dispatch_id:
    description: |
      Logical dispatch intent within a run. Owned by L1. FK parent: run_id.
      A logical dispatch may spawn multiple attempts (retry/fallback).
    $ref: "#/definitions/token"

  attempt_id:
    description: |
      One terminal dispatch attempt. Owned by L1. FK parent: dispatch_id.
      Every (re)submission mints a NEW attempt_id (no `retrying` state, no
      attempt reuse), so attempt_id maps to exactly one submission.
    $ref: "#/definitions/token"

  route_resolution_id:
    description: |
      The single immutable route selected for ONE attempt. Owned by L1.
      FK parent: attempt_id. Write-once: an update to an existing
      route_resolution_id is FORBIDDEN.
    $ref: "#/definitions/token"

  # ---- run_event_log: append-only operational ledger (NO evidence_trust_tier). ----
  run_event:
    description: |
      One operational transition (dispatch / retry / pause / cancel /
      operator-decision). Carries FK ids only; never carries an
      evidence_trust_tier.
    type: object
    required:
      - run_id
      - sequence
      - event_type
      - occurred_at
    additionalProperties: false
    properties:
      run_id:
        $ref: "#/definitions/run_id"
      dispatch_id:
        $ref: "#/definitions/dispatch_id"
      attempt_id:
        $ref: "#/definitions/attempt_id"
      route_resolution_id:
        $ref: "#/definitions/route_resolution_id"
      sequence:
        description: Per-run monotonic ordering key (append-only).
        type: integer
        minimum: 0
      event_type:
        description: |
          The kind of operational transition this event records. These
          are LIFECYCLE-OPERATIONAL values ONLY (dispatch / retry /
          pause / cancel / operator-decision / etc.). This enum MUST
          NOT contain any evidence-tier, certification, or strict-P3
          value — operational events are never strict-P3 evidence
          (FK spec §3.2). Trust stays verifier-derived in
          scripts/_lib/route_trust.py.
        type: string
        enum:
          - run_created
          - run_setup_recorded
          - dispatch_created
          - attempt_started
          - route_resolved
          - attempt_submitted
          - attempt_succeeded
          - attempt_failed
          - retry_scheduled
          - fallback_selected
          - paused
          - resumed
          - cancelled
          - operator_decision
          - run_completed
          - run_aborted
      occurred_at:
        $ref: "#/definitions/timestamp"
      reason:
        description: |
          OPTIONAL human-readable reason for pause / cancel / abort /
          retry transitions. Free text; never a tier or certification.
        type: string
        minLength: 1
      operator_decision:
        description: |
          OPTIONAL structured operator-decision payload for
          event_type=operator_decision (operator-approved override,
          halt-and-ask resolution, etc.). GUARDRAIL: this object MUST
          NOT carry an evidence_trust_tier; an operator decision is an
          operational record, never strict-P3 evidence.
        type: object
        required:
          - decided_by
          - decision
        additionalProperties: false
        properties:
          decided_by:
            description: Identity of the operator/maintainer who decided.
            type: string
            minLength: 1
          decision:
            description: |
              The operational decision taken (e.g. approve-override,
              halt, force-cancel). Operational, not a trust tier.
            type: string
            minLength: 1
          rationale:
            type: string
            minLength: 1
      # GUARDRAIL: no `evidence_trust_tier` key may be added to run_event.

  # ---- route_resolution: immutable content-addressed record (write-once). ----
  route_resolution:
    description: |
      Write-once content-addressed record of the route selected for one
      attempt. Its content hash is `route_resolution_sha256`. NO
      evidence_trust_tier field (trust is verifier-derived elsewhere).
    type: object
    required:
      - route_resolution_id
      - attempt_id
      - route_resolution_sha256
      - plan_digest
      - policy_digest
      - catalog_snapshot_hash
      - resolver_version
      - requested_model_id
      - selected_catalog_model_id
      - provider_returned_model_id
      - execution_policy
    additionalProperties: false
    properties:
      route_resolution_id:
        $ref: "#/definitions/route_resolution_id"
      attempt_id:
        description: FK parent — the attempt this resolution belongs to.
        $ref: "#/definitions/attempt_id"
      route_resolution_sha256:
        description: |
          Content hash binding this resolution to its bytes. Same field is
          added additively to the receipt inventory by W0-L4 so a receipt
          binds the resolution metadata with the same hash discipline.
        $ref: "#/definitions/sha256"
      plan_digest:
        $ref: "#/definitions/sha256"
      policy_digest:
        $ref: "#/definitions/sha256"
      catalog_snapshot_hash:
        $ref: "#/definitions/sha256"
      resolver_version:
        $ref: "#/definitions/token"
      requested_model_id:
        description: |
          What the operator/plan asked for. Identity is looked up from the
          typed-ID registry, never parsed from the id string.
        type: string
        minLength: 1
      selected_catalog_model_id:
        type: string
        minLength: 1
      provider_returned_model_id:
        type: string
        minLength: 1
      execution_policy:
        description: |
          The execution-risk / sandbox / network clamp APPLIED to this
          resolution. This is a DISTINCT axis from evidence trust: it
          governs what the dispatched execution is permitted to do
          (workspace / network / shell / secret / sandbox), NOT how
          trustworthy its output is. House style mirrors
          route-profile.schema.yaml `execution_risk`. NO
          evidence_trust_tier key here.
        type: object
        required:
          - workspace_access
          - network_access
          - shell_permissions
          - secret_path_access
          - sandbox_policy
        additionalProperties: false
        properties:
          workspace_access:
            type: string
            enum:
              - none
              - read-only
              - scoped-write
              - full-write
          network_access:
            type: string
            enum:
              - none
              - provider-egress
              - public-egress
              - unrestricted
          shell_permissions:
            type: string
            enum:
              - none
              - read-only
              - sandboxed
              - unrestricted
          secret_path_access:
            type: string
            enum:
              - none
              - env-refs-only
              - secret-store-refs
          sandbox_policy:
            type: string
            enum:
              - none
              - local-sandbox
              - external-cli-sandbox
              - host-default
      capability_record_ref:
        description: |
          OPTIONAL advisory input only — a capability snapshot (L3) referenced
          BY this resolution as config. The capability score NEVER flows into
          evidence_trust_tier. Direction is L1 -> L3 (advisory), never L3 -> L1.
          The pointer is the L3 route tuple + captured_at key
          (capability-record-v1), NOT an inlined capability body and NOT
          a tier. Identity fields are looked-up-from-the-registry, never
          parsed from a catalog model id string (FK spec §6).
        type: object
        required:
          - family
          - serving_provider
          - execution_cli
          - wire_protocol
          - model_id
          - captured_at
        additionalProperties: false
        properties:
          family:
            $ref: "#/definitions/token"
          serving_provider:
            $ref: "#/definitions/token"
          execution_cli:
            $ref: "#/definitions/token"
          wire_protocol:
            $ref: "#/definitions/token"
          model_id:
            description: |
              Logical catalog model id of the referenced capability
              snapshot. Identity is looked up, never parsed from this
              string.
            type: string
            minLength: 1
          captured_at:
            description: The L3 capability snapshot's captured_at key.
            $ref: "#/definitions/timestamp"
          capability_record_sha256:
            description: |
              OPTIONAL content hash of the referenced capability record
              for stable advisory pinning. Advisory only; never a tier.
            $ref: "#/definitions/sha256"

  # ---- dispatch: logical dispatch intent within a run. ----
  dispatch:
    description: |
      One logical dispatch intent within a run. A dispatch may spawn
      multiple attempts (retry / fallback / override). FK parent: run_id.
      Carries FK ids only; NO evidence_trust_tier.
    type: object
    required:
      - dispatch_id
      - run_id
      - created_at
    additionalProperties: false
    properties:
      dispatch_id:
        $ref: "#/definitions/dispatch_id"
      run_id:
        description: FK parent — the run this dispatch belongs to.
        $ref: "#/definitions/run_id"
      created_at:
        $ref: "#/definitions/timestamp"
      intent:
        description: |
          OPTIONAL free-form label for the dispatch intent (e.g. the
          phase/role being dispatched). Display-only; never a tier.
        type: string
        minLength: 1

  # ---- attempt: one terminal submission (write-once / create-once). ----
  attempt:
    description: |
      One terminal dispatch attempt — maps 1:1 to a single submission.
      FK parent: dispatch_id. Every (re)submission mints a NEW attempt_id
      (no `retrying` state, no attempt reuse): each attempt is terminal.
      Create-once under the CAS predicate. NO evidence_trust_tier.
    type: object
    required:
      - attempt_id
      - dispatch_id
      - run_id
      - created_at
    additionalProperties: false
    properties:
      attempt_id:
        $ref: "#/definitions/attempt_id"
      dispatch_id:
        description: FK parent — the dispatch this attempt belongs to.
        $ref: "#/definitions/dispatch_id"
      run_id:
        description: FK to the owning run (denormalized for the FK spine).
        $ref: "#/definitions/run_id"
      created_at:
        $ref: "#/definitions/timestamp"
      terminal_status:
        description: |
          Terminal outcome of this attempt. Operational only: an
          attempt is terminal once set, never reopened (no `retrying`).
        type: string
        enum:
          - succeeded
          - failed
          - cancelled

  # ---- setup_state: thin per-run setup record. ----
  setup_state:
    description: |
      A thin per-run setup-state record capturing the immutable inputs a
      run was initialized with (the profile/plan/catalog snapshot it was
      pinned to). One per run. NO evidence_trust_tier.
    type: object
    required:
      - run_id
      - initialized_at
    additionalProperties: false
    properties:
      run_id:
        $ref: "#/definitions/run_id"
      initialized_at:
        $ref: "#/definitions/timestamp"
      route_profile_id:
        description: OPTIONAL token id of the route profile this run was pinned to.
        $ref: "#/definitions/token"
      plan_digest:
        $ref: "#/definitions/sha256"
      policy_digest:
        $ref: "#/definitions/sha256"
      catalog_snapshot_hash:
        $ref: "#/definitions/sha256"

  # ---- sequence allocator: per-run monotonic ordering contract. ----
  sequence_allocator:
    description: |
      The per-run monotonic `sequence` allocator CONTRACT. Each run owns
      a single strictly-increasing counter. Every appended run_event
      claims next_sequence = last allocated + 1, gap-free and unique per
      run (enforced structurally by UNIQUE(run_id, sequence) in the
      Wave-1 DDL and by the cas_predicate at_sequence assertion). This is
      a CONTRACT shape, not a live allocator implementation.
    type: object
    required:
      - run_id
      - next_sequence
    additionalProperties: false
    properties:
      run_id:
        $ref: "#/definitions/run_id"
      next_sequence:
        description: The next sequence value to be allocated for this run.
        type: integer
        minimum: 0

  # ---- CAS predicate (CONTRACT only; engine/SQLite is Wave 1). ----
  cas_predicate:
    description: |
      Compare-and-swap predicate guarding `attempt` and `route_resolution`
      writes (write-once / no-overwrite). This is a CONTRACT shape, NOT an
      implementation. The SQLite enforcement (triggers, transaction
      isolation) is authored later by W0-L1 in Wave 1. The predicate is:
      "apply new_state to `target` ONLY IF its current state equals
      expected_prior" — a write-once create asserts expected_prior=absent;
      an append asserts expected_prior=the last-known sequence.
    type: object
    required:
      - target
      - expected_prior
    additionalProperties: false
    properties:
      target:
        description: |
          What the swap guards. `attempt` and `route_resolution` are
          create-once; `run_event_log` is append-only by sequence.
        type: string
        enum:
          - attempt
          - route_resolution
          - run_event_log
      expected_prior:
        description: |
          The asserted current state the write is conditioned on.
          `absent` = create-once (no prior row may exist);
          `at_sequence` = append must extend exactly this last sequence.
        type: object
        required:
          - kind
        additionalProperties: false
        properties:
          kind:
            type: string
            enum:
              - absent
              - at_sequence
          sequence:
            description: Required when kind=at_sequence; the expected last sequence.
            type: integer
            minimum: 0
      new_sequence:
        description: |
          The sequence the append claims (must equal expected
          at_sequence + 1). Present for run_event_log appends.
        type: integer
        minimum: 0

  # ---- Read-only shadow-emitter interface (INTERFACE only). ----
  shadow_emitter_event:
    description: |
      The field shape a read-only shadow emitter emits. INTERFACE contract
      only — explicitly NOT an implementation and NOT a writer into any
      durable store. A shadow emitter OBSERVES run-state transitions and
      emits a projection for downstream observability; it has NO write
      path into run_event_log, route_resolutions, or the receipt
      inventory, and it carries NO evidence_trust_tier.
    type: object
    required:
      - run_id
      - sequence
      - event_type
      - emitted_at
    additionalProperties: false
    properties:
      run_id:
        $ref: "#/definitions/run_id"
      dispatch_id:
        $ref: "#/definitions/dispatch_id"
      attempt_id:
        $ref: "#/definitions/attempt_id"
      route_resolution_id:
        $ref: "#/definitions/route_resolution_id"
      sequence:
        description: The source run_event sequence this projection mirrors.
        type: integer
        minimum: 0
      event_type:
        description: Mirrors the source run_event.event_type (operational only).
        type: string
      emitted_at:
        $ref: "#/definitions/timestamp"

properties:
  schema_version:
    type: integer
    enum:
      - 1

  run_id:
    $ref: "#/definitions/run_id"

  run_event_log:
    description: Append-only ledger of EVERY operational transition for this run.
    type: array
    items:
      $ref: "#/definitions/run_event"

  route_resolutions:
    description: |
      Immutable, content-addressed route_resolution records for this run
      (one per attempt). Write-once.
    type: array
    items:
      $ref: "#/definitions/route_resolution"

  setup_state:
    description: The thin per-run setup-state record (one per run).
    $ref: "#/definitions/setup_state"

  dispatches:
    description: |
      Logical dispatch intents for this run (FK parent: run_id). A
      dispatch may spawn multiple attempts.
    type: array
    items:
      $ref: "#/definitions/dispatch"

  attempts:
    description: |
      Terminal dispatch attempts for this run (FK parent: dispatch_id).
      Each attempt maps 1:1 to a submission; create-once.
    type: array
    items:
      $ref: "#/definitions/attempt"

  sequence_allocator:
    description: |
      The per-run monotonic sequence allocator CONTRACT for the
      append-only run_event_log.
    $ref: "#/definitions/sequence_allocator"

``````

**FILE: `manifest/run-state.ddl.sql` (full text, inlined — this is the authoritative byte content under review):**

``````sql
-- run-state.ddl.sql — v2 Wave 0 L1 run-state store DDL (W0-L1 contract artifact).
--
-- DECLARATIVE SCHEMA ONLY. This file is a CONTRACT artifact, not engine code.
-- It encodes the run-state store's structural invariants (FK spine, append-only
-- monotonic ordering, write-once content-addressed route_resolution, and the
-- two-ledger no-cross-write wall) as SQLite CREATE TABLE statements with
-- PRIMARY KEY / FOREIGN KEY / UNIQUE / CHECK constraints. It is the SQL mirror
-- of manifest/run-state.schema.yaml ($id: run-state-v1).
--
-- What is NOT here (deferred to Wave 1 engine code, NOT this contract):
--   * Live compare-and-swap enforcement and immutability TRIGGERS (write-once
--     route_resolution / append-only run_event_log are declared here via
--     UNIQUE/CHECK/PK constraints; the live BEFORE UPDATE/DELETE triggers and
--     transaction-isolation that make them tamper-evident at runtime are Wave 1).
--   * Any INSERT / SELECT / UPDATE / DELETE statements, views, or application
--     logic. There is NO DML here.
--   * Any evidence / trust-tier columns on ANY table (the two-ledger wall:
--     trust stays verifier-derived in scripts/_lib/route_trust.py).
--
-- THE TWO-LEDGER NO-CROSS-WRITE WALL (structural):
--   This store contains the run_event_log operational ledger ONLY. There is NO
--   evidence_receipts table here and NO evidence_trust_tier column on any table.
--   The hash-bound evidence ledger is a SEPARATE object
--   (manifest/lifecycle-receipt-inventory.schema.yaml). The two ledgers link
--   ONLY by shared ids; this store never writes into the receipt inventory.

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- runs — top of the FK spine. One row per v2 lifecycle run.
-- run_id is token-shaped (CHECK mirrors the schema `token` pattern); it is the
-- NEW v2 run id, DISTINCT from the legacy freeform receipt run_id (FK spec §7.1).
-- The thin per-run setup-state lives inline on this row (one setup per run).
-- ---------------------------------------------------------------------------
CREATE TABLE runs (
  run_id                TEXT PRIMARY KEY
                          CHECK (run_id GLOB '[a-z]*'
                                 AND run_id NOT GLOB '*[^a-z0-9._-]*'),
  schema_version        INTEGER NOT NULL CHECK (schema_version = 1),
  initialized_at        TEXT NOT NULL,
  -- thin setup-state (immutable inputs the run was pinned to):
  route_profile_id      TEXT,
  plan_digest           TEXT CHECK (plan_digest IS NULL OR plan_digest GLOB 'sha256:*'),
  policy_digest         TEXT CHECK (policy_digest IS NULL OR policy_digest GLOB 'sha256:*'),
  catalog_snapshot_hash TEXT CHECK (catalog_snapshot_hash IS NULL OR catalog_snapshot_hash GLOB 'sha256:*'),
  -- per-run monotonic sequence allocator contract (the run_event_log claims
  -- next_sequence = next_sequence allocated here; gap-free, strictly increasing):
  next_sequence         INTEGER NOT NULL DEFAULT 0 CHECK (next_sequence >= 0)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- dispatches — logical dispatch intent. FK parent: runs(run_id).
-- A dispatch may spawn multiple attempts.
-- ---------------------------------------------------------------------------
CREATE TABLE dispatches (
  dispatch_id  TEXT PRIMARY KEY
                 CHECK (dispatch_id GLOB '[a-z]*'
                        AND dispatch_id NOT GLOB '*[^a-z0-9._-]*'),
  run_id       TEXT NOT NULL,
  created_at   TEXT NOT NULL,
  intent       TEXT,
  FOREIGN KEY (run_id) REFERENCES runs(run_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- attempts — one terminal submission. FK parent: dispatches(dispatch_id).
-- Create-once: every (re)submission mints a NEW attempt_id; no `retrying`
-- state, no attempt reuse. attempt_id PK + the absence of any UPDATE path
-- (Wave-1 triggers) encode write-once.
-- ---------------------------------------------------------------------------
CREATE TABLE attempts (
  attempt_id      TEXT PRIMARY KEY
                    CHECK (attempt_id GLOB '[a-z]*'
                           AND attempt_id NOT GLOB '*[^a-z0-9._-]*'),
  dispatch_id     TEXT NOT NULL,
  run_id          TEXT NOT NULL,
  created_at      TEXT NOT NULL,
  terminal_status TEXT CHECK (terminal_status IS NULL
                              OR terminal_status IN ('succeeded','failed','cancelled')),
  FOREIGN KEY (dispatch_id) REFERENCES dispatches(dispatch_id),
  FOREIGN KEY (run_id)      REFERENCES runs(run_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- route_resolutions — immutable, content-addressed, write-once record of the
-- single route selected for one attempt. FK parent: attempts(attempt_id).
--   * Content-addressed: route_resolution_sha256 is the PRIMARY KEY (TEXT),
--     so a given resolution's bytes have exactly one row — re-inserting the
--     same content collides on the PK rather than mutating.
--   * Write-once per logical id: UNIQUE(route_resolution_id) forbids a second
--     row reusing an existing route_resolution_id (an update to an existing
--     route_resolution_id is FORBIDDEN; Wave-1 triggers block UPDATE/DELETE).
--   * One resolution per attempt: UNIQUE(attempt_id).
-- ---------------------------------------------------------------------------
CREATE TABLE route_resolutions (
  route_resolution_sha256    TEXT PRIMARY KEY
                               CHECK (route_resolution_sha256 GLOB 'sha256:*'),
  route_resolution_id        TEXT NOT NULL UNIQUE
                               CHECK (route_resolution_id GLOB '[a-z]*'
                                      AND route_resolution_id NOT GLOB '*[^a-z0-9._-]*'),
  attempt_id                 TEXT NOT NULL UNIQUE,
  plan_digest                TEXT NOT NULL CHECK (plan_digest GLOB 'sha256:*'),
  policy_digest              TEXT NOT NULL CHECK (policy_digest GLOB 'sha256:*'),
  catalog_snapshot_hash      TEXT NOT NULL CHECK (catalog_snapshot_hash GLOB 'sha256:*'),
  resolver_version           TEXT NOT NULL
                               CHECK (resolver_version GLOB '[a-z]*'
                                      AND resolver_version NOT GLOB '*[^a-z0-9._-]*'),
  requested_model_id         TEXT NOT NULL CHECK (length(requested_model_id) > 0),
  selected_catalog_model_id  TEXT NOT NULL CHECK (length(selected_catalog_model_id) > 0),
  provider_returned_model_id TEXT NOT NULL CHECK (length(provider_returned_model_id) > 0),
  -- execution_policy is the execution-risk/sandbox/network clamp (a DISTINCT
  -- axis from evidence trust); stored as a JSON-text blob in this declarative
  -- schema, structurally validated by run-state.schema.yaml at the YAML layer:
  execution_policy           TEXT NOT NULL CHECK (length(execution_policy) > 0),
  -- OPTIONAL advisory L1->L3 capability pointer (never a tier):
  capability_record_ref      TEXT,
  FOREIGN KEY (attempt_id) REFERENCES attempts(attempt_id)
  -- NOTE: deliberately NO evidence_trust_tier column. The capability score
  -- (advisory, L1->L3 only) NEVER becomes a trust tier here.
);

-- ---------------------------------------------------------------------------
-- run_event_log — the append-only OPERATIONAL ledger. One row per operational
-- transition (dispatch / retry / pause / cancel / operator-decision / ...).
--   * Append-only monotonic ordering: UNIQUE(run_id, sequence) makes each
--     run's sequence strictly unique and gap-checkable; CHECK(sequence >= 0).
--   * event_type CHECK is the operational-only enum — it deliberately contains
--     NO evidence-tier / certification value (operational events are never
--     strict-P3 evidence).
--   * Wave-1 triggers enforce append-only (block UPDATE/DELETE) and the live
--     CAS sequence allocation (sequence = runs.next_sequence at insert time).
-- ---------------------------------------------------------------------------
CREATE TABLE run_event_log (
  run_id              TEXT NOT NULL,
  sequence            INTEGER NOT NULL CHECK (sequence >= 0),
  event_type          TEXT NOT NULL CHECK (event_type IN (
                          'run_created',
                          'run_setup_recorded',
                          'dispatch_created',
                          'attempt_started',
                          'route_resolved',
                          'attempt_submitted',
                          'attempt_succeeded',
                          'attempt_failed',
                          'retry_scheduled',
                          'fallback_selected',
                          'paused',
                          'resumed',
                          'cancelled',
                          'operator_decision',
                          'run_completed',
                          'run_aborted'
                        )),
  occurred_at         TEXT NOT NULL,
  dispatch_id         TEXT,
  attempt_id          TEXT,
  route_resolution_id TEXT,
  reason              TEXT,
  -- operator-decision payload (structured) for event_type='operator_decision';
  -- stored as JSON-text in this declarative schema:
  operator_decision   TEXT,
  PRIMARY KEY (run_id, sequence),
  UNIQUE (run_id, sequence),
  FOREIGN KEY (run_id)              REFERENCES runs(run_id),
  FOREIGN KEY (dispatch_id)         REFERENCES dispatches(dispatch_id),
  FOREIGN KEY (attempt_id)          REFERENCES attempts(attempt_id),
  FOREIGN KEY (route_resolution_id) REFERENCES route_resolutions(route_resolution_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall): an
  -- operational event is never strict-P3 evidence. There is NO evidence_receipts
  -- table in this store; evidence is the SEPARATE receipt inventory, linked only
  -- by shared ids.
);

``````

**FILE: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (full text, inlined — this is the authoritative byte content under review):**

``````markdown
---
id: v2-wave0-l1-run-state-contract-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - manifest/run-state.schema.yaml
  - manifest/run-state.ddl.sql
  - manifest/route-profile.schema.yaml
---

# v2 Wave 0 — L1 run-state contract (W0-L1)

This is the **L1 durable-state contract** for v2: the body of the
`run-state-v1` schema home (`manifest/run-state.schema.yaml`) and its
declarative SQLite DDL contract (`manifest/run-state.ddl.sql`). It is
authored against — and does NOT change — the frozen W0-T0 homes / FK / wall
decisions in
`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md` (the
"FK spec" below). Where the two disagree, the FK spec wins and this doc is
wrong.

This contract authors schema bodies and a **declarative** DDL only. The
run-state engine / store behavior — live compare-and-swap, immutability and
append-only triggers, transaction isolation, the live sequence allocator — is
**Wave 1**, explicitly NOT authored here.

## 1. The run-state object model

A `run-state-v1` instance is the per-run durable record of one v2 lifecycle
run. Top-level shape:

| Field | Kind | Meaning |
|---|---|---|
| `schema_version` | required, `const 1` | Frozen home version. |
| `run_id` | required, `token` | Top of the FK spine (this run). |
| `run_event_log` | required, array | Append-only operational ledger (§3). |
| `route_resolutions` | required, array | Immutable content-addressed resolutions (§4). |
| `setup_state` | optional, object | Thin per-run setup-state record. |
| `dispatches` | optional, array | Logical dispatch intents. |
| `attempts` | optional, array | Terminal submission records. |
| `sequence_allocator` | optional, object | Per-run monotonic `sequence` allocator CONTRACT. |

`additionalProperties: false` holds at **every** object level, so no
`evidence_trust_tier` (or any other) key can validate anywhere in the tree.
The `required`, `$id: run-state-v1`, FK spine, ledger separation, and
write-once `route_resolution` required-field set are the **frozen** home parts
and are byte-stable from W0-T0.

The thin `setup_state` record captures the immutable inputs a run was
initialized with (the `route_profile_id`, `plan_digest`, `policy_digest`,
`catalog_snapshot_hash` it was pinned to) — one per run.

## 2. The FK spine (id ownership)

The hierarchy is `run_id` ⊃ `dispatch_id` ⊃ `attempt_id` ⊃
`route_resolution_id`, and **all four ids are owned by L1** (FK spec §2). A
retry / fallback / operator override mints a NEW `attempt_id` with a NEW
immutable `route_resolution_id` — it never mutates a prior selection (every
attempt is terminal; no `retrying` state; no attempt reuse).

| Id | FK parent | Format | Table |
|---|---|---|---|
| `run_id` | (top) | `token` | `runs` |
| `dispatch_id` | `run_id` | `token` | `dispatches` |
| `attempt_id` | `dispatch_id` | `token` | `attempts` |
| `route_resolution_id` | `attempt_id` | `token` | `route_resolutions` |
| `route_resolution_sha256` | content hash | `sha256:` | `route_resolutions` (PK) |

The v2 `run_id` is token-shaped because it is a NEW id. It is **distinct from**
(and not string-equal to) the legacy freeform receipt-inventory `run_id` (FK
spec §7.1; see also the L4 contract spec). Consumers MUST NOT assume the two
`run_id`s are equal by string.

No-orphan-FK (FK spec §8): every FK field here targets a home defined in the
FK spec. No FK targets an undefined home.

## 3. The two-ledger no-cross-write wall

There are two ledgers and a **structural** wall between them (FK spec §3):

1. **`run_event_log`** (here) — an append-only ledger of EVERY operational
   transition (`run_created`, `dispatch_created`, `attempt_started`,
   `route_resolved`, `attempt_submitted`, `attempt_succeeded`/`_failed`,
   `retry_scheduled`, `fallback_selected`, `paused`, `resumed`, `cancelled`,
   `operator_decision`, `run_completed`, `run_aborted`). Ordered by a per-run
   monotonic `sequence`.
2. **`evidence_receipts`** — the SEPARATE hash-bound receipt inventory at
   `manifest/lifecycle-receipt-inventory.schema.yaml`.

The wall, restated as this contract enforces it:

- **`run-state-v1` has NO `evidence_receipts` table and NO receipt writer.**
  It references receipt evidence ONLY by shared ids.
- **NEITHER ledger carries an `evidence_trust_tier` field.** The
  `event_type` enum is operational-only and contains NO evidence-tier or
  certification value — an operational event is never strict-P3 evidence.
  Trust stays verifier-derived in `scripts/_lib/route_trust.py`.
- The two ledgers link **ONLY via shared ids**; neither writes into the other.

## 4. Immutable content-addressed `route_resolution` + CAS + ordering

A `route_resolution` is a **write-once** record of the single route selected
for one attempt. Required fields (frozen by FK spec §4):
`route_resolution_id`, `attempt_id` (FK), `route_resolution_sha256`,
`plan_digest`, `policy_digest`, `catalog_snapshot_hash`, `resolver_version`,
`requested_model_id`, `selected_catalog_model_id`,
`provider_returned_model_id`, `execution_policy`.

- **Content-addressed.** `route_resolution_sha256` (`^sha256:[0-9a-f]{64}$`)
  is the content hash of the resolution's bytes. In the DDL it is the TABLE
  **PRIMARY KEY**, so identical content has exactly one row.
- **Write-once.** An update to an existing `route_resolution_id` is FORBIDDEN.
  The DDL encodes this with `UNIQUE(route_resolution_id)` and
  `UNIQUE(attempt_id)` (one resolution per attempt); the live UPDATE/DELETE
  immutability triggers are Wave 1.
- **`execution_policy` is a DISTINCT axis from evidence trust.** It is the
  execution-risk / sandbox / network clamp applied to the dispatch
  (`workspace_access`, `network_access`, `shell_permissions`,
  `secret_path_access`, `sandbox_policy`, house-styled on
  route-profile's `execution_risk`). It governs what the execution may DO, not
  how trustworthy its output is. It carries NO tier.
- **`capability_record_ref` is advisory L1 → L3 only.** A resolution MAY point
  at an L3 `capability-record-v1` snapshot (route tuple + `captured_at`) as
  advisory input config. The capability score NEVER flows into a trust tier;
  there is no L3 → L1 evidence edge. Identity is looked-up-from-the-registry,
  never parsed from a catalog model id string.

**CAS predicate (CONTRACT only).** Writes of an `attempt` and its
`route_resolution` are guarded by a compare-and-swap predicate
(`cas_predicate`): apply `new_state` to `target` ONLY IF its current state
equals `expected_prior`. A create-once write asserts `expected_prior=absent`;
a `run_event_log` append asserts `expected_prior=at_sequence <last>` and claims
`new_sequence = last + 1`. This is a contract shape; the live SQLite CAS /
isolation is Wave 1.

**Append-only ordering.** The `run_event_log` is ordered by a per-run
monotonic `sequence` (the `sequence_allocator` contract: each run owns one
strictly-increasing, gap-free counter). The DDL encodes this with
`PRIMARY KEY (run_id, sequence)` + `UNIQUE(run_id, sequence)` and
`CHECK(sequence >= 0)`.

## 5. The read-only shadow-emitter INTERFACE

`shadow_emitter_event` is an **INTERFACE contract** — the field shape a
read-only shadow emitter emits when it OBSERVES run-state transitions for
downstream observability. It is explicitly **NOT** an implementation and
**NOT** a writer: it has no write path into `run_event_log`,
`route_resolutions`, or the receipt inventory, and it carries no
`evidence_trust_tier`. The emitted projection mirrors the source
`run_event` (`run_id`, FK ids, `sequence`, `event_type`, `emitted_at`).

## 6. Declarative DDL contract

`manifest/run-state.ddl.sql` is a **declarative schema artifact**, not engine
code: `CREATE TABLE` for `runs`, `dispatches`, `attempts`,
`route_resolutions`, and `run_event_log`, with PK / FK / UNIQUE / CHECK
constraints that encode the contract above. It contains NO DML
(INSERT/SELECT/UPDATE/DELETE), NO views, and NO application logic. The header
notes that trigger / engine enforcement (live CAS, immutability, append-only
triggers, isolation) is Wave 1.

## 7. What this contract does NOT do

- It does NOT author the run-state engine / store, triggers, or isolation
  (Wave 1).
- It does NOT add an `evidence_receipts` table or any receipt writer
  (two-ledger wall).
- It introduces NO `evidence_trust_tier` field anywhere and changes NO
  `scripts/_lib/route_trust.py` / `strict_p3_core` behavior.
- It does NOT change the frozen W0-T0 home parts (`$id`, `required`, FK spine,
  walls, write-once `route_resolution` required fields).
- It does NOT edit `coverage-manifest.schema.yaml` or
  `capability-record.schema.yaml` (other worktrees own those bodies).

``````

**FILE: `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md` (full text, inlined — this is the authoritative byte content under review):**

``````markdown
---
id: v2-wave0-l4-receipt-resolution-binding-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - manifest/lifecycle-receipt-inventory.schema.yaml
  - manifest/run-state.schema.yaml
---

# v2 Wave 0 — L4 receipt ↔ run-state binding (W0-L4)

This is the **L4 contract**: how a lifecycle receipt
(`manifest/lifecycle-receipt-inventory.schema.yaml`) binds to v2 run-state
(`run-state-v1`). It is authored against the frozen W0-T0 homes / FK rules in
`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md` (the "FK
spec"), especially §7 (content-addressed binding) and §7.1 (the `run_id`
naming-collision rule). `wt-c1-state` is the sole writer of the receipt
inventory.

The entire L4 change is **additive and optional** — it adds reference fields,
not a new receipt category, not a `schema_version` bump, not a new `required`
entry.

## 1. The additive `route_resolution_sha256` binding

The canonical, content-addressed binding between a receipt and v2 run-state is
the **`route_resolution_sha256`** field (FK spec §7):

- It is the content hash (`^sha256:[0-9a-f]{64}$`) of the immutable L1
  `run-state-v1` `route_resolution` record (which uses the same field as its
  content address / PK).
- It is added as an OPTIONAL receipt property, modeled exactly on the existing
  optional route/endpoint metadata fields (`endpoint_origin_hash`,
  `route_attestation_profile_id`): a freestanding optional property, NOT added
  to any `required` list and NOT a `dependencies` trigger.
- It binds the resolution metadata with the **same hash discipline** as the
  existing `prompt_sha256` / `input_artifact_sha256` /
  `output_artifact_sha256` / `stderr_sha256` hashes — a receipt names the
  resolution by content, not by a freeform string.

This is the receipt inventory's primary FK into v2 run-state (FK spec §8):
`route_resolution_sha256` → the content-addressed `route_resolution` record in
`run-state-v1` (L1).

## 2. The additive coverage-manifest reference

L4 (alongside the W0-L2 coverage work) also adds an OPTIONAL
`coverage_manifest_path` (+ optional `coverage_manifest_sha256`) receipt
property pointing at the L2 `coverage-manifest-v1` schema's instances
(`manifest/coverage-manifest.schema.yaml`). This is an additive reference
only; the inventory does not own or edit the coverage-manifest body. Same
backward-compatibility discipline as §1.

## 3. SC-7 grandfathering charter

Every change here is governed by the **SC-7 grandfathering** rule:

- **No `schema_version` bump.** The inventory `schema_version` enum stays
  `[1, 2, 3, 4]`. A version bump would break grandfathering — older receipts
  and older verifiers fail closed on an unknown `schema_version`.
- **No new `required` field.** The new fields are optional everywhere.
- **Every existing receipt validates UNCHANGED.** Existing receipts carry
  none of these new fields and remain valid. (Verified: all positive
  lifecycle-receipt fixtures still validate against the edited inventory; the
  only failing fixtures are the pre-existing negative ones, failing for their
  intended reasons.)
- **Never restamped, never re-tiered.** A historical receipt is never rewritten
  to add `route_resolution_sha256` (or any other field) and never has its
  trust tier changed.

The inventory's header history block carries a dated (2026-06-22) entry
documenting both additions as backward-compatible.

## 4. The `run_id` naming-collision rule (FK spec §7.1)

The legacy receipt-inventory `run_id` and the v2 run-state `run_id` share a
NAME but are NOT the same thing, and the receipt↔run-state binding does NOT go
through `run_id`:

- **Different semantic level.** The v2 run-state `run_id` is a lifecycle-run id
  (top of the L1 FK spine). The legacy receipt `run_id` is a
  dispatch/receipt-level id.
- **Different format.** The v2 run-state `run_id` is token-shaped
  (`^[a-z][a-z0-9._-]*$`). The legacy receipt `run_id` is grandfathered
  FREEFORM, conventionally `<phase>-r<round>-<family>-<role>-<ISO8601>` — it
  contains uppercase letters and colons, so it does NOT match the v2 token
  pattern.
- **Bound only by content hash.** A receipt binds to v2 run-state via
  `route_resolution_sha256` (content hash), NEVER by `run_id` string equality.
  Consumers MUST NOT assume the two `run_id`s are equal by string.

Therefore L4:

- **Does NOT re-key, require, or restamp the legacy `run_id`.** It stays a
  distinct, grandfathered freeform field, unchanged.
- **MAY** additionally add OPTIONAL token-shaped `dispatch_id` /
  `attempt_id` / `route_resolution_id` reference fields to the receipt (the
  legacy inventory already carries an optional freeform `dispatch_id`; any new
  v2 token-shaped FK refs are additive and optional, and the canonical,
  authoritative binding remains `route_resolution_sha256`).

## 5. What this contract does NOT do

- It does NOT bump `schema_version` or add a new `required` field.
- It does NOT restamp or re-tier any historical receipt.
- It does NOT add an `evidence_trust_tier` (the inventory's existing optional
  tier field is untouched) and changes NO `route_trust.py` behavior.
- It does NOT edit the run-state schema body (that is the L1 contract) or the
  coverage-manifest body (other worktree).

``````

**Additive L4 properties on `manifest/lifecycle-receipt-inventory.schema.yaml` (excerpt — the additive optional fields under review; no schema_version bump, no new required entry):**

``````yaml
# --- header history (backward-compatibility record) ---
#   - v2 Wave 0 W0-L4 receipt↔run-state binding (no schema-version
#     bump, 2026-06-22): receipts may optionally carry
#     `route_resolution_sha256` — the content hash of the immutable
#     L1 `run-state-v1` `route_resolution` record (see
#     `manifest/run-state.schema.yaml` and
#     `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`).
#     This is the canonical, content-addressed binding between a
#     receipt and v2 run-state, with the same hash discipline as the
#     existing prompt/raw/stderr/output_artifact hashes. It is NOT a
#     re-key of the legacy freeform `run_id` field (the legacy
#     receipt `run_id` is grandfathered FREEFORM and stays distinct
#     from the token-shaped v2 run-state `run_id`; see FK spec §7.1).
#     Backward-compatible: existing receipts carry no
#     `route_resolution_sha256` and remain valid; they are NEVER
#     restamped (SC-7 grandfathering).
#   - v2 Wave 0 W0-L2 coverage-manifest reference (no schema-version
#     bump, 2026-06-22): receipts may optionally carry
#     `coverage_manifest_path` (+ optional `coverage_manifest_sha256`)
#     pointing at the L2 `coverage-manifest-v1` schema's instances
#     (`manifest/coverage-manifest.schema.yaml`). Additive reference
#     only; this file does not own or edit the coverage-manifest body.
#     Backward-compatible: existing receipts carry neither field and
#     remain valid; they are NEVER restamped.

# --- additive optional receipt properties ---
        route_resolution_sha256:
          description: |
            (v2 Wave 0 W0-L4, no schema-version bump) Optional
            content hash binding this receipt to the immutable L1
            `run-state-v1` `route_resolution` record (see
            `manifest/run-state.schema.yaml`). Same `sha256:` hash
            discipline as prompt_sha256 / output_artifact_sha256 /
            stderr_sha256. This is the CANONICAL, content-addressed
            binding between a receipt and v2 run-state — NOT a re-key
            of the legacy freeform `run_id` (which is grandfathered
            distinct; FK spec §7.1). Missing on legacy receipts;
            never restamped (SC-7).
          type: string
          pattern: "^sha256:[0-9a-f]{64}$"

        coverage_manifest_path:
          description: |
            (v2 Wave 0 W0-L2, no schema-version bump) Optional
            repo-relative path to an L2 `coverage-manifest-v1` instance
            (`manifest/coverage-manifest.schema.yaml`) for the review
            round this receipt belongs to. Additive reference only;
            this inventory does not own the coverage-manifest body.
            Missing on legacy receipts; never restamped.
          type: string
          minLength: 1

        coverage_manifest_sha256:
          description: |
            (v2 Wave 0 W0-L2, no schema-version bump) Optional sha256
            of `coverage_manifest_path` bytes, for the same hash
            discipline as the other receipt hashes. Missing on legacy
            receipts; never restamped.
          type: string
          pattern: "^sha256:[0-9a-f]{64}$"
``````

**REQUIRED OUTPUT — verdict-shaped artifact.** Write ONLY the artifact (no
stdout commentary; the wrapper handles the output path it gave you). The
artifact MUST be:

1. YAML frontmatter delimited by `---` lines, carrying exactly these keys:
   - `phase: D.5`
   - `role: verifier`
   - `family: codex`
   - `deliverable_id: v2-wave0-L1`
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
