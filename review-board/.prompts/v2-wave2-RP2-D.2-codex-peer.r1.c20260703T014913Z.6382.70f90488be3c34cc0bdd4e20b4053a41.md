# D.2 Code Correctness Review (peer) — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **codex peer** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a **D.2 line-level correctness audit** of the V2-RP-2 durable capability-cache WRITE PATH +
READ-BACK. Audit the code AS WRITTEN for correctness + the Board-D charter. The frozen
`manifest/capability-record.schema.yaml` is byte-unchanged — EXPECTED and CORRECT; do NOT propose
edits to it.

FILES UNDER REVIEW:
- `scripts/_lib/capability_cache.py` (the write-path module — the core artifact).
- `scripts/model-capability-assess.py` — the CLI wiring: `--write-cache`, `load_capability_cache`,
  and the `CapabilityCache(...).write(record)` loop over `sanitized["capability_records"]`.
- `examples/v2-wave2-rp2-*.py` — the five fixtures (SC-2 no-promote, SC-9 identity-lookup, no-secrets
  write-gate, Q10 expiry/invalidation, EH-4 run-state gate-edges).
- `scripts/verify-capability.sh` (leg 8 runs the five fixtures).
REFERENCE (READ-ONLY, do not edit): `scripts/_lib/run_state_store.py` (the C1 store whose
canonicalization + `_normalize_key` skeleton the cache mirrors),
`docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen W0-L3 record + §3 hard wall).

BOARD-D CHARTER (re-assert on the code — these are the correctness invariants):
1. The capability cache NEVER becomes evidence and NEVER promotes trust — NO receipt-inventory import,
   NO `evidence_trust_tier` WRITE target (the SC-2 grep must be `eq:0`; the code matches on the
   skeleton, never the literal write).
2. SC-2 re-asserted on the DURABLE cache: `scan_record_body` rejects a forbidden tier / strict-P3 key
   at any depth (skeleton-normalized) AND a raw secret via the framework scanner, fail-closed, BEFORE
   any body or index line is written.
3. Identity looked-up not parsed (SC-9): `normalize_route_key` / `route_key_fingerprint` /
   `lookup` key on the typed 5-tuple; `model_id` is never `.split(...)`/parsed to derive a field; an
   extra or missing route_key field is rejected.
4. No raw secrets in the cache.

CORRECTNESS CHECKLIST (try to break each):
1. **SC-2 firewall ordering** — is `scan_record_body` called before any `os.replace` /
   `_append_index`? Can a forbidden-key or secret body ever leave a body file or index line behind?
2. **Skeleton normalization** — does `_normalize_key` (NFKC + lowercase + strip non-alnum) truly
   collapse `evidenceTrustTier`, `evidence.trust.tier`, spaced/zero-width variants to the forbidden
   skeleton? Any bypass?
3. **Content address / canonicalization** — `canonical_record_bytes` = `json.dumps(sort_keys=True,
   separators=(",",":"), ensure_ascii=False).encode("utf-8")`, no trailing newline (byte-identical to
   the C1 discipline). Is the read-back double-check (`_load_verified_body`: raw re-hash AND canonical
   re-hash) correct — does a non-canonical or tampered on-disk body get skipped, never returned?
4. **Append-only** — `write_record` writes the body once (only if absent) atomically (temp +
   `os.replace`) and only APPENDS to `index.jsonl`; nothing mutates or deletes. Any code path that
   overwrites/deletes a body or rewrites the index?
5. **No `sqlite3.connect`** — `grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py` is `0`
   (EH-4 raw-connect closure: no database, nothing to seal).
6. **Q10 read-time invalidation** — `lookup` returns the freshest VALID entry: miss iff
   `now >= expiry` OR `route_key_fingerprint != current`; freshest by `(captured_at, seq)`; a
   `ContentAddressMismatch` body is skipped (not returned), a superseded valid entry still can be.
7. **SC-9 route_key** — `normalize_route_key` rejects a non-dict, an extra key, a missing/empty field;
   `route_key_fingerprint` derives only from the typed tuple.
8. **CLI wiring** — `--write-cache` persists only `sanitized["capability_records"]` (already
   sanitized) through `cache.write`, which re-runs the SC-2 firewall; no raw/unsanitized path.

Confirm the five fixtures actually fail-closed (each asserts the reject path and exits non-zero on
regression). You MAY inspect files / run git / run the fixtures (direct-run evidence allowed).

Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`, `role: peer`, `family: codex`,
`deliverable_id: v2-wave2-rp2`, `status: completed`), H1 title, a findings table (id, file:line,
severity, authority), then a `## Verdict` heading whose first non-blank line is exactly `Approve` (the
code is correct and honors the charter; the fixtures fail-closed) or `Request changes` (a GENUINE new
correctness blocker — id + file:line + authority + required action).
