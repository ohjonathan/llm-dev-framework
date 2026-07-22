# i129-capture — local self-review (NOT certification)

**Slice:** Move 6 slice 5 of 7 — V2-I129 / issue #129 (opt-in capture hygiene).
**Author family:** Claude/Anthropic (self-authored). **Excluded** from every
countable certifying seat.
**Posture:** full receipt/verifier **Board C**; strict-P3 certification **HELD**,
none claimed. **No board has run** — external transmission is not authorized by
the implementing kickoff; **0 external review rounds consumed**. This note and
the deterministic fixture are interim, **non-certifying** evidence; they do not
substitute for a completed strict-P3 Board C and manufacture no lifecycle receipt
or certification.

## Scope actually implemented

Opt-in, default-off capture hygiene on the canonical dispatch/capture path:
deterministic head/tail truncation and/or deterministic gzip of the RAW
transcript + stderr captures, finalized and hashed **before** the dispatch
result / lifecycle receipt row is written, with additive
`transcript_or_log_sha256` + closed `capture_hygiene` receipt metadata and
additive verifier checks. Default-off is byte-for-byte compatible; every
historical receipt and artifact is preserved and re-verifies unchanged.

## Self-checked invariants

- **Default-off byte-equality**: with no flags the finalization block is never
  entered; bytes, paths, hashes, exit behavior, and verification are unchanged
  (fixture C1, module + real dispatch).
- **Frozen order**: raw → truncate → gzip → atomic commit → SHA-256 of committed
  bytes → result/receipt append. The SHA binds the committed (gzip) bytes as
  stored; verification never hashes the decompressed representation.
- **Deterministic**: repeated runs produce byte-identical committed bytes and
  hashes (canonical gzip header: mtime=0, OS=0xff, no FNAME). Binary /
  invalid-UTF-8 input is deterministic.
- **Honest truncation**: exact byte counts recorded; the omitted middle is
  absent from the committed artifact and NOT claimed as complete evidence; the
  redaction scan still examines the full retained content (head+marker+tail).
- **Fail-closed**: invalid/empty/duplicate/overflow/unusably-small CLI values
  exit 64 before any evidence creation; a finalization failure raises before the
  receipt append, leaving the original capture intact and no temporary artifact.
- **No bypass**: compression does not bypass redaction, path-containment,
  symlink-escape, provenance, dispatch-bundle, or strict-P3 checks; verdict
  artifacts and verdict-deriving captures (F36 promotion, AGY transcripts,
  Gemini raw_stdout) are excluded from hygiene.
- **No schema-version bump**; legacy receipts validate and verify unchanged; no
  historical evidence rewritten, restamped, migrated, recompressed, or re-hashed.
- **Sibling writers** (repair-redispatch, record-fallback-receipt) propagate the
  metadata; append-supplemental-review is proven outside the producer path.

## Residual / not in scope

Issue #214 evidence relocation; deletion / pruning / retention / Git-history
rewriting; historical receipt migration; timeout/process-kill; route
selection/health/LCP/FSM/substitution; telemetry / prompt-mode; run-state /
route-resolution schemas; trust tiers / capability / certification predicates /
merge authority; `i87-lean`, `i125-eh15c`, tags, releases, unrelated issue
closure.

## Next maintainer decision

Authorize external Board-C transmission (B.1 → fixes → D.2 → fixes → D.5 against
fresh immutable target SHAs, hard ceiling 3 rounds) **or** request corrections.
The prepared-but-untransmitted packet + per-seat route readiness are recorded in
this directory ([`route-readiness.yaml`](route-readiness.yaml)); the receipt
inventory ([`lifecycle-receipts.yaml`](lifecycle-receipts.yaml)) is empty because
no board has run.
