---
id: log_20260522_runtime-overlay-architecture
type: log
status: active
event_type: feature
source: codex
branch: codex/runtime-overlay-architecture
created: 2026-05-22
---

# Runtime overlay architecture

## Summary

Implemented the runtime overlay architecture proposal for llm-dev-framework:
generated, non-evidence skills/plugins/extensions layered on top of the
portable markdown bundle while preserving rendered prompts and lifecycle
receipts as the strict-P3 evidence path.

Goal: reduce repeated prompt/context loading and make runtime-specific
affordances available without forking doctrine or weakening receipt evidence.

## Implementation

- Added `docs/runtime-overlay-architecture.md` as an Ontos-valid architecture
  proposal with current runtime evidence, template/script counts, Output A/B
  boundaries, hook policy, rollout, and acceptance criteria.
- Added `scripts/generate-overlays.sh`, which emits shared references,
  five generated skills, a gate-run artifact helper, and Codex/Claude/Gemini
  runtime packages.
- Added `scripts/llm-dev generate-overlays` as the adopter-facing wrapper
  command. Reserved Output A commands remain unimplemented.
- Updated `manifest/generator-spec.md` with optional Output B generation,
  overlay metadata, templates `00`-`24`, and invariants preserving prompt
  bytes, receipt hashes, and the hook/receipt boundary.
- Updated README command and bundle-surface references for the new overlay
  command and generator script.

Key decisions:

- Keep `01-worker-session-contract` in rendered prompt bytes for this slice.
- Treat every overlay artifact as `evidence_role: none`.
- Persist hook/gate output as `gate-run-artifact-only`, not as lifecycle
  receipt content.
- Emit overlays per adopter by default; generated packages are fixtures and
  runtime affordances, not canonical doctrine.

Alternatives considered:

- Skill-bound worker contracts were deferred because they would require
  receipt schema changes to bind skill identity/version/hash.
- Hook output written directly into receipts was rejected for the first
  implementation to preserve backward compatibility.
- Hand-authored runtime packages were rejected in favor of generated overlays
  traceable to the canonical bundle.

Impacts:

- Existing strict-P3 verification and adopter install flows remain valid
  without overlays.
- Runtime packages can now be generated and validated for Codex, Claude Code,
  and Gemini CLI.
- Future Output A prompt generation has a documented interface and evidence
  invariant but is not implemented here.

## Testing

- `bash -n scripts/generate-overlays.sh scripts/llm-dev`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-tokens.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-shellcheck.sh`
- Generated all overlays in a temp directory; validated Codex plugin JSON,
  Claude plugin manifest, Gemini extension manifest, and gate-run artifact
  metadata.
- Generated overlays through `scripts/llm-dev generate-overlays`.
- Ran strict-P3 lifecycle fixture with `--skip-dispatch-verification` under
  `LLM_DEV_TEST_FIXTURE=1`.
- Ran `ontos map --verbose` and confirmed no diagnostics mention
  `runtime-overlay-architecture`.

## Documentation

- `docs/runtime-overlay-architecture.md`
- `manifest/generator-spec.md`
- `README.md`
