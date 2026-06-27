---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-rp2
status: completed
---

# Board D (RP-2) Adversarial Review

## Verdict
Approve

No blocker found.

## Evidence

- Ran `scripts/verify-capability.sh`: pass.
- Ran both RP-2 fixtures directly:
  - `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py`: pass.
  - `examples/v2-wave1-rp2-identity-lookup-fixture.py`: pass.
- Ran direct harness emit: 3 W0-L3 records emitted; families `glm,qwen,glm`; no `evidence_trust_tier`; no receipt/run-state FK.
- Custom hostile catalog with `model_id: anthropic/claude-opus-5` but registry identity `family: glm`, `serving_provider: neuralwatt` emitted:
  - `route_key.family = glm`
  - `route_key.serving_provider = neuralwatt`
  - `route_key.model_id = anthropic/claude-opus-5`
  - derived tier `self-asserted-router`
  - strict-P3 eligible `False`

## Findings

SC-2 holds. The adapter builds records without `evidence_trust_tier` or receipt/run-state FK, and route trust remains derived through `scripts/_lib/route_trust.py`, not capability score. Smuggled `evidence_trust_tier`, nested receipt FK, and off-lattice reach values were rejected by schema validation.

SC-9 holds. `candidate_to_route_key()` copies identity from `ModelCandidate` fields, and the misleading first-party-looking model id stayed opaque. I found no model-id parsing path that can leak `anthropic`/`openai` tokens into `family` or `serving_provider`.

Conformance holds for live harness output. `verify-capability.sh` validates emitted records and catches the hostile unknown-family case by excluding out-of-enum rows from `capability_records[]` while retaining them in advisory availability.

No capability-cache write path found. The harness writes raw probe files, reports, route recommendation snippets, and optional standalone emitted records; it does not write a capability cache, receipt inventory, or run-state evidence ledger.

Frozen schema is byte-unchanged in this worktree: `git diff -- manifest/capability-record.schema.yaml` produced no output; SHA-256 observed: `8b9bb3f6cf962627190ba19c7a79206ef3eaf0739ea296d566caa7d11d917061`.

## Should-Fix

`verify-capability.sh` does not recompute in-lattice cross-field min consistency. A hand-mutated record with contradictory but enum-valid values was accepted by schema-only validation (`CONTRADICTORY_IN_LATTICE_SCHEMA_RC 0`). I could not make the current harness emit that shape through inputs, and the spec notes schema alone cannot compute sibling min, so this is not a blocker. A verifier-side recompute assertion would harden future adapter changes.
