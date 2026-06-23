---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave0-L3
status: completed
---

# v2-wave0-L3 Capability-Record Adversarial Re-Review

## Verdict
Concur

D.4 resolves the material W0-L3 issues. `prompt_shape` is no longer a stored schema property; the reach lattice, min-rule, omitted-source/omitted-cap semantics, and external fingerprint-invalidation boundary are now explicit. The hard wall still holds: no declared `evidence_trust_tier` property, no receipt/run-state FK, and closed objects throughout. `scripts/verify-capability.sh` passes SC-2 and SC-9.

## Findings

No blocker or major findings.

### W0-L3-ADV-001

Severity: minor  
Location: docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:216  
Why it matters: §0 and §6 now say the SC-2/SC-9 wall fixtures ship in this round, but this parenthetical still says the SC-2 negative fixture is exercised “in a later round.” That is stale D.4 status text.  
Concrete fix: Update the parenthetical to state that SC-2 is exercised in this round by `examples/v2-wave0-capability-no-promote-fixture.py` via `scripts/verify-capability.sh`.

### W0-L3-ADV-002

Severity: minor  
Location: docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:133  
Why it matters: A schema-valid instance can still contradict the min-rule, for example `sandbox_capabilities.filesystem_access: none`, `policy_caps.max_filesystem_access: read-only`, and `effective_route_capabilities.composed_filesystem_access: full-write`. This is not a W0-L3 wall failure because §1.2 explicitly defers the cross-field CHECK to Wave 1+, but it is the exact negative case future engine tests need.  
Concrete fix: Carry this reproduction into the Wave 1 composition-engine fixture set, or add a non-normative example now labeled “schema-valid but contract-invalid pending Wave 1 consistency check.”
