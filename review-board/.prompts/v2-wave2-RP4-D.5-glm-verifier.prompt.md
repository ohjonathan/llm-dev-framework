# D.5 Verifier — v2-wave2-rp4 (Wave-2 cache/run-state secret hygiene)

You are a **glm D.5 verifier** for the RP-4 (Wave 2 / T2) cache/run-state secret-hygiene deliverable.
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the B.1 + D.2 boards
reached a sound conclusion and that the deliverable certifies — NOT a fresh full review. Minimal tool
use: READ the artifacts, then emit your verdict to STDOUT. Do NOT write any file.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of the `---` frontmatter). No preamble, no
  "I'll read…", no "Here is my verdict". No markdown code fence (no triple-backtick). The reply IS the
- Read the files SILENTLY. Do NOT emit ANY narration of your process — no "Let me read…", no "Based
  on my audit…", no plan, no step commentary, no "here is my verdict" lead-in. Any such text appearing
  BEFORE the opening `---` frontmatter fence makes the artifact shape-invalid and the dispatch FAILS.
  Your ENTIRE visible reply IS the verdict document; it begins at the `-` of `---`.
  document, streamed to stdout.
- REDACTION SAFETY: do NOT run the fixture/gate scripts (they name high-entropy fixture filenames in
  the transcript that trip the attested-route redaction scanner). Verify by READING only. Do NOT paste
  any git SHA, sha256 hash, full fixture path/filename, or any other long (>=40-char) unbroken token.
- BREVITY IS MANDATORY: keep the ENTIRE artifact SHORT. Each check-table cell is ONE short phrase
  (≤12 words) — NEVER a paragraph or a long slash-joined list. The `## Verdict` heading + bare word
  come LAST and are MANDATORY; if you write long prose you run out and OMIT them → dispatch FAILS.
- Do NOT REPRODUCE a literal secret-key example in your verdict. NEVER write a secret key-name token
  followed by a colon/equals and a value (any `<secret-key-name><colon-or-equals><value>` literal) —
  the attested redaction scan flags it and REJECTS your artifact. Refer to the residual ABSTRACTLY
  ('the no-space api-key comment residual', 'a zero-width-spliced comment-key'); show NO such literal.
- CONCRETE: a fixture filename WITH a line range (e.g. `some-cache-fixture.py:120-140`) is itself a
  >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the expiry
  fixture", "capability_cache", "route_redaction"), never name+extension+line-range or a full path.
  Report QUALITATIVELY ("diff is empty", "the negative fixtures fail-closed", "g1-g3 PASS"). Keep prose
  normal-width. No long-filename shell echoes.

ORCHESTRATOR-PREFLIGHT FACTS you may rely on (already verified by the meta board with direct-run):
`scripts/_lib/route_trust.py` and `scripts/_lib/run_state_store.py` are byte-unchanged vs origin/main
(git diff empty each); the RP-4 negative fixtures (cache/run-state hygiene, EH-3 depth-audit, cli-probe
bounded-completion) are fail-closed and pass green; and `bash scripts/verify-run-state.sh` (C1 gates
g1-g3 + SC-6/SC-7) PASSES. Treat these as verified; do NOT re-run them.

Verify by READING:
1. The two scope-locks are byte-stable + the C1 gates g1-g3 hold (orchestrator-preflight above —
   confirm qualitatively). Hygiene did NOT weaken C1.
2. Read the six B.1 + D.2 board artifacts (`review-board/v2-wave2-RP4-B.1-*.md` and `…-D.2-*.md`) —
   confirm all conclude Approve / Concur.
3. No new merge-blocker: the negative fixtures fail-closed (the `#api_key` (no-space comment-key, colon-delimited) no-space + zero-width
   comment-key residual blocked on the run-state surface; cache secret/endpoint blocked); the shared
   `_scan_secret_key_literals` refactor is additive (no regression / no false positive); the #109
   cli-probe process-group fix reaps the orphan; regressions clean.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 1
---

# D.5 Verifier — RP-4 cache/run-state secret hygiene

(a short check table: Check | Evidence (qualitative — NO hashes/paths) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve when the scope-locks are byte-unchanged, the fixtures fail-closed, g1-g3 PASS, and no new
blocker was surfaced)
