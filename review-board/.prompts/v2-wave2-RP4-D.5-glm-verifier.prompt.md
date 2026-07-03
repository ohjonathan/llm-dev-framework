# D.5 Verifier — G1 delta re-review (round 2) — v2-wave2-rp4 (at-rest redaction exemption)

You are a **glm D.5 verifier** for the RP-4 (Wave 2 / T2) at-rest redaction-exemption fix (G1).
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the D.2 board
reached a sound conclusion on the G1 DELTA and that the deliverable re-certifies strict-P3 over the
fix — NOT a fresh full review. Minimal tool use: READ the artifacts, then emit your verdict to
STDOUT. Do NOT write any file.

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
  ('the illustrative fake-secret comment residual', 'a grandfathered historical key-literal'); show
  NO such literal.
- CONCRETE: a fixture filename WITH a line range (e.g. `some-exemption-fixture.py:120-140`) is itself
  a >=40-char token and REJECTS the artifact. Cite files by a SHORT bare name only ("the at-rest
  fixture", "the exemptions registry", "route_redaction"), never name+extension+line-range or a full
  path. Report QUALITATIVELY ("lifecycle = strict_p3_review_complete", "D.6 gate exit 0", "the at-rest
  fixture fail-closes"). Keep prose normal-width. No long-filename shell echoes.

WHAT G1 IS: a hash-pinned, AT-REST-ONLY redaction exemption. T2's hardened scanner is correct at
capture time, but verify-family-dispatch's committed-artifact RE-SCAN tripped on illustrative fake
secrets in 9 historical GLM sidecars that validated clean before the hardening (breaching §8 / §11).
G1 grandfathers each by an exact (path, content-hash) pair — void on any edit — consulted ONLY by the
committed-file re-scan, never at capture time or on the cache / run-state persist path.

ORCHESTRATOR-PREFLIGHT FACTS you may rely on (already verified by the meta board with direct-run;
do NOT re-run): `verify-lifecycle --mode strict-p3` reports `strict_p3_review_complete`;
`verify-d6-gate --strict-p3` exits 0; the G1 at-rest exemption fixture fail-closes
(same-content-at-non-exempt-path FLAGS, edited-exempt-content FLAGS, capture-time ignores the
registry); a credential-free `verify-all` is clean save the one expected non-green — the
operator-local live probe; and `route_trust`, `run_state_store`, plus G1's base scanner def body are
byte-unchanged.

Verify by READING:
1. The arbiters are green over the fix (lifecycle strict_p3_review_complete, D.6 gate exit 0) and the
   at-rest fixture fail-closes — confirm qualitatively from the preflight facts.
2. Read the three D.2 G1-delta board artifacts (`review-board/v2-wave2-RP4-D.2-*.md`) — confirm all
   conclude Approve / Concur.
3. No new merge-blocker: the exemption is at-rest-only (sole consumer from the committed-file
   re-scan; capture-time / persist path never reach the registry), void-on-edit, exactly-pinned to the
   9 flagged files, base scanner byte-unchanged; no historical receipt restamped.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 2
---

# D.5 Verifier — G1 delta (RP-4 at-rest redaction exemption)

(a short check table: Check | Evidence (qualitative — NO hashes/paths) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve when the arbiters are green, the at-rest fixture fail-closes, verify-all is clean bar the
live probe, and the D.2 delta board concludes Approve/Concur)
