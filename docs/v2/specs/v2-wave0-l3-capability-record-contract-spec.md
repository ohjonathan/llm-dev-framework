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
