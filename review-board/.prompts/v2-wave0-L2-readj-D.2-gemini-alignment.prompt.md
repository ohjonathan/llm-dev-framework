You are writing an ALIGNMENT review document for the v2 Wave 0 **W0-L2 coverage-manifest** FROZEN
schema (strict-P3 re-adjudication for certification, D.2 correctness lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (orchestrator already verified with direct-run git): the FROZEN contract
`manifest/coverage-manifest.schema.yaml` is byte-unchanged vs origin/main. Certification re-review,
not a request to change it.

READ (file reads only):
- `manifest/coverage-manifest.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1.1 path uniqueness, §3/§3.2
  coverage_complete + fail-closed, §6 SHA-ack override + B2, §7.1 canonical injective preimages).

ALIGNMENT lens — does the schema AS WRITTEN conform to the L2 spec?
1. B1 conditional gates `coverage_complete: true` on diff_quiet_predicate.quiet=true +
   governed_code_pathspec + path_coverage; forbids sha_ack_override.
2. B2 conditional forces `coverage_complete: false` whenever `sha_ack_override` is present.
3. Disposition enum = {re-review, downgrade-from-strict-p3} exactly (§6).
4. Canonical digest preimage descriptions injective (§7.1): NUL-delimited tree listings,
   length-prefixed scope.
5. Hash patterns `^sha256:[0-9a-f]{64}$`; FK to L1 run_id present; `additionalProperties: false`.
6. Flag any deviation citing doc:section / schema-field authority.

Known already-adjudicated residuals (do NOT re-raise): digest-injectivity P1 fix landed; empty
path_coverage is a documented MINOR; tree-identity / per-path-uniqueness / docs+review-board exclusion
are VERIFIER-layer (Wave-1) rules by design.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave0-l2-readj
status: completed
evidence_mode: static-inspection
---

# Board B (W0-L2) Alignment Review — schema correctness vs spec

(analysis: constraint-verification table with doc:section / schema-field citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the orchestrator byte-stability fact; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
direct-run-style evidence (exceeds your cap, invalidates the receipt).
