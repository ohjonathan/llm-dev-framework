# B.1 Design Review (adversarial) — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (EXCLUDED).

This is a **B.1 spec/design review** (NOT a line audit — that is D.2) of the V2-RP-2 durable
capability-cache WRITE PATH + READ-BACK: a new append-only, content-addressed store of W0-L3 record
BODIES that sits behind the shipped W0-L3 capability adapter. Independently confirm (or refute) that
the DESIGN is sound against (1) the C1 run-state store content-address contract, (2) the frozen W0-L3
capability record, and (3) the SC-2 firewall. The frozen `manifest/capability-record.schema.yaml` is
byte-unchanged — EXPECTED and CORRECT; do NOT propose edits to it.

DESIGN UNDER REVIEW: `review-board/v2-wave2-RP2-B.1-design.md` (the design note; §4 records the Q10
cache-side expiry decision VERBATIM — adjudicate the actual decision, not a paraphrase).
CODE THE DESIGN DESCRIBES (read for grounding, but this is a DESIGN lens):
`scripts/_lib/capability_cache.py`, the cache wiring in `scripts/model-capability-assess.py`
(`--write-cache` / `load_capability_cache` / `CapabilityCache.write`), the five
`examples/v2-wave2-rp2-*` fixtures, `scripts/verify-capability.sh` (leg 8).
CONTRACT REFERENCES: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen W0-L3
record + its §3 hard wall), `scripts/_lib/run_state_store.py` (C1 store — canonicalization discipline
+ `_normalize_key` skeleton, READ-ONLY reference).

BOARD-D CHARTER (the invariants this design must honor — try to find a DESIGN flaw that breaks any):
1. The capability cache NEVER becomes evidence and NEVER promotes trust — there is no
   receipt-inventory path and no `evidence_trust_tier` WRITE anywhere in the design.
2. SC-2 is re-asserted on the DURABLE cache (not just the frozen schema): the write-time firewall
   rejects a body carrying a forbidden tier / strict-P3 key (skeleton-normalized) AND a raw secret,
   fail-closed, BEFORE anything is persisted.
3. Identity is looked-up, not parsed (SC-9): the typed 5-tuple route_key is taken as given;
   `model_id` is one opaque component, never split to derive another identity field.
4. No raw secrets in the cache: the body is run through the framework secret scanner before persist.

DESIGN-LEVEL QUESTIONS (adversarial — try to find a DESIGN flaw), plus the FOUR B.1 adjudication
points from the design note §5 (these are surfaced HONESTLY, not defects — ratify or push back):
1. **File-store vs SQLite.** The design chose a content-addressed file store + append-only
   `index.jsonl` (no database) specifically to honor the EH-4 no-raw-connect discipline (nothing to
   seal). Is that the right persistence target for a "durable, append-only, content-addressed store"?
2. **Whole-body hash vs C1's allowlist preimage (§2).** C1 hashes an allowlisted subset; the cache
   hashes the whole record body (the record has no non-preimage field). Is "reuse the C1
   canonicalization discipline" = the serialization discipline (byte-identical), with the
   field-selection step a no-op for this record shape, the intended reading?
3. **Self-derived fingerprint (§5.3).** The route_key fingerprint is a hash of the stored typed tuple,
   so a stored entry's fingerprint always matches its own key by construction; registry-drift is
   modeled in the fixture by drifting the index fingerprint. Does this faithfully model "registry
   identity changed" for a Wave-2 cache that does not yet own a live registry fingerprint source — or
   should a future wave thread a registry-supplied fingerprint into `lookup`?
4. **`captured_at`/`expiry` provenance.** The cache reads `captured_at`/`expiry` from the record
   body's own frozen fields unless the caller overrides. Should read-time freshness key on the body's
   `expiry` (as designed) rather than a cache-injected TTL?
5. **Q10 read-time expiry (§4, the recorded decision).** Read-time invalidation (miss iff
   `now >= expiry` OR fingerprint drift), freshness by supersession (append new entry, read-back
   returns freshest valid), no delete/restamp, tamper-inert on read. Is this decision sound and
   consistent with append-only immutability?

You MAY inspect files / run git (direct-run evidence allowed). Emit a verdict-shaped artifact: YAML
frontmatter (`phase: B.1`, `role: adversarial`, `family: codex`,
`deliverable_id: v2-wave2-rp2`, `status: completed`), H1 title, a findings table, then a `## Verdict`
heading whose first non-blank line is exactly `Approve` (the design soundly realizes the charter + the
four adjudication points resolve as the note reads; ratify Q10) or `Request changes` (a GENUINE new
design soundness hole — give id + doc:section authority + required action).
