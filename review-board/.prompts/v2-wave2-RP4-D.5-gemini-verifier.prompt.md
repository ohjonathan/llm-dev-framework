You are a **gemini D.5 verifier** for the v2 Wave 2 **RP-4** at-rest redaction-exemption fix (G1) —
the G1 delta re-review (round 2). Author family = anthropic (EXCLUDED). Your scope is NARROW
(Template 15) and ADVISORY: confirm the D.2 board reached a sound conclusion on the G1 DELTA and the
deliverable re-certifies strict-P3 over the fix — NOT a fresh full review. Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement. No markdown code fence.
- After the frontmatter, your first content line must be the H1 title (`# ...`). Do NOT put a
  `## Verdict`, a table, or any prose before that H1.
- Do NOT run any shell/bash command. Verify by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

WHAT G1 IS: a hash-pinned, AT-REST-ONLY redaction exemption. T2's hardened scanner is correct at
capture time, but verify-family-dispatch's committed-artifact RE-SCAN tripped on illustrative fake
secrets in 9 historical GLM sidecars that validated clean before the hardening (breaching §8 / §11).
G1 grandfathers each by exact `(path, sha256)` — void on any edit — consulted ONLY by the
committed-file re-scan, never at capture time or on the cache / run-state persist path.

FACTS the meta board already verified with direct-run (you may rely on these — do NOT re-derive):
`bash scripts/verify-lifecycle.sh --mode strict-p3` reports `strict_p3_review_complete`;
`bash scripts/verify-d6-gate.sh --strict-p3` exits 0; the G1 at-rest exemption fixture fail-closes
(same-content-at-non-exempt-path FLAGS, edited-exempt-content FLAGS, capture-time ignores the
registry); a credential-free `verify-all` is clean save the one expected non-green — the
operator-local neuralwatt LIVE PROBE; and `scripts/_lib/route_trust.py`,
`scripts/_lib/run_state_store.py`, plus G1's `scan_text_for_secrets` def body are byte-unchanged.

Verify by READING:
1. Confirm (qualitatively, relying on the facts above) the arbiters are green over the fix —
   lifecycle = strict_p3_review_complete, D.6 gate exit 0 — and the at-rest fixture fail-closes.
2. Read the three D.2 G1-delta board artifacts (`review-board/v2-wave2-RP4-D.2-*.md`) — confirm all
   conclude Approve / Concur.
3. No new merge-blocker: the exemption is at-rest-only (SOLE consumer `scan_committed_artifact` from
   the committed-file re-scan; capture-time / persist path never reach the registry), void-on-edit
   ((path, sha256) key), exactly-pinned to the 9 flagged historical files, and leaves
   `scan_text_for_secrets` byte-unchanged so capture-time detection is unweakened; no historical
   receipt was restamped.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# D.5 Verifier (advisory) — G1 delta (RP-4 at-rest redaction exemption)

(a short check table: Check | Evidence (qualitative — NO hashes/paths) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the facts above; set `evidence_mode: static-inspection` and
use ONLY the `static-inspection` evidence label — do NOT claim any execution-style evidence (it exceeds
your cap and invalidates the receipt). This verifier is advisory.
