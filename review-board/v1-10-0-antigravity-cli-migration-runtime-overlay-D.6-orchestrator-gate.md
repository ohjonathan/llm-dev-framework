---
id: v1-10-0-antigravity-cli-migration-runtime-overlay-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-runtime-overlay
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
captured_at: 2026-05-24T22:30:00Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - Optional-live-AGY-import-inventory-capture-against-real-imported-plugins
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Runtime Overlay (Slice 3)

## Certification statement

**`provider_limited_fallback_complete`** for Slice 3 of
v1-10-0-antigravity-cli-migration.

The implementation session is a single Claude session; the strict-
P3 review path (three non-author-family CLIs producing verdict-
shaped evidence in the current session) is not achievable. Author
family is `claude`. The two non-Claude review families available
locally are `codex` and `gemini`; AGY counts as a gemini substrate
(execution_cli only), gpt counts as a codex substrate (provider
equivalence), so there are exactly two distinct non-author review
families in this session. Per the source handoff Lifecycle Review
Path, the slice routes to provider-limited fallback honestly: D.6
+ Phase E are mandatory and present; D.2 / D.3 / D.5 ship as honest
stubs labeled `provider_limited_fallback: true`.

Strict-P3 is **NOT** certified for Slice 3. Closure of the
deferred review chain routes to a maintainer dispatch under a
multi-CLI environment.

## Implementation obligations — verification

The source implementation orchestrator prompt
([`docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-dispatch-verifier-maintainer-release-prompt.md`](../docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-dispatch-verifier-maintainer-release-prompt.md)'s
sibling for Slice 3) lists seven implementation obligations (A
through G). All seven are present in this slice.

| Obligation | Surface | Status |
|------------|---------|--------|
| A. AGY overlay target in generator | [scripts/generate-overlays.sh](../scripts/generate-overlays.sh) — target allowlist widened to `codex\|claude\|gemini\|agy\|all`; `--target all` derives `["codex","claude","gemini","agy"]`; `make_agy()` writes `plugin.json` at the package root with `metadata.overlay_target=agy`, `evidence_role=none`, `strict_p3_evidence=false`, `rendered_prompts_required_for_evidence=true`, `hook_output_policy=gate-run-artifact-only`, and the five generated skill entries | complete |
| B. Wrapper support | [scripts/llm-dev](../scripts/llm-dev) — usage advertises `--target codex\|claude\|gemini\|agy\|all` and the optional `--agy-import-manifest` arg; delegation passes `"$@"` through unchanged | complete |
| C. Generated AGY package shape | `<out>/overlays/agy/{plugin.json,overlay-metadata.yaml,references/,scripts/,skills/}`; `plugin.json` parses; metadata identifies `overlay_target: agy`; the root `.llm-dev-overlay-manifest.json` includes `agy` in `targets`; `agy plugin validate` reports `[ok]` with 5 skills processed when AGY 1.0.2 is locally available | complete |
| D. Import inventory boundary | [scripts/generate-overlays.sh](../scripts/generate-overlays.sh) emits `overlays/agy/references/import-inventory.md` documenting the allowed inventory fields (`plugin_name`, `plugin_version`, `source_runtime`, `import_source`, `observed_at_utc`) and the forbidden keys/patterns; safe inventories pass validation and get recorded as `import-inventory.recorded.json` with `evidence_role: none`. Imported inventory MUST NOT be cited as dispatch/D.2/D.5/D.6/strict-P3/receipt/verifier evidence | complete |
| E. Refuse override attacks | `validate_agy_imports()` hard-fails (exit 64) BEFORE any overlay file is written when an inventory tries to override `prompt_sha256`, `artifact_hash`, `prompt_path`, `evidence_path`, `evidence_role`, `lifecycle_receipt`, `receipt_hash`, `template_id`, `strict_p3_*`, secret keys (`account_id`, `email`, `refresh_token`, `access_token`, `api_key`, `client_secret`), or string values matching the strict-P3 status pattern, path traversal (`../`), or framework-path hijack (`framework.md`, `templates/`, `manifest/`, `tokens.md`, `playbook.md`). F15 covers all four required attack classes (prompt_sha256, path traversal, evidence_role mutation, strict-P3 status injection); the refusal phase is pre-publication and `<out>/overlays/` is never created | complete |
| F. Fixture coverage | [examples/v1_10_0-agy-cli-migration-fixtures/F15-agy-overlay.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F15-agy-overlay.yaml) — structural fixture with five provenance fields and `runner_output_kind: structural`; body covers the positive case, the four override-attack refusal cases, the safe-inventory recording case, and the plugin-import boundary attestation. README updated with the Slice 3 inventory table. [examples/runtime-overlay-fixture.py](../examples/runtime-overlay-fixture.py) extended with `REFERENCES_BY_RUNTIME`, `AGY_PLUGIN_METADATA_REQUIRED`, `AGY_OVERRIDE_ATTACKS`; `validate_overlay` default `expected_targets` widened to include `agy`; new direct `--target agy`, wrapper `--target agy`, safe-inventory recording, and cross-target rejection blocks; `agy plugin validate` invoked when locally available. AGY fixture-provenance loop in `scripts/verify-all.sh` PASSes all 18 fixtures (Slice 1's 8 + Slice 2's 9 + Slice 3's F15) | complete |
| G. Architecture docs | [docs/runtime-overlay-architecture.md](../docs/runtime-overlay-architecture.md) — section 2 runtime evidence row added for AGY (1.0.2; `plugin list/import/install/uninstall/enable/disable/validate/link`); section 4 Output B diagram lists the AGY plugin package; section 7 packaging block documents `agy/plugin.json` at the root, the `import-inventory.md` reference, the `validate_agy_imports` refusal contract, and the imported-plugin non-evidence boundary; section 7 metadata example widened to include `agy`; section 11 acceptance criteria add the `agy plugin validate` smoke check and the AGY plugin-import boundary. No edits to the v1.10.0 AGY proposal body, `framework.md`, `tokens.md`, schema, example manifests, dispatch/verifier scripts, or `scripts/verify-all.sh` | complete |

## Hard-invariant attestation

| Invariant | Verification |
|-----------|--------------|
| No `family: agy` | `RG-v1.10.0-ro-4-no-family-agy-introduced` passes (0 ACTIVE hits in `manifest/v1-10-0-antigravity-cli-migration-runtime-overlay.yaml` + F15) |
| Overlays are ergonomics only | AGY plugin.json metadata stamps `evidence_role: none`, `strict_p3_evidence: false`, `rendered_prompts_required_for_evidence: true`, `hook_output_policy: gate-run-artifact-only`; mirrored by `overlays/agy/overlay-metadata.yaml`; documented in `references/evidence-boundary.md` (shared) and `references/import-inventory.md` (AGY-specific) |
| No default flip | Slice 3 does not touch `scripts/cli-probe.sh`, dispatch/verifier scripts, or any default-resolution code path. Gemini remains the default until Slice 4 |
| No dispatch / verifier behavior change | `RG-v1.10.0-ro-6` shows `git diff main..HEAD` for the forbidden surfaces (`scripts/cli-probe.sh`, `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/verify-all.sh`, `templates/02-phase-dispatch-handoff.md`, schema, examples, tokens, `framework.md`, proposal body) is empty (G-scope-3) |
| AGY + Gemini CLI = one google/gemini provider slot | Provider/family cardinality is owned by Slice 1's schema (F7) and Slice 2's verifier predicate (F8b). Slice 3 does not touch either surface |
| Override attempts fail closed | `validate_agy_imports()` refuses BEFORE publication; F15 documents all four required attack classes; `examples/runtime-overlay-fixture.py` exercises each attack and asserts exit 64 + stderr token + no `<out>/overlays/` written |
| Plugin install / import inventory / skill activation / hook output ≠ evidence | `references/import-inventory.md` records the rule explicitly; recorded inventory carries `evidence_role: none` and `strict_p3_evidence: false`; `references/evidence-boundary.md` (shared) restates the strict-P3 evidence path (rendered prompt bytes, lifecycle receipts, verifier command output, D.6 final approval) |

## Forbidden-path attestation

`G-scope-3` (manifest gate prerequisite) verifies that no edits
land in any of:

- `tokens.md`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-all.sh`
- `framework.md`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`

This protects Slice 1 (probe-schema, merged in PR #43), Slice 2
(dispatch-verifier, merged in PR #44), Slice 4 (default flip,
upcoming), the proposal-body wayfinding rule, and the DC-18
framework-doctrine follow-up which remains a separate workstream.

## AGY plugin-import boundary attestation

The Slice 3 implementation surface preserves the non-evidence
boundary for AGY plugins and their imported inventory:

- generated AGY metadata (`plugin.json` and `overlay-metadata.yaml`)
  both stamp `evidence_role: none`, `strict_p3_evidence: false`,
  `rendered_prompts_required_for_evidence: true`, and
  `hook_output_policy: gate-run-artifact-only`;
- `references/import-inventory.md` documents the allowed-field
  contract and the forbidden-field refusal contract;
- `validate_agy_imports()` enforces the refusal contract
  pre-publication;
- safe inventories are recorded as `import-inventory.recorded.json`
  with `evidence_role: none` and `strict_p3_evidence: false` at the
  top of the recorded file;
- F15 documents all four required attack classes and asserts the
  refusal phase + non-success outcome;
- `examples/runtime-overlay-fixture.py` exercises every attack and
  the safe-inventory recording path;
- `references/evidence-boundary.md` (shared) restates the strict-P3
  evidence path (rendered prompt bytes, lifecycle receipts,
  verifier output, D.6 final approval) and excludes plugin install,
  import inventory, skill activation, and hook output.

## Deferred dispatch (maintainer-owned)

| Item | Owner | Closure command (when multi-CLI environment available) |
|------|-------|--------------------------------------------------------|
| D.2 codex peer | maintainer | `bash scripts/dispatch-family-review.sh --deliverable v1-10-0-antigravity-cli-migration-runtime-overlay --phase D.2 --role peer --family codex` |
| D.2 codex alignment | maintainer | `... --role alignment --family codex` |
| D.2 codex adversarial | maintainer | `... --role adversarial --family codex` |
| D.3 canonical consolidation | maintainer | `... --phase D.3 --role meta-consolidator --family codex` |
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` (optionally add `--expected-cli agy` to dogfood the Slice 2 substrate while attesting the same gemini-family verdict — provider cardinality unchanged) |
| Optional live AGY import-inventory capture | maintainer (multi-runtime environment) | Re-run the AGY `--agy-import-manifest` validator against a real AGY-imported plugin inventory to upgrade F15 from `runner_output_kind: structural` to a live capture with a real SHA-256 |

## Maintainer release actions

Per the source handoff Release Policy, all release actions are
maintainer-deferred unless explicitly authorized. This slice ends
with changes staged in the working tree of
`codex/v1-10-0-agy-runtime-overlay`:

| Action | Status |
|--------|--------|
| git commit | deferred — maintainer |
| git tag | deferred — maintainer |
| git push | deferred — maintainer |
| GitHub PR / merge | deferred — maintainer |
| GitHub release | deferred — maintainer |
| Issue closure | deferred — maintainer |

Restamping commits in this workstream are mechanical-only per
`framework.md:1117-1120`: only ROADMAP status/SHA lines and proposal
metadata `TBD` fields may change; verifier, schema, template,
token, script, fixture, and runtime payload changes are forbidden
in restamps.

## Final status string

```
v1-10-0-antigravity-cli-migration-runtime-overlay: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
