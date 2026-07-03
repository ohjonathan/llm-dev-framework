You are writing an ALIGNMENT review document for the **mr-local-cli-class-fix** point-fix diff
(D.2 lens). Author family = anthropic (EXCLUDED). This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING
  before it — no narration, no acknowledgement.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACTS you may rely on (already verified by the author with the deterministic fixture suite and a
live probe run; reproductions and full evidence are in the brief):
- The deterministic opencode fixture suite passes at both the base and the fix commit in a clean
  clone, including three new local-cli-error cases.
- The live probe passes end-to-end with a fresh opencode data dir (glm attested + S6a sidecar,
  qwen leg completed with the new default model), and correctly reports local-cli-error against a
  corrupt data dir.

FINAL-ROUND CONTEXT: codex adversarial rounds raised three blockers, all since fixed on this
branch: the local-signature regex was tightened to process-local markers only (bare SQL phrases
dropped, negative-control fixture case added); Template 02's S4a tuple/example no longer
recommend the retired Qwen pin (now qwen3.5-397b with a dynamic-catalog warning); and the probe
now verifier-validates a failed ADVISORY receipt BEFORE softening it to a WARN, staying fatal on
rejection (the attested failed path is already fatal via its classification and intentionally
does not consult the verifier — see the brief). Your earlier approvals predate the last edit —
re-check the advisory-softening axis against the current probe state and re-confirm the other
axes still hold.

READ (file reads only):
- `review-board/mr-local-cli-class-fix-review-brief.md` (defects, change surface, residuals)
- `examples/model-routing-neuralwatt-opencode-live-probe.py` (current state)
- `scripts/dispatch-family-review.sh` — the failure-classifier region (search for
  `opencode_dispatch_failure_class`)
- `scripts/verify-family-dispatch.sh` — `OPENCODE_FAILURE_CLASSES`
- `templates/02-phase-dispatch-handoff.md` — the OpenCode failure-class taxonomy paragraph
- `docs/model-routing-and-tooling-abstraction-proposal.md` §4.3-§4.4 (governance + trust tiers)

ALIGNMENT lens — does the change AS WRITTEN conform to the framework's declared contracts?
1. S3/S4 substrate invariants hold: the qwen leg stays `advisory_only` +
   `evidence_trust_tier: self-asserted-router`; the S6a-attested tuple (glm/glm-5.2 via
   neuralwatt/opencode) keeps hard-fail gating; no trust-tier or strict-P3 cardinality change.
2. Proposal §4.3 discipline: this is NOT an executable-allowlist widening — confirm the diff
   touches no executable acceptance matrix, and that the new enum member ships with a fixture
   matrix (the discipline §4.3 demands for substrate changes).
3. Taxonomy documentation: Template 02's enumerated class list matches the verifier frozenset and
   the wrapper classifier exactly (all eight members, identical spelling).
4. Advisory-leg softening is consistent with the framework's own evidence doctrine: evidence that
   is `self-asserted-router` can never count for review cardinality, so a hard verify-all gate on
   it enforced nothing — confirm the probe's docstring/brief states this honestly and the
   attested leg's gate is genuinely unchanged.
5. Flag any deviation citing doc:section / file authority.

Known residuals (adjudicated in the brief — do NOT re-raise as blockers): bare "Unexpected server
error" without local sqlite signatures stays server-5xx; the separate capability-assess taxonomy
is untouched; the worktree containment rc=65 environment behavior.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: mr-local-cli-class-fix
status: completed
evidence_mode: static-inspection
---

# D.2 Alignment Review — mr-local-cli-class-fix vs framework contracts

(analysis: conformance table with doc:section / file citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING plus the author-verified facts above; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
run-based evidence (exceeds your cap, invalidates the receipt).
