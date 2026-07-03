You are writing an ALIGNMENT review document for the v2 Wave 2 **RP-4** cache/run-state secret-hygiene
deliverable (B.1 design lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- After the frontmatter, your first content line must be the H1 title (`# ...`). Do NOT put a
  `## Verdict`, a table, or any prose before that H1.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (the meta board already verified with git): `scripts/_lib/route_trust.py` and
`scripts/_lib/run_state_store.py` are both byte-unchanged vs origin/main. This is a design review, not
a request to change anything.

READ (file reads only):
- Design note: `review-board/v2-wave2-RP4-B.1-design.md`
- Code the design describes: `scripts/_lib/route_redaction.py`, `scripts/cli-probe.sh`
- Manifest: `manifest/v2-wave2-RP4.yaml`

BOARD CHARTERS this design must satisfy (judge conformance to BOTH):
- **Board A (run-state):** no raw secret / secret-bearing endpoint persists into a run-state snapshot;
  the two-ledger wall + C1 integrity gates stay intact (`verify-run-state.sh` g1-g3 still PASS).
  Includes the `#api_key:` no-space + zero-width comment-key residual caught in the run-state
  serialized-bytes scan.
- **Board D (cache):** no raw secret / secret-bearing endpoint persists into the capability cache;
  redaction blocks it fail-closed.

ALIGNMENT lens — does the design conform to the charters + invariants?
1. The extension reuses the SAME detector C1 trusts (additive by construction) — it can only reveal a
   hidden secret, never suppress a finding or lower a threshold.
2. The `_scan_secret_key_literals` refactor is a single source of truth across `scan_route_profile` +
   `scan_text_for_secrets`; no regression, no false positive on `cache_key` / `public_key` /
   `routing_key` / env-refs / model ids.
3. Comment-key coverage: no-space `#` leading boundary + `_strip_zero_width` for the `api<ZWSP>key:`
   sibling; a `vault://…#api_key` fragment stays clean (no `:`/`=`+value tail).
4. The `route_trust.py` trust predicate is untouched (hygiene never derives/mutates
   `evidence_trust_tier`); `run_state_store.py` is byte-unchanged.
5. The `cli-probe.sh` `setsid` process-group fix (#109) signals the whole group in the perl-absent
   fallback (perl PRIMARY unchanged); degrades to group-blind only when BOTH perl AND setsid are
   absent.
6. EH-3 depth-audit pins (entropy / decode-suppression / URL-query / endpoint-origin / adversarial
   false-negatives) are guarded.
7. Flag any deviation citing doc:section / charter authority.

Known + intended (do NOT raise): `route_trust.py` + `run_state_store.py` byte-unchanged is EXPECTED;
the shared-helper refactor is deliberate; `scan_route_profile` `mode` accepts only `"strict"` by
design.

Output ONLY the document, starting with `---`:

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# Board A+D (RP-4) Alignment Review — design-vs-charters

(analysis: constraint-verification table with doc:section / charter citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the byte-stability fact above; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
execution-style evidence (it exceeds your cap and invalidates the receipt).
