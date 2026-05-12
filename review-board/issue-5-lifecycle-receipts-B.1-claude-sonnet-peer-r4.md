---
id: issue-5-lifecycle-receipts-B.1-claude-sonnet-peer-r4
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: peer
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 4) — issue-5-lifecycle-receipts B.1 (claude-sonnet)

## Summary

Request Changes. The seven spec components are structurally present and the `--family-as` mechanism introduced in `scripts/dispatch-family-review.sh` is sound in principle: it correctly prevents claiming `claude-sonnet` while dispatching `claude-opus` by enforcing `--model sonnet` (or a `claude-sonnet-*` literal) and rejecting `--model auto`, and it does not widen the binary allowlist (`codex|gemini|claude` at line 311 is unchanged). However, the mechanism exposes a concrete verification gap: `scripts/verify-family-dispatch.sh`'s `same_family_model` function only handles base family names (`claude`, `codex`, `gemini`) and returns `False` for every variant family (`claude-sonnet`, `claude-opus`, `claude-haiku`). Because `--family-as` records `family: claude-sonnet` in the dispatch result entry, the verifier rejects the r4 result entries for D.2 and D.5 with `primary_model_requested='sonnet' is not in dispatch family 'claude-sonnet'` and `model_used='sonnet' is not in dispatch family 'claude-sonnet'`. Consequently `verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` currently emits `status=review_pending` (not `strict_p3_review_complete`), and `verify-all.sh` fails its production strict-P3 regression block. One blocker must be resolved before B.1 r4 can close.

## Findings

### Component walk (spec §Solution 1–7)

**1. `scripts/verify-lifecycle.sh --mode strict-p3`**
Present and executable. Correctly builds the `(phase, role, family)` expected set from `model_assignments`, indexes the inventory by latest-round-per-tuple, enforces author-family exclusion, adversarial-provider distinction, hash-binding to dispatch result, frontmatter field matching, and XOR strict/fallback. The `--skip-dispatch-verification` env-guard (`LLM_DEV_TEST_FIXTURE=1`) is in place. Status line and exit codes match the spec. No issues here.

**2. `scripts/verify-d6-gate.sh --strict-p3 --manifest <path>`**
Present. The `--strict-p3` + `--manifest` path delegates to `verify-lifecycle.sh`; the Reproduction column in the gate table is never `eval`'d. `verify-d6-gate.sh --strict-p3` without `--manifest` correctly hard-fails (exit 1). Matches the spec security boundary requirement.

**3. `scripts/dispatch-family-review.sh --family-as` (the change under review)**

*Dispatch-time enforcement (sound):*
- Lines 330–365 validate: `family_as` must be a recognized variant (`claude-opus|claude-sonnet|claude-haiku|codex|codex-*|gemini|gemini-*`); variant provider must equal `--family` (no cross-provider relabeling); `--model` must not be `auto` (variant drift closed); model suffix must match the declared variant (`claude-sonnet` → `sonnet` or `claude-sonnet-*`).
- Binary allowlist at line 311 (`codex|gemini|claude`) is unchanged — `--family-as` only affects the receipt/result `family` field, not binary resolution.
- P14 enforcement in the wrapper (`--orchestrator-family` must equal `--family`) correctly applies at the provider level, not variant level; same-provider orchestration is allowed as intended.

*Verification-time gap (blocker):*
The `--family-as` mechanism records `canonical_family` (= `"claude-sonnet"`) as `family` in the dispatch result entry (line 1748: `"family": family`). When `verify-family-dispatch.sh` later validates that result, it reads `fam = "claude-sonnet"` and calls:
```python
# verify-family-dispatch.sh lines 1952–1958
if primary_requested and not same_family_or_delegated_model(fam, primary_requested):
    add_problem(...)
if model_used and not same_family_or_delegated_model(fam, model_used):
    add_problem(...)
```
`same_family_or_delegated_model("claude-sonnet", "sonnet")` → `same_family_model("claude-sonnet", "sonnet")`:
```python
# lines 494–504: only handles "claude", "codex", "gemini" as base names
if family == "gemini": ...
if family == "claude": return m in {"opus","sonnet","haiku"} or m.startswith("claude-")
if family == "codex":  ...
return False   # ← "claude-sonnet" falls through here
```
Result: `False` → two problems appended → `verify-family-dispatch.sh` exits 1.

**Confirmed with direct execution:**
```
$ bash scripts/verify-family-dispatch.sh --require-complete \
    --intent review-board/issue-5-lifecycle-receipts-D.2-dispatch-intent.yaml \
    --result review-board/issue-5-lifecycle-receipts-D.2-dispatch-result.yaml
FAIL issue-5-lifecycle-receipts-D.2-claude-sonnet-peer-r4:
    ↳ primary_model_requested='sonnet' is not in dispatch family 'claude-sonnet'
    ↳ model_used='sonnet' is not in dispatch family 'claude-sonnet'
verify-family-dispatch: FAILED — 2 violation(s)
```

**Confirmed cascade to verify-lifecycle.sh:**
```
$ bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3
verify-lifecycle: FAIL — strict-P3 lifecycle verification rejected (6 issue(s))
...
verify-lifecycle: status=review_pending
```

**Confirmed cascade to verify-all.sh:**
```
$ bash scripts/verify-all.sh
verify-all: FAILED: verify-family-dispatch.sh verify-lifecycle.sh(production)
```

**4. `scripts/llm-dev verify-lifecycle <manifest>` (adopter wrapper)**
Present; delegates correctly to `verify-lifecycle.sh --mode strict-p3`. `verify-adopter.sh` remains manifest-conformance-only with the caveat line. No issues.

**5. Manifest schema v1.6.0 (`lifecycle_receipt_inventory_path`)**
`manifest/issue-5-lifecycle-receipts.yaml` correctly opts in with `manifest_version: "1.6.0"` and the inventory path field. Pre-v1.6.0 manifests unchanged. No issues.

**6. Inventory schema (`manifest/lifecycle-receipt-inventory.schema.yaml`)**
Present and structurally consistent with the spec fields. No issues.

**7. Forbiddance (README, framework.md, playbook.md, Template 07)**
The README documents `verify-lifecycle.sh` with its status codes, the manifest-only caveat on `verify-adopter.sh`, and the `--allow-warn` + `provider-limited-review-exception` path. No unsupported forbiddance claims found. No issues.

### Receipt inventory state (as of r4 dispatch setup)

| (phase, role, family) | Latest round | strict_p3_candidate | Verification |
|-----------------------|:------------:|:-------------------:|:-------------|
| B.1 peer claude-sonnet | r1 (indexed as latest) | false (fallback) | dispatch-pending: r4 intent entry has no result yet |
| B.1 alignment codex | r1 | true | PASS |
| B.1 adversarial gemini | r1 | true | PASS |
| D.2 peer claude-sonnet | r4 | true | FAIL: `same_family_model` bug (R4-1) |
| D.2 alignment codex | r1 | true | PASS |
| D.2 adversarial gemini | r1 | true | PASS |
| D.5 verifier claude-sonnet | r4 | true | FAIL: `same_family_model` bug (R4-1) |
| D.5 verifier codex | r1 | true | FAIL: D.5 intent has pending r4 entry (no B.1 r4 result yet — different phase, but same intent file) |
| D.5 verifier gemini | r1 | true | PASS |

Note: round-2/3 entries for `(B.1/D.2/D.5, peer/verifier, claude)` (family=`"claude"`, not `"claude-sonnet"`) do not satisfy the `claude-sonnet: peer` / `claude-sonnet: verifier` model_assignments requirements. The latest-round selection finds round-1 `family: claude-sonnet` (fallback) for B.1, and round-4 `family: claude-sonnet` (strict) for D.2/D.5.

### `--family-as` security boundary (not widened)

The wrapper's binary allowlist at line 311 accepts only `codex|gemini|claude` for `--family`. `--family-as` is an annotation layer that records the variant name and enforces model-suffix matching; it does not admit new binary paths. A caller cannot use `--family-as claude-sonnet` to bypass the `claude` binary resolution path. Cross-provider relabeling (e.g., `--family codex --family-as claude-sonnet`) is rejected at line 340–342. Auto-model drift (claiming `claude-sonnet` while letting the CLI default to `opus`) is rejected at line 344–347.

## Verdict

Request Changes

## Blockers

- **ID:** R4-1  
  `scripts/verify-family-dispatch.sh` `same_family_model` function does not handle variant family names (`claude-sonnet`, `claude-opus`, `claude-haiku`). The function falls through to `return False` for any family that is not literally `"claude"`, `"codex"`, or `"gemini"`. Because `--family-as` records `family: claude-sonnet` in dispatch result entries, every `primary_model_requested` and `model_used` validation on those entries fails (`'sonnet' is not in dispatch family 'claude-sonnet'`). This makes the D.2 and D.5 r4 dispatch results unprovable, `verify-lifecycle.sh` stuck at `review_pending`, and `verify-all.sh` failing the production strict-P3 regression block.  
  **Required fix:** extend `same_family_model` to handle the three claude variants — e.g.:
  ```python
  if family == "claude-opus":
      return m == "opus" or m.startswith("claude-opus")
  if family == "claude-sonnet":
      return m == "sonnet" or m.startswith("claude-sonnet")
  if family == "claude-haiku":
      return m == "haiku" or m.startswith("claude-haiku")
  ```
  The same extension applies to any other code path in `verify-family-dispatch.sh` that calls `same_family_model` with a variant family value (e.g., the `fallback_candidate_chain` check at line 1847).

## Should-fix

- **R4-S1**: After fixing R4-1, the B.1 r4 dispatch result and receipt (this session) must also be appended and committed so `(B.1, peer, claude-sonnet)` round=4 appears in the inventory with `strict_p3_candidate: true`. Until then, the indexed receipt for that tuple remains the round-1 fallback entry, and the B.1 dispatch intent will still fail `--require-complete` due to the pending r4 entry.

- **R4-S2**: The final-approval gate table row 15 (Prerequisite: "Strict-P3 lifecycle receipts verified") is currently marked `PASSED | command-exit-0`, but the deliverable is at `review_pending`. After R4-1 is fixed and the B.1 r4 receipt is appended, row 15 should be re-verified and the gate table updated to reflect the post-fix evidence timestamp.
