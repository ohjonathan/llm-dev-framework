---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave3-rp3
status: completed
---

# Board C (RP-3) Alignment Review — V2-RP-3 route-resolution FSM

This alignment review evaluates the v2 Wave 3 RP-3 route-resolution finite state machine implementation against the frozen specifications (S2 and S3) and proposal invariants.

| Alignment Invariant / Requirement | Source Specification | Source File Reference | Code / Manifest Citation | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Separation of Three Mechanisms**: The route resolver is a deterministic pure function; dispatch attempts are terminal with no `retrying` state; the lifecycle VSM is not imported or written to. | Proposal §6.5 | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L3-32](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L3-L32) (Header documentation); [L219-274](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L219-L274) (`resolve_routes` pure function); [L408-420](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L408-L420) (Terminal attempt states, no `retrying`). | Aligned |
| **Derivation and Widening Protection (SC-2)**: The resolver reads trust via `derive_route_trust_tier` and never widens it; operational event logs never raise or write to `evidence_trust_tier`. | Proposal §13 (SC-2); S2 §4.4 | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L257-263](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L257-L263) (Trust derived, never widened); [L482-484](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L482-L484) (Content-addressing does not package tier). | Aligned |
| **Registry Identity Lookup (SC-9)**: Identity fields are retrieved from the typed registry tuple; `model_id` is an opaque string and is never split or parsed. | Proposal §13 (SC-9) | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L178-204](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L178-L204) (`_identity_from_registry` raises `SpecDefect` on missing registry keys; treats `model_id` as opaque). | Aligned |
| **One-Directional Interface**: Resolver holds no reference to write paths into the lifecycle layer or the `route_resolutions` table. | Proposal §6.5 & §10 | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L23-29](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L23-L29) (Imports verify-route-profile, route_trust, run_state_store read helpers only); [L367-370](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L367-L370) (Returns policy dict rather than performing db writes). | Aligned |
| **Certifying-Fallback Elements**: Certification is retained only when all three ordered elements are present (operator decision preceding attempt sequence, re-issued board plan, re-derived trust); visibility alone fails. | S2 §4.4 | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L526-543](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L526-L543) (Halt-first posture); [L546-619](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L546-L619) (`certifying_fallback_release_ok` checks ordering sequence, reissued plan, and P14 AI-authored pin constraints). | Aligned |
| **Risk Copy-Step & Q10 ceiling (AC-CP-1..4)**: Copy emits exactly the five execution-risk keys, no tier key. Expired/stale capability profile only tightens the recommendation ceiling to the conservative floor; route remains selectable. | S3 §4.5 & §11.9; S2 §4.5 | [route_resolver.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py) | [L354-396](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L354-L396) (`build_execution_policy` applies clamp, enforces exactly 5 keys, rejects extra keys); [L285-318](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L285-L318) (`_q10_recommendation_ceiling` tightens without blocking). | Aligned |
| **Frozen Contracts**: `route_trust.py`, `route-profile.schema.yaml`, and `run-state.schema.yaml` are unmodified. | Preflight Fact | [route_trust.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_trust.py) | Verified byte-unchanged vs origin/main. | Aligned |

### Deviations and Observations
- No deviations from S2 and S3 specifications have been identified in the codebase or the testing fixtures.
- The 3-of-5 semantic clamp gap identified in S3 §8.4 is verified by [valid-clamp-scope-3-of-5.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/examples/route-profile-fixtures/valid-clamp-scope-3-of-5.yaml). The codebase correctly aligns with this 3-field clamp constraint in [route_resolver.py:L344-L351](file:///Users/jonathanoh/Developer/workspaces/wt-rp3-fsm/scripts/_lib/route_resolver.py#L344-L351), preserving current verifier expectations without silent drift.

## Verdict

Approve
