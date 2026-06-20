---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing OpenCode Advisory Substrate D.5 Claude Verifier R2

## Verdict

Approve

## Corrections

None. This corrective R2 pass re-checks the committed tree at `4a695be` (not an
uncommitted worktree). The R1 artifact's three optional-hardening residual risks
have all been closed by `4a695be`:

- `opencode_model_ref` model segment is now charset-validated AND GLM-lineage
  checked on both the wrapper and verifier sides; the provider prefix is now
  charset-validated as a lowercase metadata token.
- `recovery_caveat` was removed from the high-entropy suppression set, so it is
  scanned like ordinary result metadata.
- `artifact_sha256` on failed advisory rows now requires the exact
  `sha256:missing` sentinel.

## Verification Notes

All five mandated R2 points pass at HEAD `4a695be`:

1. **`recovery_caveat` not suppressed — PASS.** `4a695be` deletes
   `"recovery_caveat"` from `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS`
   (`route_redaction.py:253-257`). The set now contains only generated
   capture/supersession ID fields: `capture_id`, `superseded_by_capture_id`,
   `supersedes_capture_ids`. `recovery_caveat` therefore flows through the full
   `scan_text_for_secrets` heuristic (high-entropy included) like any result
   scalar.

2. **Wrapper caveat uses stable placeholder — PASS.**
   `dispatch-family-review.sh:3237` sets `artifact_caveat_path="<expected-artifact>"`;
   the missing-artifact summary at `:3383` interpolates `${artifact_caveat_path}`,
   not the absolute `$resolved_artifact`. `recovery_caveat` is built from that
   summary (`:3394`, `:3397`). No absolute path or generated scratch ID enters
   the caveat text. Other summary branches (`:3377`, `:3381`) are static
   descriptive strings.

3. **OpenCode provider tokens lowercase — PASS.**
   `verify-family-dispatch.sh:2781-2790` rejects `opencode_provider_id` (and
   `serving_provider` when present) unless it matches `^[a-z][a-z0-9._-]*$`, and
   requires `serving_provider == opencode_provider_id`. `""`/`opencode` still
   rejected. Wrapper `endpoint_origin_label` likewise constrained to a coarse
   lowercase token.

4. **Failed rows require exact `sha256:missing` — PASS.**
   `verify-family-dispatch.sh:3294` now reads `if claimed_hash != "sha256:missing":`
   (was `not in ("sha256:missing", "", None)`). Empty/None no longer accepted.
   Dispatch always emits `sha256:missing` via `file_hash` on a missing artifact,
   so completed and failed paths stay consistent and fail-closed.

5. **Surviving invariants intact — PASS.**
   - GLM lineage: wrapper `is_glm_lineage` gates `expected_model`/logical
     `--model` and the `opencode_model_ref` model segment
     (`dispatch:806-838`). Verifier enforces GLM lineage on `expected_model`,
     `model_id`, `resolved_model`, `model_used`, `primary_model_requested`,
     every `model_candidate_list[]` element, and the `opencode_model_ref` model
     segment (`verify:2799-2837`), plus a p14 pin at `verify:1618-1624`.
   - Exact `provider/model`: both sides require `count("/") == 1`, provider ==
     `opencode_provider_id`, model `^[A-Za-z0-9][A-Za-z0-9._:-]*$`.
   - Endpoint hashing: `dispatch:2495-2520` hashes only
     `scheme://hostname[:port]`, emits `env:<ENV>:unset` and
     `env:<ENV>:set-unparseable` (incl. on `ValueError` from `parsed.port`); no
     raw URL/userinfo/query in the material. stdin-fed to avoid argv exposure.
   - Closed failure classes: `OPENCODE_FAILURE_CLASSES` is a 7-member frozenset
     (`verify:327-335`); dispatch clamps any non-enum to `malformed-output`
     (`:3756-3758`); the derivation ladder's `else` defaults non-verdict/clean
     exit-0 stdout to `malformed-output` (the removed `elif exit_code==0` branch
     was redundant — the block only runs when `artifact_status != completed`).
     Failed rows require a member; completed rows forbid the field
     (`verify:2838-2845`).
   - Tooling boundary: argv is JSON-encoded via python (`dispatch:3860-3877`),
     avoiding `opencode_model_ref` quoting bugs. `--family opencode` rejection
     and schema `propertyNames.not.enum` (top-level `cli_capability_matrix.opencode`
     blocked, nested `glm.execution_clis.opencode` allowed) unchanged from R1.

Bounded checks run: `python3 examples/model-routing-opencode-fixture.py` → exit
0, terminal `PASS model-routing-opencode-fixture`. `bash -n` on both scripts and
`ast.parse` on `route_redaction.py` → clean. `git show 4a695be` confirms the
diff scope (fixture +454, route_redaction −1, dispatch +67/−, verify +65/−). I
did not run the full `verify-all.sh` suite.

## Residual Risks

- **Self-reported provider integrity (inherent).** Cross-field consistency is
  enforced, but the system cannot physically attest the downstream
  OpenAI-compatible endpoint is the claimed provider. Correctly bounded by the
  `self-asserted-router` trust tier and advisory/non-gating posture; not a
  defect of this slice.
- **`recovery_caveat` high-entropy now scanned (low residual).** Removing the
  suppression means a wrapper-templated caveat that legitimately embedded a
  long benign token could in principle trip the heuristic; current caveat text
  is fixed-template with the `<expected-artifact>` placeholder and the
  fail-mode summary, so no false positive is expected. Net safer than R1.
