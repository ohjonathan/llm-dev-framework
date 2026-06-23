---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave0-L3
status: completed
---

# v2 Wave 0 L3 Capability-Record D.5 Verification

## Verdict
Concur

## Findings

- ID: D5-L3-N1
  Severity: minor
  Location: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:216`
  Why it matters: §0 and `scripts/verify-capability.sh` now correctly state that the SC-2 wall fixture ships and runs in this round, but this parenthetical still says the SC-2 negative fixture is exercised “in a later round.” This does not weaken the schema wall or the fixture result, but it is stale contract prose.
  Concrete fix: Reword the parenthetical to say the SC-2 negative fixture is exercised by `scripts/verify-capability.sh` in W0-L3; only composition-engine fixtures remain Wave 1+.

## Evidence

Targeted verification passed: `check-jsonschema --check-metaschema manifest/capability-record.schema.yaml` and `bash scripts/verify-capability.sh` both exited 0. The SC-2 fixture validated a maximal capability record, rejected `evidence_trust_tier` smuggling at root/effective/route_key, and kept the GLM router route non-strict. The SC-9 fixture confirmed trust derivation takes no model-id argument and is invariant under misleading catalog ids.

D.4 fixes hold: `prompt_shape` is absent from the stored schema shape, reach lattice enum order is frozen, `effective = min(source, cap)` and missing-data semantics are documented, and fingerprint invalidation is marked external/registry-owned. Structural checks found no declared evidence tier or receipt/run-state FK keys, with every object node closed by `additionalProperties: false`.

DDL sanity: `sqlite3 :memory: < manifest/run-state.ddl.sql` exited 0; no L3 DDL surface was introduced. Full `verify-all.sh` was also run, but failed on unrelated external live probe flakiness (`model-routing-neuralwatt-opencode-live-probe.py` qwen `not-found-404`); the L3 capability checks inside it passed.
