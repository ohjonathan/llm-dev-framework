# D.2 Code Correctness Review (alignment) — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **glm alignment** D.2 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use:
READ the files, then emit your verdict to stdout.

OUTPUT DISCIPLINE (failure = rejected):
- Your FIRST output character MUST be `-` (start of the YAML frontmatter). NO prose preamble, NO
  acknowledgement, NO ``` code fence anywhere.
- Read the files SILENTLY. Do NOT emit ANY narration of your process — no "Let me read…", no "Based
  on my audit…", no plan, no step commentary, no "here is my verdict" lead-in. Any such text appearing
  BEFORE the opening `---` frontmatter fence makes the artifact shape-invalid and the dispatch FAILS.
  Your ENTIRE visible reply IS the verdict document; it begins at the `-` of `---`.
- Emit the verdict to STDOUT. Write NO file.
- Do NOT emit ANY unbroken token ≥40 chars. This INCLUDES a full fixture filename with a line
  range — e.g. NEVER write `v2-wave2-rp2-cache-...-fixture.py:120-140` (it exceeds 40 chars and the
  attested-tier redaction scan REJECTS the whole artifact). Cite files by a SHORT bare name only
  ("the expiry fixture", "capability_cache", "route_redaction", "the write path"); never paste a git
  SHA, a sha256 hex digest, a capture-id, or a full path. Report locations qualitatively.
- Minimal tool use: READ the files, then emit the verdict.

This is a **D.2 line-level correctness audit** of the V2-RP-2 durable capability-cache WRITE PATH +
READ-BACK, on the ALIGNMENT lens: does the code AS WRITTEN conform to the Board-D charter + the C1
store discipline? The frozen `manifest/capability-record.schema.yaml` is byte-unchanged — do NOT
propose edits to it.

READ:
- `scripts/_lib/capability_cache.py` (the write-path module — the core artifact).
- `scripts/model-capability-assess.py` (CLI wiring: `--write-cache`, `load_capability_cache`, the
  `CapabilityCache(...).write(record)` loop over the sanitized `capability_records`).
- `examples/v2-wave2-rp2-*.py` (the five fixtures) + `scripts/verify-capability.sh` (leg 8).
- `scripts/_lib/run_state_store.py` (the C1 store the cache mirrors) +
  `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen record + §3 hard wall).

ALIGNMENT checklist — confirm each conforms, cite file:line / doc:section authority:
1. The cache NEVER becomes evidence and NEVER promotes trust — NO receipt-inventory import, NO
   `evidence_trust_tier` WRITE target (skeleton-matched, never the literal write).
2. SC-2 firewall (`scan_record_body`) rejects a forbidden tier / strict-P3 key at any depth
   (skeleton-normalized, mirroring `run_state_store._normalize_key`) AND a raw secret, fail-closed,
   BEFORE any body or index line is written.
3. Identity looked-up not parsed (SC-9): `normalize_route_key` keys on the typed 5-tuple; `model_id`
   is never split; an extra/missing route_key field is rejected.
4. No raw secrets: body run through the framework secret scanner before persist.
5. Content address mirrors the C1 discipline: `json.dumps(sort_keys=True, separators=(",",":"),
   ensure_ascii=False)`, UTF-8, no trailing newline; `_load_verified_body` re-hashes raw AND canonical
   on read-back.
6. Append-only: body written once (only if absent), atomically; only APPENDS to `index.jsonl`;
   nothing mutated/deleted. NO `sqlite3.connect` anywhere (EH-4 closure).
7. Q10 read-time invalidation: `lookup` misses on `now >= expiry` OR fingerprint drift, returns the
   freshest valid entry, skips a tampered body.

Confirm the five fixtures fail-closed (each asserts the reject path). Flag any deviation citing
file:line + authority.

Output ONLY the document, reproducing THIS EXACT structure. The frontmatter is TWO `---` fence lines —
one BEFORE the keys and one AFTER (a line that is exactly `---`) — then a blank line, then the `# ` H1.
Do NOT omit the closing `---` fence. Nothing before the first `---`; nothing after the verdict word's
paragraph.

---
phase: D.2
role: alignment
family: glm
deliverable_id: v2-wave2-rp2
status: completed
round: 1
---

# D.2 Code Correctness Review (alignment) — V2-RP-2 capability-cache write-path

(one findings table: columns id | location (short, e.g. `capability_cache:97`) | severity | authority)

## Verdict

Approve

(the line under `## Verdict` is EXACTLY one bare word — `Approve` or `Concur` when the code conforms and
the fixtures fail-closed, or `Request changes` for a GENUINE new correctness/charter blocker — then one
short paragraph of justification.)
