---
phase: D.2
deliverable_id: v2-wave3-rp3
consolidated_by: claude
consolidator_role: board-c-runner
status: completed
---

# D.2 Consolidated Verdict — v2-wave3-rp3 Route-Resolution FSM (code review)

Board: 3 families (author family `anthropic` excluded). Phase D.2 = code review of the RP-3
route-resolution FSM implementation (`scripts/_lib/route_resolver.py`,
`scripts/verify-route-resolver.sh`, `examples/route-resolver-fixture.py`, fixtures) against
the frozen S2 + S3 contracts.

## Family verdict table

| Family | Role | Verdict | Key finding (1-line) |
|---|---|---|---|
| codex | adversarial | **Request changes** | 3 blockers: (a) `mint_route_resolution` accepts a caller-supplied `execution_policy` carrying a 6th `evidence_trust_tier` key — fixture only rejects a TOP-LEVEL tier, not a NESTED one (SC-2 / AC-CP-2 breach at the output boundary); (b) same nested-tier gap re-stated as the copy-step wall miss; (c) certifying trust-boundary halt bypassed for identity-only route objects (both explicit tier fields absent ⇒ no halt). |
| gemini | alignment | Approve | All 7 alignment invariants aligned vs frozen S2 + S3; no deviations; frozen contracts byte-unchanged. |
| glm | peer | Approve | Implementation well-designed and complete; 2 minor non-blocking notes (chain_event spine-only; release_ok matches dict-shaped model_assignments — integration deferred). Explicitly asserts element-3 trust re-derivation is CORRECTLY delegated receipt-side (two-ledger wall). |

## Enumerated findings by family

### codex (adversarial) — Request changes
- **RP3-D2-001 (Blocker, SC-2 trust widening):** `mint_route_resolution` (route_resolver.py:486) can emit a route-resolution whose nested `execution_policy` carries `evidence_trust_tier`; the shipped fixture (route-resolver-fixture.py:276) only rejects a top-level smuggled tier. Direct probe: `mint_route_resolution(..., execution_policy={<five keys>, "evidence_trust_tier":"first-party-native"})` → accepted, minted, sha computed.
- **RP3-D2-002 (SC-9):** No issue. `model_id` bait strings did not affect typed identity or derived tier.
- **RP3-D2-003 (merged-mechanism / one-directionality):** No issue. No `retrying`, chain events require spine IDs, top-level lifecycle fields rejected by the preimage helper (`ContentAddressMismatch`).
- **RP3-D2-004 (Blocker, certifying-fallback S2 §4.4):** trust-boundary halt bypassed when the helper receives identity-only route objects — derived trust changes (`first-party-native` → `self-asserted-router`) but both explicit `evidence_trust_tier` fields are absent, so `require_certifying_fallback_halt(..., is_certifying=True)` does not halt (route_resolver.py:513/526). Same root cause as B.1 blocker B1-BLK-01.
- **RP3-D2-005 (Blocker, execution-risk wall S3 §11.9 / §4.5):** `build_execution_policy` itself emits exactly five keys and Q10 never widens, BUT `mint_route_resolution` accepts a caller-supplied six-key `execution_policy`, violating AC-CP-2 at the resolver OUTPUT boundary (route_resolver.py:376/486). Same probe/root-cause as RP3-D2-001.

### gemini (alignment) — Approve
All 7 invariants Aligned: separation of three mechanisms (§6.5); SC-2 derivation/widening protection; SC-9 registry identity lookup; one-directional interface; certifying-fallback three ordered elements; risk copy-step & Q10 ceiling (AC-CP-1..4, exactly five keys, rejects extra keys at route_resolver.py:354-396); frozen contracts unmodified. No deviations identified. 3-of-5 semantic clamp gap verified by the clamp-scope fixture.

### glm (peer) — Approve
Both acceptance surfaces green; frozen artifacts byte-unchanged. Findings 1-3 & 6-7 Info (separation, SC-2/SC-9, S2 §4.4 elements, verifier genuinely exercises negatives). Minor/non-blocking:
- `chain_event` returns only spine fields; event-specific metadata is caller-added (documented spine helper).
- `certifying_fallback_release_ok` matches `model_assignments` only as a dict with a `family` key; real board-manifest integration deferred per spec table.
- `attempt_failed_event` documents (but does not inline-enforce) that `reason` never carries a tier — acceptable since Gate-3 two-ledger wall is the real enforcement.
- Notably GLM asserts element-3 (re-derive trust) is INTENTIONALLY not re-checked in `certifying_fallback_release_ok` because trust derivation is receipt-side; re-deriving it log-side would cross the two-ledger wall.

## Contradictions
- **Contradiction:** Is the certifying-fallback trust-boundary handling for identity-only route objects a defect (must fail closed / derive tiers) or correct-by-design (trust is receipt-side, log-side must NOT re-derive)?
  - **codex (adversarial) says:** Blocker RP3-D2-004 — the halt must derive missing tiers or fail closed; leaving both tier fields `None` silently skips the halt on a real trust-boundary crossing (evidence: direct probe showing `no halt` with derived tiers crossing).
  - **glm (peer) says:** Correct-by-design — element-3 trust re-derivation is receipt-side (`route_trust`); the log-side `release_ok` must not re-derive or it crosses the two-ledger wall; the trust-carryover fixture pins derivation at `route_trust`.
  - **Resolution:** NOT resolvable from the artifacts alone at the runner level — the two families are reasoning about different call sites. codex targets `require_certifying_fallback_halt` / `crosses_certifying_boundary` (the HALT gate, which compares supplied tier fields and can no-op when they are absent); glm defends `certifying_fallback_release_ok` (the release gate, which correctly delegates derivation). These are not the same function, so both can be locally correct, yet codex's concrete probe shows a real no-halt on a crossing boundary at the HALT gate. This is a genuine blocker for the orchestrator's D.4 decision — whether the HALT gate must derive/fail-closed on absent tiers is a spec-interpretation call, not a fact the runner can adjudicate. Preserved as D2-BLK-02.

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): the certifying-fallback identity-only / tier-absence seam is raised by codex (as a blocker) and touched by glm (as correct-by-design) — high-visibility, contested.
- Issues raised by 1 family with reproduction (evidence-preserved): codex nested-`evidence_trust_tier`-in-`mint_route_resolution` bypass (RP3-D2-001/005) — concrete probe, names the fixture gap (top-level only).
- Issues raised by 1 family without reproduction (advisory): glm's 3 minor slice-scoped delegation notes.

## Preserved blockers

- **ID:** D2-BLK-01
- **Raised by:** codex / adversarial
- **Description:** `mint_route_resolution` accepts a caller-supplied `execution_policy` dict that carries a sixth key `evidence_trust_tier` (nested inside `execution_policy`), mints the route-resolution, and computes `route_resolution_sha256` — bypassing the five-key execution-risk wall at the resolver OUTPUT boundary. The shipped negative fixture only rejects a TOP-LEVEL smuggled tier, not a nested one. Violates SC-2 (no trust widening) and AC-CP-2 (exactly five execution-risk keys, no tier key).
- **Location:** `scripts/_lib/route_resolver.py:486` (`mint_route_resolution`); fixture gap at `examples/route-resolver-fixture.py:276`
- **Evidence:** direct-run — `bash scripts/verify-route-resolver.sh` passes; a direct `mint_route_resolution(..., execution_policy={<five keys>, "evidence_trust_tier":"first-party-native"})` probe is accepted and minted.
- **Reproduction:** Call `rr.mint_route_resolution(...)` with an `execution_policy` containing the five valid keys plus `"evidence_trust_tier":"first-party-native"`; observe the resolution is accepted, the key survives, and `route_resolution_sha256` is minted.
- **Required action:** (For orchestrator D.4 decision — NOT actioned by the runner.) Make `mint_route_resolution` validate/construct `execution_policy` through the five-key wall before hashing (reject any non-execution-risk key, including nested tier keys); add a nested-tier negative regression fixture.

- **ID:** D2-BLK-02
- **Raised by:** codex / adversarial
- **Description:** Certifying-fallback trust-boundary halt can be bypassed when `require_certifying_fallback_halt` receives identity-only route objects: derived trust changes across the fallback (`first-party-native` → `self-asserted-router`) but both explicit `evidence_trust_tier` fields are absent, so `crosses_certifying_boundary` (comparing supplied tier fields) does not detect the crossing and no halt occurs. Violates S2 §4.4's family/provider/tier boundary halt. (Same root cause as B.1 blocker B1-BLK-01; GLM's peer verdict contests whether this is a defect — see Contradictions.)
- **Location:** `scripts/_lib/route_resolver.py:513` (`crosses_certifying_boundary`) / `:526` (`require_certifying_fallback_halt`)
- **Evidence:** direct-run — existing negatives (`wrong-dispatch-id`, `plan-not-reissued`, `chain-fallback-missing-dispatch-id`) pass, but this trust-only boundary is uncovered; probe shows `derived_failed_tier=first-party-native`, `derived_replacement_tier=self-asserted-router`, then `OBSERVED: no halt`.
- **Reproduction:** Build a native-Claude identity and a same-family/same-provider router-mediated Claude identity WITHOUT explicit `evidence_trust_tier` on either route object; call `rr.require_certifying_fallback_halt(..., is_certifying=True)`; observe no halt despite the derived trust crossing.
- **Required action:** (For orchestrator D.4 decision — NOT actioned by the runner. Spec-interpretation call given the codex/glm contradiction.) Either derive the boundary tiers from typed identity via `route_trust` inside the HALT gate, or fail closed when a certifying-boundary check lacks derived tiers; add a `trust-only-native-to-router` negative fixture.
