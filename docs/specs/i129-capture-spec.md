---
id: i129-capture-spec
type: spec
status: complete
source: claude
created: 2026-07-22
---

# i129-capture spec — opt-in capture hygiene (V2-I129 / issue #129, Move 6 slice 5 of 7)

## Problem

In evidence-heavy adopter repos, strict-P3 lifecycle captures (raw worker
transcripts + stderr) accumulate quickly (issue
[#129](https://github.com/ohjonathan/llm-dev-framework/issues/129) cites ~437
files / ~14 MB in one adopter, largest single stderr 2.2 MB). Because receipt
inventories hash-pin each artifact and `verify-lifecycle.sh` re-checks existence
+ SHA-256, adopters **cannot** compress or prune these files after the fact
without breaking mechanical re-verification of certified lifecycles. Retention
is correct; the growth rate is the problem.

## Solution (frozen scope)

Add **opt-in, default-off** capture hygiene on the canonical dispatch/capture
path so a newly produced RAW transcript / stderr capture is **finalized in its
committed form before** the dispatch result and lifecycle receipt row are
written. The recorded SHA-256 then binds the committed bytes **as stored**, and
the verifier validates them as-is.

**Frozen pipeline order (non-negotiable):**

```
raw captured bytes
  → deterministic head/tail truncation (if enabled)
  → deterministic gzip (if enabled)
  → atomic final artifact commit
  → SHA-256 of the committed bytes
  → result / receipt append
```

Orthogonal to issue #214's evidence-relocation RFC: **no** evidence is moved and
**no** retention / pruning / deletion / migration / re-hash of historical
evidence is implemented.

## CLI contract (`scripts/dispatch-family-review.sh`)

- `--max-capture-bytes <positive-int>` — enables deterministic head/tail byte
  truncation to at most `<n>` bytes (including one explicit ASCII marker).
- `--gzip-threshold <positive-int>` — enables deterministic gzip when the
  finalized (post-truncation) uncompressed size is **strictly greater** than
  `<n>`.
- Either flag alone or both together enable capture hygiene; both default unset
  (hygiene off). Repo convention: long `--kebab-case`, space-separated value.
- **Invalid / empty / duplicate / overflowing / unusably-small values fail with
  usage exit 64 BEFORE any provider execution or evidence creation.** "Unusably
  small" means a `--max-capture-bytes` below `MARKER_LEN + 2·64` bytes (the
  marker plus a meaningful head + tail), enforced by the single source of truth
  `scripts/_lib/capture_hygiene.py`.

## Truncation (bytes; binary / invalid-UTF-8 safe)

- Operates on **bytes**, never characters or lines; binary and invalid-UTF-8
  input is deterministic (pure slicing).
- If the captured bytes do not exceed the cap, they are preserved **exactly**
  (`truncated: false`); an exact-cap capture is preserved, `cap + 1` truncates.
- If they exceed the cap, retain a deterministic head + tail separated by one
  unambiguous, fixed-length ASCII marker (`<<<LLM-DEV-CAPTURE-HYGIENE-TRUNCATION-v1
  … >>>` with zero-padded byte counts + the original SHA-256), so the final
  uncompressed artifact — including the marker — is **exactly** the cap.
- The receipt/result metadata truthfully records `original_bytes`,
  `retained_bytes` (head + tail), `omitted_bytes`, `head_bytes`, `tail_bytes`,
  `final_uncompressed_bytes`, and `truncated`.

## Compression (deterministic gzip, after truncation)

- Runs only after truncation. Uses `zlib` with a fixed gzip container
  (`wbits=31` ⇒ `mtime=0`, no FNAME; the OS byte is normalized to `0xff`), so
  identical finalized input + identical policy yields byte-identical gzip output
  and SHA-256 across repeated executions on a fixed zlib build. No current
  timestamp, source filename, or host data enters the header.
- A compressed capture uses an unambiguous `.gz` committed path; the result and
  receipt point at that file. The SHA binds the **gzip bytes as stored**;
  verification never hashes the decompressed representation.
- Records `compression: gzip | none`, `committed_bytes` (stored size), and
  `final_uncompressed_bytes` (the pre-compression finalized size).

## Schema + receipt binding (additive; no schema-version bump)

`manifest/lifecycle-receipt-inventory.schema.yaml` gains, on **receipt items
only**:

- `transcript_or_log_sha256` (optional; `^(sha256:)?[0-9a-f]{64}$`, mirroring
  `stderr_sha256`) — binds the committed transcript bytes for hygienized
  captures. Distinct from `raw_transcript_sha256`, whose F36 promotion-time
  semantics are unchanged and never overloaded.
- `capture_hygiene` — a closed (`additionalProperties: false`) block
  `{policy_version, transcript, stderr}` where each stream is a closed
  `captureHygieneEntry` with the byte counts, `truncated`, `compression`,
  `committed_bytes`, `extension`, and optional `marker` / `original_sha256`.
- A `dependencies` entry `transcript_or_log_sha256 → transcript_or_log_path`
  (the reverse is deliberately NOT declared, so legacy rows carrying the path
  without a hash still validate).

No `schema_version` bump: additive optional receipt fields follow the SC-7
grandfathering precedent (route_resolution_sha256 / coverage_manifest); only new
top-level arrays bump. Legacy inventories validate and verify unchanged.

## Verifier behavior (`verify-lifecycle.sh` + `verify-family-dispatch.sh`)

Extended **additively**, gated on field presence:

- The committed artifact bytes are hashed first (`transcript_or_log_sha256` for
  hygienized transcripts; existing `stderr_sha256` for stderr) — binding the
  bytes as stored (gzip bytes when compressed).
- For gzip captures, a **bounded, zip-bomb-guarded** gunzip (`zlib`
  decompressobj with an output-overrun abort at the declared
  `final_uncompressed_bytes`) feeds only the metadata consistency checks and the
  existing redaction / secret scan. Malformed gzip, trailing bytes after the
  member, decompression beyond the declared bound, missing marker,
  marker/offset mismatch, count/flag/mode/extension inconsistency, a `.gz`
  committed path without the metadata + hash, and hash mismatch are all
  rejected.
- Compression does **not** bypass redaction, path-containment, symlink-escape,
  provenance, dispatch-bundle, or strict-P3 checks; it changes no certification
  rule, evidence tier, family/provider counting, or route trust. The success
  verdict remains `strict_p3_review_complete`, emitted only when all checks pass.
- `output_artifact_path` verdict artifacts are **not** hygiene targets, and
  verdict-DERIVING captures (F36 raw-transcript promotion, AGY transcript
  replay, Gemini `raw_stdout` byte-compare) are excluded from hygiene so their
  existing byte-equality/replay checks keep passing.

## Sibling / repair writers (audited)

- `scripts/llm-dev repair-redispatch --freeze-new-captures` — preserves the
  source capture's compression suffix (a `.gz` source stays `.gz`) and carries
  the `capture_hygiene` block + committed-transcript hash onto the repaired
  receipt/result (bytes are copied verbatim). No silent metadata drop.
- `scripts/llm-dev record-fallback-receipt` — carries the failed row's
  `capture_hygiene` + `transcript_or_log_sha256` forward when present (the
  reused capture path is preserved verbatim). Additive.
- `scripts/append-supplemental-review.sh` — **outside** the dispatch
  capture-producer path: it hash-binds the artifact it is given and
  existence-checks a (possibly `.gz`) transcript path that verify-lifecycle
  treats as opaque for `supplemental_reviews[]` rows; it produces no hygienized
  captures and emits no hygiene metadata. No change required, and no supplemental
  schema change.

## Honest limitation (must never be overstated)

Truncation is a **deliberate, recorded content reduction**. Bytes in the omitted
middle are, by construction, absent from the committed artifact and are
therefore **not** present for the redaction scan. This is recorded truthfully
via `omitted_bytes` and MUST NOT be described as complete evidence, nor treated
as raising the evidentiary value of the capture. The redaction scan still
examines the full logical retained content (head + marker + tail, gunzipped).

## Review posture

Author family = Claude/Anthropic (self-authored), excluded from every countable
certifying seat. This is a full receipt/verifier **Board C** slice. The maintainer
authorized external transmission and an **ADVISORY, provider-limited board ran —
3 external rounds (B.1 → fixes → D.2 → fixes → D.5; ceiling reached)**. Across all
three rounds only ONE route-ready non-author family (gemini/AGY, advisory, AGY
1.0.8) completed; codex was route-degraded on review workloads every round and
glm/NeuralWatt was route-blocked (credentials absent), so strict-P3's ≥3-family
quorum was **never reached** → certification is **HELD** and none is claimed (the
canonical verifier does not emit `strict_p3_review_complete` for this deliverable's
own lifecycle). All advisory findings, plus a subsequent maintainer PR-review
falsification pass (4 P1 + 3 P2 findings at target `9e53603`), were fixed on the
branch — hardening, not certification. The deterministic fixture, this spec, and
the advisory reviews are interim, non-certifying evidence. See
[`review-board/i129-capture/local-self-review.md`](../../review-board/i129-capture/local-self-review.md),
`review-board/i129-capture/advisory/`, and
`docs/reviews/i129-capture-{B.1,D.2,D.5}-advisory-verdict.md`.
