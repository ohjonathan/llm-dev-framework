---
id: issue-5-lifecycle-receipts-B.1-codex-alignment
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: alignment
family: codex
status: completed
evidence_labels_used: [direct-run]
---

## Summary
Needs Fixes. The branch implements the seven named surfaces and `bash scripts/verify-all.sh` plus `bash scripts/verify-adopter.sh manifest/example-manifest.yaml` pass, including the manifest-only caveat. However, the strict-P3 proof is still not aligned with the spec's central promise: lifecycle receipts are not fully hash-bound to the prompt/input bytes or to the specific dispatch result entry they cite, and `verify-d6-gate.sh --strict-p3` can exit 0 without delegating to `verify-lifecycle.sh`. Those gaps keep the D.6 self-attestation failure class partially open.

## Findings
- `scripts/verify-lifecycle.sh` exists and covers the broad shape from component 1: strict-p3 mode, inventory resolution from `lifecycle_receipt_inventory_path`, expected tuples over B.1/B.2/D.2/D.5, output-artifact hash recomputation, frontmatter checks, author-family exclusion, adversarial provider distinction, fallback exception handling, and per-receipt `verify-family-dispatch.sh --require-complete` subprocess calls.
- `scripts/verify-d6-gate.sh` implements `--strict-p3` and `--manifest`, checks for the lifecycle row, uses `command-exit-0`, and avoids evaluating the Reproduction column. The strict path is incomplete because the manifest/delegation step is optional and a no-manifest strict run exits 0 after row presence only.
- `scripts/dispatch-family-review.sh --append-receipt` is implemented with required `--phase`, `--template-id`, and `--template-version` flags, appends only after the result file write, and rejects missing explicit provenance. The receipt writer reuses prompt/artifact/raw hashes and timestamps, but the verifier does not later prove those receipt fields match the cited dispatch result entry.
- `scripts/llm-dev verify-lifecycle <manifest>` delegates to `verify-lifecycle.sh --mode strict-p3`, with an optional `--allow-warn` passthrough.
- `manifest/deliverable-manifest.schema.yaml` additively accepts `manifest_version: "1.6.0"` and defines optional top-level `lifecycle_receipt_inventory_path` without breaking older versions.
- `manifest/lifecycle-receipt-inventory.schema.yaml` defines the requested canonical receipt fields, including `run_id`, tuple identity, provider/template fields, prompt/input/output hashes, transcript path, timestamps, exit code, strict/fallback booleans, and dispatch intent/result paths.
- Template 07, README, framework doctrine, and playbook all add the intended caveat/forbiddance language: `verify-adopter.sh` is manifest-conformance-only, local receipts are consistency-bound but unsigned, and D.6/merge/closure/"llm-dev complete" claims require strict lifecycle success or the named warning-only provider-limited exception.

## Blockers
- **ID:** ALIGN-BLOCKER-1
  `verify-lifecycle.sh` does not actually validate the receipt's prompt/input hash binding or bind a receipt to the specific dispatch result entry that produced it. The verifier checks field presence/types at `scripts/verify-lifecycle.sh:493`, recomputes only `output_artifact_sha256` at `scripts/verify-lifecycle.sh:552`, and then runs `verify-family-dispatch.sh` against the whole cited intent/result file at `scripts/verify-lifecycle.sh:610`; it never compares `receipt.prompt_sha256`, `receipt.input_artifact_sha256`, `receipt.output_artifact_path`, or `receipt.output_artifact_sha256` to a matching result entry. Direct run evidence: `examples/lifecycle-receipt-fixtures/receipts-strict-happy.yaml:31` and `:53` contain dummy prompt/input hashes, while `review-board/framework-integrity-remediation-r8-dispatch-result.yaml:77` has the real Codex prompt hash, yet `bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml --mode strict-p3` returned `verify-lifecycle: status=strict_p3_review_complete`. This diverges from spec components 1 and 6, which promise hash-bound execution receipts.

- **ID:** ALIGN-BLOCKER-2
  Dispatch-bundle attestation is not receipt-specific. A receipt only names `dispatch_intent_path` and `dispatch_result_path`; if that pair passes as a bundle, the receipt is treated as attested even when the cited bundle does not contain that receipt's family/role/artifact. The strict-happy fixture demonstrates the gap: the Claude peer receipt at `examples/lifecycle-receipt-fixtures/receipts-strict-happy.yaml:22` cites the r8 dispatch pair at `:41`, but that intent explicitly says Claude is not recorded there (`review-board/framework-integrity-remediation-r8-dispatch-intent.yaml:47`). The no-skip direct run still returned `strict_p3_review_complete`. This diverges from the spec's promise that every required `(phase, role, family)` receipt has dispatch-bundle attestation.

- **ID:** ALIGN-BLOCKER-3
  Strict receipts are not required to be strict candidates. The code only rejects `strict_p3_candidate=true` combined with `provider_limited_fallback=true` (`scripts/verify-lifecycle.sh:542`) and sets `fallback_seen` when fallback is true (`scripts/verify-lifecycle.sh:549`); a required receipt with both booleans false is not rejected and can still contribute to `strict_p3_review_complete` at `scripts/verify-lifecycle.sh:775`. That leaves a third, non-strict/non-fallback state even though the spec says strict-P3 has no unknown loophole and strict mode exits 0 only for real strict-P3 review completion.

- **ID:** ALIGN-BLOCKER-4
  `verify-d6-gate.sh --strict-p3` can pass without proving lifecycle receipts. With no `--manifest` and no frontmatter manifest path, it exits 0 after row presence and prints a warning (`scripts/verify-d6-gate.sh:287` and `:306`). Direct run: `bash scripts/verify-d6-gate.sh --strict-p3 examples/d6-strict-fixture-passing.md` exited 0 while saying to supply a manifest to fully verify receipts. The same row matcher accepts prerequisites that merely start with the required text (`scripts/verify-d6-gate.sh:223`), while the spec says the prerequisite is exactly `Strict-P3 lifecycle receipts verified`. This diverges from component 2's promise that strict mode delegates to `verify-lifecycle.sh` to prove the row is honest.

## Should-fix
- `scripts/dispatch-family-review.sh --append-receipt` always writes `round: 1` (`scripts/dispatch-family-review.sh:1898`) and rejects duplicate `(phase, role, family, round)` receipts instead of offering a round bump path (`scripts/dispatch-family-review.sh:1944`). That makes multi-round receipt handling manual despite the spec's latest-round model.
- The lifecycle verifier documents five statuses, including `implementation_verified`, but the current code has no path that emits `implementation_verified`; either implement the staged status or narrow the documented status enum.
- `manifest/issue-5-lifecycle-receipts.yaml` says the gate prerequisites include the new strict-P3 row (`manifest/issue-5-lifecycle-receipts.yaml:137`), but the actual `gate_prerequisites` list shown through `:178` has only the six standard categories and no strict lifecycle row. If generated D.6 artifacts are manifest-driven, this can omit the required row before Template 07 compensates manually.
