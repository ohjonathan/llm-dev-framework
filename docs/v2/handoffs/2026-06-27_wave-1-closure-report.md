---
id: v2-wave1-closure-report
type: log
status: active
date: 2026-06-27
depends_on:
  - v2-implementation-tracker
  - wave-1-build
---

# v2 Wave 1 — §9 Closure Report (Check-in #2 / merge gate)

Per-wave Orchestrator closure for v2 Wave 1 (build against the Wave-0-frozen
contracts). Integration branch: `v2/wave-1-integration` (PR #118). Author family
`anthropic` excluded from every reviewer slot; boards = codex (openai/adversarial)
+ gemini-via-AGY (google/alignment) + attested-glm (neuralwatt-via-opencode/peer).

## §9 fields

| Field | Status |
|---|---|
| **slices** | 8 built + integrated: C1, C2, RP-2(T7′), RP-4(T8), I91 (strict-P3); RP-1b, I90, I66 (light track). |
| **boards** | 5 strict-P3 slices ran **B.1 (design) + D.2 (code) + D.5 (verify)**, three families each, author-excluded. All Approve; ~18 genuine bugs found + fixed across the D.4 rounds. |
| **d6_gates** | **All 8 clear D.6.** 5 strict-P3: `verify-d6-gate.sh --strict-p3 --manifest` OK + delegated `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`. 3 light-track: `verify-d6-gate.sh` (non-strict) OK. |
| **glm_attesting** | YES for all 5 strict-P3 boards — glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` + `.raw/*` sidecars; route-trust validates them strict-P3-eligible. **NOTE (updated 2026-06-27):** the Wave-1-close `server-5xx` reading was a local OpenCode-DB misdiagnosis, not a NeuralWatt outage; the endpoint is healthy and the live-probe PASSes (re-confirmed during the W0-L1/L2 re-adjudication). |
| **negative_fixtures** | All present + fail-closed (verified in verify-all): C1 run-state gates g1a–g3c (immutability/CAS/blob-wall/secret), C2 Falsifier-B + drift/scope-shrink, RP-2 SC-2/SC-9, RP-4 secret-hygiene variants, I91 comment-aware dangerous-direction (26 cases). |
| **verify_all** | **Green on the deterministic subset** (single FAIL = the operator-local `model-routing-neuralwatt-opencode-live-probe.py`, an external live network probe returning a transient upstream `server-5xx`; pre-existing test, on `origin/main`; SKIPs in credential-free CI). Credential-free `verify-all.sh` run captured as the definitive green. **(Updated 2026-06-27:** that live-probe FAIL was the same OpenCode-local-DB misdiagnosis noted in `glm_attesting` / `w0_freeze_gates`, NOT a NeuralWatt outage; with the local OpenCode DB rebuilt the live-probe now **PASSes** — re-confirmed during the W0-L1/L2 re-adjudication. The board sidecars come from `dispatch-family-review.sh`, a different probe; the credential-free run remains the CI-definitive green.) |
| **grandfathering** | SC-7 intact — pre-L4 grandfathered receipts validate unchanged; no historical receipt restamped/re-tiered (verify-schema + no-restamp tamper fixture PASS). |
| **i92_sequenced** | YES — I92 merged at the Phase-U quiescent point (after U3+U2, zero in-flight dispatches); post-merge smoke dispatch passed; all main boards ran on the post-I92 wrapper. |
| **w0_freeze_gates** | **Complete (2026-06-27).** (a) Board A verified the three W0-freeze runtime integrity gates ENFORCED at runtime (not declared) via C1 — verify-run-state g1–g3 PASS. (b) The **W0-L1/L2 strict-P3 re-adjudication is DONE** — new ≥3-family boards `v2-wave0-l1-readj` (W0-L1 + W0-L4) and `v2-wave0-l2-readj` (W0-L2) ran codex (openai) + gemini-via-AGY (google) + attested-GLM (`glm`/neuralwatt, `neuralwatt-opencode-glm-5-2-v1`) across B.1+D.2+D.5, author=anthropic excluded. All 18 verdicts Approve; no preserved blocker (no contract re-open); glm receipts carry `attested-third-party` + committed live-probe sidecars; frozen contracts byte-unchanged. Both boards reach `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete` and `verify-d6-gate --strict-p3` exit 0. The earlier `server-5xx` was a local OpenCode-DB misdiagnosis (live-probe now PASS). W0-L1/L4/L2 carry forward to Wave 2. |
| **blocked** | Nothing blocked. (The earlier provider-availability condition — attested-glm `server-5xx` — was a local OpenCode-DB misdiagnosis and is resolved; the W0-L1/L2 re-adjudication ran and certified 2026-06-27.) |
| **ready_for_wave_2** | **Prerequisite (2) cleared (2026-06-27).** The W0-L1/L2 strict-P3 re-adjudication now certifies (`strict_p3_review_complete` on both boards). Wave-2 remains gated only on (1) C1-impl merge (awaiting user authorization) and on this re-adjudication being authorized to merge/carry forward. |
| **merge_decision** | **Surfaced for user authorization — never auto-merged.** PR #118 carries the 8 slices + all strict-P3 closure evidence. |

## What changed this closure pass (beyond the original D.2 boards)

1. **B.1 design-review boards** added for all 5 strict-P3 slices. The Wave-1 runbook designed boards as D.2+D.5 only, but `verify-lifecycle --mode strict-p3` (v1.7.1+) hard-requires **B.1+D.2+D.5** — a runbook/verifier `spec-defect`. Resolved by running genuine B.1 design-vs-frozen-contract boards (operator-approved), not by relabeling.
2. **D.5 receipts regenerated** — the earlier D.5 set was malformed (codex wrote `family: openai`; gemini emitted narration with no frontmatter; hash drift from retries). Regenerated clean with strict prompts.
3. **deliverable_id reconciliation** — inventory/intent/manifest/frontmatter aligned to lowercase so the dispatch wrapper, lifecycle verifier, and artifacts agree.
4. **Attestation sidecars committed** — `.route-attestation/*.live-probe.yaml` + `.raw/*.raw.txt`/`*.stderr*.txt` (the strict-P3 execution attestation) are dot-dir files; committed per slice so the integrated tree validates.
5. **C2 D.2-glm orphan fixed** — a 3-round re-dispatch had orphaned the canonical artifact (sha mismatch); regenerated with a lean prompt (glm flakes producing artifacts on multi-fixture-run prompts).

## Documented residuals (should-fix, none merge-blocking)

- **C1** — in-process raw `sqlite3.connect(file)` bypasses the engine-layer content-hash/secret scan (Python+SQLite limit; everything via the supported API + DB triggers is enforced).
- **RP-4** — `#api_key:` no-space comment key + a zero-width variant ("acceptable for Wave 1").
- **I91** — multi-line shell strings / JS template literals (deep tokenization edge; common cases hold).
- **cli-probe.sh** — GNU-timeout fallback is process-group-blind on perl-absent hosts (perl path is primary + hardened; Wave-2 should-fix).

## Decisions requested at this gate

1. **PR #118 merge** authorization (the 8 Wave-1 slices). Never auto-merged.
2. **Push** authorization to update the PR branch with this closure evidence (35+ commits ahead of origin, local only).
3. **W0-L1/L2 re-adjudication** — **DONE 2026-06-27**: boards `v2-wave0-l1-readj` + `v2-wave0-l2-readj` certified strict-P3 (3-family codex/gemini/attested-GLM; `strict_p3_review_complete` + `verify-d6-gate --strict-p3` exit 0; PR #120). The earlier `server-5xx` was a local OpenCode-DB misdiagnosis, not a provider outage. Clears the Wave-2 prerequisite; awaiting merge authorization to carry the certification forward.
