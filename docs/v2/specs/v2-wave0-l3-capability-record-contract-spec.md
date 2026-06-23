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
profiles, expiry/fingerprint invalidation logic (proposal §5.4), and the
cross-field consistency CHECK that recomputes/rejects contradictory composed
fields (§1.2) — is **Wave 1+** and is NOT authored here. This round delivers the
schema body, this contract doc, and the two **wall fixtures** that prove SC-2
(capability cannot promote trust) and SC-9 (identity looked-up) structurally
(`examples/v2-wave0-capability-no-promote-fixture.py`,
`examples/v2-wave0-identity-lookup-fixture.py`, driven by
`scripts/verify-capability.sh`). Those fixtures assert the wall only; they do NOT
exercise the Wave-1 composition engine. What W0-L3 guarantees today is that the
*frozen shape* admits no field that could become an evidence-promotion surface.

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
| `effective_route_capabilities` | derived (composition) | `can_run_suite`, `composed_filesystem_access`, `composed_network_access` — the composed-capability INPUTS. `prompt_shape` is NOT stored here (it is an L1 dispatch-time derivation; see §1.1). |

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
layers — the composed-capability INPUTS (`can_run_suite`,
`composed_filesystem_access`, `composed_network_access`).
`effective_route_capabilities` has **no edge to evidence eligibility** (§3
below).

Every layer object is OPTIONAL (a partially-probed route may omit a layer); the
only required root fields are the frozen `schema_version`, `route_key`,
`captured_at`, `expiry`, and the derived `effective_route_capabilities`. (Within
`effective_route_capabilities` nothing is individually required — see §1.2 for
why `prompt_shape` is not stored, and §1.3 for partial-record / missing-data
semantics.)

## 1.1 prompt_shape is an L1 dispatch-time derivation, NOT a stored field (B1)

The capability record exposes capability **INPUTS**, not the final dispatch
**SELECTION**. Prompt shape is route-derived "together with the time budget"
(SC-5, proposal §5.5, closing #87). The time/latency budget is a **dispatch-time
input** that is deliberately **absent from the route-scoped record key** (the key
is the route tuple + `captured_at` + `expiry`, with no budget/profile
dimension). The same route tuple under a 2-minute vs a 30-minute budget would
therefore select different prompt shapes, so a single canonical `prompt_shape`
**cannot** be emitted from the record alone.

Resolution (fix-option (a), the option SC-5 makes most natural): **`prompt_shape`
is NOT a stored or required field of the capability record.** It was removed from
`effective_route_capabilities` (neither a property nor required). Prompt-shape
selection is an **L1 dispatch-time derivation** that consumes this record's
composed capabilities (`can_run_suite`, composed reach) **plus the time budget**;
L1 emits the one canonical `prompt_shape: full|lean`. A route that cannot
suite-run within its agentic time budget is dispatched a lean prompt because its
composed runner/sandbox capability and the budget say so — **never** because of
any evidence ceiling. This keeps the record budget-independent and canonical, and
keeps the only consequence of the capability score "prompt SHAPE selection (with
the budget)" while moving the selection to where the budget actually lives. (The
alternatives — adding a budget dimension to the record key, or freezing a
budget-independent rule — were rejected: the former multiplies a route-scoped
record across budget profiles; the latter contradicts SC-5's explicit
"together with the time budget.")

## 1.2 Composition is FROZEN: reach lattice + min-rule + validation trigger

`policy_caps` may only LOWER a ceiling, and `effective_route_capabilities` is the
post-clamp composition. To make that implementable and checkable, the contract
freezes the ordering, the rule, and the validation trigger:

- **Frozen reach lattice (total order, ascending).** Filesystem reach:
  `none < read-only < scoped-write < full-write`. Network reach:
  `none < provider-egress < public-egress < unrestricted`. Both enums are
  **declared in ascending order** in the schema and in §5; the order is the
  lattice.
- **Composition rule.** Each composed reach is the **minimum** of the owning
  source layer and every applicable `policy_caps` ceiling under that lattice:
  `composed_filesystem_access = min(sandbox.filesystem_access,
  policy_caps.max_filesystem_access)` and likewise for network.
  `can_run_suite` is the post-clamp AND of `runner.test_suite_exec`, the
  effective reach the suite needs, and `policy_caps.shell_exec_allowed`. A clamp
  can only lower; it can never raise a capability the source lacks.
- **Default behavior.** An **omitted policy cap** means **no ceiling** (do not
  lower) — composition then uses the source value alone. (An omitted *source*
  layer means do-not-compose; see §1.3.)
- **Validation trigger.** A composed field that **exceeds either input** under
  the lattice (e.g. `sandbox.filesystem_access: none`,
  `max_filesystem_access: read-only`, but `composed_filesystem_access:
  full-write`) is **CONTRADICTORY and INVALID**. The structural JSON-Schema shape
  alone cannot compute `min` across sibling objects, so this cross-field
  consistency **CHECK is Wave-1 engine work**; the contract freezes the ordering,
  the `min` rule, and this trigger so the engine has an unambiguous definition of
  "contradictory effective field," and authors must only populate composed fields
  that satisfy `effective = min(source, cap)`.

## 1.3 Missing-data semantics for partial records

Every source layer is optional, but the derived view is required. The contract
fixes what an **omitted** layer/field means so partial records compose
deterministically:

- An **omitted source layer** (e.g. no `sandbox_capabilities`) means
  **do-not-compose** for any derived field that depends on it: the corresponding
  `composed_*` field is **omitted, not defaulted** to a value, and `can_run_suite`
  is omitted when the runner or sandbox layer it needs is absent. An omitted
  source is "unprobed," **not** an implicit `false`/`none`.
- An **omitted boolean capability** (e.g. `runner.test_suite_exec` absent) is
  **unknown/unprobed**, not `false`; `can_run_suite` is only asserted when its
  inputs are present and compose to a definite verdict.
- An **omitted policy cap** means **no clamp** (do not lower), per §1.2.
- `prompt_shape` is unaffected by partiality here because it is not stored (§1.1);
  L1 derives it at dispatch from whatever composed inputs are present plus the
  budget.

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

**Fingerprint invalidation is an EXTERNAL invariant, outside this frozen shape.**
This contract carries **no fingerprint field**: the route fingerprint is owned by
the typed-ID registry (proposal §5.4 / §5.6), and the invalidation *logic* —
recomputing the fingerprint, comparing it, and expiring the record — is explicitly
**Wave 1+** (§0, §6). The references to fingerprint invalidation in the schema
(`route_key` and `expiry` descriptions) and here are therefore citations to that
registry-owned invariant, not a promise of a field or behavior in this shape. The
only invalidation surface *in* the frozen shape is the `route_key` identity and
the `expiry` TTL backstop.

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
route still resolving non-strict — is shipped and verified in this freeze
(`examples/v2-wave0-capability-no-promote-fixture.py`, one of the two wall
fixtures); the SHAPE frozen here is what makes that fixture's outcome
structurally guaranteed.)

## 4. L1 → L3 directionality (advisory only)

The only relationship between the capability record (L3) and run state (L1) is
**advisory and one-directional, L1 → L3** (W0-T0 §5; proposal §5.1):

- A `route_resolution` (L1) MAY reference a capability snapshot (L3) as advisory
  input config — a pointer keyed by the route tuple + `captured_at`. That edge is
  owned and written by L1; L3 holds no pointer back.
- The capability score **NEVER flows into `evidence_trust_tier`** and never
  promotes a tier (invariant 6 / SC-2 / Diagram D3's blocked edge). The record's
  composed capabilities are an **input** to L1's dispatch-time prompt-shape
  derivation (with the time budget; §1.1) — the record does not store the
  selection — and that is its only consequence in the lifecycle.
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
and composition compose cleanly with `execution_risk`. The filesystem and
network reach enums are declared in **ascending lattice order**, and that order
is the frozen total order the `min` composition rule uses (§1.2).

W0-L3 kept the frozen W0-T0 home parts byte-stable: `$id: capability-record-v1`,
the `route_key` definition and root reference, the root `required` list, the
shared `definitions`, and the root `additionalProperties: false`. Only the
six-layer + `effective_route_capabilities` BODY sections were filled.

## 6. What this spec does NOT do

- It does NOT author the capability assessment ENGINE/harness, probes, scoring,
  fingerprint/expiry invalidation logic, or the cross-field composition
  consistency CHECK (Wave 1+, proposal §5.4; §1.2).
- It ships only the two **wall fixtures** (SC-2 + SC-9) and their verifier; it
  does NOT author composition-engine fixtures (those are Wave 1+).
- It does NOT add an `evidence_trust_tier` field or any receipt/run-state FK.
- It does NOT edit `manifest/run-state.schema.yaml`,
  `manifest/coverage-manifest.schema.yaml`,
  `manifest/lifecycle-receipt-inventory.schema.yaml`, or
  `scripts/_lib/route_trust.py` / `strict_p3_core`.
