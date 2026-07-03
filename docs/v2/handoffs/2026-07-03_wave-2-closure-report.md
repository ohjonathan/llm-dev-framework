---
id: v2-wave2-closure-report
type: log
status: active
date: 2026-07-03
depends_on:
  - v2-implementation-tracker
  - v2-wave-2-kickoff-handoff
  - v2-wave-2-retrospective
---

# v2 Wave 2 — §9 Closure Report (merged)

Per-wave Orchestrator closure for v2 Wave 2 (capability cache write-path + cache/run-state
secret hygiene). Slices merged individually to `main` 2026-07-03 in the order #144 & #146 →
#145 → #147 (tracker) last, on user authorization (never auto-merged). Author family
`anthropic` excluded from every reviewer slot; boards = codex (openai) + gemini-via-AGY
(google) + attested-GLM (`neuralwatt-opencode-glm-5-2-v1`) across B.1 + D.2 + D.5.

## §9 fields

| Field | Status |
|---|---|
| **prerequisites** | wave1_merged: yes (#118); w0_l1l2_readjudication: `strict_p3_certified: true` (#120); glm_healthy: yes (live-probe PASS, S6a sidecar); worktrees_fresh: yes. |
| **slices** | **RP-2 cache write-path** (T1, Board D) — Approve, strict-P3 CERTIFIED, **merged `bff842f7` (PR #144)**. **RP-4 cache/run-state hygiene** (T2, Boards A+D) — Approve, strict-P3 CERTIFIED, **merged `32dd94eb` (PR #145)**. **I94 template-only** (T3, light) — Approve, **merged `0c40e0c0` (PR #146)**. Tracker docs — **merged `79701bb4` (PR #147)**. |
| **boards** | 2 strict-P3 slices ran **B.1 (design) + D.2 (code) + D.5 (verify)**, 3 families each, author-excluded; all reach `strict_p3_review_complete`. **7 genuine bugs fixed + 1 accepted should-fix** across the D.4 rounds (T1: RP2-B1-01 restamp bypass, RP2-B1-CX-01 W0-L3 shape gate; T2: D2-CODEX-001/002/003/004 + RP4-001; deferred: D2-CODEX-RP4-002 visible combining-mark). |
| **d6_gates** | **All clear D.6.** 2 strict-P3: `verify-d6-gate.sh --strict-p3 --manifest` OK + delegated `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`. T3 light: `verify-d6-gate.sh` (non-strict) OK. T2's D.6 final-approval was **regenerated** for the G1 delta round (19 rows, honest D.5). |
| **glm_attesting** | YES for both strict-P3 slices — glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` + `.raw/*` sidecars. No provider outage this wave. |
| **negative_fixtures** | All present + fail-closed (verified in verify-all + post-merge). 12 Wave-2 fixtures registered: 6 T2 `rp4-*` (cache/run-state comment-key incl. no-space + zero-width; EH-3 depth-audit; cli-probe bounded-completion; D.2 splice/URL-frag; G1 at-rest exemption; **G1 at-rest registry closed-set pin**) + 6 T1 `rp2-*` (SC-2 no-promote, SC-9 identity-lookup, no-secrets, cache-expiry, EH-4 run-state gate-edges, W0-L3 shape). |
| **q10_decision** | **read-time invalidation, append-only, no delete/restamp** (miss on `now ≥ body.expiry` OR registry-fingerprint drift; freshness by supersession). Decided at T1's B.1 design board; recorded to the tracker. |
| **persistence_deviation** | **B.1-ratified:** the durable cache is a standalone content-addressed FILE store under `.llm-dev/capability-cache/` + an append-only index (reusing C1 content-address / secret-scan / no-raw-connect discipline), **NOT** the C1 SQLite store; `capability_record_ref` stays the advisory L1→L3 bridge (SC-2 wall intact). Adjudicated by all 3 families (codex ADJ-1, gemini Point 1, glm Ratify). |
| **g1_defect** | **Merge-gating G1 (Meta-adjudicated), FIXED in-slice.** T2's hardened KV scanner retroactively failed `verify-family-dispatch`'s committed-artifact re-scan on FOUR historical GLM bundles (`eh-1-…` PR #142 + `v2-wave1-RP4` B.1/D.2/D.5) — illustrative fake secrets that validated clean pre-hardening (§8/§11 breach; editing them is a §2 hard stop). Fix: a hash-pinned, **at-rest-only** exemption (`manifest/redaction-at-rest-exemptions.yaml` + `route_redaction.scan_committed_artifact`, consulted ONLY by the committed-file re-scan; void-on-edit; 9 exact `(path,sha256)`), a **closed-set drift-pin**, 3 negative fixtures, a delta D.2/D.5 re-review, and a regenerated D.6. Post-merge integration sweep: **0 route-redaction violations** **through `verify-family-dispatch`'s committed-artifact re-scan** (the path the defect surfaced on); `scan_text_for_secrets` byte-unchanged. **Caveat:** the exemption is NOT hooked into `verify-lifecycle --mode strict-p3`'s re-scan sites, so the historical wave1-RP4 receipts still fail through the lifecycle path (~62 route-redaction violations) — G1 grandfathering is **incomplete on the lifecycle path**, tracked as **#153** (a follow-up, not Wave-2 scope). |
| **verify_all** | **Green on the credential-free subset** post-merge (sole non-green = operator-local `model-routing-neuralwatt-opencode-live-probe.py`). All 12 Wave-2 fixtures now run green on the merged tree (the 6 `rp2-*` fixtures activate once #144 landed). |
| **cache_evidence_wall_intact** | YES — SC-2 upheld on the durable cache (no receipt-inventory path, no `evidence_trust_tier` write from the cache path); SC-9 identity looked-up not parsed. |
| **c1_integrity_intact** | YES — `verify-run-state.sh` g1–g3 PASS pre- and post-merge; `run_state_store.py` + `route_trust.py` byte-unchanged vs `origin/main`. |
| **residuals_addressed** | rp4_comment_key: done (T2). cli_probe_timeout: done (T2 setsid PGID-leader + watchdog). i91_multiline: deferred → **#150**. c1_raw_connect: deferred + documented (#125 guard; route via Meta). g1_lifecycle_rescan_hook: deferred → **#153** (verify-lifecycle re-scan not hooked to the at-rest exemption). |
| **ready_for_wave_3** | **Wave-2-owed prerequisites met; RP-3 additionally EH-2-gated.** C3's dependency (RP-4 run-state hygiene merged) is met; RP-2 merged (RP-3's data dependency). **RP-3's B.1 is ALSO gated on EH-2 re-ratification (#134), which is NOT yet ratified** (board still running) — so Wave 3 is Wave-2-unblocked but not unconditionally unblocked. |
| **merge_decision** | **MERGED 2026-07-03 on user authorization** (order #144 & #146 → #145 → #147 last; merge-commit convention; never auto-merged). `main` @ `79701bb4` at wave close; has since advanced to `cbb196a3` (post-wave #148 `ed29282a` landed the #143 attestation SHA-shape fix — #143 now CLOSED — plus a session-log archive commit). |

## What changed after the original boards (the two Meta rounds on G1)

1. **G1 round-1 (Meta adjudication).** My initial "accepted exemption + tooling follow-up" disposition was insufficient (it silently un-grandfathered historical receipts) and under-reported the blast radius (missed eh-1 from sibling PR #142). Corrected with the hash-pinned at-rest-only exemption + 3 fixtures + a 3-family delta D.2/D.5 re-review; strict-P3 re-certified.
2. **G1 round-2 (Meta re-review).** Cleared the fix as sound; required two majors (a **closed-set registry pin** so the allowlist can't drift without a reviewed fixture change; **regenerating the stale D.6 final-approval** to state the D.5 outcome honestly — codex Request-changes adjudicated resolved) + fold-ins (void-on-edit docstring de-overclaim; rp2 SKIP→`skipped`; D.4 receipt-inventory addendum; tracker #149 posture bullet + I91 → #150). All landed; then adversarially re-verified (5 parallel skeptics: R1/R2/R3/R5 CONFIRMED_SOUND, R4 re-checked directly).

## Documented residuals (should-fix, none merge-blocking)

- **#149** — pre-existing R30-B (`artifact_source=worker_file`) directory-sweep backlog; fails identically on clean `origin/main`; ZERO route-redaction violations; invisible to `verify-all`. Era-gate R30-B per §11 as a standalone slice.
- **#150** — I91 multi-line shell-string / JS-template-literal tokenization residual in `grep-code-only.sh`; `wt-i91-parser` verifier-behavior slice at Wave-3 planning.
- **D2-CODEX-RP4-002** — visible combining-mark splice; accepted should-fix (unbounded visible-obfuscation class), tracked follow-up.
- **C1 raw-`sqlite3.connect` bypass** — documented deferred hardening (#125 guard; spine off-limits until C3; route via Meta Orchestrator).
- **#153** — the G1 at-rest exemption is hooked into `verify-family-dispatch`'s committed-artifact re-scan but NOT into `verify-lifecycle --mode strict-p3`'s re-scan sites; the historical wave1-RP4 receipts still fail through the lifecycle path (~62 route-redaction violations). G1 grandfathering is incomplete on the lifecycle path; fix = hook the exemption into the lifecycle re-scan. NOT Wave-2 scope.
- **Adopter-registry governance (open question)** — the closed-set drift-pin hard-pins 9 **framework-repo** paths; there is no path for a downstream **adopter** to grandfather their own historical receipts under the same doctrine. If the shared-scanner-hardening pattern is reused, adopters need a per-repo exemption registry (or a documented convention), not a framework-repo-only allowlist. Route to the Meta Orchestrator as a governance decision.

## Merge outcome

| PR | Slice | Merge commit |
|---|---|---|
| #144 | V2-RP-2 capability cache write-path | `bff842f7` |
| #146 | V2-I94 handoff template #94 | `0c40e0c0` |
| #145 | V2-RP-4 cache/run-state hygiene + G1 | `32dd94eb` |
| #147 | Wave-2 tracker rows + G1 round-2 + real merge SHAs | `79701bb4` |

`main` @ `79701bb4`. Phase-E retrospective: `docs/v2/retros/v2-wave-2-retrospective.md`.
