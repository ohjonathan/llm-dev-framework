You are writing an ALIGNMENT review document for the v2 Wave 1 RP-2/T7′ W0-L3 capability-record conformance adapter. This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of `---`). NOTHING before it — no preamble, no "I will…", no narration.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

ORCHESTRATOR-PREFLIGHT FACT (verified by orchestrator with direct-run git): the FROZEN `manifest/capability-record.schema.yaml` is byte-unchanged vs origin/main. Treat that as verified; focus your reading on the harness/adapter.

READ (file reads only):
- `scripts/model-capability-assess.py` — the harness + W0-L3 adapter
- `scripts/verify-capability.sh` — conformance check
- `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py`, `examples/v2-wave1-rp2-identity-lookup-fixture.py`
- FROZEN: `manifest/capability-record.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (§1 compositional model + min-lattice, §1.2 composition frozen, §2 identity looked-up-never-parsed); proposal §11 invariants; §13 SC-2/SC-9

ALIGNMENT lens — does the adapter conform to the FROZEN W0-L3 contract + specs/invariants?
1. Frozen schema byte-unchanged (verified by orchestrator-preflight; confirm no schema edits).
2. The emitted W0-L3 records match the schema EXACTLY: required route_key (5-tuple), captured_at, expiry, effective_route_capabilities; additionalProperties:false respected; NO evidence_trust_tier anywhere (SC-2; §11.6 — capability never promotes trust).
3. route_key identity is LOOKED-UP from the typed registry, NEVER parsed from the model_id string (SC-9; §2). The model_id is opaque.
4. effective_route_capabilities composed per the §1.2 frozen min-lattice; no contradictory layers.
5. NO capability-cache WRITE path was added (Wave 2 boundary).
6. Flag any deviation from the frozen contract, L3 spec, or §11 invariants with doc:line authority.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp2
status: completed
---

# Board D (RP-2) Alignment Review — V2-RP-2 W0-L3 conformance adapter

(analysis: constraint-verification table with doc:line citations; deviations)

## Verdict

(first non-blank line EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
