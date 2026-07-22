---
id: i129-capture-tracker
type: tracker
status: in_progress
source: claude
created: 2026-07-22
---

# i129-capture tracker (Move 6, slice 5 of 7)

**Issue:** [#129](https://github.com/ohjonathan/llm-dev-framework/issues/129) — capture hygiene: compress/cap large raw lifecycle transcripts at capture time. Handles `V2-I129`. Orthogonal to #214's evidence-relocation RFC.
**Review tier:** full receipt/verifier **Board C** (roadmap slice-table row). Strict-P3 certification is **HELD** / none claimed. **No board has run — external transmission is NOT authorized by the implementing kickoff; 0 external review rounds consumed.** The Board-C/strict-P3 review packet + per-seat route readiness are PREPARED but NOT transmitted. Hard round ceiling = 3; never a Round 4.
**Author family:** Claude/Anthropic (self-authored); excluded from every countable certifying seat. The manifest board is the real Board-C composition (also satisfies `verify-p3.sh`).
**Branch:** `claude/i129-capture`. **Worktree:** `../wt-i129-capture`. **Base:** `origin/main` `6ae22f17aa1d9a4cebb860f3ee21f841ee4a2f81` (PR #247 merge; live `origin/main` tip at branch creation).
**Manifest:** [`manifests/i129-capture.yaml`](../../manifests/i129-capture.yaml). **Spec:** [`docs/specs/i129-capture-spec.md`](../specs/i129-capture-spec.md).

## Status

| Phase | State |
|---|---|
| A (spec) | complete — [`docs/specs/i129-capture-spec.md`](../specs/i129-capture-spec.md) (CLI + schema + verifier contract; honest omitted-middle limitation; held posture) |
| C (implementation) | complete — new `scripts/_lib/capture_hygiene.py` (deterministic truncation + gzip + atomic commit + bounded gunzip read-back); `scripts/dispatch-family-review.sh` `--max-capture-bytes` / `--gzip-threshold` flags + exit-64 validation + single finalization choke point + result/receipt propagation; additive receipt schema; `verify-lifecycle.sh` transcript hash bind + hygiene validation + gunzip-before-scan; `verify-family-dispatch.sh` gunzip-before-scan on raw sidecars; sibling-writer propagation (repair-redispatch / record-fallback-receipt); fixture + EH-12 registration + schema pass/reject regressions |
| verification (local) | green — dedicated fixture (module + real dispatch + real verifiers + real redaction scanner + 2 non-vacuous production mutations), `verify-schema.sh` (capture-hygiene pass + 2 rejects), EH-12 runner-order, `verify-lifecycle.sh` accept/reject on a real hygienized bundle, syntax/compile, changed-path scope gate, frozen-surface byte-equality (`git diff --quiet` vs base), `git diff --check`, aggregate `verify-all.sh`, Ontos link-check (target 0 branch-introduced) |
| B.1 (board) | **ADVISORY provider-limited — round 1 (external rounds consumed: 1 of 3)** vs target `e4c3c75`. gemini/AGY (AGY 1.0.8) completed → **Request changes**: 2 blockers + 3 nits, **all fixed** (see correction R1). codex route-degraded on the review workload (no promotable output in 2 bounded attempts; liveness fine). glm/NeuralWatt **route-blocked — credentials absent**. Strict-P3 (≥3 route-ready non-author families) NOT reached → HELD. See [`docs/reviews/i129-capture-B.1-advisory-verdict.md`](../reviews/i129-capture-B.1-advisory-verdict.md), `review-board/i129-capture/advisory/`. |
| correction (R1, advisory B.1 findings) | applied — gemini's 2 blockers + 3 nits fixed with fixture regressions `[B1]`,`[B2]`,`[N2]`: (B1) undeclared-truncation detection (a truncation marker in committed content without declared `capture_hygiene.truncated=true` now fails); (B2) marker reconstructed from declared counts + `original_sha256` and pinned; (N1) 64 MiB hard decompress ceiling; (N2) negative-count rejection; (N3) `repair-redispatch` refreshes the result row's `transcript_or_log_sha256`. `verify-all` re-green. **0 additional external rounds** (local fixes to B.1 findings). New immutable target for D.2 = the R1-fixes commit. |
| D.2 (board) | **ADVISORY provider-limited — round 2 (external rounds consumed: 2 of 3)** vs target `cfe6d0d`. gemini/AGY completed → **Request changes**: confirmed all 5 B.1 fixes correct + non-vacuous, raised 1 new blocker + 1 nit, **both fixed** (see correction R2). codex route-degraded again (rc 1, no output on a 9 KB fix-diff packet); glm/NeuralWatt creds-absent. Quorum still infeasible → HELD. See [`docs/reviews/i129-capture-D.2-advisory-verdict.md`](../reviews/i129-capture-D.2-advisory-verdict.md). |
| correction (R2, advisory D.2 findings) | applied — `[D.2-B]` negative `final_uncompressed_bytes` no longer drives an unlimited/negative decompress bound (non-negative-only tightening + ≥0 clamp in `load_committed_capture` and `_bounded_gunzip`); `[D.2-N]` `content_has_truncation_marker` is now structural (marker at its own head offset + `len==head+marker+tail` + `original>len`), removing the quoted-marker false positive. Fixture `[D.2-B]`/`[D.2-N]` controls added; `verify-all` re-green. New immutable target for D.5 = the R2-fixes commit. |
| D.5 (board) | **ADVISORY provider-limited — round 3 of 3 (CEILING reached; no Round 4)** vs final target `1f06ce9`. gemini/AGY verifier → **Approve**: `D2-B1` + `D2-N1` verified-correct, no regression, 0 blockers. codex route-degraded (3rd consecutive); glm/NeuralWatt creds-absent. Single-family advisory Approve — certifies nothing. See [`docs/reviews/i129-capture-D.5-advisory-verdict.md`](../reviews/i129-capture-D.5-advisory-verdict.md). |
| D.6 / certification | **HELD — decision returns to the maintainer.** Board complete: 3 external rounds consumed; across all three only ONE route-ready non-author family (gemini/AGY, advisory) ever completed — codex route-degraded every round, glm/NeuralWatt creds-absent every round — so strict-P3's ≥3-family quorum was **never reached**. The canonical lifecycle verifier does **not** emit `strict_p3_review_complete` for this deliverable; no certification is claimed. All 7 advisory findings (3 blockers + 4 nits) were fixed and D.5-verified correct — code-quality assurance, not certification. Prereqs for a future strict-P3 board: codex review-workload recovery + NeuralWatt creds + AGY ≥1.1.1 (certifying gemini seat), against a fresh immutable target. |
| merge | **pending — maintainer decision.** Draft PR #248 against `main` with ordinary `Closes #129`; kept draft; #129 remains OPEN. Options: authorize a future strict-P3 board once routes are ready, or merge under explicit maintainer authority with certification recorded HELD (i150 / i122 / i124-fb precedent). |

## Command

`scripts/dispatch-family-review.sh … [--max-capture-bytes <n>] [--gzip-threshold <n>]` — opt-in, default-off capture hygiene for the RAW transcript + stderr captures. `--max-capture-bytes` truncates to at most `<n>` bytes with one explicit marker + honest byte counts; `--gzip-threshold` deterministically gzips a finalized capture larger than `<n>` bytes. Either or both. Invalid/empty/duplicate/overflow/unusably-small values exit `64` before any evidence creation. Default-off is byte-for-byte compatible.

## Changed paths

- `scripts/_lib/capture_hygiene.py` — NEW shared module: `finalize_capture` (truncate → gzip → atomic commit → sha256), `load_committed_capture` / `read_capture_for_scan` (bounded, zip-bomb-guarded gunzip), `validate_capture_hygiene`, `build_marker` / `truncate_bytes` / `gzip_bytes`, `validate_flag_int`; `finalize` / `validate` / `constants` CLI subcommands.
- `scripts/dispatch-family-review.sh` — `--max-capture-bytes` / `--gzip-threshold` flags + init; exit-64 validation before evidence creation; single finalization choke point after the OpenCode sanitize block; result + receipt propagation of `transcript_or_log_sha256` + `capture_hygiene`; verdict-deriving-capture (F36/AGY) exclusions; `--help` synopsis.
- `manifest/lifecycle-receipt-inventory.schema.yaml` — additive receipt-item `transcript_or_log_sha256` + closed `capture_hygiene` block (`captureHygieneEntry` via a YAML anchor) + `transcript_or_log_sha256 → transcript_or_log_path` dependency. No schema-version bump.
- `scripts/verify-lifecycle.sh` — `capture_hygiene` module import; `verify_capture_hygiene_block` helper; transcript hash bind + hygiene validation; gunzip-before-scan at the transcript + stderr scan sites.
- `scripts/verify-family-dispatch.sh` — `capture_hygiene` import; gunzip-before-scan on the committed raw-sidecar redaction re-scan.
- `scripts/llm-dev` — `repair-redispatch --freeze-new-captures` suffix preservation + hygiene-metadata carry-forward; `record-fallback-receipt` hygiene-metadata carry-forward.
- `scripts/verify-schema.sh` — capture-hygiene positive fixture + required-field + closed-object reject regressions.
- `scripts/verify-all.sh` — registers `i129-capture-fixture.py` once via the EH-12 `python_fixtures=()` array.
- `examples/eh12-runner-order-fixture.sh` — companion mirror row + pass-message update (not a second registration).
- `examples/i129-capture-fixture.py` — deterministic, network-free fixture driving the real production path.
- `examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-{pass,missing-committed-bytes,unknown-key}.yaml` — schema regressions.
- `manifests/i129-capture.yaml`, `docs/specs/i129-capture-spec.md`, `docs/trackers/i129-capture.md`, `docs/logs/2026-07-22_i129-capture-implementation.md` — manifest / spec / tracker / log.
- `docs/v2/trackers/implementation.md`, `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — truthful current-state reconciliation.
- `review-board/i129-capture/local-self-review.md`, `review-board/i129-capture/lifecycle-receipts.yaml`, `review-board/i129-capture/route-readiness.yaml` — local self-review, empty receipt inventory (no board run), and per-seat route-readiness record.

## Frozen / out of scope

Byte-identical vs base `6ae22f17`: every historical receipt corpus (`review-board/*` excluding the new `review-board/i129-capture/`, `examples/v1_9_5-self-receipting-fixtures/`, `examples/v1_9_6-self-receipting-dogfood-fixtures/`), the run-state schema/DDL, route-profile / route-attestation profiles, and `scripts/dispatch-telemetry.py`. No historical receipt or artifact is rewritten, restamped, migrated, recompressed, or re-hashed. NOT implemented: #214 evidence relocation; deletion / pruning / retention scheduling / Git-history rewriting; timeout / process-kill behavior; route selection / health / LCP / FSM / substitution; telemetry or prompt-mode work; run-state or route-resolution schemas; trust tiers, capability scores, certification predicates, merge authority; `i87-lean`, `i125-eh15c`, tags, releases, or unrelated issue closure. No family/provider/trust/board substitution outside the declared board plan.

## Watch item

Capture hygiene is OPT-IN and additive: never alter default-off bytes/paths/hashes/exit/verification; never rewrite/restamp/migrate/recompress/re-hash a historical receipt or artifact; never upgrade evidence/trust/capability/route-trust/certification; never describe truncated evidence as complete or bypass the redaction / path-containment / symlink / provenance / dispatch-bundle / strict-P3 checks. The SHA binds committed bytes as stored; verification only bounded-gunzips (zip-bomb-guarded) for metadata + the redaction scan. Verdict-deriving captures (F36 promotion, AGY transcripts, Gemini raw_stdout) and `output_artifact_path` verdict artifacts are never hygiene targets. `i87-lean` and `i125-eh15c` remain unstarted.
