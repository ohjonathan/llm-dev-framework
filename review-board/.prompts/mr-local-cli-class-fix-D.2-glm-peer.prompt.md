# D.2 Point-Fix Correctness Review (peer) — mr-local-cli-class-fix

You are the **glm peer** D.2 reviewer. Author family = anthropic (EXCLUDED).

CRITICAL OUTPUT RULES (failure to follow = rejected, artifact not promoted):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING
  before it — no preamble, no "I will read...", no "Here is my verdict".
- Do NOT wrap your output in a markdown code fence. No ``` anywhere. Output the RAW document only.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.
- Do NOT run shell commands. READ files with your file-reading tool only, and read efficiently
  (the brief first, then only the regions it points at).
- In your document, refer to files QUALITATIVELY (say "the live probe", "the dispatch wrapper",
  "the verifier", "the fixture", "Template 02") and cite approximate regions, not long literal
  tokens. Do NOT reproduce git hashes, sha256 digests, or any long unbroken token.

CONTEXT (facts you may rely on; full evidence in the brief): a two-defect point fix. Defect 1 —
the live probe pinned a qwen model that left the serving catalog, so an advisory-only leg
hard-failed verify-all; the fix updates the default, adds a catalog preflight that SKIPs an
advisory leg when its model is not served, and downgrades provider-side advisory failures to
non-gating WARNs while keeping the attested glm leg hard-failing and keeping framework-side
contract violations fatal on every leg. Defect 2 — a corrupt local opencode data dir made the
LOCAL opencode server print "Unexpected server error" before any upstream request, which the
wrapper classified as upstream server-5xx; the fix adds a new failure class (local-cli-error)
detected from local sqlite/migration signatures BEFORE any HTTP-status pattern, added everywhere
the taxonomy lives (wrapper classifier + its shell allowlist, verifier enum, probe set, fixture
stub matrices, Template 02 prose). The deterministic fixture suite and a live probe run are green
on the fix (author-verified; see the brief).

FINAL-ROUND CONTEXT: since the first peer round, an adversarial reviewer had three blockers
fixed — the local-signature list was tightened to process-local markers only (bare SQL phrases
dropped, with a negative-control fixture case), the handoff template no longer recommends the
retired qwen pin, and the probe now validates a failed advisory receipt with the verifier BEFORE
softening it to a warning (staying fatal on rejection; the attested failed path is already fatal
via its classification). Re-confirm your checklist on the CURRENT file states.

READ (in this order, efficiently):
1. `review-board/mr-local-cli-class-fix-review-brief.md`
2. `examples/model-routing-neuralwatt-opencode-live-probe.py` — docstring, DEFAULT_MODELS,
   is_s6a_attested, fetch_catalog_model_ids, run_probe exit paths, main
3. `scripts/dispatch-family-review.sh` — search for `opencode_dispatch_failure_class`
4. `scripts/verify-family-dispatch.sh` — search for `OPENCODE_FAILURE_CLASSES`

PEER checklist — confirm each (cite qualitatively, e.g. "the classifier branch in the wrapper"):
1. The new class literal is spelled identically in the wrapper classifier, the wrapper shell
   allowlist, the verifier enum, and the probe set.
2. The local-signature check precedes every HTTP-status pattern and its signature list is
   plausibly local-only (sqlite/migration shapes), so genuine upstream failures keep their
   classes.
3. Every framework-side violation path in the probe still returns a fatal status on BOTH legs;
   only provider-side outcomes soften, and only on advisory legs; the attested tuple check is
   exact (family glm AND model glm-5.2).
4. The catalog preflight fails open (unreachable/garbage catalog can only lead to a normal
   dispatch, never a spurious failure) and is consulted only for advisory legs.
5. The brief's residuals are honestly scoped (nothing in the diff contradicts them).

Output ONLY the document, starting with `---` at the very first character:

---
phase: D.2
role: peer
family: glm
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Peer Review — point-fix correctness and completeness

(a findings table: id, location described qualitatively, severity, authority — confirm checklist
items 1-5)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR
Reject — use Approve/Concur if the diff is correct and only the known residuals remain)
