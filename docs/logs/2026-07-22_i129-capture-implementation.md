---
id: log_20260722_i129-capture
type: log
event_type: feature
source: claude
branch: claude/i129-capture
created: 2026-07-22
---

# i129-capture implementation log (V2-I129 / issue #129, Move 6 slice 5 of 7)

**Base:** `origin/main` `6ae22f17aa1d9a4cebb860f3ee21f841ee4a2f81` (PR #247 merge).
**Branch/worktree:** `claude/i129-capture` / `../wt-i129-capture`.

## What shipped

Opt-in, default-off capture hygiene on the canonical dispatch/capture path
(issue #129). A newly produced RAW transcript / stderr capture is finalized in
its committed form — deterministic head/tail truncation (if enabled) →
deterministic gzip (if enabled) → atomic commit → SHA-256 of the committed bytes
— **before** the dispatch result and lifecycle receipt row are written, so the
recorded SHA binds the committed bytes as stored and verification validates them
as-is. Orthogonal to #214; no evidence relocation, retention, deletion, or
historical re-hash.

## Design decisions

- **Single finalization choke point** in `dispatch-family-review.sh`, immediately
  after the OpenCode stderr-sanitize block and before the result-file lock — the
  one point downstream of every raw-byte-consuming gate (F35 shape, F36/F38
  promotion, evidence-cap scan, AGY binding) and upstream of both writers. It is
  gated on the flags, so default-off never enters it and stays byte-for-byte
  identical (the early hashes at the historical hashing block are left untouched).
- **New shared module** `scripts/_lib/capture_hygiene.py` is the single source of
  truth for both the producer (`finalize` / `validate` subcommands via `python3`)
  and the verifiers (imported `load_committed_capture` / `validate_capture_hygiene`).
- **Deterministic gzip** via `zlib` `wbits=31` (mtime=0, no FNAME) with the OS
  byte normalized to `0xff`, so the header is fully canonical; the fixture pins
  header bytes + round-trip + repeated-run byte-identity (the DEFLATE payload can
  differ across zlib *versions* — documented, not silently assumed).
- **Fixed-length ASCII marker** (zero-padded byte counts + original SHA-256), so
  `MARKER_LEN` is a compile-time constant and `head + marker + tail == cap`
  exactly for a truncated capture — no circular length dependence.
- **Additive receipt schema, no version bump**: new optional
  `transcript_or_log_sha256` (mirrors `stderr_sha256`) + a closed `capture_hygiene`
  block on receipt items only, plus a `transcript_or_log_sha256 → transcript_or_log_path`
  dependency. Follows the SC-7 additive-field precedent; legacy rows validate and
  verify unchanged. `raw_transcript_sha256` (F36 promotion-time) is NOT overloaded.
- **Verdict-deriving captures excluded**: F36 raw-transcript promotion, AGY
  transcript replay, and Gemini `raw_stdout` byte-compare are hard-excluded from
  hygiene so their existing byte-equality/replay checks keep passing;
  `output_artifact_path` verdict artifacts are never hygiene targets.
- **Bounded, zip-bomb-guarded gunzip** feeds the metadata checks and the existing
  redaction scan; a `.gz` committed path (or gzip magic) without the metadata +
  hash is rejected (closes the silent-metadata-drop hole across sibling writers).

## Sibling / repair writers

- `repair-redispatch --freeze-new-captures`: preserves the `.gz` suffix on
  re-frozen captures and carries the `capture_hygiene` block + committed-transcript
  hash forward.
- `record-fallback-receipt`: carries the failed row's `capture_hygiene` +
  `transcript_or_log_sha256` forward when present.
- `append-supplemental-review.sh`: proven outside the capture-producer path (no
  hygienized captures produced; transcript treated as opaque for
  `supplemental_reviews[]`); no change.

## Verification (local, green)

Dedicated fixture (`examples/i129-capture-fixture.py`) driving the real module,
the real dispatch producer path, the real `verify-lifecycle.sh` /
`verify-family-dispatch.sh` / `verify-schema.sh`, and the real redaction scanner,
covering default-off byte-equality, below-cap / exact-cap / cap+1 boundaries,
truncation head/tail/marker/counts, compression-only golden determinism,
truncation+compression, repeated-run identity, transcript/stderr independence,
invalid-UTF-8/binary determinism, result/receipt binding of final bytes, legacy
pass, tampered gzip / counts / flags / mode / marker / extension, malformed /
trailing / zip-bomb, missing metadata, invalid-CLI-exits-64-with-no-evidence,
finalization-failure-fails-closed, redaction-scans-retained-content (omitted
middle absent), and two non-vacuous production mutations
(hashing-before-finalization, metadata-dropped). Registered once via the EH-12
runner (with the mirror row); schema pass + 4 rejects (missing-committed-bytes,
unknown-key, block-without-hash, stderr-without-path) in `verify-schema.sh`.

## Posture

Author family Claude/Anthropic, self-authored. Full receipt/verifier Board C
slice. The maintainer authorized external transmission and an **ADVISORY,
provider-limited board ran — 3 external rounds (B.1 → fixes → D.2 → fixes → D.5;
ceiling reached, no Round 4)**. Across all three rounds only ONE route-ready
non-author family (gemini/AGY, advisory, AGY 1.0.8) completed; codex was
route-degraded on review workloads every round and glm/NeuralWatt was
route-blocked (creds absent), so strict-P3's ≥3-family quorum was **never
reached** → strict-P3 certification **HELD**, none claimed (the canonical verifier
does not emit `strict_p3_review_complete` for this deliverable's own lifecycle).

## Advisory findings + maintainer PR-review (all fixed)

The advisory board surfaced 7 findings over B.1 (2 blockers + 3 nits) and D.2 (1
blocker + 1 nit); D.5 verified them correct. A subsequent maintainer PR-review
(falsification pass at target `9e53603`) then raised 4 P1 + 3 P2 findings — all
fixed on the branch (a local PR-review correction, NOT an external board round;
the round-3 ceiling stands): P1-1 require the content hash whenever a
capture_hygiene sub-block is present (schema `allOf` + runtime); P1-2 atomic write
no longer pre-unlinks the destination (no same-path data loss on a replace
failure); P1-3 marker detection scans all matches (an earlier quoted marker can't
hide the real one); P1-4 repair-redispatch stamps the matched NEW hygiene block,
not the old receipt's; P2-1 honor declared mode over 2-byte gzip magic
(binary-safe); P2-2 producer refuses a gzip capture exceeding the verifier
decompression ceiling; P2-3 verify `original_sha256` for untruncated captures.
Fixture gains `[P1-1]`..`[P2-3]` + a repair-redispatch integration control.

The advisory reviews + this log + the fixture are interim, non-certifying
evidence. **Post-merge disposition (2026-07-22):** PR #248 was squash-merged to `main` as
`a67f42a057831edcf304f134b316f14f9db5cca8` (final source head
`9e710adf615264710a69689239d596bf863f1604`) under **explicit maintainer merge authority with
certification recorded HELD** — not strict-P3 certified (the canonical verifier never emitted
`strict_p3_review_complete`), and the merge does not upgrade the advisory evidence. **#129 is
CLOSED/COMPLETED** (auto-closed by the merged `Closes #129`). A future strict-P3 board (≥3
route-ready non-author families — codex recovery + NeuralWatt creds + AGY ≥1.1.1) against a fresh
immutable target remains the prerequisite for any actual certification. The next sequential slice
`i87-lean` and `i125-eh15c` remain unstarted.
