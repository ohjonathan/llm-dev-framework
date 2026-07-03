# D.5 Verifier — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **glm verifier** for the V2-RP-2 durable capability-cache write-path strict-P3 board.
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the B.1 + D.2 boards
reached a sound conclusion and that the deliverable certifies — NOT a fresh full review.

OUTPUT DISCIPLINE (failure = rejected):
- Your FIRST output character MUST be `-` (start of the YAML frontmatter). NO prose preamble, NO
- Read the files SILENTLY. Do NOT emit ANY narration of your process — no "Let me read…", no "Based
  on my audit…", no plan, no step commentary, no "here is my verdict" lead-in. Any such text appearing
  BEFORE the opening `---` frontmatter fence makes the artifact shape-invalid and the dispatch FAILS.
  Your ENTIRE visible reply IS the verdict document; it begins at the `-` of `---`.
  "I'll read…", NO "Here is my verdict", NO ``` code fence anywhere. The reply IS the document.
- The frontmatter is TWO `---` lines: one BEFORE the keys and one AFTER (a line that is exactly
  `---`), THEN a blank line, THEN the `# ` H1. NEVER omit the CLOSING `---` fence — an unclosed
  frontmatter is shape-invalid and the dispatch FAILS.
- Do NOT run shell commands. Verify by READING only. (Running the verifier script names a high-entropy
  fixture filename in the transcript that trips the attested-route redaction scanner.)
- REDACTION SAFETY: do NOT paste any git SHA, sha256 hash, full fixture path/filename, or any other
  unbroken token ≥40 chars. Report results QUALITATIVELY ("the frozen schema diff is empty", "the
- CONCRETE: a fixture filename WITH a line range (e.g. `some-cache-fixture.py:120-140`) is itself a
  >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the expiry
  fixture", "capability_cache", "route_redaction"), never name+extension+line-range or a full path.
- BREVITY IS MANDATORY: keep the ENTIRE artifact SHORT. Each check-table Evidence cell is ONE short
  phrase (≤12 words) — NEVER a paragraph, NEVER a long slash-joined list like `a/b/c/d/e`. The
  `## Verdict` heading and its bare verdict word come LAST and are MANDATORY; if you write long prose
  you will run out of room and OMIT the verdict → the dispatch FAILS. Write a terse ≤5-row table, then
  immediately the `## Verdict` heading and the bare word.
  capability verifier passes green", "the five negative fixtures fail-closed"). Keep prose
  normal-width.

FACTS you may rely on (already verified by the orchestrator with direct-run): the frozen
`manifest/capability-record.schema.yaml` is byte-unchanged vs origin/main (git diff empty), and the
capability verifier (`scripts/verify-capability.sh`, whose leg 8 drives all five
`examples/v2-wave2-rp2-*` fixtures — SC-2 no-promote, SC-9 identity-lookup, no-secrets write-gate, Q10
expiry/invalidation, EH-4 run-state gate-edges) passes green. Treat these as verified; do not re-run
them.

Verify by READING:
1. Confirm (qualitatively) the frozen schema is byte-stable and the verifier is green (the facts
   above), and the five negative fixtures fail-closed.
2. Read the six B.1 + D.2 board artifacts (`review-board/v2-wave2-RP2-B.1-*.md` and `…-D.2-*.md`) —
   confirm all conclude Approve/Concur, and that any D.4 fix-summary
   (`review-board/v2-wave2-RP2-D.4-fix-summary.md`, if present) closes every D.3 blocker. If there was
   no D.3 blocker, confirm the shipped code stands.
3. No new merge-blocker: the four B.1 adjudication points (file-store vs SQLite; whole-body hash;
   self-derived fingerprint; captured_at/expiry provenance) were surfaced HONESTLY and adjudicated —
   they are not defects. The Board-D charter (cache never evidence, never promotes trust; SC-2 on the
   durable cache; SC-9 identity looked-up; no raw secrets) is upheld.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave2-rp2
status: completed
round: 1
---

# D.5 Verifier — V2-RP-2 capability-cache write-path

(a short check table: Check | Evidence (qualitative — NO hashes/paths) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve when the frozen schema is byte-unchanged, the verifier is green, the boards concluded
Approve, and no new blocker was surfaced)
