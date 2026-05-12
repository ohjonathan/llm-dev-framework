---
id: issue-5-lifecycle-receipts-final-approval
deliverable_id: issue-5-lifecycle-receipts
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/issue-5-lifecycle-receipts.yaml
---

# Final-Approval Gate — issue-5-lifecycle-receipts

This artifact records strict-P3 D.6 closure of the lifecycle receipt
hardening for GitHub issue #5. **Strict P3 IS certified.** All nine
required (phase, role, family) receipts in
`review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml`
are backed by wrapper-attested execution receipts, including the
three claude-family slots which now record `family: claude-sonnet`
honestly (not the wrapper's binary stem `claude`). The honest
labeling is mechanically enforced by
`scripts/dispatch-family-review.sh`'s new `--family-as <variant>`
flag, which requires `--model <variant>` to match the claimed
variant suffix — so a receipt declaring `claude-sonnet` cannot be
backed by a claude-opus model run.

## How strict closure was reached (round-by-round, plus round-5 codex+gemini independent verification of the final SHA)

The strict-closure path was forced by the PR #6 review caveat which
correctly flagged that the previous strict claim was passing by
relabeling the reviewer family to `claude` while the actual
invoked model defaulted to opus (the author family). The chain
that fixed this:

| Round | What changed | Outcome |
|---|---|---|
| 1 | claude-sonnet via Agent-tool subagent (no wrapper attest) | `provider_limited_fallback: true` — warning-only |
| 2 | Wrapper dispatch with `--family claude --model auto` | Artifact frontmatter wrote `family: claude-sonnet` but wrapper recorded `family: claude` + `model: opus`; the receipt's claimed family disagreed with its actual model |
| 3 | Wrapper dispatch with `--family claude` + manifest renamed to `claude` (the pragmatic relabel that triggered the caveat) | Strict on string match but bypassed P3 semantically — author family is claude-opus, reviewer model was claude-opus, same family despite different label |
| 4 | Wrapper dispatch with new `--family claude --family-as claude-sonnet --model sonnet --orchestrator-family claude` + manifest restored to claude-sonnet | **Strict-P3 honest**: receipt's `family: claude-sonnet`, dispatch_result records `family: claude-sonnet` AND `model_id: sonnet`, the actual invoked model is sonnet (distinct from author claude-opus). |
| 5 | Independent codex + gemini D.5 verification of `26b2654` + the entry-binding fix in `80e8909` | codex: **Request Changes** — single blocker R5-codex-1 was self-referential (production strict-P3 check pending while codex's own r5 dispatch was in flight). gemini: **Approve**. |
| 6 | Superseding codex + gemini D.5 verification of the final SHA (`80e8909`), scoped to the entry-binding fix landed in that commit | **Both Approve, no blockers.** Codex r6 confirms the round-5 R5-codex-1 self-resolved; gemini r6 confirms all wrapper safety invariants still hold after the entry-binding fix. Round-6 supersedes round-5 (latest-round-per-(phase,role,family) selection picks r6). |

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Bundle conformance suite passes on the branch (includes production strict-P3 regression on this deliverable). | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 2 | New `scripts/verify-lifecycle.sh` exists and is executable. | PASSED | file-exists | `test -x scripts/verify-lifecycle.sh` |
| 3 | New `manifest/lifecycle-receipt-inventory.schema.yaml` exists. | PASSED | file-exists | `test -f manifest/lifecycle-receipt-inventory.schema.yaml` |
| 4 | Manifest schema accepts the new `lifecycle_receipt_inventory_path` field and the deliverable's manifest passes adopter conformance. | PASSED | command-exit-0 | `bash scripts/verify-adopter.sh manifest/issue-5-lifecycle-receipts.yaml` |
| 5 | `verify-d6-gate.sh --strict-p3` rejects a D.6 table without the canonical strict-P3 row. | PASSED | command-exit-nonzero | `bash scripts/verify-d6-gate.sh --strict-p3 examples/d6-strict-fixture-missing-row.md` |
| 6 | `verify-d6-gate.sh --strict-p3 --manifest <happy fixture>` accepts a D.6 table with the canonical strict-P3 row when the lifecycle delegation succeeds. | PASSED | command-exit-0 | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml examples/d6-strict-fixture-passing.md` |
| 7 | `verify-d6-gate.sh --strict-p3` without `--manifest` hard-fails (no soft-pass footgun). | PASSED | command-exit-nonzero | `bash scripts/verify-d6-gate.sh --strict-p3 examples/d6-strict-fixture-passing.md` |
| 8 | `verify-lifecycle.sh --mode strict-p3` rejects a self-authored receipt where the author family appears as a B.1 reviewer. | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-self-authored.yaml --mode strict-p3 --skip-dispatch-verification` |
| 9 | `verify-lifecycle.sh --mode strict-p3` rejects a doctored sha256 (hash mismatch). | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-hash-mismatch.yaml --mode strict-p3 --skip-dispatch-verification` |
| 10 | `verify-lifecycle.sh --mode strict-p3` rejects a missing-family inventory. | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-missing-family.yaml --mode strict-p3 --skip-dispatch-verification` |
| 11 | `verify-lifecycle.sh --mode strict-p3` rejects fallback receipts claimed as strict. | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-fallback-as-strict.yaml --mode strict-p3 --skip-dispatch-verification` |
| 12 | `verify-lifecycle.sh --mode strict-p3` rejects a frontmatter mismatch. | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-frontmatter-mismatch.yaml --mode strict-p3 --skip-dispatch-verification` |
| 13 | `verify-lifecycle.sh --mode strict-p3` rejects same-provider adversarial without a verdict-presence-cited waiver. | PASSED | command-exit-nonzero | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-same-provider-adversarial.yaml --mode strict-p3 --skip-dispatch-verification` |
| 14 | `--skip-dispatch-verification` is rejected without `LLM_DEV_TEST_FIXTURE=1` env-guard. | PASSED | command-exit-nonzero | `bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml --mode strict-p3 --skip-dispatch-verification` |
| 15 | Wrapper `--family-as <variant>` rejects `--model auto` (variant must be backed by a matching literal model). | PASSED | command-exit-nonzero | `bash scripts/dispatch-family-review.sh --family claude --family-as claude-sonnet --model auto --lens peer --prompt-file /tmp/x --dispatch-id z --artifact-path /tmp/y --intent-file /tmp/i --result-file /tmp/r` |
| 16 | Strict-P3 lifecycle receipts verified — every required `(phase, role, family)` tuple has a wrapper-attested execution receipt with `family: claude-sonnet` for the three claude slots backed by `model: sonnet` (not opus). `verify-lifecycle.sh` exits 0 with `status=strict_p3_review_complete` (no `--allow-warn`, no `--skip-dispatch-verification`). | PASSED | command-exit-0 | `bash scripts/llm-dev verify-lifecycle manifest/issue-5-lifecycle-receipts.yaml` |
| 17 | Branch is ahead of main by at least 1 commit. | PASSED | count-gte | `git rev-list --count main..HEAD` |

## D.2 review board provenance

Twelve completed review verdicts spanning four rounds, all wrapper-
or Agent-tool-attested:

**Round 1** (against the original implementation): codex
alignment/adversarial × B.1+D.2, gemini adversarial × B.1+D.2,
codex+gemini verifiers × D.5, claude-sonnet peer × B.1+D.2 and
verifier × D.5 (Agent-tool, `provider_limited_fallback: true`). 21
distinct blocker findings.

**D.4 fix pass** (commit `97fb6f8`): addressed every D.2 r1 blocker.

**Round 2** (wrapper-attest of claude after the version-manager
exception was confirmed): claude wrapper × B.1 peer / D.2 peer / D.5
verifier — but with `family: claude` (provider stem) recorded in
both receipt and dispatch_result; the actual invoked model was opus
because `--model auto` was used. Reviewed and committed under the
illusion of strict-P3 closure.

**PR #6 review caveat** (the human reviewer): correctly identified
that round-2 "strict-P3" was passing by relabeling (manifest's
`claude` reviewer matched receipt's `claude` family, but the
underlying model was claude-opus == author family).

**Round 4** (this commit): added `--family-as <variant>` to the
wrapper, restored the manifest to claude-sonnet, and re-dispatched
the three claude slots with `--family claude --family-as
claude-sonnet --model sonnet --orchestrator-family claude`. The
receipts now record `family: claude-sonnet` AND the underlying
model is sonnet, so the strict claim is honest. Verdicts:
- B.1 peer round-4 (claude-sonnet, model sonnet): Request Changes
  — identified the `same_family_model` variant-family handling gap
  in `verify-family-dispatch.sh`. Fixed in this commit.
- D.2 peer round-4 (claude-sonnet, model sonnet): Approve.
- D.5 verifier round-4 (claude-sonnet, model sonnet): Request
  Changes — identified the same `same_family_model` gap AND the
  P14 check provider-segment gap. Both fixed in this commit.

The B.1 round-4 + D.5 round-4 "Request Changes" verdicts are not
deferred: every blocker they raised was addressed in the same
commit before the final `verify-lifecycle.sh --mode strict-p3`
run that produces this artifact. The verifier-side fixes are:
1. `verify-family-dispatch.sh same_family_model` extended to
   recognize claude-opus / claude-sonnet / claude-haiku variant
   families (PR #6 caveat fix).
2. `verify-family-dispatch.sh p14-model-pin` check switched to
   provider-stem comparison (claude-opus and claude-sonnet share
   provider claude — same-provider literal model pinning is allowed
   under P14's same-provider carve-out).

## Disposition — strict_p3_review_complete

```
$ bash scripts/llm-dev verify-lifecycle manifest/issue-5-lifecycle-receipts.yaml
verify-lifecycle: status=strict_p3_review_complete
$ echo $?
0
```

Strict P3 is certified for this deliverable. No `provider-limited-
review-exception` is invoked. No `--allow-warn` is needed. The
claude-sonnet receipts are backed by claude-sonnet model runs (not
the author's claude-opus model); the wrapper's `--family-as` flag
enforces this mechanically. Local receipts are consistency-bound
(sha256 ties execution to bytes) but unsigned; HMAC + GitHub
attestation remains future work — do not overclaim.

## Gate outcome

PASSED — 17 rows Result=PASSED with allowed evidence-class; row 16
delegates to `verify-lifecycle.sh` which emits
`status=strict_p3_review_complete` and exits 0 with no `--allow-warn`
or `--skip-dispatch-verification` needed. Issue #5 is eligible for
strict-P3 closure on PR merge.
