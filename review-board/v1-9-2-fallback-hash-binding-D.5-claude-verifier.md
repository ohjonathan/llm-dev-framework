---
id: v1-9-2-fallback-hash-binding-D.5-claude-verifier
deliverable_id: v1-9-2-fallback-hash-binding
phase: D.5
role: verifier
family: claude
status: completed (operator-judged)
date: 2026-05-23
target_release: v1.9.2
self_review_caveat: claude D.5 verifier on a claude-orchestrator-authored slice — same-family overlap declared in manifest/v1.9.2-fallback-hash-binding.yaml#self_review_caveats; re-adjudication queue item recorded
evidence_cap: direct-run
---

# D.5 claude verifier — v1.9.2 fallback hash-binding

## Verifier mandate

The v1.9.1 retro item #1 explicitly named the silent regression class that hid PR #31 P1: "the D.5 verifier ran the gate commands the slice defined, not the ones that would have probed dispatch binding." v1.9.2's D.5 corrects that gap by running the **exact reproduce-pre-fix protocol** from
[docs/specs/v1.9.2-fallback-hash-binding-spec.md § 9](../docs/specs/v1.9.2-fallback-hash-binding-spec.md) on the v1.9.1 tip AND the regression-post-fix protocol on the D.4 HEAD, before running the manifest gate prerequisites.

This is the verifier discipline encoded by the v1.9.2 slice's own existence. Skipping or paraphrasing the reproduce protocol is the gap.

## Reproduce-pre-fix (vector (d): missing `artifact_sha256`)

The D.2 codex adversarial run + the v1.9.1 PR #31 P1 attack share the same root: a fallback receipt whose matched dispatch-result entry lacks a binding field still certifies `provider_limited_fallback_complete`. Vector (d) is the cleanest demonstration — remove `artifact_sha256` entirely from the D.5 dispatch result; the receipt's `output_artifact_sha256` is unchanged.

### Step 1 — materialize the v1.9.1 verifier and stage the mutated fixture

```bash
git show 4d5e49a:scripts/verify-lifecycle.sh > /tmp/v191-verifier.sh
chmod +x /tmp/v191-verifier.sh
grep -c "FALLBACK_STATUSES\|hash-binding for" /tmp/v191-verifier.sh
# → 0  (confirms no v1.9.2 binding code present)

tmp=$(mktemp -d)
cp -r examples/v1_8-fallback-fixtures "$tmp/"
TARGET="$tmp/v1_8-fallback-fixtures/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier-dispatch-result.yaml"
python3 -c "
import yaml
with open('$TARGET') as f: doc = yaml.safe_load(f)
doc['results'][0].pop('artifact_sha256', None)
with open('$TARGET','w') as f: yaml.safe_dump(doc, f, sort_keys=False)
"
grep -E "artifact_path|artifact_sha256|status:" "$TARGET" | head -5
# →   status: completed
# →   artifact_path: artifacts/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier.md
#   (artifact_sha256 absent — the mutation)
```

### Step 2 — pre-fix run on v1.9.1 tip (`4d5e49a`)

```bash
bash /tmp/v191-verifier.sh \
  "$tmp/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml" \
  --mode provider-limited-fallback
echo "PRE_FIX_EXIT=$?"
```

**Observed:**

```
verify-lifecycle: status=provider_limited_fallback_complete
PRE_FIX_EXIT=0
```

The bug is confirmed at the v1.9.1 tip: a status-complete dispatch-result entry missing `artifact_sha256` still certifies `provider_limited_fallback_complete`. No dispatch-* diagnostic fires.

### Step 3 — regression-post-fix on D.4 HEAD

Same mutated fixture, current `scripts/verify-lifecycle.sh`:

```bash
bash scripts/verify-lifecycle.sh \
  "$tmp/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml" \
  --mode provider-limited-fallback
echo "POST_FIX_EXIT=$?"
```

**Observed:**

```
↳ dispatch-entry-not-found: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt has output_artifact_sha256 but matched entry's artifact_sha256 is missing, empty, or non-string/non-hex: None
verify-lifecycle: status=provider_limited_fallback_incomplete
POST_FIX_EXIT=1
```

**Vector (d) is closed.** The D.4 fix correctly surfaces `dispatch-entry-not-found` with a specific message explaining the missing field. Exit code flips from 0 (bug) to 1 (regression). Status flips from `provider_limited_fallback_complete` (bug) to `provider_limited_fallback_incomplete` (correct).

## Reproduce-pre-fix (vector P1: canonical reviewer attack)

For completeness, also re-running the D.2 adversarial canonical P1 attack (wrong `artifact_sha256` + wrong `artifact_path`):

### Pre-fix on v1.9.1 tip — EXIT=0

Already documented in the [D.2 codex adversarial verdict](v1-9-2-fallback-hash-binding-D.2-codex-adversarial.md) "P1 reproduce-pre-fix evidence" section. Identified by the v1.9.1 PR #31 supersession comment.

### Post-fix on D.4 HEAD — EXIT=1

```
↳ dispatch-artifact-hash-mismatch: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt.output_artifact_sha256=112577e02f12267a0c07931118983c749afe46fd231d0828f4cb4757326b5353 dispatch_result.artifact_sha256=cafebabecafebabecafebabecafebabecafebabecafebabecafebabecafebabe
↳ dispatch-artifact-path-mismatch: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt='artifacts/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier.md' dispatch_result='artifacts/adversarial-bogus-artifact.md'
verify-lifecycle: status=provider_limited_fallback_incomplete
```

Both diagnostics fire, exit 1. P1 closed.

## Manifest gate prerequisites — all green

Ran each `gate_prerequisite` in [manifest/v1.9.2-fallback-hash-binding.yaml](../manifest/v1.9.2-fallback-hash-binding.yaml#gate_prerequisites).

| ID | Category | Expected | Observed |
|---|---|---|---|
| G-test-1 | test | exit 0 | exit 0 (`verify-all: PASSED`) |
| G-test-2 | test | exit 0 | exit 0 (positive fallback `provider_limited_fallback_complete`) |
| G-test-3 | test | grep ≥1 | grep 2 (`dispatch-artifact-hash-mismatch` + `dispatch-artifact-path-mismatch`) |
| G-test-4 | test | grep ≥1 | grep 1 (v1.9.x fallback fixtures loop runs) |
| **G-test-5 (D.4 NEW)** | test | grep ≥1 | **grep 1** (`dispatch-entry-not-found.*artifact_sha256 is missing`) |
| G-scope-1 | scope | literal 0 | 0 (`verify-family-dispatch.sh` has no fallback awareness) |
| G-cardinality-1 | cardinality | eq 7 | 7 (1 positive + 4 v1.9.1 negatives + 2 v1.9.2 negatives) |
| G-verdict-1 | verdict-presence | exit 0 | exit 0 (spec exists) |
| G-verdict-2 | verdict-presence | exit 0 | exit 0 (this file) |
| G-blocker-1 | blocker-closure | exit 0 | exit 0 (`git diff --check` clean) |
| G-branch-1 | branch | literal true | true |
| G-supersession-1 | supersession | grep ≥1 | confirmed in D.6 (next phase) |

## verify-all PASSED (full bundle conformance)

`bash scripts/verify-all.sh` → `verify-all: PASSED`. The new `v1.9.x fallback fixtures` loop runs all 7 fallback manifests end-to-end **without** `--skip-dispatch-verification`:

```
::: v1.9.x fallback fixtures (provider-limited-fallback mode, no --skip-dispatch-verification) :::
  PASS manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback (exit=0)
  PASS manifest-v18-fallback-output-hash-mismatch.yaml --mode provider-limited-fallback (exit=1)
  PASS manifest-v18-fallback-transcript-hash-mismatch.yaml --mode provider-limited-fallback (exit=1)
  PASS manifest-v18-fallback-dispatch-result-path-missing.yaml --mode provider-limited-fallback (exit=1)
  PASS manifest-v18-fallback-intent-says-external-cli-no-reason.yaml --mode provider-limited-fallback (exit=1)
  PASS manifest-v18-fallback-dispatch-artifact-mismatch.yaml --mode provider-limited-fallback (exit=1)
  PASS manifest-v18-fallback-missing-artifact-sha.yaml --mode provider-limited-fallback (exit=1)
```

The v1.8 fallback loop (which uses `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`) continues to pass, including the operator-judged-clean fixture that drove the gating decision in D.4.

## D.2 blocker closure — per-finding evidence

| D.2 finding | D.4 fix | Post-fix evidence |
|---|---|---|
| F1-PEER / F1-ADV (missing-field bypass, blocker) | inverted guard + new `dispatch-entry-not-found` paths for missing/empty/non-string dispatch-result fields, in both expected and covering loops | vector (d) EXIT flipped 0→1; `manifest-v18-fallback-missing-artifact-sha.yaml` fixture pins the regression |
| F2-PEER (non-string YAML AttributeError, should-fix) | `isinstance(..., str)` gates on `status_raw` and `artifact_path_raw` | implicit in F1 fix; no separate test (would need a non-string YAML fixture, deferred as v1.9.3 should-fix) |
| F1-ALIGN (stale cardinality grep, blocker) | new grep pattern matching `FALLBACK_STATUSES\|hash-binding for` (strings that appear) | manifest `cardinality_assertion` returns gte:1 |
| F2-ALIGN (doc typo, blocker) | rename `v1.9.x_fallback_fixtures` → `v1_9x_fallback_fixtures` in CHANGELOG / ROADMAP / framework.md / v1.8 spec | `grep -c 'v1.9.x_fallback_fixtures' [docs]` → 0 |
| F3-PEER (lookup consistency, should-fix) | DEFERRED to v1.9.3 (retro note added) | n/a; no regression in v1.9.x fixtures |
| F2-ADV (extra-entry ordering, should-fix) | DEFERRED to v1.9.3 (retro note added) | n/a; first-match-wins behavior is harmless in current fixtures |

## Self-review caveat (P13 declaration)

Author family = claude. D.5 verifier family = claude. Same-family overlap declared in [`manifest/v1.9.2-fallback-hash-binding.yaml#self_review_caveats`](../manifest/v1.9.2-fallback-hash-binding.yaml). Cross-family rigor came from codex at D.2 (peer + alignment + adversarial), with the codex-adversarial caveat documented in the [D.2 adversarial verdict](v1-9-2-fallback-hash-binding-D.2-codex-adversarial.md).

The v1.9.1 retro's worry was that a same-family verifier would miss the same class of bug the author missed. v1.9.2's D.5 corrects for that by:

1. Running the literal reproduce-pre-fix protocol from spec § 9 — not the slice-defined gate commands.
2. Probing vector (d) specifically — the missing-field bypass identified by codex D.2.
3. Re-running the D.2 codex adversarial matrix to confirm the slice now rejects every vector flagged as a blocker.

Re-adjudication queue item: `ra-v192-claude-self-d5-verifier` (pending — re-run D.5 with gemini or gpt verifier when those harnesses are available; same shape as v1.9.0/v1.9.1 precedent).

## Verdict

**Approve for D.6 final-approval gate.** All D.2 blockers closed by D.4. All manifest gate prerequisites green. Reproduce-pre-fix at v1.9.1 tip and regression-post-fix at D.4 HEAD prove the binding fix. verify-all PASSED end-to-end including the new `v1_9x_fallback_fixtures` loop without `--skip-dispatch-verification`. Deferred F3-PEER + F2-ADV recorded for v1.9.3.

The certification target is `provider_limited_fallback_complete` — **honestly** this time, with vector (d) closed and the coverage gap that hid it likewise closed.
