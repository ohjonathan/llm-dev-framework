# D.2 Code Correctness Review (peer) — v2-wave2-rp4 (cache/run-state secret hygiene)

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
  ('the no-space api-key comment residual', 'a zero-width-spliced comment-key'); show NO such literal.
- CONCRETE: a fixture filename WITH a line range (e.g. `some-cache-fixture.py:120-140`) is itself a
  >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the expiry
  fixture", "capability_cache", "route_redaction"), never name+extension+line-range or a full path.
  (short paths + line numbers are fine; no hashes). Keep prose normal-width.
- Minimal tool use: READ the files below.

This is a **D.2 line-level correctness audit** of the RP-4 (Wave 2 / T2) diff that extends
`route_redaction` secret-hygiene to the capability CACHE (**Board D**) and RUN-STATE snapshots
(**Board A**), hardens the comment-key residual, folds EH-3, and closes the #109 cli-probe orphan-pipe
residual. Check the code as written for correctness + completeness.

READ:
- `scripts/_lib/route_redaction.py` (the diff — `_scan_secret_key_literals`, `_strip_zero_width`,
  `PROFILE_KV_RE` `#` leading boundary, `scan_text_for_secrets`, `scan_route_profile`)
- `scripts/cli-probe.sh` (the `setsid` process-group fix in the GNU-timeout fallback)
- `examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py`,
  `examples/v2-wave2-rp4-eh3-depth-audit-fixture.py`,
  `examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py`

BOARD CHARTERS (both apply):
- **Board A (run-state):** no raw secret / secret-bearing endpoint persists into a run-state snapshot;
  the two-ledger wall + C1 gates stay intact (`verify-run-state.sh` g1-g3 still PASS). Includes the
  `#api_key` (no-space comment-key, colon-delimited) no-space + zero-width comment-key residual in the run-state serialized-bytes scan.
- **Board D (cache):** no raw secret / secret-bearing endpoint persists into the capability cache;
  redaction blocks it fail-closed.

PEER CORRECTNESS CHECKLIST:
1. Comment-key: `PROFILE_KV_RE` `#` leading boundary captures no-space `#api_key (colon-delimited) <literal>`; a
   `vault://…#api_key` fragment stays clean (no `:`/`=`+value tail).
2. Zero-width: `_strip_zero_width` (explicit set + Unicode `Cf`) applied at the entry of
   `scan_text_for_secrets`, per-line in the shared/profile scan, and in `_is_profile_secret_key`; no
   `api<X>key:` splice evades normalization.
3. Additivity: the shared `_scan_secret_key_literals` is one source of truth across
   `scan_route_profile` + `scan_text_for_secrets`; it only ADDS findings; frozen profile semantics
   (to-EOL value capture, scan-all-pairs, flow-scalar trim, inline-comment trim, env-ref allowance)
   preserved. No regression vs the Wave-1 profile scan.
4. No false positive: `cache_key` / `public_key` / `routing_key` / `primary_key`, env-refs, redaction
   markers, model ids, safe digests, public URLs stay clean.
5. Process-group kill: the perl-absent fallback runs the bounded command as a new process-group LEADER
   via `setsid` and signals the whole group (TERM → grace → KILL); group-blind `-k` only when BOTH
   perl AND setsid are absent.

Known + intended (NOT blockers — do not raise): `route_trust.py` + `run_state_store.py` byte-unchanged
is EXPECTED; the shared-helper refactor is deliberate; `scan_route_profile` `mode` accepts only
`"strict"` by design.

Output ONLY the document — reproduce THIS EXACT structure. TWO `---` fences (open AND close); the
H1 comes AFTER the closing `---`; keep it TERSE (short cells, each ≤12 words); the `## Verdict`
heading + bare word come LAST and are MANDATORY — do not run long and omit them.

---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 1
---

# D.2 Code Correctness Review (peer) — V2-RP-4 cache/run-state hygiene

(one TERSE findings table: id | location (SHORT bare name, e.g. `route_redaction`) | severity | authority)

## Verdict

Approve

(the line under `## Verdict` is EXACTLY one bare word — `Approve`/`Concur` when it soundly conforms
and only known/intended items remain, or `Request changes` for a GENUINE new blocker + authority.)

