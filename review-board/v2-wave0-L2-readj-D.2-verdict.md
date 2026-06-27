---
phase: D.3
role: consolidator
family: claude
deliverable_id: v2-wave0-l2-readj
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict — v2-wave0-l2-readj (W0-L2 coverage re-adjudication, strict-P3)

Cross-provider strict-P3 **re-adjudication for certification** of the FROZEN W0-L2 coverage-manifest
contract (`manifest/coverage-manifest.schema.yaml`). Author family `anthropic` excluded → **codex**
(adversarial / openai), **gemini** (alignment / google), **glm** (peer / neuralwatt,
attested-third-party) across **B.1** design-vs-intent + **D.2** schema correctness, with
codex / gemini / glm **D.5** verifiers. The frozen contract is byte-unchanged vs `origin/main` (this
is a re-review, not a re-author). **All three families Approve on every phase.**

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 (design-vs-frozen-contract) | Approve | Approve | Approve |
| D.2 (schema correctness) | Approve | Approve | Approve |
| D.5 (verification) | Approve | Approve | Approve |

The Wave-0 codex-only board's conclusion is independently confirmed by two additional non-author
families. codex re-ran `verify-coverage.sh` + custom draft-07 probes (bare `coverage_complete:true`
rejected; `true` requires `diff_quiet_predicate.quiet:true` + `governed_code_pathspec` +
`path_coverage`; `sha_ack_override` + `true` rejected; disposition enum exactly
`{re-review, downgrade-from-strict-p3}`; injective NUL-delimited tree / length-prefixed scope
preimages; `evidence_trust_tier` smuggling rejected). gemini and glm confirmed the same B1/B2
conditionals, the adds-strictness-only / fail-closed semantics, tree-binding-not-commit-binding, and
the FK to L1 `run_id` by inspection.

## Documented residuals (already-adjudicated in Wave 0 — non-blocking, by design)

- The digest-injectivity P1 fix (length-prefixed scope preimage) already landed in Wave 0 and is
  proven by `examples/v2-wave0-l2-digest-injectivity-fixture.py`.
- An empty `path_coverage[]` is a documented MINOR (Wave-1 derive-never-trust + the C2 D.6 gate
  recompute close any strict bypass at runtime).
- Tree-identity (`git cat-file -t <reviewed_tree> == tree`), per-path uniqueness, and the
  `docs/**` + `review-board/**` exclusion are VERIFIER-layer (Wave-1) rules that draft-07 cannot
  express — by design, not schema holes (and now enforced by `verify-d6-gate.sh`'s coverage gate).

These are pre-existing, by-design items — not introduced or altered by this re-adjudication.

## Preserved blockers

None. No family surfaced a new merge-blocking finding in the frozen contract; no contract re-open.

## Verdict

Approve
