---
id: log_20260709_analyze-codex-code-mode-host-runtime
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-07-09
---

# analyze-codex-code-mode-host-runtime

## Goal

Identify the cause of the `codex-code-mode-host` failure reported while
working around Issue 201, and establish a durable remediation without changing
the falsifier implementation.

## Key Decisions

- Treat the failure as a local Codex installation problem, not a repository
  failure: the exact `ENOENT` trace predates creation of the Issue 201 worktree.
- Recommend upgrading the Homebrew Cask to Codex 0.144.1 or later rather than
  copying a host binary or setting a cross-bundle override.

## Findings

- Homebrew Cask Codex 0.144.0 installed only
  `codex-aarch64-apple-darwin`; its expected sibling
  `codex-code-mode-host` was absent.
- A contemporaneous Issue 198 dispatch trace recorded Codex attempting to
  spawn that missing sibling and receiving OS error 2 (`ENOENT`).
- The target Issue 201 worktree was created after the first failure and has no
  `codex-code-mode-host` reference or configuration.
- Upstream Codex 0.144.1 includes the macOS installation repair and a fallback
  for a missing companion host.

## Alternatives Considered

- Reinstalling the same 0.144.0 Cask: rejected because it preserves the
  incomplete package layout.
- Pointing `CODEX_CODE_MODE_HOST_PATH` at the ChatGPT app bundle or copying its
  host: rejected as a non-durable mixed-build workaround.

## Impacts

- No repository implementation was changed.
- Live Codex review dispatches can fail before repository commands execute
  until the local Cask is upgraded.

## Testing

- Confirmed `codex doctor` reports the local version as 0.144.0 and 0.144.1 as
  available.
- Confirmed the expected companion path is absent and the active ChatGPT app
  bundle has a separate, working host.
- After upgrade, validate with `codex --version`, a full app restart, and a
  minimal Code Mode `pwd` task.

## Conclusions

This is a known Codex 0.144.0 macOS packaging defect, not an Issue 201 source
or worktree defect. Upgrade with `brew upgrade --cask codex`.

## Next Steps

1. Upgrade the Cask to 0.144.1 or later.
2. Restart Codex fully and open a new task.
3. Smoke-test Code Mode before resuming the Issue 201 dispatches.
