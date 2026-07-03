You are writing a D.5 VERIFIER document for the V2-RP-2 (v2 Wave 2) durable **capability-cache
write-path** strict-P3 board (advisory, static-inspection lens). Pure text generation. Your scope is
NARROW: confirm the B.1 + D.2 boards reached a sound conclusion and no new merge-blocker was
surfaced — NOT a fresh full review.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement. After the closing `---`, the FIRST content line
  is the H1 title (`# ...`); no `## Verdict`, table, or prose before that H1.
- Do NOT run any shell/bash command. Verify by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACTS you may rely on (already verified for you): the frozen
`manifest/capability-record.schema.yaml` is byte-unchanged vs origin/main (git diff empty), and the
capability verifier (`scripts/verify-capability.sh`, whose leg 8 drives all five
`examples/v2-wave2-rp2-*` fixtures) passes green. Treat these as verified; do not re-run them.

Verify by READING:
1. Confirm (qualitatively) the frozen schema is byte-stable and the verifier is green (the facts
   above).
2. Read the six B.1 + D.2 board artifacts (`review-board/v2-wave2-RP2-B.1-*.md` and `…-D.2-*.md`) —
   confirm all conclude Approve/Concur, and that any D.4 fix-summary
   (`review-board/v2-wave2-RP2-D.4-fix-summary.md`, if present) closes every D.3 blocker. If there was
   no D.3 blocker, confirm the shipped code stands.
3. No new merge-blocker: the four B.1 adjudication points (file-store vs SQLite; whole-body hash;
   self-derived fingerprint; captured_at/expiry provenance) were surfaced HONESTLY and adjudicated —
   they are not defects. The Board-D charter (cache never evidence, never promotes trust; SC-2 on the
   durable cache; SC-9 identity looked-up; no raw secrets) is upheld by the board conclusions.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: gemini
deliverable_id: v2-wave2-rp2
status: completed
evidence_mode: static-inspection
---

# D.5 Verifier — V2-RP-2 capability-cache write-path

(a short check table: Check | Evidence (qualitative) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve when the schema is byte-unchanged, the verifier is green, the boards concluded Approve, and
no new blocker was surfaced)

Evidence note: you verified by READING + the stated facts; use ONLY a static-inspection-style evidence
label. This verdict is ADVISORY — do NOT claim any evidence beyond reading files and the stated facts
(that would exceed your cap and invalidate the receipt).
