# D.5 Verifier — v2-wave0-l2-readj (W0-L2 coverage)

You are a **D.5 verifier** for the v2 Wave 0 **W0-L2 coverage-manifest** strict-P3 re-adjudication.
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the B.1 + D.2 boards
reached a sound conclusion and that the frozen contract certifies — NOT a fresh full review.

The contract under review is FROZEN + merged (Wave 0 / PR #106) and must be byte-unchanged vs
origin/main: `manifest/coverage-manifest.schema.yaml`.

Verify:
1. **Frozen contract byte-unchanged** — the file above is unmodified vs origin/main. (codex/glm:
   `git diff origin/main..HEAD -- manifest/coverage-manifest.schema.yaml | wc -l` == 0. gemini: rely
   on the orchestrator-confirmed byte-stability fact; do not run shell.)
2. **Deterministic schema/fixture checks pass** — `bash scripts/verify-wave0-deterministic.sh` is
   green (schema metaschema + coverage fixtures incl. the digest-injectivity fixture). (codex/glm
   only; gemini: confirm by reading the schema + fixtures + the orchestrator fact, no shell.)
3. **No new merge-blocker** — the B.1 + D.2 boards (codex adversarial + gemini alignment + glm peer)
   surfaced no GENUINE new design/correctness soundness hole. The only residuals are the KNOWN ones:
   the digest-injectivity P1 fix already landed; empty `path_coverage[]` is a documented MINOR; and
   tree-identity / per-path-uniqueness / docs+review-board exclusion are VERIFIER-layer (Wave-1) rules
   draft-07 cannot express (by design).

Emit a verdict-shaped artifact (this is your stdout; write NO file if you are gemini): YAML
frontmatter (`phase: D.5`, `role: verifier`, `family: <YOUR FAMILY — codex | gemini | glm>`,
`deliverable_id: v2-wave0-l2-readj`, `status: completed`), an H1 title, a short check table, then a
`## Verdict` heading whose first non-blank line is exactly `Approve` when the contract is
byte-unchanged, the deterministic checks pass, and no new blocker was surfaced — or `Request changes`
if a real blocker exists (a contract re-open).

**gemini (static-inspection cap):** set `evidence_mode: static-inspection` in your frontmatter and use
ONLY the `static-inspection` evidence label. You ran no commands (you verified by reading + the
orchestrator-confirmed facts). Do NOT claim any direct-run-style evidence — that exceeds your cap and
invalidates the receipt.
