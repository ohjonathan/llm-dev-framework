You are writing an ADVERSARIAL review document for the V2-RP-2 (v2 Wave 2) durable **capability-cache
write-path** (strict-P3 review, D.2 code-correctness lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement. After the closing `---`, the FIRST content line
  is the H1 title (`# ...`); no `## Verdict`, table, or prose before that H1.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on: the frozen W0-L3 contract `manifest/capability-record.schema.yaml` is
byte-unchanged vs origin/main. This is a review of a NEW write-path behind it.

READ (file reads only):
- `scripts/_lib/capability_cache.py` (the write-path module — the core artifact).
- `scripts/model-capability-assess.py` (the CLI wiring: `--write-cache`, `load_capability_cache`, and
  the `CapabilityCache(...).write(record)` loop over the sanitized `capability_records`).
- `examples/v2-wave2-rp2-*.py` (the five fixtures).
- `scripts/verify-capability.sh` (leg 8 runs the five fixtures).
- `scripts/_lib/run_state_store.py` (the C1 store the cache mirrors) and
  `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen record + §3 hard wall).

ADVERSARIAL lens — attack the code for a correctness hole OR a Board-D charter breach:
1. **Evidence / trust promotion.** Is there ANY path by which caching a body makes it evidence or
   promotes a route's trust tier? Any `evidence_trust_tier` WRITE target, any import of a receipt
   inventory, any FK into the lifecycle-receipt inventory? (Charter: the cache is NEVER evidence.)
2. **SC-2 firewall bypass.** Can a body carrying a forbidden tier / strict-P3 key (try
   camelCase / dotted / spaced / zero-width obfuscations) or a raw secret slip `scan_record_body` and
   get persisted? Is the firewall run BEFORE any body file / index line is written (fail-closed)?
3. **SC-9 identity.** Is `model_id` ever split/parsed to derive another identity field? Does the typed
   5-tuple route_key reject an extra or missing field? Can two distinct routes collide on one key?
4. **Append-only.** Any code path that mutates or deletes a stored body or rewrites the index? Is the
   body written once (only if absent), atomically?
5. **No database.** Any `sqlite3.connect` (or reachable raw connection) in the cache module? (EH-4
   closure — there should be no connection to abuse.)
6. **Content-address correctness.** Can a non-canonical or tampered on-disk body be returned by
   `lookup`? Does `_load_verified_body` verify BOTH the raw re-hash and the canonical re-hash?
7. **Q10 read-time invalidation.** Can an expired (`now >= expiry`) or fingerprint-drifted entry be
   returned? Is the freshest-valid selection (`captured_at`, then append order) correct?
Flag any finding citing file:line + doc:section / schema-field authority. Distinguish a GENUINE new
blocker from the known-and-intended design choices (file-store-not-SQLite; whole-body hash; the
self-derived fingerprint is the Wave-2 model — a future wave may thread a registry fingerprint).

Output ONLY the document, starting with `---`:

---
phase: D.2
role: adversarial
family: gemini
deliverable_id: v2-wave2-rp2
status: completed
evidence_mode: static-inspection
---

# Board D (V2-RP-2) Adversarial Review — cache-write-path code correctness

(analysis: findings table with file:line + authority; attacks attempted; what held)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING only; use ONLY a static-inspection-style evidence label — do
NOT claim any evidence beyond reading files (that would exceed your cap and invalidate the receipt).
