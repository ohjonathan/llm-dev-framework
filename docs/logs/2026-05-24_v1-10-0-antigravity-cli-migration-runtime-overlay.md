---
id: log_20260524_v1-10-0-antigravity-cli-migration-runtime-overlay
type: log
status: active
event_type: chore
source: codex
branch: codex/v1-10-0-agy-runtime-overlay
created: 2026-05-24
concepts:
  - antigravity-cli
  - runtime-overlay
  - slice-3
  - provider-limited-fallback
  - output-b
  - plugin-import-boundary
  - validate-agy-imports
  - f15
---

# v1-10-0-antigravity-cli-migration-runtime-overlay (Slice 3) — Phase E Ontos log

## Summary

Implemented Slice 3 of `v1-10-0-antigravity-cli-migration` end-to-end
on branch `codex/v1-10-0-agy-runtime-overlay` off `main @ 5baa94b`
(PR #44 merge). Added the Antigravity (`agy`) target to
[`scripts/generate-overlays.sh`](../../scripts/generate-overlays.sh)
and the adopter wrapper
[`scripts/llm-dev`](../../scripts/llm-dev). The generated AGY
package places `plugin.json` at the package root (matching `agy
plugin install`'s discovery contract) and stamps `evidence_role:
none` across both `plugin.json.metadata` and
`overlays/agy/overlay-metadata.yaml`. New
`validate_agy_imports()` refusal validator hard-fails (exit 64)
**before** any overlay file is written when an inventory tries to
override framework-owned evidence fields (prompt hashes, evidence
paths, lifecycle receipts, strict-P3 status language) or hijacks
framework paths. Safe inventories pass and get recorded as
`overlays/agy/references/import-inventory.recorded.json` with
`evidence_role: none`. Authored F15 fixture (structural) plus
extended `examples/runtime-overlay-fixture.py` to cover the
positive AGY case, `--target all` (4 targets), wrapper delegation,
4 override-attack refusals, safe-inventory recording, and
cross-target rejection of `--agy-import-manifest`. Updated
`docs/runtime-overlay-architecture.md` sections 2 / 4 / 7 / 11 to
document the AGY target additively. Wrote the full lifecycle
artifact set through Phase E under provider-limited fallback.
Final status:

```
v1-10-0-antigravity-cli-migration-runtime-overlay: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```

## Changes Made

| Surface | Change |
|---------|--------|
| [`scripts/generate-overlays.sh`](../../scripts/generate-overlays.sh) | Usage block widened to advertise `--target codex\|claude\|gemini\|agy\|all` and the optional `--agy-import-manifest <path>` arg; bash arg parsing accepts the new arg with cross-target guard (only valid with `--target agy` or `--target all`); python heredoc receives `agy_import_manifest_arg = sys.argv[5]`; `targets` list for `--target all` widened to `["codex","claude","gemini","agy"]`; new `FORBIDDEN_IMPORT_KEYS` / `FORBIDDEN_SECRET_KEYS` / `STRICT_P3_PATTERN` / `HIJACK_PREFIXES` constants; new `validate_agy_imports(payload, path_prefix)` recursive validator; new `load_agy_import_manifest(path_str)` loader; validator invoked immediately after `targets` derivation and BEFORE `overlay_root` / `tmp_parent` creation so refusal happens pre-publication; new `import_inventory_doc` constant; new `make_agy(runtime_dir)` writes `plugin.json` at the package root with `name`, `version`, `description`, `author`, `license`, `keywords`, `skills` array of five generated entries, and `metadata` block (`overlay_target=agy`, `evidence_role=none`, `strict_p3_evidence=false`, `rendered_prompts_required_for_evidence=true`, `hook_output_policy=gate-run-artifact-only`, `overlay_source_bundle_version`); also emits `references/import-inventory.md` and (when a safe inventory was supplied) `references/import-inventory.recorded.json` with `evidence_role: none`; added `elif target == "agy": make_agy(runtime_dir)` branch in the dispatch loop. |
| [`scripts/llm-dev`](../../scripts/llm-dev) | Usage block updated: `generate-overlays --target codex\|claude\|gemini\|agy\|all --out <dir> [--force] [--agy-import-manifest <path>]`. Delegation logic unchanged (passes `"$@"` through). |
| [`examples/v1_10_0-agy-cli-migration-fixtures/F15-agy-overlay.yaml`](../../examples/v1_10_0-agy-cli-migration-fixtures/F15-agy-overlay.yaml) | New structural fixture with five provenance fields and `runner_output_kind: structural`, `session_id: slice-3-impl-2026-05-24-runtime-overlay`. Body documents the positive AGY package generation case, the four override-attack refusal cases (A1 `prompt_sha256`, A2 path traversal / framework-path hijack, A3 `evidence_role` mutation, A4 strict-P3 status injection), the safe-inventory recording case, and the plugin-import boundary attestation. |
| [`examples/v1_10_0-agy-cli-migration-fixtures/README.md`](../../examples/v1_10_0-agy-cli-migration-fixtures/README.md) | Added "Slice 3 fixture inventory" section with F15 row; relocated the prior "Slice 3 / Slice 4 additions" paragraph into a Slice-4-only follow-up section. |
| [`examples/runtime-overlay-fixture.py`](../../examples/runtime-overlay-fixture.py) | Added `AGY_REFERENCES`, `REFERENCES_BY_RUNTIME`, `AGY_PLUGIN_METADATA_REQUIRED`, and `AGY_OVERRIDE_ATTACKS` constants. `validate_overlay` default `expected_targets` widened to include `"agy"`; references-set assertion uses `REFERENCES_BY_RUNTIME`; manifest-paths block adds `agy/plugin.json` at the root; new `agy` post-validate block asserts `plugin.json.metadata` matches `AGY_PLUGIN_METADATA_REQUIRED`, the five skill names appear in `skills[*].name`, and no `.agy-plugin/` directory exists. Added: direct `--target agy` invocation; wrapper `--target agy` invocation; iteration over `AGY_OVERRIDE_ATTACKS` asserting exit 64 + refusal stderr token + no `<out>/overlays/` written; safe-inventory recording assertion; cross-target rejection of `--agy-import-manifest` outside agy/all. `agy plugin validate` invoked when AGY CLI is on PATH. |
| [`docs/runtime-overlay-architecture.md`](../runtime-overlay-architecture.md) | Section 2 runtime evidence table adds the AGY row (`agy --version` → `1.0.2`; plugin subcommands `list`, `import`, `install`, `uninstall`, `enable`, `disable`, `validate`, `link`). Section 4 Output B diagram lists the AGY plugin package. Section 7 packaging block documents `agy/plugin.json` at the root (not nested under `.agy-plugin/`), the `import-inventory.md` reference, the `validate_agy_imports` refusal contract, and the imported-plugin non-evidence boundary. Section 7 metadata example widened to include `agy`. Section 11 acceptance criteria add `agy plugin validate <tmp>/overlays/agy` "passes when locally available" and the AGY plugin-import non-evidence assertion. |
| [`manifest/v1-10-0-antigravity-cli-migration-runtime-overlay.yaml`](../../manifest/v1-10-0-antigravity-cli-migration-runtime-overlay.yaml) | New Slice 3 deliverable manifest stamping `manifest_version: "1.10.0"`. Declares scope, 12 cardinality_assertions, 6 regression_guards (RG-v1.10.0-ro-1 through RG-v1.10.0-ro-6), 7 gate_prerequisites including G-scope-3 + G-verdict-1. Validated against the schema via `check-jsonschema`. |
| [`docs/trackers/v1-10-0-antigravity-cli-migration-runtime-overlay.md`](../trackers/v1-10-0-antigravity-cli-migration-runtime-overlay.md) | New tracker mirroring Slice 2's six-column format. Covers phases 0, A, C.1–C.6, D.2 (3 lenses), D.3, D.5, D.6, E. |
| `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-*.md` | Six review-board artifacts: three D.2 codex stubs (peer / alignment / adversarial — provider-limited fallback), D.3 verdict stub (blocked pending D.2), D.5 gemini-verifier stub (with optional `--expected-cli agy` dogfood path for the maintainer), D.6 orchestrator gate (certification statement, obligation table A–G, hard-invariant + forbidden-path + AGY-plugin-import-boundary attestations, deferred-dispatch table, final status string). D.4 skipped because D.3 carries no blockers under provider-limited fallback. |
| [`docs/retros/v1-10-0-antigravity-cli-migration-runtime-overlay-retro.md`](../retros/v1-10-0-antigravity-cli-migration-runtime-overlay-retro.md) | Goal, per-obligation outcome (A–G), what-went-well (4), what-didn't-go-as-planned (3), what-I'd-do-differently (3), deferred items table, v1.10.1 recommendations (none — Slice 3 is implementation). |
| [`ROADMAP.md`](../../ROADMAP.md) | New "Slice 3 — Runtime overlay (in progress)" sub-section under the v1.10.0 entry. Documents scope, AGY package shape, override-attack refusal contract, plugin-import boundary, and hard-invariant preservation. Merge SHA placeholder is `TBD` (mechanical post-merge restamp per [`framework.md:1117-1120`](../../framework.md)). |

## Key Decisions

- **Provider-limited fallback (mirrors Slices 1 and 2).** Single
  Claude session has only two distinct non-author review families
  available (codex, gemini). AGY counts as a gemini substrate; gpt
  counts as a codex substrate. Strict-P3 is structurally not
  achievable in-session. D.2 / D.3 / D.5 ship as honest stubs with
  `provider_limited_fallback: true`.
- **AGY `plugin.json` placement at the package root, NOT nested
  under `.agy-plugin/`.** Confirmed by `agy plugin install --help`
  error message ("failed to read plugin.json: open
  --help/plugin.json"). `agy plugin validate <path>` against the
  generated package reports `[ok]` with 5 skills processed. The
  fixture asserts the absence of any `.agy-plugin/` directory.
- **Refusal phase = pre-publication.** `validate_agy_imports()`
  runs immediately after `targets` derivation and BEFORE
  `overlay_root` / `tmp_parent` are created. A refusal raises
  `SystemExit(64)`; no temp dir is leaked, no overlays/ directory
  is written. F15 and `runtime-overlay-fixture.py` both assert
  `not (<out> / "overlays").exists()` after each attack.
- **`--agy-import-manifest` is JSON-only.** Avoids introducing a
  PyYAML dependency in the generator. F15 documents this; F15's
  attack inputs are JSON. Future enhancement could accept YAML,
  but the JSON-only contract keeps the generator's dependency
  surface minimal.
- **AGY `plugin.json.skills` uses the array form `[{name, path}]`
  rather than the directory form `"./skills/"`.** Both are accepted
  by `agy plugin validate`, but the array form enumerates in
  `agy plugin list` and is the more conservative choice if AGY
  tightens its schema in a future release. Matches the spec example.
- **Cross-target validator constraint.**
  `--agy-import-manifest <path>` is only valid with `--target agy`
  or `--target all`; passing it with `--target codex|claude|gemini`
  hard-fails at the bash arg-validation layer with
  `--agy-import-manifest requires --target agy or --target all`.
- **Recording schema for safe inventories.** When a safe inventory
  is supplied, the generator writes
  `references/import-inventory.recorded.json` with top-level
  `evidence_role: none`, `strict_p3_evidence: false`, a
  `recorded_at_utc` timestamp, a `source` field naming the CLI flag,
  and the validated inventory verbatim under `inventory:`.
- **G-scope-3 is the Slice 3 forbidden-path attestation gate.**
  Mirrors Slice 2's G-scope-2. Asserts zero `git diff main..HEAD`
  on `tokens.md`, schema, example manifests, template 02, cli-probe,
  dispatch/verifier scripts, `scripts/verify-all.sh`, `framework.md`,
  and the v1.10.0 AGY proposal body.
- **F15 picked up automatically by the existing AGY fixture-
  provenance loop.** The loop in `scripts/verify-all.sh` (lines
  525–635) globs `examples/v1_10_0-agy-cli-migration-fixtures/*.yaml`
  and enforces the five provenance fields on every entry — no edit
  to `verify-all.sh` is required for F15, satisfying the Slice 3
  forbidden-path rule on that script.

## Testing

```bash
bash -n scripts/generate-overlays.sh                # OK
bash -n scripts/llm-dev                              # OK
python3 examples/runtime-overlay-fixture.py          # runtime-overlay-fixture: OK
bash scripts/verify-all.sh                           # PASSED; AGY loop = 18 PASS
bash scripts/verify-frontmatter.sh                   # OK
bash scripts/verify-schema.sh                        # OK (2 manifests validated)
check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml \
                 manifest/v1-10-0-antigravity-cli-migration-runtime-overlay.yaml
                                                     # ok -- validation done
agy plugin validate <tmp>/overlays/agy               # [ok] 5 skills processed
git diff main..HEAD -- <11 forbidden surfaces>       # 0 diff lines
git diff --check                                     # clean
```

## Deferred (maintainer-owned)

- D.2 codex peer / alignment / adversarial dispatches under a
  multi-CLI environment.
- D.3 canonical consolidation.
- D.5 gemini verifier dispatch (optionally `--expected-cli agy` to
  dogfood the Slice 2 substrate).
- Optional live AGY import-inventory capture to upgrade F15 from
  `runner_output_kind: structural` to a real SHA-256.
- AGY default flip + readiness evidence + Slice 4 lifecycle.
- Maintainer release actions: commit / tag / push / PR / merge /
  GitHub release / issue closure.
