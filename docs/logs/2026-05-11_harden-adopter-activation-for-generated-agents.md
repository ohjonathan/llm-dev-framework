---
id: log_20260511_harden-adopter-activation-for-generated-agents
type: log
status: active
event_type: fix
source: codex
branch: main
created: 2026-05-11
---

# Harden adopter activation for generated AGENTS

## Summary

Follow-up hardening after testing the v1.5.0 adopter story against a
repo that already has generated AGENTS.md instructions. The transcript
showed that "just install it" was too glib for Ontos-style repos:
AGENTS.md may be owned by another generator, and a wrapper invoked by
absolute path from another working directory could bind to the wrong
repo.

## Root Cause

The v1.5.0 AGENTS mitigation treated marker replacement as sufficient.
That preserves bytes, but it does not respect generator ownership rules
such as Ontos' `<!-- USER CUSTOM -->` preserved section. A later AGENTS
regeneration could drop an llm-dev block appended outside that section.

Separately, `scripts/llm-dev` resolved the repo root from the caller's
current working directory before considering the copied wrapper's own
location. Absolute invocations from another git repo therefore looked
for `.llm-dev/config.yaml` in the caller repo.

## Fix Applied

- `scripts/llm-dev` now prefers the repo that owns the copied wrapper
  when that repo has `.llm-dev/config.yaml`, then falls back to the
  caller's git root, then the wrapper parent.
- `scripts/llm-dev agents install` still replaces an existing
  llm-dev marker block in place when no preserved custom section owns
  the file. When AGENTS.md has `<!-- USER CUSTOM -->` /
  `<!-- /USER CUSTOM -->`, it inserts the managed block inside that
  section before the closing marker; stale llm-dev blocks outside that
  section are removed during the refresh. Files without a preserved
  custom section keep the prior EOF append behavior.
- USER CUSTOM detection now accepts leading/trailing whitespace and CRLF
  line endings, ignores marker examples inside fenced code blocks, and
  preserves AGENTS.md symlinks by updating the symlink target.
- Canonical llm-dev start/end marker matching now documents and tests the
  same whitespace/CRLF tolerance, while invalid AGENTS.md paths are
  refused with structured diagnostics.
- README, framework doctrine, and the v1.5.0 adopter spec now document
  the generated-AGENTS behavior.
- `examples/install-adopter-fixture.sh` now covers absolute wrapper
  invocation from another repo, generated-AGENTS USER CUSTOM insertion,
  migration of an older outside-section llm-dev block, marker
  normalization, fenced marker examples, symlink preservation, and
  byte-identical reruns of the generated-AGENTS path. It also covers
  canonical marker normalization and refusal diagnostics for directory,
  dangling-symlink, directory-target-symlink, and non-writable AGENTS.md
  paths.

## Key Decisions

- Keep AGENTS.md ownership with the existing generator when a preserved
  USER CUSTOM section exists.
- Preserve the existing marker contract so already-installed llm-dev
  blocks remain refreshable.
- Avoid adding a new dependency or YAML/parser surface; the fix stays in
  the existing bash/awk wrapper.

## Alternatives Considered

- Fail installs whenever AGENTS.md appears generated. Rejected because it
  would make the one-prompt install brittle for repos that already expose
  a safe preserved section.
- Always append at EOF and document the caveat. Rejected because it is
  not durable under AGENTS regeneration.
- Introduce a separate `--agents-mode` flag. Deferred; current behavior
  can safely infer the common preserved-section case without widening the
  CLI.

## Impacts

- Ontos-generated AGENTS.md files can keep Ontos ownership while still
  preserving llm-dev activation across regeneration.
- Absolute wrapper calls are less surprising and bind to the adopter repo
  that owns `scripts/llm-dev`.
- Windows-style CRLF files, indented marker lines, and AGENTS.md symlinks
  no longer fall out of the generated-AGENTS preservation path.
- Invalid AGENTS.md shapes now fail before mutation with clear `llm-dev:`
  diagnostics.
- The public AGENTS marker contract remains backward-compatible.

## Testing

- `bash examples/install-adopter-fixture.sh`
- `bash scripts/verify-shellcheck.sh`
- `git diff --check`
- `bash scripts/verify-version-bump.sh`
- `bash scripts/verify-all.sh`
