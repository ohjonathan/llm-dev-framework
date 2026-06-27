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
| **glm_attesting** | YES for all 5 strict-P3 boards — glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` + `.raw/*` sidecars; route-trust validates them strict-P3-eligible. **NOTE:** the neuralwatt-glm *serving endpoint* is presently returning `server-5xx` (see verify_all). |
| **negative_fixtures** | All present + fail-closed (verified in verify-all): C1 run-state gates g1a–g3c (immutability/CAS/blob-wall/secret), C2 Falsifier-B + drift/scope-shrink, RP-2 SC-2/SC-9, RP-4 secret-hygiene variants, I91 comment-aware dangerous-direction (26 cases). |
| **verify_all** | **Green on the deterministic subset** (single FAIL = the operator-local `model-routing-neuralwatt-opencode-live-probe.py`, an external live network probe returning a transient upstream `server-5xx`; pre-existing test, on `origin/main`; SKIPs in credential-free CI). Credential-free `verify-all.sh` run captured as the definitive green. |
| **grandfathering** | SC-7 intact — pre-L4 grandfathered receipts validate unchanged; no historical receipt restamped/re-tiered (verify-schema + no-restamp tamper fixture PASS). |
| **i92_sequenced** | YES — I92 merged at the Phase-U quiescent point (after U3+U2, zero in-flight dispatches); post-merge smoke dispatch passed; all main boards ran on the post-I92 wrapper. |
| **w0_freeze_gates** | **Partial.** (a) Board A verified the three W0-freeze runtime integrity gates ENFORCED at runtime (not declared) via C1 — verify-run-state g1–g3 PASS. (b) The **W0-L1/L2 strict-P3 re-adjudication is NOT yet run** — the W0-L1/L2/L3 boards remain **codex-only** (their original Wave-0 posture, providers were down). It is **deferred**: the attested-glm endpoint is currently `server-5xx`, so a real ≥3-family board cannot be run reliably right now. |
| **blocked** | Nothing code-blocked. One **provider-availability** condition: attested-glm serving endpoint returning 5xx (blocks the W0-L1/L2 re-adjudication until it recovers). |
| **ready_for_wave_2** | **Conditional.** Wave-2 starts only after (1) C1-impl merges (awaiting user authorization) and (2) the W0-L1/L2 strict-P3 re-adjudication clears `strict_p3_certified: true` (deferred on glm-endpoint health). |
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
3. **W0-L1/L2 re-adjudication** timing: run now once the glm endpoint recovers, or track as a Wave-2 prerequisite.
