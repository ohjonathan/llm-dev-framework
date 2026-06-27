You are writing an ALIGNMENT review document for the v2 Wave 0 **W0-L2 coverage-manifest** FROZEN
contract (strict-P3 re-adjudication for certification, B.1 design lens). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (orchestrator already verified with direct-run git): the FROZEN contract
`manifest/coverage-manifest.schema.yaml` is byte-unchanged vs origin/main. This is a certification
re-review, not a request to change it.

READ (file reads only):
- `manifest/coverage-manifest.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1/§1.1 coverage object + path
  uniqueness, §2 FK to L1, §3/§3.2 coverage_complete + fail-closed matrix, §4 diff-quiet predicate,
  §5 code-only pathspec, §6 SHA-ack override + B2, §7/§7.1 tree-binding + injective preimages).

ALIGNMENT lens — does the frozen schema DESIGN conform to the L2 spec + invariants?
1. `coverage_complete` ADDS strictness only; never relaxes/substitutes `strict_p3_core` (§3).
2. Fail-closed: absent closure inputs ⇒ not complete (§3.2).
3. B1 conditional: `coverage_complete: true` requires diff_quiet_predicate.quiet=true +
   governed_code_pathspec + path_coverage; forbids sha_ack_override.
4. B2 conditional + disposition enum (`re-review`, `downgrade-from-strict-p3` only): override forces
   `coverage_complete: false` (§6).
5. Tree-binding not commit-binding (§7); four canonical digest preimages injective (§7.1).
6. FK to L1 `run_id`, non-orphan, no re-definition of L1 fields (§2). `additionalProperties: false`.
7. Flag any deviation citing doc:section authority.

Known already-adjudicated residuals (do NOT re-raise): digest-injectivity P1 fix already landed;
empty path_coverage is a documented MINOR; tree-identity / per-path-uniqueness / docs+review-board
exclusion are VERIFIER-layer (Wave-1) rules by design.

Output ONLY the document, starting with `---`:

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave0-l2-readj
status: completed
evidence_mode: static-inspection
---

# Board B (W0-L2) Alignment Review — design-vs-frozen-contract

(analysis: constraint-verification table with doc:section citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the orchestrator byte-stability fact; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
direct-run-style evidence (exceeds your cap, invalidates the receipt).
