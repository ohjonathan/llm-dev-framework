# D.2 code — G1 delta re-review (round 2) — v2-wave2-rp4 (at-rest redaction exemption)

You are the **glm peer** D.2 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use: READ
the files, then emit your verdict to STDOUT. Do NOT write any file.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NO prose
  preamble, NO "I'll read…", NO acknowledgement, NO markdown code fence (no triple-backtick). The
- Read the files SILENTLY. Do NOT emit ANY narration of your process — no "Let me read…", no "Based
  on my audit…", no plan, no step commentary, no "here is my verdict" lead-in. Any such text appearing
  BEFORE the opening `---` frontmatter fence makes the artifact shape-invalid and the dispatch FAILS.
  Your ENTIRE visible reply IS the verdict document; it begins at the `-` of `---`.
  reply IS the document, streamed to stdout.
- Do NOT paste any git SHA, sha256 hash, full fixture path/filename, or any other long (>=40-char)
  unbroken high-entropy token. Do NOT echo long filenames in shell. Report file:line QUALITATIVELY
- Do NOT REPRODUCE a literal secret-key example in your verdict. NEVER write a secret key-name token
  followed by a colon/equals and a value (any `<secret-key-name><colon-or-equals><value>` literal) —
  the attested redaction scan flags it and REJECTS your artifact. Refer to the residual ABSTRACTLY
  ('the illustrative fake-secret comment residual', 'a grandfathered historical key-literal'); show
  NO such literal.
- CONCRETE: a fixture filename WITH a line range (e.g. `some-exemption-fixture.py:120-140`) is itself
  a >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the at-rest
  fixture", "the exemptions registry", "route_redaction"), never name+extension+line-range or a full
  path. (short paths + line numbers are fine; no hashes). Keep prose normal-width.
- Minimal tool use: READ the files below.

This is a **DELTA** re-review of ONE merge-gating fix (G1) on top of the already-approved RP-4
(Wave 2 / T2) slice — NOT a fresh review of the whole slice. G1 adds a hash-pinned, AT-REST-ONLY
redaction exemption so verify-family-dispatch's committed-artifact RE-SCAN stops tripping on
illustrative fake secrets in 9 historical GLM review-prose / stderr sidecars that validated clean
BEFORE T2 hardened the scanner (runbook §8 existing-receipts-validate-unchanged / §11 grandfathering).
Check the G1 delta as written for correctness + completeness.

READ (the G1 delta only):
- `route_redaction` (NEW `load_at_rest_exemptions` + `scan_committed_artifact`; the unchanged
  `scan_text_for_secrets` they delegate to)
- `verify-family-dispatch` (the two committed-file re-scan sites now calling
  `scan_committed_artifact`)
- the exemptions registry (9 path+hash+reason entries)
- the at-rest exemption fixture (the negative fixtures)

PEER CORRECTNESS CHECKLIST:
1. At-rest-only: `scan_committed_artifact` is the SOLE registry consumer, reached ONLY from the
   committed-file re-scan; capture-time and the cache / run-state persist path call the unchanged
   scanner directly and never consult the registry. A new secret cannot be exempted.
2. Void-on-edit: the key is a (path, content-hash) pair; any byte change ⇒ different hash ⇒ full scan.
3. Exactly-pinned: exact (path, hash) equality — no glob / prefix / hash-only fallback; exactly the 9
   flagged historical files, nothing broader.
4. Capture-time unweakened: the base scanner is byte-unchanged, so new output and cache / run-state
   blobs scan as before.
5. Fixtures: the negatives prove same-content-at-non-exempt-path FLAGS, edited-exempt-content FLAGS,
   capture-time ignores the registry.

Known + intended (NOT blockers — do not raise): the 9 exempted files are historical GLM sidecars with
illustrative fake secrets predating the hardened scanner — grandfathering them read-only is the
deliberate §11 remedy; a missing registry file is tolerated BY DESIGN; `route_trust` /
`run_state_store` byte-unchanged is EXPECTED.

Output ONLY the document — reproduce THIS EXACT structure. TWO `---` fences (open AND close); the
H1 comes AFTER the closing `---`; keep it TERSE (short cells, each ≤12 words); the `## Verdict`
heading + bare word come LAST and are MANDATORY — do not run long and omit them.

---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 2
---

# D.2 code — G1 delta re-review (round 2) — V2-RP-4 at-rest exemption

(one TERSE findings table: id | location (SHORT bare name, e.g. `route_redaction`) | severity | authority)

## Verdict

Approve

(the line under `## Verdict` is EXACTLY one bare word — `Approve`/`Concur` when the G1 delta soundly
conforms (at-rest-only, void-on-edit, exactly-pinned, capture-time unweakened) and only
known/intended items remain, or `Request changes` for a GENUINE new blocker + authority.)
