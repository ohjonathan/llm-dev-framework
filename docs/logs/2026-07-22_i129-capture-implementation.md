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
runner (with the mirror row); schema pass + 2 rejects in `verify-schema.sh`.

## Posture

Author family Claude/Anthropic, self-authored. Full receipt/verifier Board C
slice; **no board run** (external transmission not authorized by the implementing
kickoff); 0 external review rounds; strict-P3 certification **HELD**, none
claimed (the canonical verifier does not emit `strict_p3_review_complete` for
this deliverable's own lifecycle). The immutable Board-C review packet + per-seat
route readiness are prepared under `review-board/i129-capture/` but NOT
transmitted. Next maintainer decision: authorize external board transmission or
request corrections. #129 remains OPEN until the implementation PR merges;
`i87-lean` and `i125-eh15c` remain unstarted.
