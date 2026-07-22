---
id: log_20260722_archive-i129-capture-move-6-slice-5-248-merge
type: log
status: complete
event_type: chore
source: claude
branch: main
created: '2026-07-22'
---

# archive i129-capture Move 6 slice 5 (#248) merge

## Summary

Move 6 slice 5 of 7 (`i129-capture` / `V2-I129` / #129) merged to `main` on **2026-07-22**
via squash commit `a67f42a` (base `6ae22f1`, PR **#248**) under **explicit maintainer merge
authority with strict-P3 certification HELD** (not certified). This is the Ontos session-log
half of the standard merge archival. **Issue #129 is CLOSED/COMPLETED** (auto-closed by the
merged `Closes #129`); the merged branch `claude/i129-capture` was deleted.

The slice adds **opt-in, default-off capture hygiene** on the canonical dispatch/capture path:
`raw bytes → deterministic head/tail truncation (if enabled) → deterministic gzip (if enabled) →
atomic commit → SHA-256 of the committed bytes → result/receipt append`. The recorded SHA binds
the committed bytes **as stored**; verification never hashes the decompressed representation.
Default-off is **byte-for-byte compatible**; every historical receipt/artifact is preserved
unchanged. Orthogonal to #214 — no evidence relocation/retention/deletion.

## Changes Made

- **`scripts/_lib/capture_hygiene.py`** (new) — single source of truth: deterministic truncation
  (fixed-length ASCII marker), deterministic gzip (`zlib wbits=31`, mtime=0/OS 0xff), atomic
  F22/F23 commit, bounded zip-bomb-guarded gunzip read-back, and validation.
- **`scripts/dispatch-family-review.sh`** — `--max-capture-bytes` / `--gzip-threshold` flags +
  exit-64 validation before any evidence creation; one finalization choke point; result+receipt
  propagation; verdict-deriving captures (F36 / AGY / Gemini `raw_stdout`) and
  `output_artifact_path` excluded.
- **`manifest/lifecycle-receipt-inventory.schema.yaml`** — additive `transcript_or_log_sha256` +
  closed `capture_hygiene` block (receipt items only); `allOf` requiring the content hash whenever
  a `capture_hygiene` sub-block is present, and (R2-2) requiring **both** `stderr_path` and
  `stderr_sha256` with the `capture_hygiene.stderr` sub-block + reverse dependency. No
  schema-version bump (SC-7 precedent); legacy rows validate unchanged.
- **`scripts/verify-lifecycle.sh` / `scripts/verify-family-dispatch.sh`** — transcript hash bind,
  `capture_hygiene` consistency (counts/flags/mode/marker/extension/undeclared-truncation), the
  R2 hidden-gzip / stderr-coupling / suffix-keyed preliminary-gate guards, and bounded
  gunzip-before-scan so compression never bypasses redaction/hash/structural checks.
- **`scripts/llm-dev`** — `repair-redispatch` / `record-fallback-receipt` propagate hygiene
  metadata (repair stamps the matched **new** capture's block).
- **Fixtures** — `examples/i129-capture-fixture.py` (module + real dispatch + real verifiers +
  real redaction scanner + non-vacuous production mutations + repair integration + the R2
  controls) registered once via the EH-12 runner (+ mirror); `verify-schema.sh` capture-hygiene
  pass + 4 reject regressions.

## Review posture

Full receipt/verifier **Board C** slice, author family Claude/Anthropic (excluded from countable
seats). The maintainer authorized external transmission and an **ADVISORY, provider-limited board
ran — 3 external rounds (B.1 → D.2 → D.5; ceiling reached, no Round 4)**. Across all three only
one route-ready non-author family (gemini/AGY, advisory, AGY 1.0.8) completed; codex was
route-degraded on review workloads every round and glm/NeuralWatt was route-blocked (creds
absent), so strict-P3's ≥3-family quorum was **never reached → certification HELD / not claimed**
(the canonical verifier does not emit `strict_p3_review_complete`). Two subsequent maintainer
**PR-review falsification passes** (R1: 4 P1 + 3 P2; R2: 3 residual findings) were addressed on
the branch as local PR-review corrections (NOT Round 4; the round-3 ceiling stood), each pinned by
fixture controls. The merge is an explicit maintainer merge-override with certification HELD
(i150 / i122 / i124-fb precedent).

## Testing

Local verification green at the merged head: `i129-capture-fixture.py` PASS; `verify-schema.sh`
PASS (capture-hygiene pass + 4 rejects); `verify-all.sh` PASSED (ShellCheck skipped on this host;
opt-in NeuralWatt probe skipped); syntax/compile; frozen-surface `git diff --quiet` vs base
`6ae22f17` exit-0; `git diff --check` clean; changed-path scope gate (only untracked scratch dirs
flagged); Ontos link-check 0 branch-introduced. No implementation/evidence/schema/template/board/
trust/route/certification state was changed by this archival step — docs-only session log.
