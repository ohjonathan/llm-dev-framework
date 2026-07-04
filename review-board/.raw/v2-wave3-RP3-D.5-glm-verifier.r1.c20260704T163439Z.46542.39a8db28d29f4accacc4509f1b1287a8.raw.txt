---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave3-rp3
status: completed
evidence_mode: direct-run
---

# D.5 Verify — v2-wave3-rp3 route-resolution FSM (glm, narrow recheck)

Narrow scope (Template 15): confirm prior D.2 findings addressed and no regression. No fresh review.

## Evidence (direct-run)

| Check | Command | Result |
|---|---|---|
| Verifier harness | `scripts/verify-route-resolver.sh` | GREEN — `verify-route-resolver: OK` |
| Fixture corpus | `examples/route-resolver-fixture.py` | GREEN — `route-resolver-fixture: OK` (all fail-closed / pinned) |

Fixture corpus exercised: S2 §6 nine dispatch/certifying-fallback negatives; S3 §11.9 invariant walk + WF-2 FORBIDDEN_KEYS backstop; RP-3 one-directionality wall (resolver exposes NO lifecycle write path; lifecycle write into `route_resolution` REJECTED by verifier, addendum §10); Falsifier-B strict_p3_core trust identical pre/post resolver run, plus LIVE mutants in both directions; SC-9 registry-tuple identity (not model_id-parsed); positive AC-CP-1..4 + §4.4 certifying-fallback release.

## Cardinality (frozen-contract) assertions

| Assertion | Source | Count | Outcome |
|---|---|---|---|
| `route_trust` accept/reject byte-unchanged | `git diff origin/main..HEAD -- scripts/_lib/route_trust.py \| wc -l` | 0 | HOLDS |
| route-profile schema byte-unchanged | `git diff origin/main..HEAD -- manifest/route-profile.schema.yaml \| wc -l` | 0 | HOLDS |
| run-state schema byte-unchanged | `git diff origin/main..HEAD -- manifest/run-state.schema.yaml \| wc -l` | 0 | HOLDS |
| no resolver→ route_resolutions write path | `grep -cEi 'INSERT INTO route_resolutions\|UPDATE route_resolutions\|write_route_resolution\|put_route_resolution' scripts/_lib/route_resolver.py` | 0 | HOLDS (one-directional) |

Resolver READS trust (route_trust frozen), never widens it; the one-directional interface is enforced at the verifier boundary, not by convention. RC-3 ceiling only tightens, never widens (§11.9 walk + clamp fixtures pass). No preserved D.2 blockers observed in-slice; D5-BLK-01 (recursive five-key wall at output boundary, depth-agnostic) and D5-BLK-02 (derived-trust crossing halt identity-only) both reflected as PASSING fixture cases — addressed, not regressed.

## Verdict

Approve
