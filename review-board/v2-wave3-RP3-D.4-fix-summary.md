---
id: v2-wave3-rp3-D.4-fix-summary
deliverable_id: v2-wave3-rp3
role: fix-author
family: claude
phase: D.4
canonical_verdict_consumed: review-board/v2-wave3-RP3-D.5-verdict.md
status: completed
---

# Fix Summary — v2-wave3-rp3 / D.4

Two high-severity blockers were preserved by Board-C strict-P3 (codex adversarial
at D.2, re-confirmed by codex verifier direct-run at D.5; canonical verdicts
`review-board/v2-wave3-RP3-D.2-verdict.md` and `-D.5-verdict.md`). Both were
reproduced on HEAD before fixing and both are now closed to the frozen specs.
gemini/glm "Approve" verdicts were accurate ONLY w.r.t. the shipped acceptance
surface (no regression, frozen contracts byte-unchanged); they did not exercise
the codex probes. codex's direct-run is the higher-evidence signal and is
adjudicated correct.

## Canonical 5-section structure (v1.4+ S4 freeze)

## Per-blocker fix table
| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| D5-BLK-01 (= D2-BLK-01) | Enforce the execution-risk five-key wall **recursively at the resolver OUTPUT boundary**. New `_assert_no_forbidden_state(obj, where)` reuses the FROZEN `verify-route-profile.walk(...)` recursion + `FORBIDDEN_KEYS` set (no second, drifting wall) to reject any forbidden receipt/run-state/tier key (`evidence_trust_tier`, `route_resolution`, `run_event_log`, `capability_score`, `receipt(s)`, …) at ANY depth. Wired into `build_execution_policy` (after the top-level five-key check) and into `mint_route_resolution` (before hashing). The frozen hasher's `additionalProperties:false` mirror only guards the TOP level of the route_resolution and does NOT recurse into `execution_policy`, so a NESTED tier previously slipped through. | `examples/route-resolver-fixture.py` cases (d) `mint_route_resolution REJECTS a NESTED evidence_trust_tier` + (e) `build_execution_policy REJECTS a deeply-nested forbidden route_resolution key` | `scripts/_lib/route_resolver.py:337` (`_assert_no_forbidden_state`), `:437` (build_execution_policy call), `:538` (mint_route_resolution call); fixtures `examples/route-resolver-fixture.py:371`, `:386` | direct-run (repro before/after) |
| D5-BLK-02 (= D2-BLK-02 / B1-BLK-01) | The certifying-fallback HALT gate now decides the `trust` boundary axis on the **DERIVED trust tier of each route's LINEAGE** via `route_trust.derive_route_trust_tier(...)`, NOT only on the explicit `evidence_trust_tier` fields. New pure helper `_derived_boundary_tier(route)` derives from `family / execution_cli / serving_provider / wire_protocol / router_substrate`; `crosses_certifying_boundary` compares the two derived tiers. An identity-only crossing (both explicit tiers absent, lineage changes) now registers as a `trust` crossing and `require_certifying_fallback_halt(..., is_certifying=True)` HALTS. Per the orchestrator adjudication (below), this does NOT breach the two-ledger wall: the derived tier is used ONLY to decide the halt/operator_decision flow and is NEVER written into run-state/route_resolution as evidence and NEVER raised as a receipt tier. | `examples/route-resolver-fixture.py` case (10) `certifying-fallback-derived-trust-crossing HALTS (identity-only, tiers absent)` + premise/axis/advisory cross-checks | `scripts/_lib/route_resolver.py:560` (`_derived_boundary_tier`), `:613` (derived-trust comparison in `crosses_certifying_boundary`); fixture `examples/route-resolver-fixture.py:288` | direct-run (repro before/after) |

## Test-anchor additions (v1.4+ S4)

| Test file:line | Test name | Closes blocker | Satisfies spec § 18 anchor | Evidence |
|----------------|-----------|----------------|----------------------------|----------|
| `examples/route-resolver-fixture.py:371` | `§11.9 walk: mint_route_resolution REJECTS a NESTED evidence_trust_tier (D5-BLK-01, recursive five-key wall at the OUTPUT boundary)` | D5-BLK-01 | S3 §11.9 / §4.5 AC-CP-2 (exactly five execution-risk keys, no tier key at any depth) | direct-run |
| `examples/route-resolver-fixture.py:386` | `§11.9 walk: build_execution_policy REJECTS a deeply-nested forbidden route_resolution key (D5-BLK-01, wall is depth-agnostic)` | D5-BLK-01 | S3 §11.9 / §4.5 AC-CP-2 | direct-run |
| `examples/route-resolver-fixture.py:266` | `certifying-fallback-derived-trust-crossing premise (same family/provider, explicit tiers absent, DERIVED lineage tiers cross)` | D5-BLK-02 | S2 §4.4 (tier is a boundary axis) | direct-run |
| `examples/route-resolver-fixture.py:283` | `certifying-fallback-derived-trust-crossing detects the trust axis only` | D5-BLK-02 | S2 §4.4 | direct-run |
| `examples/route-resolver-fixture.py:288` | `certifying-fallback-derived-trust-crossing HALTS (identity-only, tiers absent) — D5-BLK-02` | D5-BLK-02 | S2 §4.4 (HALT-first on a family/provider/**tier** boundary crossing) | direct-run |
| `examples/route-resolver-fixture.py:294` | `advisory dispatch does NOT halt on the same derived-trust crossing` | D5-BLK-02 | S2 §4.4 (certifying-only gating; advisory fallback is visible-in-log only) | direct-run |

## Should-fix disposition
| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| Scope-lock allowlist completeness (codex D.5) | deferred | The board manifest `allowed_path_patterns` enumerate `review-board/v2-wave3-RP3*` and `review-board/.prompts/v2-wave3-RP3*` but NOT `.raw` / `.route-attestation`, and do not list `manifest/v2-wave3-RP3.yaml` / `scripts/verify-all.sh`. This is an allowlist-enumeration gap / board-evidence measurement artifact, not a slice-source scope violation. Per the orchestrator directive this D.4 pass does NOT touch the manifest (it is out of scope-lock and frozen for me); the orchestrator will patch the manifest allowlist at integration. Recorded as deferred, not silently skipped. |

## Spec deviations declared
None. Both fixes implement the frozen specs exactly.

**Orchestrator adjudication note (D5-BLK-02).** The D.2 verdict preserved a
codex/glm contradiction: codex (adversarial) calls the identity-only no-halt a
blocker; glm (peer) calls element-3 trust re-derivation "correct-by-design"
(receipt-side, log-side must not re-derive). The orchestrator adjudicated for
this D.4 pass: the certifying-fallback HALT gate MUST fire on a
derived-trust-tier crossing. Rationale — S2 §4.4 lists **tier** as a boundary
axis, and `derive_route_trust_tier` is a PURE LINEAGE function
(`family / execution_cli / serving_provider / wire_protocol / router_substrate`)
the resolver already calls for element-3 annotation; calling it to decide a HALT
does not make route data into receipt evidence and does not write or raise any
`evidence_trust_tier` as evidence. glm's objection is scoped to
`certifying_fallback_release_ok` (the RELEASE gate, which correctly delegates
derivation receipt-side and is UNCHANGED here); the fix touches only
`crosses_certifying_boundary` / the HALT gate. The two-ledger wall constraint is
preserved: the resolver still never writes a derived tier into
run-state/route_resolution as evidence and never raises a receipt tier — it uses
the derived tier ONLY to decide whether the halt/operator_decision flow is
required. This is a spec INTERPRETATION under orchestrator authority, not a spec
deviation.

## Scope-lock proof
- **Forbidden paths unchanged:** `git status --porcelain` shows exactly two
  modified files — `scripts/_lib/route_resolver.py` and
  `examples/route-resolver-fixture.py` — both in the declared allowlist. No
  `docs/logs/` touch (forbidden_paths). No frozen file touched: `git diff --
  scripts/_lib/route_trust.py manifest/route-profile.schema.yaml
  manifest/run-state.schema.yaml scripts/verify-route-profile.py
  scripts/_lib/run_state_store.py | wc -l` == 0. `scripts/verify-route-resolver.sh`
  needed no edit (the fixture corpus is the acceptance surface it drives).
- **Cardinality assertions (manifest `cardinality_assertions`):**
  - `route_trust.py byte-unchanged` — `git diff origin/main..HEAD -- scripts/_lib/route_trust.py | wc -l` == 0 → **PASS**
  - `route-profile.schema.yaml byte-unchanged` — 0 → **PASS**
  - `run-state.schema.yaml byte-unchanged` — 0 → **PASS**
  - `one-directionality: no write/INSERT into route_resolutions` — `grep -cEi 'INSERT INTO route_resolutions|UPDATE route_resolutions|write_route_resolution|put_route_resolution' scripts/_lib/route_resolver.py` == 0 → **PASS**. `_derived_boundary_tier` only CALLS the pure `route_trust` lineage function and returns a string; it creates no lifecycle→route_resolutions write path.
- **Forbidden symbols:** manifest `forbidden_symbols: []` — none declared; N/A.

## Regression count (v1.4+ S4)

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 2 |
| Preserved blockers REMAINING (re-deferred or not addressed) | 0 |
| New tests added | 8 assertions (2 fixture groups: D5-BLK-01 cases d,e; D5-BLK-02 case 10 with premise/axis/halt/advisory sub-checks) |
| Lines changed (git diff --shortstat) | +193 / -3 |
| Commits in this D.4 round | 1 |
| New blockers INTRODUCED by this D.4 round | 0 (all 30 pre-existing fixture cases remain green) |

## Smoke checks after fix
| Check | Result | Evidence |
|-------|--------|----------|
| `bash scripts/verify-route-resolver.sh` | PASS (rc=0) | `verify-route-resolver: OK` |
| `python3 examples/route-resolver-fixture.py` | PASS (rc=0) | `route-resolver-fixture: OK (all cases fail-closed / pinned)` — 30 pre-existing + 8 new assertions all green |
| `git diff --check` | PASS | clean (no whitespace errors) |
| `bash scripts/verify-frontmatter.sh` | PASS (rc=0) | `verify-frontmatter: OK` |
| `bash scripts/verify-portability.sh` | PASS (rc=0) | `verify-portability: OK` |
| frozen-diff guard | PASS | `git diff origin/main..HEAD -- route_trust.py route-profile.schema.yaml run-state.schema.yaml | wc -l` == 0 |

## Smoke-check re-baseline (v1.3+)
Check ONE:

- [x] No fix in this summary changes the shape of an artifact that a manifest
  `smoke_checks[*].checks[*].command` regex consumes. `smoke_checks` as authored
  at Phase 0 remain correct. Both fixes are internal to `route_resolver.py`
  validation logic + fixture additions; the `route_resolution` record shape,
  `execution_policy` five-key vocabulary, and event shapes are unchanged (a
  well-formed five-key policy still builds/mints identically — only malformed
  nested-forbidden-key and identity-only-crossing inputs now fail closed).

## Commits
| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| (pending) | D5-BLK-01, D5-BLK-02 | `V2-RP-3 fix: recursive execution-risk wall (D5-BLK-01) + derived-trust-tier certifying halt (D5-BLK-02)` |

## Before/after reproduction evidence

**D5-BLK-01 (nested `evidence_trust_tier`) — §11.9 / §4.5 AC-CP-2**
- BEFORE: `mint_route_resolution(..., execution_policy={<five keys>, "sandbox_policy": {"mode": ..., "evidence_trust_tier": "first-party-native"}})` → ACCEPTED + minted (`sha256:febac944…`). `build_execution_policy` with a nested `route_resolution` key → ACCEPTED.
- AFTER: both → `SpecDefect: $.execution_policy.sandbox_policy.evidence_trust_tier: execution_policy carries forbidden receipt/run-state/tier key 'evidence_trust_tier' at nested depth …` (and `…route_resolution…` respectively).

**D5-BLK-02 (identity-only derived-trust crossing) — S2 §4.4**
- Premise (unchanged both ways): native Claude lineage → `first-party-native`; router-mediated Claude lineage → `self-asserted-router`; same family, same provider, both explicit `evidence_trust_tier` absent.
- BEFORE: `crosses_certifying_boundary(...)` == `[]`; `require_certifying_fallback_halt(..., is_certifying=True)` → returned (no halt).
- AFTER: `crosses_certifying_boundary(...)` == `['trust']`; `require_certifying_fallback_halt(..., is_certifying=True)` → `ResolverHalt(crossed=('trust',))`. Advisory (`is_certifying=False`) still does not halt.
