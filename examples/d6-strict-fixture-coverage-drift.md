---
id: lifecycle-coverage-drift-fixture-final-approval
deliverable_id: lifecycle-coverage-drift-fixture
role: final-approval
status: passed
coverage_manifest_path: coverage-drift-manifest.yaml
coverage_complete: false
---

<!--
  v2 Wave 0 Board B — SC-3a coverage-drift SHAPE fixture.

  PURPOSE
  This fixture represents a review round whose `reviewed_tree_digest`
  differs from the current HEAD governed tree (coverage DRIFT): the
  board certified a tree it no longer covers because governed code
  paths changed between the reviewed state and HEAD over the code-only
  pathspec (docs and review-board/ excluded). Under the ADDITIVE D.6
  closure gate (D.6 closure = `strict_p3_core AND coverage_complete`),
  a strict-P3 closure over THIS artifact MUST fail (expected nonzero
  exit).

  WHERE THE DRIFT LIVES (the Wave-1 consumption surface)
  The gate-table rows are ALL `PASSED` and the canonical strict-P3 row
  (#3) is present + correctly tagged, so the table is well-formed under
  the UNCHANGED (Wave 0) engine. The coverage gap is recorded in the
  FRONTMATTER, NOT as a forced FAILED row:
    coverage_complete: false          # the additive closure result
    coverage_manifest_path: ...        # the diff-quiet predicate record
  The companion coverage manifest (`coverage-drift-manifest.yaml`,
  alongside this file) records the diff-quiet predicate as NOT quiet:
    git diff --quiet <reviewed_treeish> HEAD -- <code-only-pathspec>
  exits nonzero (governed code changed since review) -> `quiet: false`
  -> `coverage_complete: false`. The SHA-naming acknowledgment override
  is deliberately ABSENT, so the gap is not resolved by re-review or
  downgrade out of strict-P3.

  EXPECTED EXIT (frozen for Wave 1)
    verify-d6-gate.sh --strict-p3 <this>  ->  nonzero (exit 1): once
        Wave 1 reads `coverage_complete: false`, strict closure fails
        on the coverage face even though strict_p3_core is unchanged.
    verify-d6-gate.sh            <this>  ->  exit 0: plain mode is not
        a coverage concern; the table is well-formed and all-PASSED.
        Coverage only ADDS strictness in strict-P3 (D.6 closure =
        strict_p3_core AND coverage_complete); it never relaxes
        strict_p3_core and never gates plain mode.

  WAVE BOUNDARY (gate wiring is Wave 1)
  Wave 0 freezes only this fixture SHAPE + the EXPECTED exit code. It
  does NOT wire the gate: `scripts/verify-d6-gate.sh` does not yet read
  `coverage_complete` / `coverage_manifest_path`. Under the UNCHANGED
  engine, the strict-P3 path still hard-fails WITHOUT a `--manifest`
  (codex ALIGN-BLOCKER-4), so the registered loop entry
    examples/d6-strict-fixture-coverage-drift.md|--strict-p3|1
  already observes exit 1 today (manifest-required hard-fail). Wave 1
  REPLACES that reason with the coverage-face reason: it wires the
  `coverage_complete` predicate into verify-d6-gate.sh, reads the
  frontmatter consumption surface above, and the SAME registered entry
  (expected exit 1) then certifies the coverage-drift behavior. The
  expected exit code is therefore stable across the wave boundary; only
  the FAILING REASON migrates from "manifest required" to "coverage
  incomplete".

  GUARDRAIL: this fixture freezes SHAPE + expected-exit only. It does
  NOT carry `evidence_trust_tier`; it does NOT make a live gate
  pass/fail by changing gate logic; it never relaxes strict_p3_core.
-->

# Final-Approval Gate — lifecycle-coverage-drift-fixture (coverage drift)

This fixture demonstrates the SC-3a coverage-drift face: a review round
whose `reviewed_tree_digest` no longer matches the HEAD governed tree.
The gate table is well-formed and carries the canonical strict-P3 row,
so it PASSES in plain mode. The drift is recorded in the frontmatter
(`coverage_complete: false` + `coverage_manifest_path`) — the surface
Wave 1 reads. Once Wave 1 wires the additive `coverage_complete` closure
gate, `verify-d6-gate.sh --strict-p3` MUST fail this artifact (expected
nonzero exit) because the governed code paths changed since review and
no SHA-acknowledgment override resolves the gap.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Bundle conformance suite passes. | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 2 | D.6 final-approval artifact exists. | PASSED | file-exists | `test -f examples/d6-strict-fixture-coverage-drift.md` |
| 3 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` has a hash-bound execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/llm-dev verify-lifecycle examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml` |

## Failure diagnosis

No gate-table row is FAILED: the strict_p3_core face is intact (row #3).
The coverage gap is the ADDITIVE face recorded in frontmatter —
`coverage_complete: false`, sourced from the companion coverage manifest
whose diff-quiet predicate over the governed code-only pathspec is NOT
quiet (governed code changed since the board's `reviewed_tree_digest`).
The SHA-naming acknowledgment override is absent, so the coverage gap is
not resolved by re-review or downgrade out of strict-P3. Wave 1's
`coverage_complete` closure gate is what surfaces this as a strict-P3
failure.

## Gate outcome

PASSED in plain mode (3 rows, all PASSED with allowed evidence-class; the
strict-P3 row is row #3). EXPECTED to FAIL under `--strict-p3` once Wave 1
wires the `coverage_complete` closure gate (D.6 closure = strict_p3_core
AND coverage_complete), because `coverage_complete: false` on drift and
no acknowledgment override resolves it. Coverage only ADDS strictness to
strict_p3_core; it never relaxes it.
