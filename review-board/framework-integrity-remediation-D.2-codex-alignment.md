---
id: framework-integrity-remediation-D.2-codex-alignment
deliverable_id: framework-integrity-remediation
phase: D.2
role: alignment
family: codex
evidence_labels_used: [direct-run, static-inspection]
reference_documents_consulted:
  - frameworks/llm-dev-v1/templates/04-review-board-alignment.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md
status: completed
---

# Alignment Review — framework-integrity-remediation / D.2 / codex

## 1. Architecture compliance

The implementation mostly follows the approved framework-only architecture: one new verifier script, ten lifecycle fixtures plus the D.6 helper, schema additions, verify-all fixture wiring, and doctrine/template prose updates are present in the expected bundle surfaces.

Two verifier behaviors do not match the approved contract and are blocking:

- `validate_FL` does not enforce the required role/phase/status frontmatter validation for non-Product lifecycle backing artifacts. It checks existence for `phase_b_canonical_verdict_path`, `phase_d3_canonical_verdict_path`, and `phase_d5_verifier_output_path`, but does not validate their frontmatter before accepting them. It also parses Phase B engineering verdict role/family without checking `phase`, `status`, or the full expected frontmatter shape.
- `validate_FL` does not implement the manifest-driven per-board Product verdict cardinality cross-check when `--manifest` is supplied with `review_rounds[]`; it enforces only the `>=1` Product floor and otherwise returns OK.

## 2. Diagram-architecture cross-reference

The implementation matches the state-machine ordering for the SPEC-6 r9 role-set normalization: missing required roles emit `missing-role`, duplicate roles emit `duplicate-role` only after all required roles are present, and the same-provider adversarial check runs after the role-set pass.

The state machine also requires frontmatter validation before hollow-value rejection and author-family checks, and Product cardinality validation when manifest review rounds are supplied. Those two states are not fully implemented.

## 3. Roadmap alignment

The B.3 r9 gate approved Phase C with zero preserved blockers and three non-blocking should-fix items. Phase C implemented the intended surfaces, and `bash frameworks/llm-dev-v1/scripts/verify-all.sh` passed. The two blockers below are D.2 implementation/spec mismatches, not spec re-review.

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| Role-set `{peer, peer, alignment}` emits `missing-role`, not `duplicate-role`. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:823` | Yes | direct-run: `lifecycle-claim-missing-role.md` exited 1 with `missing-role`; implementation at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:414`. |
| `duplicate-role` is reserved for duplicated roles after all three required roles are present. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:829` | Yes | direct-run temp fixture `{peer, peer, alignment, adversarial}` exited 1 with `duplicate-role`; implementation at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:417`. |
| Adversarial provider distinctness runs after role-set validation. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:839` | Yes | static-inspection: gated by `if not missing_required` at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:421`. |
| Product author-family exclusion fires on user-facing FL retros without requiring `--manifest`. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:891` | Yes | static-inspection: Product family check is inside `if user_facing:` and not manifest-gated at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:431`. |
| Missing manifest on `user_facing: true` emits `info-product-verdict-cardinality-skipped`. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:872` | Yes | direct-run: `lifecycle-claim-user-facing.md` exited 0 and emitted the info line; implementation at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:463`. |
| Forbidden phrase list has exactly the six approved phrases. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:330` | Yes | static-inspection: tuple at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:108`. |
| Hollow values include empty, `tbd`, `todo`, `<todo>`, `none`, `n/a`, case/whitespace tolerant. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:798` | Yes | static-inspection: set + strip/lower at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:116` and `:137`. |
| OFW disclaimer regex accepts the canonical fixture wording. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:915` | Yes | direct-run: `lifecycle-claim-outside-framework.md` exited 0; regex at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:120`. |
| `provider()` splits on the first hyphen and preserves case. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1001` | Yes | static-inspection: `family.split("-", 1)[0]`, no lowercasing, at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:200`. |
| D.6 gate validation delegates to `verify-d6-gate.sh <path>` and reports its exit code. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:910` | Yes | static-inspection: subprocess call and `r.returncode` diagnostic at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:474`. |
| Exit codes are 0 PASS, 1 FAIL, 2 SKIP, 64 usage. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:936` | Yes | direct-run: fixture suite passed; no-arg invocation exited 64 via `verify-all.sh`; implementation declarations at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:17`. |
| All cited lifecycle artifacts validate role/phase/status frontmatter. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:796` | No | direct-run temp fixtures with `status: halted` in B.3 canonical and B.1 alignment artifacts still exited 0; implementation only checks path existence at `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:346` and partial role/family parsing at `:395`. |
| Manifest `review_rounds[]` triggers per-board Product verdict cardinality cross-check. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:865` | No | direct-run temp manifest with two B.1 review rounds and one Phase B Product verdict still exited 0; implementation has no cardinality branch after `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:463`. |
| `verify-all.sh` does not add `verify-lifecycle-claim.sh` to generic checks and runs ten fixtures plus no-arg 64 assertion. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1063` | Yes | static-inspection/direct-run: `checks=(...)` excludes it at `frameworks/llm-dev-v1/scripts/verify-all.sh:15`; lifecycle block at `:74`; verify-all passed. |
| Schema enum preserves existing six entries and appends `1.4.1`; `lifecycle_mode` is optional. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1113` | Yes | static-inspection: enum at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:192`, required list at `:95`, field at `:783`. |
| Doctrine/template prose surfaces are present. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:172` | Yes | static-inspection: P18 at `frameworks/llm-dev-v1/framework.md:771`; mode discipline at `frameworks/llm-dev-v1/playbook.md:534`; template surfaces verified in 00/02/08/09/13 and `tokens.md`. |
| §11 function/cli-flag/schema-field/test anchors resolve to on-disk surfaces. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:2284` | Mostly | Anchor rows resolve, but two verifier function behaviors do not satisfy their anchored contracts: frontmatter validation and Product cardinality. |

## 5. Backward compatibility

Schema compatibility is preserved: existing manifest versions remain in order with `"1.4.1"` appended, `lifecycle_mode` is optional, and no new top-level required field was added.

The blocking issues are verifier false negatives, not compatibility breaks. They allow invalid lifecycle backing to pass when the spec requires failure.

## 6. Consistency check

No contradiction with the B.3 r9 entry gate was found. The r9 closure of SPEC-6 is implemented correctly for the normalized `missing-role` / `duplicate-role` semantics. The current blockers are new Phase D implementation gaps against the approved §4.9 / §10.2 contract.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| Non-Product lifecycle artifacts are accepted without validating required role/phase/status frontmatter. | No | n/a | blocking |
| Manifest-supplied `review_rounds[]` does not trigger Product verdict per-board cardinality validation. | No | n/a | blocking |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | `verify-lifecycle-claim.sh` accepts invalid frontmatter on non-Product lifecycle backing artifacts. Direct probes changed the cited B.3 canonical verdict and a cited B.1 alignment verdict from `status: completed` to `status: halted`; both still passed. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:796`; state machine at `:2147`; doctrine at `frameworks/llm-dev-v1/framework.md:780` | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:346`; `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:395`; Product-only status validation exists at `:455`, showing the missing general validator. | direct-run | Add explicit frontmatter validation for every required lifecycle backing artifact: Phase A spec, Phase B canonical, Phase B engineering verdicts, D.3 canonical, and D.5 verifier. Validate expected `phase`, `role`, and `status: completed` before accepting the lifecycle claim. |
| A-2 | `--manifest` with `review_rounds[]` does not enforce the per-executed-board Product verdict cardinality cross-check. A temp user-facing fixture with two B.1 review rounds and only one Phase B Product verdict exited 0. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:269`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:865`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:562` | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:431`; `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:463` | direct-run | Implement the `manifest.review_rounds[]` cardinality branch in `validate_FL` when `user_facing: true`: count executed user-facing Phase B boards/rounds from the manifest, require corresponding resolvable Phase B Product verdict entries, and continue to emit `info-product-verdict-cardinality-skipped` only when the manifest/review-round data is absent. |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Needs Fixes

## 10. Notes

Direct-run checks performed:

- `bash frameworks/llm-dev-v1/scripts/verify-all.sh` — PASSED.
- `bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh --retro frameworks/llm-dev-v1/examples/lifecycle-claim-missing-role.md` — exited 1 with `missing-role`.
- Temp duplicate-role fixture `{peer, peer, alignment, adversarial}` — exited 1 with `duplicate-role`.
- `bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh --retro frameworks/llm-dev-v1/examples/lifecycle-claim-user-facing.md` — exited 0 and emitted `info-product-verdict-cardinality-skipped`.
- Temp bad-frontmatter fixtures for B.3 canonical and B.1 alignment `status: halted` — both unexpectedly exited 0.
- Temp user-facing manifest with two B.1 `review_rounds[]` and one Phase B Product verdict — unexpectedly exited 0.
