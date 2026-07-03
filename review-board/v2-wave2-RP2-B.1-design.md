# V2-RP-2 (Wave 2) — B.1 design-vs-contract note: capability-cache write-path

**Deliverable:** `v2-wave2-rp2` — durable capability-cache WRITE PATH + READ-BACK
behind the shipped W0-L3 capability adapter.
**Author family:** anthropic (claude-opus, Phase C). Excluded from this review.
**Module under review:** `scripts/_lib/capability_cache.py` (+ CLI wiring in
`scripts/model-capability-assess.py`, five fixtures, verifier extension).

This is the design the B.1 board reviews: the cache write-path design against
(1) the C1 run-state store's content-address contract, (2) the frozen W0-L3
capability record, and (3) the SC-2 firewall. It records the **Q10 cache-side
expiry decision verbatim** (§4) so the board adjudicates the actual decision, not
a paraphrase.

---

## 1. What the cache is (persistence target)

A **durable, append-only, content-addressed** store of W0-L3 record **BODIES**,
operator-local under `.llm-dev/capability-cache/` — a sibling of the existing
`.llm-dev/capability-runs/` raw-run directory. Layout:

```
.llm-dev/capability-cache/
    <sha256-hex>.json     one file per unique record BODY (content-addressed)
    index.jsonl           append-only ledger, one JSON line per write
```

Each `index.jsonl` line records `{route_key tuple, route_key_fingerprint,
captured_at, expiry, capability_record_sha256}`. A body file is written once,
atomically (temp file + `os.replace`), and only when it does not already exist;
re-persisting an identical body is a content-addressed no-op on the file and
appends a fresh index line (a new `captured_at` — supersession). Nothing is ever
mutated or deleted.

**Why a file store, not SQLite:** the EH-4 raw-connect closure discipline says
there must be **no reachable raw SQLite connection** to abuse. A content-addressed
file store + append-only JSONL removes the database entirely, so there is nothing
to seal — `grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py` is `0`.
This is a stronger form of the same invariant the C1 run-state store spends its
round-3/round-4 effort achieving (closuring the connection, `__slots__`).

## 2. Content address vs. the C1 store contract

The content address of a record body is

```
"sha256:" + hex(sha256(JCS-canonical record bytes))
```

where the canonical bytes are produced with the **same discipline** the C1
run-state engine uses in `run_state_store.canonical_preimage_bytes`:
`json.dumps(record, sort_keys=True, separators=(",",":"), ensure_ascii=False)`
`.encode("utf-8")` — no trailing newline, no BOM, non-ASCII kept as UTF-8 bytes.

A byte-for-byte equivalence test (`canonical_record_bytes` vs. the literal
`json.dumps(...)` call) is in the smoke checks; it confirms the address minted
here equals the **shape** of the frozen L1
`capability_record_ref.capability_record_sha256` for the same body. This is the
edge the EH-4 gate-edge fixture also pins on the C1 side (JCS include/exclude:
extra key rejected, absent optional omitted-not-null).

**One honest difference from C1's §4.1 preimage:** the C1 route_resolution hash is
computed over an **allowlisted subset** of fields (the hash field and denormalized
spine ids are excluded). The capability record has **no** such excluded field —
the frozen schema is `additionalProperties: false` with every property part of the
canonical body — so the cache hashes the **whole body** as-is. The canonicalization
*discipline* is identical; the *field-selection* step is a no-op here because the
record carries no non-preimage field. The board should confirm this reading of
"reuse the C1 store's canonicalization discipline" is what was intended (it is the
only reading consistent with a content address that round-trips the full body).

## 3. The frozen W0-L3 record + the SC-2 firewall

The record body conforms to `manifest/capability-record.schema.yaml`
(capability-record-v1), which is **byte-unchanged** (cardinality assertion 2 =
`eq:0`). Per that schema's §3 hard wall, the record has **no**
`evidence_trust_tier` field and **no** receipt/run-state FK. The cache preserves
that wall at the persistence boundary, fail-closed, before anything is written:

- **Tier-key wall (SC-2):** `scan_record_body` rejects any body carrying an
  `evidence_trust_tier` / `strict_p3` / `trust_tier` key at any depth. Keys are
  reduced to their bare alphanumeric skeleton first (mirroring
  `run_state_store._normalize_key`), so `evidenceTrustTier`, `evidence.trust.tier`,
  spaced/zero-width variants all collapse to the same forbidden skeleton
  (`evidencetrusttier`) and are caught. The code path never contains the literal
  `evidence_trust_tier` string as a write target (it matches on the skeleton), so
  the SC-2 cardinality grep for an evidence-tier WRITE is `eq:0`.
- **Secret wall:** before persisting, the body is run through the framework
  secret/tier scanner via a **READ-ONLY** import of
  `scripts/_lib/route_redaction.py` — `scan_text_for_secrets` +
  `validate_structured_redaction`, the exact pair
  `run_state_store.scan_json_blob` uses. A body carrying a raw secret or a
  secret-bearing endpoint is rejected (`SecretInRecordError`).
- **No receipt path:** the module imports **no** receipt inventory and **never**
  imports `route_trust.py`. Both are asserted structurally (AST import inspection)
  in the SC-2 durable fixture and by two code-only cardinality greps. There is no
  FK, no receipt write, and no path from the cache into the lifecycle-receipt
  inventory. The cache directory holds only `<hex>.json` bodies + `index.jsonl` —
  nothing a lifecycle-receipt verifier reads.

**SC-2 across the durable boundary:** the SC-2 durable fixture also drives
`route_trust.derive_route_trust_tier` (READ-ONLY) for the cached route and asserts
it stays `self-asserted-router` / NOT in `STRICT_P3_ELIGIBLE_TRUST_TIERS`
regardless of cache contents — there is no code path by which caching a record
promotes a route's tier.

**SC-9 (identity):** read-back keys on the **typed route_key tuple**
`(family, serving_provider, execution_cli, wire_protocol, model_id)`, taken as
given from the registry. `model_id` is one opaque component; it is never split or
parsed to derive another identity field (asserted by AST: no `model_id.split(...)`
path). Two records with the same `model_id` but a different `serving_provider` are
distinct cache keys.

---

## 4. Q10 cache-side expiry decision (RECORDED VERBATIM — this is the decision)

> **Q10 cache-side expiry (DECIDED — read-time invalidation, append-only, no
> delete/restamp):** an entry is a cache-MISS iff (a) `now >= expiry` (coarse TTL
> backstop) OR (b) its route_key fingerprint != the current registry fingerprint
> (registry-owned primary invalidation). Freshness by SUPERSESSION: a newer probe
> appends a new entry (new captured_at + new sha256); read-back returns the
> freshest valid entry. Stale entries remain immutably for audit but are inert
> (never returned). Implement fingerprint as a stable hash of the typed route_key
> tuple (the registry-owned identity); a mismatch means the registry identity
> changed.

### Rationale

- **Read-time invalidation, not write-time deletion.** Expiry and fingerprint
  invalidation are evaluated in `lookup(route_key, *, now)`, never by mutating or
  removing a stored entry. This preserves the append-only immutability invariant
  (EH-4) end-to-end: an expired or invalidated entry is simply **never returned**,
  yet it survives immutably for audit. No delete, no restamp.
- **Two invalidation axes, registry-owned primary.** (a) `now >= expiry` is the
  **coarse TTL backstop** — secondary. (b) The **route_key fingerprint** is the
  primary invalidation: the fingerprint is a stable `sha256` over the typed
  route_key tuple (the registry-owned identity). If the registry identity for a
  route changes, the stored entry's fingerprint no longer matches the current
  fingerprint, and the entry is a miss — before TTL. This matches the frozen
  schema's own framing (expiry is "secondary to fingerprint invalidation, which is
  an EXTERNAL invariant owned by the registry").
- **Freshness by supersession.** A newer probe appends a **new** entry (new
  `captured_at`, new `sha256`); read-back returns the **freshest valid** entry for
  the route (newest `captured_at`, append order as tiebreak). Older valid entries
  remain but are shadowed by the fresher one. This is the append-only analogue of
  "update": you never overwrite; you append and let read-back pick the head.
- **Tamper-inert on read.** A body that fails `sha256` verification on read-back
  (content != address) is skipped, never returned; a superseded valid entry (if
  any) can still be returned. This composes with the append-only store: a corrupted
  freshest entry does not poison the route — read-back falls back to the freshest
  *valid* one.

### Fixture coverage of Q10

`examples/v2-wave2-rp2-cache-expiry-fixture.py` pins all four: (a) `now >= expiry`
→ miss; (b) fingerprint drift → miss; (c) superseding fresh entry returned over an
older one; (d) append-only — writing a supersession mutates no prior body file and
deletes nothing.

---

## 5. Points the B.1 board should adjudicate

1. **Persistence-target shape.** The design chose a **content-addressed file store
   + append-only `index.jsonl`** (not SQLite) specifically to honor the EH-4
   no-raw-connect discipline. Confirm this is the intended persistence target for
   a "durable, append-only, content-addressed store" and that a JSONL index (vs.,
   say, a per-route directory) is acceptable. The design deliberately avoids any
   database so there is no connection to seal.
2. **Whole-body hash vs. C1's allowlist preimage (§2).** The C1 store hashes an
   allowlisted subset; the cache hashes the whole record body (the record has no
   non-preimage field). Confirm "reuse the C1 canonicalization discipline" means
   the *serialization discipline* (which is byte-identical), not the
   *field-selection* step (which is a no-op for this record shape).
3. **Fingerprint as a self-consistent hash of the stored tuple.** The fingerprint
   is computed from the typed route_key tuple, so a stored entry's fingerprint
   always matches its own route_key by construction. The registry-drift path is
   exercised in the fixture by simulating the registry emitting a different
   fingerprint for the same tuple (the index fingerprint is drifted to a value the
   current computation no longer emits). Confirm this faithfully models
   "registry identity changed" for a Wave-2 cache that does not yet own a live
   registry fingerprint source — and whether a future wave should thread a
   registry-supplied fingerprint into `lookup` rather than recomputing it from the
   tuple.
4. **`captured_at`/`expiry` provenance — ADJUDICATED (codex B.1 → RP2-B1-01, fixed).**
   The B.1 adversarial review adjudicated this: read-time freshness MUST key on the
   record body's OWN `expiry`, and the initial implementation left a restamp path
   (an overrideable/divergent index `expiry` that `lookup` read for TTL, letting an
   expired immutable body be restamped into a fresh hit without changing its hash).
   **Resolution (implemented):** the index `captured_at`/`expiry` are now a
   content-derived MIRROR of the body's frozen fields — `write_record` rejects a
   divergent override fail-closed, and `lookup` evaluates freshness from the
   VERIFIED body's own `expiry` (never the index row). The no-restamp property is
   pinned by two regression cases in `examples/v2-wave2-rp2-cache-expiry-fixture.py`
   (divergent-override rejected; a forged future-expiry index row cannot restamp an
   expired body). This makes Q10's "no restamp / freshness keys on the body's own
   expiry" structural rather than conventional.
