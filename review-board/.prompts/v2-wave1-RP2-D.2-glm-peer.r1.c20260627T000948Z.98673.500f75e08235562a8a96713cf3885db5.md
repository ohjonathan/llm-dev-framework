# Board D (RP-2) — PEER review — V2-RP-2 W0-L3 capability conformance adapter

You are the peer reviewer for the v2 Wave 1 **RP-2 / T7′ W0-L3 capability-record conformance adapter**. Author family = anthropic (excluded). The deliverable is in THIS worktree — read and run:
- `scripts/model-capability-assess.py` — the harness (T7′ added a W0-L3 adapter: emits W0-L3-conformant `capability_records[]` + keeps the flat `recommendations[]` as a derived view)
- `scripts/verify-capability.sh` — now includes a harness→W0-L3 conformance check
- `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py`, `examples/v2-wave1-rp2-identity-lookup-fixture.py` — run them
- FROZEN: `manifest/capability-record.schema.yaml`; Spec: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (§1 compositional model + min-lattice, §2 identity lookup)

**Board D (RP-2) charter:** capability NEVER promotes trust (SC-2; no evidence_trust_tier field); identity looked-up NEVER parsed from model id (SC-9); harness LIVE output conforms to W0-L3 schema; NO cache write path (Wave 2 boundary); frozen schema byte-unchanged.

**PEER lens:** Is the adapter well-designed, complete, and implementable without follow-up? Is the flat→W0-L3 mapping coherent (recommendations[] as a derived view; route_key from the registry; effective_route_capabilities composed via the §1.2 min-lattice)? Is the conformance check in verify-capability.sh clear and correct? Run the harness + fixtures and confirm behavior. Focus on design quality / completeness, not hostile attacks.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: peer, family: glm, deliverable_id: v2-wave1-rp2, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
