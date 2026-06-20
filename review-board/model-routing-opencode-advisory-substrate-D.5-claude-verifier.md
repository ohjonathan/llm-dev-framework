---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing OpenCode Advisory Substrate D.5 Claude Verifier

## Verdict

Approve

## Reviewer Findings

Non-author (Codex authored; Claude verifier seat) consolidation of the two D.2
reviews (claude-peer: Approve; gemini-adversarial: Approve). I independently
re-inspected the cited line ranges and ran the fixture. No finding blocks the
follow-up. Each mandated verification item passed:

- **GLM lineage + `opencode_model_ref` enforced in BOTH paths — PASS.**
  Wrapper validator (`dispatch-family-review.sh:810-844`) gates
  `expected_model`/logical `--model` (`auto`/empty refused), `opencode_model_ref`
  exactness (one `/`, provider==`opencode_provider_id`, model segment
  `^[A-Za-z0-9][A-Za-z0-9._:-]*$`, GLM lineage). Verifier mirror
  (`verify-family-dispatch.sh:2779-2829`) re-checks `opencode_model_ref`,
  `expected_model`, `model_id`, `resolved_model`, `model_used`,
  `primary_model_requested`, and every `model_candidate_list[]` element for GLM
  lineage. `provider_id in {"", "opencode"}` rejected on both sides.

- **Tooling-not-family isolation — PASS.** `--family opencode` rejected at
  dispatch (`:479`) and verifier (`:2603`). Schema `propertyNames.not.enum:
  ["agy","opencode"]` blocks a top-level `cli_capability_matrix.opencode` while
  `cli_capability_matrix.glm.execution_clis.opencode` is permitted. Advisory
  routes carry `advisory_only:true` + `advisory_mode:route`, so they are
  non-gating and never enter strict-P3 cardinality.

- **Redaction strict after dropping broad `recovery_caveat` suppression — PASS.**
  The diff adds `recovery_caveat` (plus capture-id identifier fields) to a new
  `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS` set that only suppresses the
  *high-entropy heuristic*; all targeted detectors (bearer/sk/JWT/cloud-key/
  secret-URL scans via `scan_text_for_secrets`) still run on the field. Path-shape
  and identifier-shape suppression are OR-combined, not a blanket skip.

- **Failure classes fail closed — PASS.** Dispatch derives a class only when
  `artifact_status != completed` (`:3725`) and clamps any non-enum value to
  `malformed-output` (`:3756-3758`); the regex ladder defaults non-verdict/clean
  exit-0 stdout to `malformed-output`. Verifier requires a member of the
  closed `OPENCODE_FAILURE_CLASSES` frozenset on `failed` rows and forbids the
  field on non-failed rows (`:2830-2838`). Failed rows without a verdict artifact
  must record `artifact_sha256:'sha256:missing'` (`:3285-3291`), which
  `file_hash` emits on a missing path (`dispatch:2636`).

- **Forgery + trust safeguards — PASS.** Result-only and intent-only OpenCode
  tuples both fail (the advisory gate fires when *either* side asserts
  `opencode`); `evidence_trust_tier` is pinned to `self-asserted-router` and
  `first-party-native` is rejected; endpoint hashing is bounded to
  `scheme://hostname[:port]` with `:unset` / `:set-unparseable` sentinels.

- **Schema/fixture coverage — PASS.** Fixture exercises top-level-opencode
  rejection (`cli-capability-top-level-opencode-rejected`) and nested
  `glm.execution_clis.opencode` acceptance (`cli-capability-glm-opencode-accepted`),
  plus forged-first-party, non-GLM lineage on intent/result/model_ref, all seven
  failure classes end-to-end, and secret/endpoint leak surfaces.

- **Board evidence does not over-claim — PASS.** Both D.2 artifacts state
  OpenCode "cannot enter strict-P3 cardinality" / "preserving strict-P3
  cardinality" as tooling. No artifact asserts strict-P3 eligibility.

## Verification Notes

- `python3 examples/model-routing-opencode-fixture.py` → exit 0, terminal
  `PASS model-routing-opencode-fixture`; all wrapper + verify subcases pass.
- Re-read enforcement at the exact cited offsets (dispatch 800-854, 3724-3759,
  2626-2636; verify 327-335, 2779-2838, 3278-3296) — claims in both D.2 reviews
  match the source.
- Inspected `git diff main...HEAD` for `route_redaction.py` (additive, +23)
  and the schema (enum widening + doc, +22). No regression to S2
  endpoint-origin logic.
- Static-inspection only; I did not run the full `verify-all.sh` suite.

## Residual Risks

- **`opencode_model_ref` provider prefix has no standalone charset regex**
  (peer-noted). Constrained only by equality with `opencode_provider_id`
  (checked non-empty/≠`opencode`). Low severity: single quoted argv token and
  JSON-key-encoded config — cosmetic drift at most, no injection. Optional
  hardening: apply the segment regex to the provider prefix too.
- **`recovery_caveat` high-entropy suppression is heuristic-wide** (peer-noted).
  A high-entropy secret matching no targeted pattern could slip through that one
  field. Acceptable: the caveat is wrapper-templated to the stable
  `<expected-artifact>` placeholder and never interpolates env/secret values;
  identity gates already constrain forged results.
- **`artifact_sha256` check accepts `""`/`None` as well as `sha256:missing`**
  on failed advisory rows (`verify:3287`). Slight laxity vs the contract's
  literal `sha256:missing`, but dispatch always emits `sha256:missing` and no
  artifact exists to verify, so it remains fail-closed. Optional: tighten to the
  exact sentinel.
- **Self-reported provider integrity** (gemini-noted): the system enforces
  cross-field consistency but cannot physically audit that the downstream
  OpenAI-compatible endpoint is the claimed provider — inherent to the
  self-asserted-router trust tier and correctly bounded as advisory/non-gating.
