# v2-wave0-L3 — B.1 codex peer review prompt
You are the **codex** family reviewer holding the **peer** lens for **v2-wave0-L3** (Board D — W0-L3 capability-record contract). This is a **v2 Wave 0 CONTRACT-FREEZE design review** at phase **B.1**. Template: 03-review-board-peer v1.0.0.
The deliverable author family is `claude-opus` and is EXCLUDED from this review; you are a non-author family.
## Your lens — Peer Review (Lens: "Is this good?")
Your lens is QUALITY, COMPLETENESS, and IMPLEMENTABILITY. Core question: is this contract well-designed, complete, clear, and implementable for Wave 1 without follow-up questions? Mandatory stance: your job is to find problems; an artifact with zero peer findings is rare and demands scrutiny. Look for: missing sections or gaps in the schema/spec coverage; unclear interfaces or muddled responsibilities; whether a Wave-1 engineer can build the engine from this contract without asking questions; spec<->schema prose consistency; whether each new validation-layer rule has a citable end-to-end trigger (reachability). What is NOT your lens: spec<->doc compliance (that is Alignment) and how it fails under hostile input (that is Adversarial) — note cross-lens findings briefly and move on. Provide positive observations too.
## Board charter
CHARTER (Board D). Certify: (1) a capability score NEVER promotes trust — STRUCTURALLY: there is NO `evidence_trust_tier` field anywhere, NO FK or write-path into the receipt inventory or run-state evidence (no `run_id`/`dispatch_id`/`attempt_id`/`route_resolution_id`/`route_resolution_sha256` field), and `additionalProperties: false` on EVERY object node (the count of `additionalProperties: false` must cover every `type: object`), so an evidence/trust key cannot validate anywhere; (2) identity is LOOKED-UP, never PARSED — `family` is a closed enum (`claude|gemini|codex|gpt|qwen|glm|kimi`), `model_id` is an opaque `minLength:1` string with no structural parse, and nothing derives `serving_provider`/developer from the model id; (3) `policy_caps` is a CLAMP that can only LOWER ceilings (never a grant, no evidence-eligibility field); (4) the only L1<->L3 edge is advisory and one-directional L1 -> L3 (no L3 -> L1 evidence edge).
## Contract files under review (inlined in full)

The COMPLETE byte content of every file you must review is inlined below. (Gemini alignment is static-inspection and cannot read files; all lenses review the inlined bytes so the review is reproducible regardless of file-system access. If you also have file access, you may cross-check, but the inlined bytes are authoritative.)

**FILE: `manifest/capability-record.schema.yaml` (full text, inlined — this is the authoritative byte content under review):**

``````yaml
# Capability-Record Schema — v2 Wave 0 L3 home (W0-T0 frozen home + hard wall).
#
# A capability record is the compositional description of what a route CAN DO,
# by ownership layer: model / protocol / adapter / runner / sandbox / policy
# capabilities composing into a derived `effective_route_capabilities` view. It
# is keyed by the route tuple (family, serving_provider, execution_cli,
# wire_protocol, model_id) plus `captured_at` and `expiry`.
#
# What this file is NOT (the HARD WALL — structural, board-certified later):
#   - It is NOT evidence and NOT a strict-P3 promotion surface. The schema has
#     NO `evidence_trust_tier` field and NO FK / write-path into the receipt
#     inventory or run-state evidence. `additionalProperties: false` at EVERY
#     object level is what makes this structural: an `evidence_trust_tier` key
#     cannot validate anywhere. Trust stays verifier-derived
#     (`scripts/_lib/route_trust.py`); a capability score can recommend a role
#     and CAP a claim, but it can never promote a route's tier.
#   - It does NOT parse identity from id strings. Identity fields (family,
#     serving_provider, execution_cli, wire_protocol, model_id) are looked up
#     from the typed-ID registry, NEVER derived from a catalog model id string
#     (e.g. never infer provider from `zai-org/GLM-5.1`).
#
# Directionality: a capability record MAY be referenced BY a route_resolution
# (L1) as advisory input config (a capability snapshot). That edge is L1 -> L3
# only. The capability score NEVER flows back into evidence_trust_tier.

$schema: "http://json-schema.org/draft-07/schema#"
$id: "capability-record-v1"
type: object
required:
  - schema_version
  - route_key
  - captured_at
  - expiry
  - effective_route_capabilities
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

  family:
    type: string
    enum:
      - claude
      - gemini
      - codex
      - gpt
      - qwen
      - glm
      - kimi

  # ---- The route-tuple key: identity LOOKED-UP, never parsed. ----
  route_key:
    description: |
      The route tuple this record is valid for. Every field is taken from the
      typed-ID registry; none is parsed from a catalog model id string. A
      fingerprint change invalidates the record.
    type: object
    required:
      - family
      - serving_provider
      - execution_cli
      - wire_protocol
      - model_id
    additionalProperties: false
    properties:
      family:
        $ref: "#/definitions/family"
      serving_provider:
        $ref: "#/definitions/token"
      execution_cli:
        $ref: "#/definitions/token"
      wire_protocol:
        $ref: "#/definitions/token"
      model_id:
        type: string
        minLength: 1

properties:
  schema_version:
    type: integer
    enum:
      - 1

  route_key:
    $ref: "#/definitions/route_key"

  captured_at:
    description: When this capability record was measured/captured.
    $ref: "#/definitions/timestamp"

  expiry:
    description: |
      Coarse TTL backstop. Secondary to fingerprint invalidation (any
      route_key/fingerprint change invalidates the record first).
    $ref: "#/definitions/timestamp"

  # Compositional capability layers — each owned by the layer it describes.
  # BODY authored by W0-L3 (Round 1 — record SHAPE only; assessment ENGINE /
  # harness behavior is Wave 1+).
  # GUARDRAIL: `additionalProperties: false` is set on every object below, so no
  # `evidence_trust_tier` key (and no receipt/run-state FK) can validate anywhere.
  # Every layer object is OPTIONAL (a partially-probed route may omit a layer);
  # only the route_key + timestamps + derived view are required at the root.
  model_capabilities:
    description: |
      Properties of the MODEL / model API itself (§5.2). Owned by the model.
      Does NOT carry tool-execution / suite-running (that is a RUNNER property).
    type: object
    additionalProperties: false
    properties:
      context_window_tokens:
        description: Maximum total context window in tokens.
        type: integer
        minimum: 1
      max_output_tokens:
        description: Maximum tokens the model may emit in one response.
        type: integer
        minimum: 1
      json_mode:
        description: Whether the model supports a structured/JSON output mode.
        type: boolean
      system_role:
        description: Whether the model honors a distinct system role.
        type: boolean

  protocol_capabilities:
    description: |
      Properties of the WIRE / API surface (§5.2). Owned by the protocol.
    type: object
    additionalProperties: false
    properties:
      streaming:
        description: Whether the protocol supports token streaming.
        type: boolean
      tool_call_protocol:
        description: |
          The tool-call protocol the wire surface speaks (or `none`). This is a
          PROTOCOL property — it does not assert the model can EXECUTE tools.
        type: string
        enum:
          - none
          - openai-tools
          - anthropic-tools
          - json-schema
      surface:
        description: The API surface shape — chat vs responses.
        type: string
        enum:
          - chat
          - responses

  adapter_capabilities:
    description: |
      Properties of the ADAPTER (§5.2): how the prompt is physically delivered.
      Owned by the adapter, not the model.
    type: object
    additionalProperties: false
    properties:
      prompt_delivery:
        description: Prompt delivery shape — stdin vs argv.
        type: string
        enum:
          - stdin
          - argv
      max_prompt_bytes:
        description: |
          Adapter-imposed ceiling on delivered prompt size in bytes (e.g. an
          argv-length limit). Distinct from the model context window.
        type: integer
        minimum: 1

  runner_capabilities:
    description: |
      Properties of the RUNNER that executes shell / test suites (§5.2). This is
      a RUNNER property, NOT a model property — "can run a test suite" lives here,
      never in `model_capabilities` (the category error this decomposition
      prevents). Does not assert ANY evidence eligibility.
    type: object
    additionalProperties: false
    properties:
      shell_exec:
        description: Whether the runner can execute shell commands.
        type: boolean
      test_suite_exec:
        description: Whether the runner can run the project's test suite.
        type: boolean
      agentic_loop:
        description: Whether the runner supports a multi-step agentic tool loop.
        type: boolean

  sandbox_capabilities:
    description: |
      Properties of the SANDBOX the route runs inside (§5.2). Owned by the
      sandbox. Describes what the sandbox PERMITS, never what the route may
      certify.
    type: object
    additionalProperties: false
    properties:
      sandbox_mode:
        description: The sandbox isolation mode the route runs under.
        type: string
        enum:
          - none
          - local-sandbox
          - external-cli-sandbox
          - host-default
      filesystem_access:
        description: Filesystem reach the sandbox grants.
        type: string
        enum:
          - none
          - read-only
          - scoped-write
          - full-write
      network_access:
        description: Network reach the sandbox grants.
        type: string
        enum:
          - none
          - provider-egress
          - public-egress
          - unrestricted

  policy_caps:
    description: |
      Operator CLAMP on the layers above (§5.2). A clamp may only LOWER a
      ceiling (a maximum the route may claim), NEVER raise trust and NEVER
      promote a tier. There is deliberately no field here that names evidence
      eligibility; the clamp is over CAPABILITY ceilings only.
    type: object
    additionalProperties: false
    properties:
      clamped_by:
        description: |
          The operator/maintainer who set the clamp, and why. Provenance only;
          carries no tier.
        type: object
        required:
          - actor_type
          - id
          - reason
        additionalProperties: false
        properties:
          actor_type:
            type: string
            enum:
              - operator
              - maintainer
          id:
            type: string
            minLength: 1
          reason:
            type: string
            minLength: 1
      max_filesystem_access:
        description: |
          Operator ceiling on filesystem reach (clamps `sandbox_capabilities`
          downward only). Lower-or-equal, never raises.
        type: string
        enum:
          - none
          - read-only
          - scoped-write
          - full-write
      max_network_access:
        description: |
          Operator ceiling on network reach (clamps `sandbox_capabilities`
          downward only).
        type: string
        enum:
          - none
          - provider-egress
          - public-egress
          - unrestricted
      shell_exec_allowed:
        description: |
          Operator clamp permitting/forbidding shell execution. `false` disables
          a runner shell capability; it can never enable one the runner lacks.
        type: boolean

  effective_route_capabilities:
    description: |
      Derived COMPOSITION of the six layers above (§5.2). Together with the
      time/latency budget it selects PROMPT SHAPE (e.g. lean-prompt when the
      route cannot suite-run in budget — #87). It has NO edge to evidence
      eligibility (§5.9 / invariant 6): there is no `evidence_trust_tier` field
      and no receipt/run-state FK. The fields are the post-clamp composed view.
    type: object
    required:
      - prompt_shape
    additionalProperties: false
    properties:
      prompt_shape:
        description: |
          The prompt shape this composition selects. Driven by composed
          execution capabilities + time budget, NEVER by evidence eligibility.
        type: string
        enum:
          - full
          - lean
      can_run_suite:
        description: |
          Composed (post-clamp) verdict on whether this route can run the test
          suite. Composition of runner/sandbox/policy — a CAPABILITY, not a
          trust signal.
        type: boolean
      composed_filesystem_access:
        description: |
          Effective filesystem reach after composing sandbox capability with the
          policy clamp (the lower of the two).
        type: string
        enum:
          - none
          - read-only
          - scoped-write
          - full-write
      composed_network_access:
        description: |
          Effective network reach after composing sandbox capability with the
          policy clamp (the lower of the two).
        type: string
        enum:
          - none
          - provider-egress
          - public-egress
          - unrestricted

  # NOTE: there is deliberately NO `evidence_trust_tier` property and NO
  # receipt/run-state FK property here, and additionalProperties:false at the
  # root forbids one being added. This absence IS the hard wall.

``````

**FILE: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (full text, inlined — this is the authoritative byte content under review):**

``````markdown
---
id: v2-wave0-l3-capability-record-contract-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/v2-proposal.md
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - manifest/capability-record.schema.yaml
  - manifest/route-profile.schema.yaml
---

# v2 Wave 0 — L3 capability-record contract (W0-L3)

This spec is the L3 contract for `manifest/capability-record.schema.yaml`
(`$id: capability-record-v1`). It freezes the **record SHAPE** of the
compositional capability record and the **hard wall** that keeps it out of the
strict-P3 evidence path. It branches FROM the W0-T0 home/FK spec
(`v2-wave0-schema-homes-and-fk-reconciliation-spec`, §6 the L3 hard wall) and
does NOT change any frozen home part.

Source of truth: `docs/v2/v2-proposal.md` §5.2 (compositional capability
records), §5.5 / §5.9 (evidence eligibility is a separate decision; Diagram D3),
§11 invariant 6 (capability cannot promote trust), §13 SC-2 / SC-9, and O2.

## 0. Scope — SHAPE only; ENGINE is Wave 1+

W0-L3 freezes the **record SHAPE only**. The capability assessment
ENGINE/harness behavior — probing routes, scoring, emitting role-recommendation
profiles, expiry/fingerprint invalidation logic (proposal §5.4) — is **Wave 1+**
and is NOT authored here. This round delivers the schema body and this contract
doc; **no fixtures and no verifiers** (those are a later round). What W0-L3
guarantees today is that the *frozen shape* admits no field that could become an
evidence-promotion surface.

## 1. The compositional model

A capability record describes **what a route CAN DO**, decomposed by the
**ownership layer that actually controls each property** (proposal §5.2). A
single lumped descriptor repeats v1's mistake of mixing concerns owned by
different layers, so the record is six independent layers composing into one
derived view:

| Layer | Owned by | Captures (frozen fields) |
|---|---|---|
| `model_capabilities` | the model / model API | `context_window_tokens`, `max_output_tokens`, `json_mode`, `system_role` |
| `protocol_capabilities` | the wire / API surface | `streaming`, `tool_call_protocol` (`none`/`openai-tools`/`anthropic-tools`/`json-schema`), `surface` (`chat`/`responses`) |
| `adapter_capabilities` | the adapter | `prompt_delivery` (`stdin`/`argv`), `max_prompt_bytes` |
| `runner_capabilities` | the runner | `shell_exec`, `test_suite_exec`, `agentic_loop` |
| `sandbox_capabilities` | the sandbox | `sandbox_mode`, `filesystem_access`, `network_access` |
| `policy_caps` | the operator (clamp) | `clamped_by` (actor+reason provenance), `max_filesystem_access`, `max_network_access`, `shell_exec_allowed` |
| `effective_route_capabilities` | derived (composition) | `prompt_shape` (`full`/`lean`, REQUIRED), `can_run_suite`, `composed_filesystem_access`, `composed_network_access` |

Two decompositions are load-bearing and stated explicitly:

- **Suite-running is a RUNNER/SANDBOX property, never a model property.**
  `shell_exec` / `test_suite_exec` / `agentic_loop` live in
  `runner_capabilities`; isolation/reach live in `sandbox_capabilities`. Putting
  "can run a test suite" on the model is the category error this decomposition
  exists to prevent (proposal §5.2). `model_capabilities` therefore carries
  *only* model-API properties (context window, JSON mode, system role).
- **`policy_caps` is a CLAMP, not a grant.** Every `policy_caps` field can only
  LOWER a ceiling (the `max_*` fields, `shell_exec_allowed: false`). It can never
  raise a capability the layer below lacks, and it carries **no field that names
  evidence eligibility** — the clamp is over CAPABILITY ceilings only.

`effective_route_capabilities` is the **post-clamp composition** of the six
layers. Together with the time/latency budget it selects **prompt shape**
(`prompt_shape: full|lean`): a route that cannot suite-run within its agentic
time budget is dispatched a lean prompt because its composed runner/sandbox
capability and budget say so (proposal §5.5, closing #87 as derived behavior) —
**never** because of any evidence ceiling. `effective_route_capabilities` has
**no edge to evidence eligibility** (§3 below).

Every layer object is OPTIONAL (a partially-probed route may omit a layer); the
only required root fields are the frozen `schema_version`, `route_key`,
`captured_at`, `expiry`, and the derived `effective_route_capabilities`
(`prompt_shape` is required within it).

## 2. The route_key — identity LOOKED-UP, never PARSED

The record is keyed by the route tuple `route_key = (family,
serving_provider, execution_cli, wire_protocol, model_id)` plus `captured_at`
and `expiry` (frozen home; W0-T0). Every `route_key` field is taken from the
**typed-ID registry** (proposal §5.6), NEVER parsed out of a catalog model id
string.

- The "provider = first hyphen-delimited segment" rule applies to **framework
  FAMILY TOKENS** (e.g. `claude-opus` → `claude`), **NOT** to catalog model ids.
- A catalog model id such as `zai-org/GLM-5.1-FP8` is an OPAQUE string in
  `model_id` (`minLength: 1`, no structural parse): nothing in the record derives
  `serving_provider` or model developer from it. Provider identity is the
  separate, registry-sourced `serving_provider` token.
- This upholds SC-9 (identity is looked up, never parsed) at the SHAPE level: the
  schema offers no field whose value is a parse of `model_id`, and `family` is a
  closed enum (`claude|gemini|codex|gpt|qwen|glm|kimi`), not a substring.

A fingerprint/route_key change invalidates the record; `expiry` is a coarse TTL
backstop secondary to fingerprint invalidation (frozen home).

## 3. The HARD WALL — structural, via `additionalProperties: false`

`capability-record-v1` is hard-walled from evidence (proposal §5.4 schema-level
wall, §5.9 Diagram D3, §11 invariant 6, O2; W0-T0 §6):

1. **NO `evidence_trust_tier` field anywhere.** The absence IS the wall. Trust
   stays verifier-derived in `scripts/_lib/route_trust.py`, keyed on route
   lineage (family + `execution_cli` + `serving_provider` + `wire_protocol`),
   never on anything a capability record declares.
2. **NO FK / write-path into the receipt inventory or run-state evidence.** The
   record has no `run_id` / `dispatch_id` / `attempt_id` / `route_resolution_id`
   / `route_resolution_sha256` field and no reference into
   `manifest/lifecycle-receipt-inventory.schema.yaml` or
   `manifest/run-state.schema.yaml`. There is no L3 → L1 evidence edge.
3. **Enforced structurally, not by convention.** `additionalProperties: false`
   is set at **every object level** (10 object nodes; verified 1:1 against
   `type: object` count). Because no object accepts unknown keys, an
   `evidence_trust_tier` key — or a receipt/run-state FK key — **cannot validate
   anywhere** in the record. This is invariant 6's "enforced by the absence of a
   field," made structural.

A capability score can recommend a route for a role and CAP what that route may
claim (via `policy_caps` ceilings); it can **never promote** a route's trust
tier. (SC-2's negative fixture — a maximal score on a `self-asserted-router`
route still resolving non-strict — is exercised in a later round; the SHAPE
frozen here is what makes that fixture's outcome structurally guaranteed.)

## 4. L1 → L3 directionality (advisory only)

The only relationship between the capability record (L3) and run state (L1) is
**advisory and one-directional, L1 → L3** (W0-T0 §5; proposal §5.1):

- A `route_resolution` (L1) MAY reference a capability snapshot (L3) as advisory
  input config — a pointer keyed by the route tuple + `captured_at`. That edge is
  owned and written by L1; L3 holds no pointer back.
- The capability score **NEVER flows into `evidence_trust_tier`** and never
  promotes a tier (invariant 6 / SC-2 / Diagram D3's blocked edge). The record
  drives prompt SHAPE (with the time budget), and that is its only consequence in
  the lifecycle.
- There is no L3 → L1 evidence edge and no L3 write-path into any evidence
  ledger. L3's sole role in the graph is being *referenced by* L1, advisorily.

## 5. House style and frozen parts

The schema follows the house style of `manifest/route-profile.schema.yaml`:
draft-07 JSON Schema parsing as YAML; a `#` header explaining the role and what
it is NOT; `$schema` / `$id` / `type: object` / `required` /
`additionalProperties: false`; a `definitions` block with the shared `token`
pattern `^[a-z][a-z0-9._-]*$`, the `sha256` pattern `^sha256:[0-9a-f]{64}$`, the
`timestamp` pattern, and the `family` enum. Capability enums reuse the
route-profile reach vocabulary (`none|read-only|scoped-write|full-write` for
filesystem, `none|provider-egress|public-egress|unrestricted` for network,
`none|local-sandbox|external-cli-sandbox|host-default` for sandbox) so the clamp
and composition compose cleanly with `execution_risk`.

W0-L3 kept the frozen W0-T0 home parts byte-stable: `$id: capability-record-v1`,
the `route_key` definition and root reference, the root `required` list, the
shared `definitions`, and the root `additionalProperties: false`. Only the
six-layer + `effective_route_capabilities` BODY sections were filled.

## 6. What this spec does NOT do

- It does NOT author the capability assessment ENGINE/harness, probes, scoring,
  or fingerprint/expiry invalidation logic (Wave 1+, proposal §5.4).
- It does NOT author fixtures or verifiers (a later W0-L3 round).
- It does NOT add an `evidence_trust_tier` field or any receipt/run-state FK.
- It does NOT edit `manifest/run-state.schema.yaml`,
  `manifest/coverage-manifest.schema.yaml`,
  `manifest/lifecycle-receipt-inventory.schema.yaml`, or
  `scripts/_lib/route_trust.py` / `strict_p3_core`.

``````

**REQUIRED OUTPUT — verdict-shaped artifact.** Write ONLY the artifact (no
stdout commentary; the wrapper handles the output path it gave you). The
artifact MUST be:

1. YAML frontmatter delimited by `---` lines, carrying exactly these keys:
   - `phase: B.1`
   - `role: peer`
   - `family: codex`
   - `deliverable_id: v2-wave0-L3`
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
