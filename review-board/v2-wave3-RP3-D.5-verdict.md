---
phase: D.5
deliverable_id: v2-wave3-rp3
status: completed
---

# Canonical D.5 Verification Verdict — v2-wave3-rp3

D.5 re-verifies the tree after the **Falsifier-B hardening** (`9698f833`, fixture-only): the
mandatory Falsifier-B negative fixture — previously a vacuous `before == after` over two identical
local calls (a #125 silently-no-op'd control) — now computes the strict_p3_core predicate from tiers
DERIVED by the real `route_trust.derive_route_trust_tier`, runs the resolver between before/after, and
PROVES non-vacuity with two mutant controls (widening + narrowing a route's tier each FLIP the
verdict). A native SC-9 case (registry identity authoritative over a model-id parse) was added.

## Family verdict table
| Family | Role | Verdict | Evidence cap |
|--------|------|---------|--------------|
| codex  | verifier | Approve | direct-run |
| gemini | verifier | Approve | static-inspection |
| glm    | verifier | Approve | direct-run |

## Preserved blockers

None. All three verifiers Approve on the hardened tree. Falsifier-B is now a live control; the four
D.4 wall closures (D5-BLK-01/02, CF, CP) re-verify fail-closed; two-ledger wall + resolver→route_resolutions
one-directionality intact; frozen contracts byte-unchanged; verify-route-resolver.sh + the full fixture
corpus (incl. hardened Falsifier-B + native SC-9) pass.

## Decision summary
D.5 verification is **Approve** (3/3 families) on the Falsifier-B-hardened tree.
