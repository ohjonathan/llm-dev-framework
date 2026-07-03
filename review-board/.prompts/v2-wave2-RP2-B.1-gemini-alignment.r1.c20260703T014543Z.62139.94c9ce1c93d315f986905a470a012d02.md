You are writing an ALIGNMENT review document for the V2-RP-2 (v2 Wave 2) durable **capability-cache
write-path** (strict-P3 review, B.1 design lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (already verified for you): the frozen W0-L3 contract
`manifest/capability-record.schema.yaml` is byte-unchanged vs origin/main. This is a review of a NEW
write-path that sits behind it, not a request to change the frozen schema.

READ (file reads only):
- `review-board/v2-wave2-RP2-B.1-design.md` (the design note; §4 records the Q10 cache-side expiry
  decision verbatim — assess the actual decision).
- `scripts/_lib/capability_cache.py` (the module the design describes).
- `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen W0-L3 record + §3 hard wall).
- `scripts/_lib/run_state_store.py` (the C1 store — canonicalization discipline + `_normalize_key`
  skeleton, the discipline the cache says it mirrors).

ALIGNMENT lens — does the cache write-path DESIGN conform to the C1 store contract, the frozen W0-L3
record, and the SC-2 firewall (the Board-D charter)? Verify each and cite doc:section authority:
1. The cache NEVER becomes evidence and NEVER promotes trust — no receipt-inventory path, no
   `evidence_trust_tier` WRITE. (Board-D charter; W0-L3 spec §3 hard wall)
2. SC-2 re-asserted on the DURABLE cache: write-time firewall rejects a forbidden tier / strict-P3 key
   (skeleton-normalized, mirroring `run_state_store._normalize_key`) AND a raw secret, fail-closed.
3. Identity looked-up not parsed (SC-9): typed 5-tuple route_key taken as given; `model_id` never
   split to derive another field.
4. No raw secrets: body run through the framework secret scanner before persist.
5. Content-address discipline mirrors the C1 store (`json.dumps(sort_keys=True,
   separators=(",",":"), ensure_ascii=False)`, no trailing newline).
6. The FOUR B.1 adjudication points (design note §5) — ratify or push back: file-store vs SQLite;
   whole-body hash vs C1's allowlist preimage; self-derived fingerprint; captured_at/expiry
   provenance. Plus the Q10 read-time-expiry decision (§4).
7. Flag any deviation citing doc:section authority.

Output ONLY the document, starting with `---`:

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave2-rp2
status: completed
evidence_mode: static-inspection
---

# Board D (V2-RP-2) Alignment Review — cache-write-path design vs contract

(analysis: constraint-verification table with doc:section citations; the four adjudication points +
Q10 decision; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the stated byte-stability fact; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any evidence
beyond reading files and the stated fact (that would exceed your cap and invalidate the receipt).
