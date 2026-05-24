---
id: v1-10-0-antigravity-cli-migration-runtime-overlay-retro
deliverable_id: v1-10-0-antigravity-cli-migration-runtime-overlay
type: log
status: complete
date: 2026-05-24
target_release: v1.10.0
---

# v1.10.0 — AGY CLI Migration Runtime Overlay (Slice 3) Retro

## 1. Goal

Implement Slice 3 of `v1-10-0-antigravity-cli-migration`: add the
Antigravity (`agy`) target to the Output B runtime overlay generator
(`scripts/generate-overlays.sh`) and the adopter wrapper
(`scripts/llm-dev generate-overlays`), preserving the non-evidence
boundary established by `docs/runtime-overlay-architecture.md`. Add
the F15 fixture and extend `examples/runtime-overlay-fixture.py` to
prove the AGY package shape, override-attack refusal, and safe-
inventory recording. Update the architecture doc to document AGY as
an Output B target without blurring the import-inventory provenance
boundary. Preserve dispatch, verifier, default-resolution, schema,
tokens, Template 02, and the Slice 2 AGY substrate exception
untouched.

## 2. Outcome

All seven implementation obligations from the source orchestrator
prompt landed.

- **A. AGY overlay target.** `scripts/generate-overlays.sh` target
  allowlist widened to `codex|claude|gemini|agy|all`; `--target all`
  now derives `["codex", "claude", "gemini", "agy"]`. New optional
  `--agy-import-manifest <path>` arg accepted in bash arg parsing
  and threaded through to the Python heredoc as `sys.argv[5]`.
  `make_agy(runtime_dir)` writes `plugin.json` at the package root
  (matching `agy plugin install`'s discovery contract, confirmed via
  the CLI's "failed to read plugin.json: open <path>/plugin.json"
  error message) with `name`, `version`, `description`, `author`,
  `license`, `keywords`, a `skills` array of the five generated
  skill entries, and a `metadata` block stamping
  `overlay_target: agy`, `evidence_role: none`,
  `strict_p3_evidence: false`,
  `rendered_prompts_required_for_evidence: true`,
  `hook_output_policy: gate-run-artifact-only`, and
  `overlay_source_bundle_version: <bundle-label>`. Generated
  `overlays/agy/references/import-inventory.md` documents the
  allowed/forbidden import-inventory field contract.
- **B. Wrapper support.** `scripts/llm-dev` usage block advertises
  `--target codex|claude|gemini|agy|all` and the optional
  `--agy-import-manifest <path>` arg. Delegation passes `"$@"`
  through unchanged.
- **C. Generated AGY package shape.**
  `<out>/overlays/agy/{plugin.json, overlay-metadata.yaml,
  references/, scripts/, skills/}`. `plugin.json` parses as valid
  JSON; metadata identifies `overlay_target: agy` and stamps the
  non-evidence invariants. Root `.llm-dev-overlay-manifest.json`
  includes `agy` in `targets`. Locally-installed
  `agy plugin validate <path>` (AGY 1.0.2) reports `[ok]` with
  5 skills processed.
- **D. Import inventory boundary.**
  `overlays/agy/references/import-inventory.md` documents the
  allowed inventory fields (`plugin_name`, `plugin_version`,
  `source_runtime` ∈ {`gemini`, `claude`, `codex`}, `import_source`,
  `observed_at_utc`) and the forbidden keys/patterns. Safe
  inventories pass validation and get recorded as
  `import-inventory.recorded.json` with top-level
  `evidence_role: none` and `strict_p3_evidence: false`. The
  recorded file is provenance only and is not lifecycle evidence.
- **E. Override-attack refusal.** `validate_agy_imports()` hard-
  fails (exit 64) **before** any overlay file is written when any
  forbidden key (`prompt_sha256`, `artifact_sha256`, `artifact_hash`,
  `prompt_path`, `rendered_prompt_path`, `evidence_path`,
  `evidence_role`, `lifecycle_receipt`, `receipt_path`,
  `receipt_hash`, `strict_p3_evidence`, `strict_p3_status`,
  `strict_p3_certification`, `template_id`, `template_version`) or
  forbidden secret key (`account_id`, `email`, `refresh_token`,
  `access_token`, `api_key`, `client_secret`) is found at any
  depth, or any string value matches the strict-P3 status pattern,
  contains path traversal (`../`), or hijacks a framework path
  prefix (`framework.md`, `templates/`, `manifest/`, `tokens.md`,
  `playbook.md`). Each refusal prints
  `generate-overlays: refused agy import override at <jq-path>:
  <reason>` and exits 64. F15 documents all four required attack
  classes; the runtime-overlay fixture exercises each attack and
  asserts the exit code + stderr token + that no `<out>/overlays/`
  directory was written (refusal phase = pre-publication).
- **F. Fixture coverage.**
  `examples/v1_10_0-agy-cli-migration-fixtures/F15-agy-overlay.yaml`
  authored as a structural fixture with the five required
  provenance fields, `runner_output_kind: structural`, `session_id:
  slice-3-impl-2026-05-24-runtime-overlay`. Body covers the
  positive case, the four override-attack refusal cases
  (A1 `prompt_sha256`, A2 path traversal, A3 `evidence_role`
  mutation, A4 strict-P3 status injection), the safe-inventory
  recording case, and the plugin-import boundary attestation. README
  updated with a Slice 3 inventory table. AGY fixture-provenance
  loop in `scripts/verify-all.sh` PASSes all 18 fixtures (Slice 1's
  8 + Slice 2's 9 + Slice 3's F15) without editing the loop itself.
  `examples/runtime-overlay-fixture.py` extended with
  `REFERENCES_BY_RUNTIME` parameterization,
  `AGY_PLUGIN_METADATA_REQUIRED` assertions, and the
  `AGY_OVERRIDE_ATTACKS` table; `validate_overlay` default
  `expected_targets` widened to `("codex", "claude", "gemini",
  "agy")`; new direct `--target agy`, wrapper `--target agy`,
  safe-inventory recording, and cross-target rejection blocks. Local
  `agy plugin validate` invoked when AGY is on PATH.
- **G. Architecture docs.**
  `docs/runtime-overlay-architecture.md` section 2 runtime evidence
  table adds the AGY row (`agy --version` → `1.0.2`; plugin
  subcommands include `list`, `import`, `install`, `uninstall`,
  `enable`, `disable`, `validate`, `link`); section 4 Output B
  diagram lists the AGY plugin package; section 7 packaging block
  documents `agy/plugin.json` at the package root, the
  `import-inventory.md` reference, the `validate_agy_imports`
  refusal contract, and the imported-plugin non-evidence boundary
  (Antigravity plugins / plugin imports / skill activation / hook
  output remain `evidence_role: none` and are never lifecycle
  evidence); section 7 metadata example widened to include `agy`;
  section 11 acceptance criteria add `agy plugin validate
  <tmp>/overlays/agy` "passes when locally available" and the AGY
  plugin-import non-evidence assertion. No edits to the v1.10.0 AGY
  proposal body, `framework.md`, `tokens.md`, schema, example
  manifests, dispatch/verifier scripts, or `scripts/verify-all.sh`.

## 3. What went well

- The Slice 2 manifest + tracker + review-board + retro templates
  transferred cleanly to Slice 3 with mechanical substitutions
  (`dispatch-verifier` → `runtime-overlay`; obligations A–J → A–G;
  fixtures 9 → 1; smoke-check fixture count 17 → 18; G-scope-2 →
  G-scope-3). The convergence reduced template churn risk.
- AGY plugin discovery turned out to use a flat `plugin.json` at the
  package root, not a nested `.agy-plugin/` directory. The CLI's
  own error message (`agy plugin install --help` →
  "failed to read plugin.json: open --help/plugin.json") was the
  authoritative signal. `agy plugin validate <path>` against the
  generated package reports `[ok]` with 5 skills, confirming the
  shape is correct against the live runtime.
- The pre-publication refusal model (validate before
  `tmp_parent` is created, no temp dirs leaked on rejection) gave
  F15 a sharp assertion target: exit code + stderr token + no
  `<out>/overlays/` written. Each of the four required attack
  classes produced a unique stderr message anchored on the violated
  rule, which keeps F15 from collapsing into "did the substring
  appear" — the fixture asserts the refusal phase.
- Local AGY CLI availability (`/Users/jonathanoh/.local/bin/agy`
  1.0.2) let the fixture run `agy plugin validate` against the
  generated package in-session as a best-effort smoke check, in
  addition to the structural assertions. This caught the implicit
  expectation that `skills` is an array of `{name, path}` objects
  rather than a path string (AGY accepts both, but the array form
  enumerates better in `agy plugin list`).

## 4. What didn't go as planned

- Strict-P3 unachievable in this session. Same root cause as
  Slices 1 and 2: a single Claude session has only two distinct
  non-author review families (codex and gemini); AGY counts as a
  gemini substrate, gpt counts as a codex substrate. Slice 3 routes
  to provider-limited fallback; D.2 / D.3 / D.5 ship as honest
  stubs.
- AGY `plugin.json` "skills" field shape: AGY accepts either a
  directory path string (`"./skills/"`) or an array of `{name,
  path}` records. The spec example used the array; the spec also
  said "framework name, version, description, skills, and
  metadata" with no detail on schema. Slice 3 emits the array form
  since `agy plugin validate` reports 5 skills processed, which is
  more informative than the directory form. If a future AGY CLI
  version tightens the schema, the array form is the more
  conservative choice.
- The `--agy-import-manifest` validator is JSON-only (no YAML
  loader added to avoid introducing a PyYAML dependency in the
  generator). F15 documents this; F15's attack inputs are JSON.
  Future enhancement could accept YAML if PyYAML is added to the
  generator surface, but the JSON-only choice keeps the generator's
  Python stdlib-only contract intact.

## 5. What I'd do differently

- Pre-author a tiny helper for emitting the per-runtime metadata
  block YAML. The current generator uses an f-string template
  inside `metadata_for(overlay_target)`; adding `agy` was a
  one-line widening of the `targets` list, but the function-vs-
  data choice for runtime-specific metadata fields (e.g., AGY
  carrying extra keys like `overlay_target: agy` inside
  `plugin.json.metadata`) feels like it could use a small dict-
  driven dispatcher to keep future targets honest.
- F15 attack input authoring could be templated. Currently each of
  the four attacks is hand-written JSON in the fixture body and
  the runtime-overlay-fixture.py constant. A small JSON-Schema or
  data-table approach would reduce drift between F15's documented
  expectations and the fixture's runtime-overlay-fixture.py
  enforcement. Not a blocker for Slice 3; worth revisiting for
  Slice 4 readiness.
- The `import-inventory.recorded.json` schema is currently the
  validated manifest verbatim under an `inventory:` key plus a few
  top-level provenance fields. A stricter safe-field filter
  (allowlist enforcement after refusal-passlist) would harden
  against unknown-key drift. Deferred — refusal-passlist is the
  primary contract and is already enforced.

## 6. Deferred items

| Item | Owner | Slice / Workstream |
|------|-------|--------------------|
| D.2 codex peer / alignment / adversarial dispatches | maintainer (multi-CLI environment) | Slice 3 strict-P3 closure |
| D.3 canonical consolidation | maintainer | Slice 3 strict-P3 closure |
| D.5 gemini verifier dispatch (optionally `--expected-cli agy`) | maintainer | Slice 3 strict-P3 closure |
| Optional live AGY import-inventory capture (upgrade F15 from structural to live SHA-256) | maintainer (multi-runtime environment) | Slice 3 / Slice 4 |
| AGY default flip + readiness evidence + Slice 4 lifecycle | implementation slice | Slice 4 |
| Safe-field allowlist hardening on `import-inventory.recorded.json` | future work | post-v1.10.0 |
| YAML loader for `--agy-import-manifest` (currently JSON-only) | future work | post-v1.10.0 |

## 7. Concrete v1.10.1 / v1.10.0-rc recommendations

(none for Slice 3 — implementation only)
