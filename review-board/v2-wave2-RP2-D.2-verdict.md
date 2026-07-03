---
phase: D.3
role: consolidator
family: claude
deliverable_id: v2-wave2-rp2
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict — v2-wave2-rp2 (V2-RP-2 capability-cache write-path, strict-P3)

Cross-provider strict-P3 review of the **V2-RP-2 capability-cache WRITE PATH + READ-BACK**
(`scripts/_lib/capability_cache.py` + CLI wiring in `scripts/model-capability-assess.py`, six
fixtures, verifier extension) behind the shipped W0-L3 capability adapter. The cache is a durable,
append-only, content-addressed store of W0-L3 record BODIES under `.llm-dev/capability-cache/`,
honoring fingerprint/expiry invalidation (Q10) with SC-2 firewall + SC-9 typed-tuple read-back and
EH-4 raw-connect closure discipline. Author family `anthropic` excluded → **codex** (adversarial at
B.1 / peer at D.2, openai), **gemini** (alignment at B.1 / adversarial at D.2, google), **glm**
(peer at B.1 / alignment at D.2, neuralwatt attested-third-party) across **B.1** design-vs-intent +
**D.2** implementation correctness, with codex / gemini / glm **D.5** verifiers. The frozen
W0-L3 capability-record contract (`manifest/capability-record.schema.yaml`) is byte-unchanged vs
`origin/main`. **All three families Approve on every phase.**

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 (design-vs-intent) | Approve | Approve | Approve |
| D.2 (implementation correctness) | Approve | Approve | Approve |
| D.5 (verification) | Approve | Approve | Approve |

codex ran the adversarial B.1 lens against the write-path design and the implemented diff, surfaced
two real merge-blockers (below), and re-reviewed to **Approve** after the fixes landed with
regression fixtures. gemini (alignment B.1 / adversarial D.2, evidence-capped static-inspection) and
glm (peer B.1 / alignment D.2, attested-third-party) independently confirmed the SC-2 firewall
(no `evidence_trust_tier` write path, no receipt/route_trust import — AST-checked), the SC-9
typed-tuple identity read-back (`model_id` opaque, never split), the Q10 read-time invalidation +
supersession semantics, the EH-4 no-raw-connect closure (`grep -cE 'sqlite3\.connect' == 0`, file
store not SQLite), and the byte-unchanged frozen contract. All three D.5 verifiers re-ran
`scripts/verify-capability.sh` (all six fixtures pass) and Approve.

## Blockers found + fixed in-wave

Both blockers were found by **codex** at the B.1 adversarial lens, fixed by the author with committed
regression fixtures, and ratified by codex re-review + the full D.2 board + all three D.5 verifiers.

- **RP2-B1-01 — restamp bypass (read-time freshness not bound to the body's own expiry).**
  The initial implementation let `lookup` read TTL/freshness from an overrideable/divergent index
  `expiry`, so an expired immutable body could be restamped into a fresh HIT via a forged
  future-expiry index row — without changing the body's content address. **Fix (commit `538849db`):**
  the index `captured_at`/`expiry` are now a content-derived MIRROR of the body's frozen fields;
  `write_record` rejects a divergent override fail-closed, and `lookup` evaluates freshness from the
  VERIFIED body's OWN `expiry`, never the index row. Pinned by two regression cases in
  `examples/v2-wave2-rp2-cache-expiry-fixture.py` (divergent-override rejected; forged future-expiry
  index row cannot restamp an expired body — content-bound freshness). This makes Q10's
  "no restamp / freshness keys on the body's own expiry" structural rather than conventional.

- **RP2-B1-CX-01 — no full W0-L3 shape gate at the persistence boundary.**
  Before the fix, a run-state-FK-shaped body (e.g. carrying `run_id` / `route_resolution_sha256` /
  `dispatch_id` at root, or an off-lattice/unknown property) could be persisted; the write path did
  not enforce the frozen schema's closed shape. **Fix (commit `ad4665dc`):** `validate_w0l3_shape`,
  a stdlib mirror of the frozen schema's `additionalProperties: false` at every object level + the
  frozen family enum, gates persistence fail-closed; a mirror-drift guard fixture asserts the mirror's
  root/route_key/nested property sets equal the frozen schema's (so the mirror cannot silently diverge
  from the contract it enforces). Pinned by `examples/v2-wave2-rp2-cache-w0l3-shape-fixture.py`
  (valid body accepted; root-FK fields, unknown props at every level, missing `expiry`, and non-enum
  family all REJECTED; mirror == frozen schema at all levels).

## Q10 cache-side expiry decision (recorded)

Recorded verbatim in `review-board/v2-wave2-RP2-B.1-design.md` §4 and adjudicated by the board:
**read-time invalidation, append-only, no delete/restamp.** An entry is a cache-MISS iff
(a) `now >= expiry` (coarse TTL backstop, secondary) OR (b) its route_key fingerprint != the current
registry fingerprint (registry-owned primary invalidation). Freshness is by SUPERSESSION — a newer
probe appends a new entry (new `captured_at` + new `sha256`); read-back returns the freshest VALID
entry. Stale/invalidated entries survive immutably for audit but are inert (never returned). A body
that fails `sha256` verification on read-back is skipped, not returned. Nothing is ever mutated or
deleted.

## Preserved blockers

None. Both merge-blockers codex surfaced at B.1 were fixed in-wave with regression fixtures and
ratified by codex re-review + the full D.2 board + all three D.5 verifiers. No family surfaced a new
merge-blocking finding at D.2; the frozen contract is not re-opened.

## Verdict

Approve
