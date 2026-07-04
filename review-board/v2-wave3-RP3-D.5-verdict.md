---
phase: D.5
deliverable_id: v2-wave3-rp3
consolidated_by: claude
consolidator_role: board-c-runner
status: completed
---

# D.5 Consolidated Verdict — v2-wave3-rp3 Route-Resolution FSM (verify)

Board: 3 families (author family `anthropic` excluded). Phase D.5 = verification of the RP-3
route-resolution FSM: run the acceptance verifier + fixture corpus, confirm the frozen-contract
cardinality assertions, and confirm whether the preserved D.2 blockers remain / regressions
exist.

## Family verdict table

| Family | Role | Verdict | Key finding (1-line) |
|---|---|---|---|
| codex | verifier | **Request changes** | Verifier + fixtures green and frozen-contract cardinality assertions hold, BUT direct-run confirms both preserved D.2 blockers STILL reproduce on HEAD (nested-tier mint still accepted; identity-only trust-boundary still no-halt); also flags 22 paths in `origin/main..HEAD` outside the manifest allowlist. |
| gemini | verifier | Approve | Static-inspection: verifier/fixtures green, frozen contracts byte-unchanged, one-directional interface intact, "no regression." (Did NOT run the blocker probes — lower-evidence static approval.) |
| glm | verifier | Approve | Direct-run: `verify-route-resolver.sh` GREEN, fixture corpus green (S2 §6 / S3 §11.9 / RP-3 wall / Falsifier-B / AC-CP), frozen diffs 0 lines, resolver write-path grep = 0. States "no D.2 blockers preserved" — scoped to the SHIPPED fixture surface, which does not cover the codex probes. |

## Enumerated findings by family

### codex (verifier) — Request changes
- `bash scripts/verify-route-resolver.sh` → PASS (`verify-route-resolver: OK`).
- `python3 examples/route-resolver-fixture.py` → PASS (`route-resolver-fixture: OK`).
- Frozen diffs (`route_trust.py`, `route-profile.schema.yaml`, `run-state.schema.yaml`) → PASS (0 lines each).
- Resolver write-path grep → PASS (0).
- **D2-BLK-01 nested-tier probe → FAIL** — pre `2eb63747`: accepted; HEAD: still accepted.
- **D2-BLK-02 identity-only trust-boundary probe → FAIL** — pre `2eb63747`: no halt; HEAD: still no halt.
- **scope-lock diff → FAIL** — 22 paths outside the declared allowlist in `origin/main..HEAD`, including `manifest/v2-wave3-RP3.yaml`, `scripts/verify-all.sh`, `review-board/.raw/v2-wave3-RP3*`, `review-board/.route-attestation/v2-wave3-RP3*`.

### gemini (verifier) — Approve
Static-inspection: verifier green, fixture corpus green, `route_trust.py` + schemas byte-unchanged (SC-2), resolver→lifecycle one-directional, no regression / scope-lock intact. Claims "the findings were addressed" — NOT corroborated by direct-run (see Contradictions). (Artifact carries a stray trailing `--print-timeout` token — cosmetic.)

### glm (verifier) — Approve
Direct-run: verifier GREEN (all cases), fixture corpus green across S2 §6 / S3 §11.9 / RP-3 wall / Falsifier-B / AC-CP, all three frozen diffs 0 lines, resolver→`route_resolutions` write path = 0 (one-directional). "No D.2 blockers preserved; no regression across the frozen-contract surface" — this is true of the SHIPPED test surface but does not exercise the codex D2-BLK-01/02 probes.

## Contradictions
- **Contradiction:** Are the preserved D.2 blockers fixed on HEAD?
  - **gemini (verifier) says:** "The findings were addressed, no regression" (static-inspection — did not run the probes).
  - **glm (verifier) says:** "No D.2 blockers preserved" (direct-run of the SHIPPED fixtures — which do not encode the two probes).
  - **codex (verifier) says:** Both blockers STILL reproduce on HEAD (direct-run of the actual probes).
  - **Resolution:** codex is correct. Direct execution of the specific probes is higher evidence than a static "addressed" claim (gemini) or a green run of a fixture corpus that does not contain those probes (glm). No slice code changed between D.2 and D.5 (the runner does not modify slice code), so the blockers necessarily persist. gemini/glm "Approve" is accurate ONLY with respect to the existing acceptance surface (no regression, frozen contracts intact); it is NOT evidence that D2-BLK-01/02 are resolved.

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): the verifier + fixture corpus is green and frozen contracts are byte-unchanged (all 3 families agree — no regression on the existing surface).
- Issues raised by 1 family with reproduction (evidence-preserved): codex confirms D2-BLK-01 and D2-BLK-02 still reproduce on HEAD (direct-run probes with before/after commit evidence); codex scope-lock diff (22 out-of-allowlist paths).
- Issues raised by 1 family without reproduction (advisory): none beyond the above.

## Should-fix findings
- **Scope-lock allowlist completeness (codex).** The 22 "out-of-scope" paths are: (a) board evidence sidecars the runner legitimately produces (`review-board/.raw/v2-wave3-RP3*`, `review-board/.route-attestation/v2-wave3-RP3*`, receipts) — the manifest `allowed_path_patterns` enumerate `review-board/v2-wave3-RP3*` and `review-board/.prompts/v2-wave3-RP3*` but NOT `.raw`/`.route-attestation`; and (b) slice wiring the author committed (`manifest/v2-wave3-RP3.yaml`, `scripts/verify-all.sh`). This is an allowlist-enumeration gap / measurement artifact, not a slice-source scope violation — flagged for the orchestrator to either widen the manifest allowlist to cover board-evidence dirs or accept as expected board output. NOT actioned by the runner.

## Preserved blockers

- **ID:** D5-BLK-01 (= D2-BLK-01, re-confirmed by direct-run at D.5)
- **Raised by:** codex / verifier (re-confirming codex/adversarial D.2)
- **Description:** `mint_route_resolution` still accepts a caller-supplied `execution_policy` carrying a nested `evidence_trust_tier` key on HEAD — the five-key execution-risk wall is not enforced at the resolver output boundary (SC-2 / AC-CP-2). Unchanged since pre-`2eb63747`.
- **Location:** `scripts/_lib/route_resolver.py:486` (`mint_route_resolution`); fixture gap `examples/route-resolver-fixture.py:276`
- **Evidence:** direct-run — nested-tier mint probe accepted on HEAD (codex D.5 check row "D2-BLK-01 nested tier probe → FAIL").
- **Reproduction:** `rr.mint_route_resolution(..., execution_policy={<five keys>, "evidence_trust_tier":"first-party-native"})` → accepted + minted on HEAD.
- **Required action:** (For orchestrator D.4 decision — NOT actioned by the runner.) Enforce the five-key wall inside `mint_route_resolution` before hashing; add a nested-tier negative regression fixture.

- **ID:** D5-BLK-02 (= D2-BLK-02 / B1-BLK-01, re-confirmed by direct-run at D.5)
- **Raised by:** codex / verifier (re-confirming codex/adversarial B.1 + D.2)
- **Description:** Certifying-fallback trust-boundary halt still does NOT fire for identity-only route objects on HEAD — derived trust crosses (`first-party-native` → `self-asserted-router`) but both explicit `evidence_trust_tier` fields are absent, so `require_certifying_fallback_halt(..., is_certifying=True)` does not halt (S2 §4.4). GLM's D.2 peer verdict contests whether this is a defect (two-ledger delegation) — spec-interpretation call for D.4.
- **Location:** `scripts/_lib/route_resolver.py:513` (`crosses_certifying_boundary`) / `:526` (`require_certifying_fallback_halt`)
- **Evidence:** direct-run — identity-only trust-boundary probe shows no halt on HEAD (codex D.5 check row "D2-BLK-02 … → FAIL").
- **Reproduction:** native-Claude → same-family/same-provider router-mediated Claude identity WITHOUT explicit `evidence_trust_tier`; `rr.require_certifying_fallback_halt(..., is_certifying=True)` → no halt on HEAD.
- **Required action:** (For orchestrator D.4 decision — NOT actioned by the runner; spec-interpretation call given the codex/glm contradiction.) Derive boundary tiers from typed identity in the HALT gate, or fail closed when a certifying-boundary check lacks derived tiers; add a `trust-only-native-to-router` negative fixture.
