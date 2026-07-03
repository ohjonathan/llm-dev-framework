# B.1 Design Review (adversarial) — v2-wave2-rp4 (Wave-2 cache/run-state secret hygiene)

You are the **glm adversarial** B.1 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use:
READ the files, then emit your verdict to STDOUT. Do NOT write any file.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NO prose
  preamble, NO "I'll read…", NO acknowledgement, NO markdown code fence (no triple-backtick). The
- Read the files SILENTLY. Do NOT emit ANY narration of your process — no "Let me read…", no "Based
  on my audit…", no plan, no step commentary, no "here is my verdict" lead-in. Any such text appearing
  BEFORE the opening `---` frontmatter fence makes the artifact shape-invalid and the dispatch FAILS.
  Your ENTIRE visible reply IS the verdict document; it begins at the `-` of `---`.
  reply IS the document, streamed to stdout.
- Do NOT paste any git SHA, sha256 hash, full fixture path/filename, or any other long (>=40-char)
  unbroken high-entropy token. Do NOT echo long filenames in shell. Report QUALITATIVELY. Keep prose
- Do NOT REPRODUCE a literal secret-key example in your verdict. NEVER write a secret key-name token
  followed by a colon/equals and a value (any `<secret-key-name><colon-or-equals><value>` literal) —
  the attested redaction scan flags it and REJECTS your artifact. Refer to the residual ABSTRACTLY
  ('the no-space api-key comment residual', 'a zero-width-spliced comment-key'); show NO such literal.
- CONCRETE: a fixture filename WITH a line range (e.g. `some-cache-fixture.py:120-140`) is itself a
  >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the expiry
  fixture", "capability_cache", "route_redaction"), never name+extension+line-range or a full path.
  normal-width.
- Minimal tool use: READ the files below; you need not run anything.

This is a **B.1 design review** (not a line audit — that is D.2) of the RP-4 (Wave 2 / T2) deliverable
that extends `route_redaction` secret-hygiene from the route PROFILE (Wave 1) to the capability CACHE
(**Board D**) and RUN-STATE snapshots (**Board A**). Try to find a genuine DESIGN flaw.

READ:
- Design note: `review-board/v2-wave2-RP4-B.1-design.md`
- Code the design describes: `scripts/_lib/route_redaction.py`, `scripts/cli-probe.sh`
- Manifest: `manifest/v2-wave2-RP4.yaml`

BOARD CHARTERS (both apply):
- **Board A (run-state):** no raw secret / secret-bearing endpoint persists into a run-state snapshot;
  the two-ledger wall + C1 integrity gates stay intact (`verify-run-state.sh` g1-g3 still PASS).
  Includes the `#api_key` (no-space comment-key, colon-delimited) no-space + zero-width comment-key residual caught in the run-state
  serialized-bytes scan.
- **Board D (cache):** no raw secret / secret-bearing endpoint persists into the capability cache;
  redaction blocks it fail-closed.

ADVERSARIAL DESIGN QUESTIONS (try to break each):
1. Is there ANY design path where the cache/run-state hygiene extension WEAKENS C1 (g1-g3) or the
   two-ledger wall — e.g. suppresses an existing finding, lowers a threshold, or short-circuits a
   gate?
2. Does the extension mutate or depend on the `route_trust.py` trust predicate
   (`evidence_trust_tier` / effective tier)? It must NOT — hygiene answers "is a secret persisted?"
   only.
3. Can the shared `_scan_secret_key_literals` refactor REGRESS the profile scan or FALSE-POSITIVE on
   `cache_key` / `public_key` / `routing_key` / env-refs (`{env:NAME}`) / model ids / a
   `vault://…#api_key` fragment?
4. Can a secret still SMUGGLE past on either surface — a no-space `#api_key` (no-space comment-key, colon-delimited) literal, a
   zero-width-obfuscated `api<ZWSP>key` (zero-width-spliced), or a secret-bearing endpoint URL?
5. Is the `setsid` process-group fix (#109) sound — could an orphan holding the captured pipe survive
   the perl-absent fallback, or the group-blind degrade path be reached silently?

Known + intended (NOT blockers — do not raise): `route_trust.py` + `run_state_store.py` byte-unchanged
is EXPECTED and CORRECT; the shared-helper refactor is deliberate; `scan_route_profile` `mode` accepts
only `"strict"` by design.

Output ONLY the document — reproduce THIS EXACT structure. TWO `---` fences (open AND close); the
H1 comes AFTER the closing `---`; keep it TERSE (short cells, each ≤12 words); the `## Verdict`
heading + bare word come LAST and are MANDATORY — do not run long and omit them.

---
phase: B.1
role: adversarial
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 1
---

# B.1 Design Review (adversarial) — V2-RP-4 cache/run-state hygiene

(one TERSE findings table: id | location (SHORT bare name, e.g. `route_redaction`) | severity | authority)

## Verdict

Approve

(the line under `## Verdict` is EXACTLY one bare word — `Approve`/`Concur` when it soundly conforms
and only known/intended items remain, or `Request changes` for a GENUINE new blocker + authority.)

