# D.5 Verifier — G1 delta re-review (round 2) — v2-wave2-rp4 (at-rest redaction exemption)

You are a **codex D.5 verifier** for the RP-4 (Wave 2 / T2) at-rest redaction-exemption fix (G1).
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the D.2 board
reached a sound conclusion on the G1 DELTA and that the deliverable re-certifies strict-P3 over the
fix — NOT a fresh full review.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of the `---` frontmatter). No preamble, no
  "I'll read…", no "Here is my verdict". No markdown code fence (no triple-backtick). The reply IS the
  document.
- REDACTION SAFETY: do NOT paste any git SHA, sha256 hash, full fixture path/filename, or any other
  long (>=40-char) unbroken token. Report results QUALITATIVELY ("lifecycle = strict_p3_review_complete",
  "D.6 gate exit 0", "the at-rest fixture fail-closes", "verify-all clean bar the live probe"). Keep
  prose normal-width.

WHAT G1 IS: a hash-pinned, AT-REST-ONLY redaction exemption. T2's hardened scanner is correct at
capture time, but verify-family-dispatch's committed-artifact RE-SCAN tripped on illustrative fake
secrets in 9 historical GLM sidecars that validated clean before the hardening (breaching §8 / §11).
G1 grandfathers each by exact `(path, sha256)` — void on any edit — consulted ONLY by the
committed-file re-scan, never at capture time or on the cache / run-state persist path.

Verify (evidence cap = direct-run — you MAY run the arbiters; keep results qualitative, do not echo
long fixture filenames / hashes):
1. **Arbiters green over the fix:** `bash scripts/verify-lifecycle.sh --mode strict-p3` reports
   `strict_p3_review_complete`; `bash scripts/verify-d6-gate.sh --strict-p3` exits 0.
2. **The G1 negative fixture fail-closes:** the at-rest exemption fixture proves (a) identical content
   at a NON-exempt path still FLAGS; (b) an exempt path with EDITED content (different sha) FLAGS
   (void-on-edit); (c) the capture-time path ignores the registry.
3. **Credential-free `verify-all` is clean** on this branch save the one expected non-green — the
   operator-local neuralwatt LIVE PROBE (no credentials in this environment). No route-redaction
   violations remain on the 4 historical bundles.
4. **D.2 delta conclusion holds:** read the three D.2 G1-delta board artifacts
   (`review-board/v2-wave2-RP4-D.2-*.md`) — confirm all conclude Approve / Concur, and that the
   exemption is at-rest-only, void-on-edit, exactly-pinned to the 9 files, and leaves
   `scan_text_for_secrets` byte-unchanged (capture-time detection unweakened).

ORCHESTRATOR-PREFLIGHT FACTS you may rely on (already verified by the meta board with direct-run):
`scripts/_lib/route_trust.py` and `scripts/_lib/run_state_store.py` are byte-unchanged vs origin/main,
and G1's `scan_text_for_secrets` def body is byte-unchanged vs its parent. Treat these as verified;
you may confirm but need not re-derive.

Output ONLY the document, starting with `---`:

---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# D.5 Verifier — G1 delta (RP-4 at-rest redaction exemption)

(a short check table: Check | Evidence (qualitative — NO hashes/paths) | Result)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve when the arbiters are green (lifecycle strict_p3_review_complete, D.6 gate exit 0), the
at-rest fixture fail-closes, verify-all is clean bar the live probe, and the D.2 delta board concludes
Approve/Concur)
