---
id: issue-5-lifecycle-receipts-D.2-codex-alignment
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: alignment
family: codex
status: completed
evidence_labels_used: [direct-run]
---

## Summary
Needs Fixes. The new surfaces are present, `dispatch-family-review.sh --append-receipt` does reject missing template provenance, and `verify-d6-gate.sh --manifest` delegates through a quoted script invocation rather than evaluating the table's Reproduction cell. The strict-P3 proof is not alignment-complete yet: lifecycle receipts are not bound to the specific dispatch entries they claim, several receipt hash fields are not validated, and the D.6 strict row check accepts non-exact prerequisites.

## Findings
- Ontos activation loaded `issue-5-lifecycle-receipts-spec`; no declared dependencies were present in the spec frontmatter.
- `bash scripts/dispatch-family-review.sh ... --append-receipt /tmp/provenance-check-receipts.yaml --phase B.1` without `--template-id` / `--template-version` exited 64 with the expected provenance-required diagnostic.
- `bash scripts/verify-adopter.sh manifest/example-manifest.yaml` exits 0 and prints the manifest-conformance-only caveat.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml examples/d6-strict-fixture-passing.md` exits 0, but that success is unsafe because the lifecycle verifier accepts receipts that are not tied to the named dispatch entries.
- `bash scripts/verify-all.sh` currently exits 1 in this workspace because `verify-family-dispatch.sh` discovers issue-5 dispatch-result files with failed Gemini entries. That may be workspace-state noise from ongoing review dispatch, but it means the current workspace does not satisfy acceptance criterion 1 as-run.

## Blockers
- **ID:** CODE-ALIGN-1
  `scripts/verify-lifecycle.sh` does not bind each receipt to a matching dispatch-result entry. Lines 610-653 only run `verify-family-dispatch.sh --require-complete` once per `(intent_path, result_path)` pair and never assert that the pair contains a completed dispatch for the receipt's `(phase, role, family)`, `output_artifact_path`, `output_artifact_sha256`, `prompt_sha256`, or transcript path. Direct-run evidence: `bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml --mode strict-p3` returns `status=strict_p3_review_complete`, even though the fixture's `fixture-B.1-claude-sonnet-peer` receipt points at `framework-integrity-remediation-r8-dispatch-intent/result`, whose dispatch entries are Codex alignment, Gemini adversarial, and Codex meta-consolidator only. This leaves the core strict-P3 invariant bypassable by attaching a receipt to any unrelated passing dispatch bundle.
- **ID:** CODE-ALIGN-2
  Receipt hash binding is incomplete. `verify-lifecycle.sh` recomputes only `output_artifact_sha256` and checks only existence for `transcript_or_log_path`; `prompt_sha256` and `input_artifact_sha256` are required as non-hollow fields but are not format-checked, recomputed, or compared to dispatch-result hashes. Direct-run evidence: changing the first receipt's `prompt_sha256` to `not-a-sha` in a temp inventory still produces `status=strict_p3_review_complete`. Also, `check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml examples/lifecycle-receipt-fixtures/receipts-strict-happy.yaml` fails because the unquoted zero-padded prompt/input hashes parse as integers, while `verify-lifecycle.sh` accepts the same inventory.
- **ID:** CODE-ALIGN-3
  The D.6 strict row check is not the exact check required by the spec. Both `verify-d6-gate.sh` lines 225-237 and `verify-lifecycle.sh` lines 693-710 use `norm.startswith(STRICT_ROW_TEXT)`, while the spec requires the Prerequisite to be exactly `Strict-P3 lifecycle receipts verified`. Direct-run evidence: a temp copy of `examples/d6-strict-fixture-passing.md` with `Strict-P3 lifecycle receipts verified forged suffix` still exits 0 under `bash scripts/verify-d6-gate.sh --strict-p3`. The script also exits 0 in row-only mode when no `--manifest` or frontmatter manifest path is available, so strict D.6 can pass without proving lifecycle honesty.
- **ID:** CODE-ALIGN-4
  Same-provider adversarial waiver proof is under-enforced in `verify-lifecycle.sh`. The spec says a same-provider adversarial receipt may pass only when the manifest lists the `(phase, family)` in `cross_provider_adversarial_passes` and a verdict-presence gate cites the artifact. Lines 354-361 reduce waivers to a `(phase, family)` set, and lines 526-533 accept that tuple without checking the waiver provider, artifact path, or any `gate_prerequisites` verdict-presence citation. That leaves a strict-P3 verifier path that can waive the adversarial-provider distinction without the required artifact proof.

## Should-fix
- Add lifecycle inventory schema validation to `verify-lifecycle.sh` or `verify-all.sh`, and quote fixture hash scalars so the bundled inventories are schema-valid YAML.
- Validate `p3_exception.required_dispatch_bundles[]` in the warning-only path; current code checks name/certification/text caveats but not the declared completed wrapper bundles.
- Add a real round input to `dispatch-family-review.sh --append-receipt`; it currently writes `round: 1` while the verifier has latest-round semantics.
