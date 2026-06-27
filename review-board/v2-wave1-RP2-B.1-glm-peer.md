---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave1-rp2
status: completed
---

# B.1 Design Review (peer) — v2-wave1-rp2

Peer (glm) assessment of whether the W0-L3 capability-record conformance adapter
on the shipped #113 harness (`model-capability-assess.py`) soundly realizes the
FROZEN Wave-0 contract (`manifest/capability-record.schema.yaml`) at the design
level. Verified by static inspection of the adapter/fiixtures/verifier plus a
direct run of `scripts/verify-capability.sh`.

| Aspect | Assessment | Notes |
|---|---|---|
| Frozen contract fidelity | Sound | Schema byte-unchanged across `da2ddf90`/`a1fad3e6`; `scripts/_lib/route_trust.py` untouched; adapter is a strict producer of `capability-record-v1` instances, never reopens the schema. |
| Compositional layer ownership (§1) | Sound | `model_capabilities` carries only model-API props; `tool_call_protocol` placed in `protocol_capabilities` (wire, not execution); suite-running never on the model. `runner_capabilities`/`policy_caps`/`adapter_capabilities` correctly omitted (optional layers). |
| Reach composition (§1.2/§1.3) | Sound | `reach_min` = `min(source, cap)` over the ascending lattice; omitted cap → source alone (no ceiling); omitted source → do-not-compose (returns None, never a default). Matches schema enum order exactly. |
| Missing-data semantics | Sound | `can_run_suite` omitted because the runner layer is unprobed — never an implicit `false`; `effective_route_capabilities` object always present, inner fields optional, exactly as §1.3 demands. |
| SC-2 wall (live) | Enforced | Cap-maximal self-asserted-router record validates yet carries NO `evidence_trust_tier`/no FK; `derive_route_trust_tier` → `self-asserted-router` (non-strict-P3) regardless of score. |
| SC-9 wall (live) | Enforced | `candidate_to_route_key` reads identity from `ModelCandidate` (registry), never parses `model_id`; forged `anthropic/claude-opus-5` id leaves family=`glm`, identity invariant, tier self-asserted. |
| Out-of-enum family (D.4) | Sound | `W0L3_FAMILY_ENUM` producer guard skips unknown families from `capability_records[]` (retained advisory) + raises defense-in-depth; never forges identity. Conformance leg (5b) regression-tests codex's `mistral` repro. |
| Hard wall structural | Sound | `additionalProperties:false` everywhere; emit path self-checks `"evidence_trust_tier"` presence → `SystemExit`; smuggling fixture proves schema rejects it. |
| Scope (no Wave-2 surface) | Correct | `--emit-capability-records` is opt-in (defaults OFF), writes a standalone validation-only JSON array; no receipt/run-state FK, no L3→L1 evidence edge, no cache write path. `recommendations[]` kept verbatim as derived view; no probe re-authoring. |
| Residual | Known/non-blocking | Conformance adapter only — the cross-field consistency CHECK engine remains Wave-1+ future work; the adapter emits known-conformant values rather than recomputing/rejecting contradictions. Documented and in-scope. |

## Verdict

Approve

The design is a faithful, complete realization of the frozen W0-L3 contract as a
producer-side conformance adapter: compositional layer ownership is correct,
the frozen reach lattices and `min` composition rule are implemented verbatim
with proper do-not-compose / no-ceiling missing-data semantics, and the hard
wall holds (no `evidence_trust_tier`, no receipt FK, structural rejection of
smuggled keys). SC-2 and SC-9 are re-asserted against the LIVE adapter output
(maximal self-asserted-router stays non-strict; forged first-party-looking ids
leave registry identity and tier unchanged), the out-of-enum family gap is
closed fail-closed (skip-from-records + retain-advisory + defense-in-depth
raise, never identity coercion), and the scope is clean — no Wave-2 cache path,
no L3→L1 evidence edge, no probe re-authoring, frozen schema byte-stable. The
sole residual is the documented "conformance adapter only" limitation, which is
explicitly in-scope for this slice and not a blocker.
