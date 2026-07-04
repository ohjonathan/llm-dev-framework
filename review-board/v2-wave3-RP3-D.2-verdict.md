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
| codex | adversarial | **Approve (round 3)** | 3 blockers: (a) `mint_route_resolution` accepts a caller-supplied `execution_policy` carrying a 6th `evidence_trust_tier` key — fixture only rejects a TOP-LEVEL tier, not a NESTED one (SC-2 / AC-CP-2 breach at the output boundary); (b) same nested-tier gap re-stated as the copy-step wall miss; (c) certifying trust-boundary halt bypassed for identity-only route objects (both explicit tier fields absent ⇒ no halt). |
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

None. All D.2/D.5 blockers are RESOLVED and codex round-3 D.2 adversarial + all three D.5 verifiers (codex/gemini/glm) Approve. See "Resolved blockers" below.

## Resolved blockers

- **ID:** D5-BLK-01 — RESOLVED at D.4 `a45096c5`. Recursive execution-risk wall: `mint_route_resolution`/`build_execution_policy` reject `evidence_trust_tier` (+ receipt/run-state forbidden keys) at ANY depth (S3 §11.9/AC-CP-2), reusing the frozen `verify-route-profile.walk`. codex round-3: nested-tier smuggling "fails closed".
- **ID:** D5-BLK-02 — RESOLVED at D.4 `a45096c5`. Certifying-fallback halt now fires on a **derived**-trust-tier crossing via `route_trust.derive_route_trust_tier` (orchestrator adjudication; two-ledger wall preserved — derived tier used only for the halt decision, never written as evidence).
- **ID:** CF — RESOLVED at D.4 `0b85cdea`. Certifying-fallback release retains certification ONLY on an explicit approval token (default-deny allowlist); a denial/`halt`/`reject` no longer retains it (S2 §4.4/§11.1).
- **ID:** CP — RESOLVED at D.4 `0b85cdea`. `mint_route_resolution` enforces the EXACT five-key `execution_policy` shape (all five present, no extras) before hashing (S3 §4.5 AC-CP-2).
- **should-fix (scope-lock allowlist)** — RESOLVED at `c4026554`: manifest scope now enumerates `scripts/verify-all.sh`, `manifest/v2-wave3-RP3.yaml`, `review-board/.raw/*`, `review-board/.route-attestation/*`; codex D.5 re-verified scope-lock diff = OK.

## Decision summary
D.2 code review is **Approve** (codex round-3, after two D.4 fix rounds; gemini + glm Approve). All wall blockers (recursive execution-risk wall, derived-trust certifying halt, approval-only certifying-fallback release, exact-five-key mint shape) are closed and fixtured; frozen contracts byte-unchanged; resolver→route_resolutions one-directionality intact.
