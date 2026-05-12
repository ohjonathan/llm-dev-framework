---
id: issue-5-lifecycle-receipts-D.5-claude-sonnet-verifier-r4
deliverable_id: issue-5-lifecycle-receipts
phase: D.5
role: verifier
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Verifier review (round 4) — issue-5-lifecycle-receipts D.5 (claude-sonnet)

## Summary

**Request Changes.** The round-4 working tree introduces a P14 gap that breaks all three required verification commands. The `--family-as` mechanism added to `dispatch-family-review.sh` correctly enforces model-variant alignment at the CLI invocation level — `--family-as claude-sonnet --model auto` is rejected, and mismatched variants (e.g. `--family-as claude-sonnet --model opus`) are also rejected. However, `verify-family-dispatch.sh`'s P14 check (`R-3`) compares the dispatch entry's `family` field to the intent's `authoring_session_family` as an exact string. When a claude-opus authoring session appends a round-4 entry with `family=claude-sonnet` and `expected_model=sonnet`, the verifier fires `FAIL p14-model-pin` because `claude-sonnet != claude-opus`, even though both are same-provider variants. This cascades into `verify-lifecycle.sh --mode strict-p3` returning `review_pending` (status=review_pending) and `verify-all.sh` exiting 1. The committed state (b2eb783) passes all verification commands and represents a sound strict-P3 baseline; the round-4 changes regress it.

## Findings

### F-1: verify-all.sh exits 1 — P14 violations in r4 dispatch intent entries

Running `bash scripts/verify-all.sh` with the current working tree produces three `FAIL p14-model-pin` diagnostics, one per modified dispatch intent file:

```
FAIL p14-model-pin: issue-5-lifecycle-receipts-B.1-claude-sonnet-peer-r4 —
  family='claude-sonnet' with literal expected_model='sonnet',
  but intent authoring_session_family='claude-opus'.
  Framework P14 (R-3): the orchestrator may not specify model versions
  for another provider family.
FAIL p14-model-pin: issue-5-lifecycle-receipts-D.2-claude-sonnet-peer-r4 — (same)
FAIL p14-model-pin: issue-5-lifecycle-receipts-D.5-claude-sonnet-verifier-r4 — (same)
```

Source: the three unstaged dispatch intent files each gained a round-4 entry with `family: claude-sonnet` and `expected_model: sonnet`, but the top-level `authoring_session_family: claude-opus` remains. `verify-family-dispatch.sh`'s P14 check (line 1134) rejects the combination because `claude-sonnet != claude-opus` as strings, without recognising that both are same-provider (`claude`) variants.

### F-2: verify-lifecycle.sh --mode strict-p3 exits 1 — review_pending

Running `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` produces six issues (two lines per affected receipt):

```
dispatch-verify-failed: receipt ('B.1', 'peer', 'claude-sonnet') round=1
  intent=issue-5-lifecycle-receipts-B.1-dispatch-intent.yaml exit=1
dispatch-verifier-output: FAIL p14-model-pin (same as above)
…(D.2, D.5 same pattern)
verify-lifecycle: status=review_pending
```

The root cause is the same P14 gap. The verifier inherits the failure because it delegates to `verify-family-dispatch.sh` for each receipt's dispatch-intent binding.

### F-3: verify-adopter.sh passes (expected)

`bash scripts/verify-adopter.sh manifest/issue-5-lifecycle-receipts.yaml` passes all four manifest-conformance checks and correctly prints the manifest-only caveat. This is consistent with the spec's design: `verify-adopter.sh` does not validate receipt dispatch provenance.

### F-4: --family-as model enforcement works at CLI level (positive finding)

Direct testing confirms the wrapper's `--family-as` enforcement is correct:

- `--family-as claude-sonnet --model auto` → rejected: "requires --model <variant> (not 'auto')"
- `--family-as claude-sonnet --model opus` → rejected: "requires --model sonnet (or claude-sonnet-*)"
- `--family-as claude-opus --model sonnet` → rejected: "requires --model opus (or claude-opus-*)"

The mechanism prevents model drift at invocation time. The gap is only in `verify-family-dispatch.sh`'s P14 post-hoc check.

### F-5: Manifest rename (staged) changes the expected receipt key set

The staged manifest change renames `claude` → `claude-sonnet` in `model_assignments` for phases B.1, D.2, and D.5. This changes the keys that `verify-lifecycle.sh` looks for in the receipt inventory: it now expects receipts with `family=claude-sonnet` (not `family=claude`). The round-3 receipts in the inventory have `family=claude` and would therefore no longer satisfy the expected set under the updated manifest — the strict-P3 closure that commit b2eb783 achieved would be invalidated even if the P14 gap were fixed, unless round-4 `family=claude-sonnet` receipts are added to the inventory.

### F-6: No round-4 receipts in inventory

The receipt inventory (`review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml`) contains entries only through round 3. Round-4 receipt entries have not been appended. The `.prompts/` and `.raw/` stubs for r4 are untracked but empty — the actual r4 Claude reviews have not executed yet. This is expected for an in-progress dispatch, but it means the deliverable cannot reach `strict_p3_review_complete` until round-4 reviews complete and receipts are appended.

### F-7: Committed state (b2eb783) is valid

The committed state passes all three verification commands per the commit message evidence and the PR #6 comment chain. The committed dispatch intents use `family: claude` (not `claude-sonnet`) and `expected_model: auto`, which avoids the P14 check entirely. The working tree degradation is entirely attributable to the round-4 setup changes.

## Verdict

Request Changes

## Blockers

- **ID:** R4-1  
  `verify-family-dispatch.sh` P14 check (`R-3`) does not distinguish same-provider variant dispatch from cross-provider model pinning. The check at line 1134 (`if fam != authoring_session_family`) treats `claude-sonnet != claude-opus` as a violation even though both share the `claude` provider stem. The fix is to compare provider stems (e.g. `provider_segment(fam) == provider_segment(authoring_session_family)`) rather than exact strings when the intent entry bears a recognized variant family, OR to add an explicit same-provider exception for `--family-as`-style dispatch entries. Without this fix, every r4 dispatch intent entry triggers a P14 failure that breaks `verify-all.sh` and cascades through `verify-lifecycle.sh`. The fix must land in the same commit that commits the r4 dispatch intent entries.

- **ID:** R4-2  
  The staged manifest change (`claude` → `claude-sonnet` in `model_assignments`) invalidates the round-3 receipt set for the purposes of `verify-lifecycle.sh`: the verifier now expects `(B.1, peer, claude-sonnet)`, `(D.2, peer, claude-sonnet)`, and `(D.5, verifier, claude-sonnet)` receipts, none of which exist in the inventory. Round-4 reviews must complete, receipts must be appended via `--append-receipt`, and `verify-lifecycle.sh --mode strict-p3` must exit 0 with `strict_p3_review_complete` before the branch is merge-ready.

## Should-fix

- The `--family-as` block comment in `dispatch-family-review.sh` (lines 318–329, working tree) says "P14 same-family self-selection — already enforced for any literal --model" but does not document that `verify-family-dispatch.sh`'s P14 check also needs to be updated. Adding a note there would prevent the same gap from recurring if another variant dispatch is introduced.

- The dispatch intent comment block explaining the family naming convention (added in the committed manifest) is present in `manifest/issue-5-lifecycle-receipts.yaml` but not mirrored in the dispatch intent files themselves. A brief comment in the intent files explaining why `authoring_session_family=claude-opus` is used alongside `family=claude-sonnet` entries would help future auditors understand the setup without needing to trace back to the commit message.
