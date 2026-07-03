You are writing an ALIGNMENT review document for the v2 Wave 2 **RP-4** cache/run-state secret-hygiene
diff (D.2 code-correctness lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- After the frontmatter, your first content line must be the H1 title (`# ...`). Do NOT put a
  `## Verdict`, a table, or any prose before that H1.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (the meta board already verified with git): `scripts/_lib/route_trust.py` and
`scripts/_lib/run_state_store.py` are both byte-unchanged vs origin/main. Certification code review,
not a request to change anything.

READ (file reads only):
- `scripts/_lib/route_redaction.py` (the diff — `_scan_secret_key_literals`, `_strip_zero_width`,
  `PROFILE_KV_RE` `#` leading boundary, `scan_text_for_secrets`, `scan_route_profile`)
- `scripts/cli-probe.sh` (the `setsid` process-group fix in the GNU-timeout fallback)
- `examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py`,
  `examples/v2-wave2-rp4-eh3-depth-audit-fixture.py`,
  `examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py`

BOARD CHARTERS the code must satisfy (judge conformance to BOTH):
- **Board A (run-state):** no raw secret / secret-bearing endpoint persists into a run-state snapshot;
  the two-ledger wall + C1 gates stay intact (`verify-run-state.sh` g1-g3 still PASS). Includes the
  `#api_key:` no-space + zero-width comment-key residual in the run-state serialized-bytes scan.
- **Board D (cache):** no raw secret / secret-bearing endpoint persists into the capability cache;
  redaction blocks it fail-closed.

ALIGNMENT lens — does the code AS WRITTEN conform to the charters?
1. Comment-key coverage: `PROFILE_KV_RE` `#` leading boundary captures no-space `#api_key: <literal>`;
   a `vault://…#api_key` fragment stays clean (no `:`/`=`+value tail).
2. Zero-width de-obfuscation: `_strip_zero_width` (explicit set + Unicode `Cf`) applied at the entry of
   `scan_text_for_secrets`, per-line in the shared/profile scan, and in `_is_profile_secret_key`.
3. Additivity: the shared `_scan_secret_key_literals` is one source of truth across
   `scan_route_profile` + `scan_text_for_secrets`; it only ADDS findings, never lowers a threshold, and
   preserves frozen profile semantics.
4. No false positive: `cache_key` / `public_key` / `routing_key` / `primary_key`, env-refs, redaction
   markers, model ids, safe digests, public URLs stay clean.
5. Process-group kill: the perl-absent fallback runs the bounded command as a new process-group LEADER
   via `setsid` and signals the whole group (TERM → grace → KILL); group-blind `-k` only when BOTH
   perl AND setsid are absent.
6. C1 not weakened: `scan_text_for_secrets` / `validate_structured_redaction` signatures + semantics
   stay backward-compatible so `run_state_store.py` needs no change.
7. Flag any deviation citing file:line / charter authority.

Known + intended (do NOT raise): `route_trust.py` + `run_state_store.py` byte-unchanged is EXPECTED;
the shared-helper refactor is deliberate; `scan_route_profile` `mode` accepts only `"strict"` by
design.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# Board A+D (RP-4) Alignment Review — code correctness vs charters

(analysis: constraint-verification table with file:line / charter citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the byte-stability fact above; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
execution-style evidence (it exceeds your cap and invalidates the receipt).
