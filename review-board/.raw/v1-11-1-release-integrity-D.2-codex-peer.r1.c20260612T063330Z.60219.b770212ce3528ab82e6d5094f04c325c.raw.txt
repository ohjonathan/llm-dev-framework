---
phase: "D.2"
role: "peer"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# Peer Review — v1-11-1-release-integrity

## Findings

PEER-1 — should-fix — scripts/llm-dev:1622

`required_current_version_banners` entries are joined directly onto `repo` without constraining them to repo-relative paths. An absolute path in a checked-in or explicit policy is honored, read, and its first non-blank line is printed in the failure output.

Evidence run:

`required_current_version_banners: ["/etc/passwd"]` in `.llm-dev/live-docs-policy.yaml` produced:

`verify-live-docs: FAIL`
`stale-version-banner: /etc/passwd:1: ##  [expected v9.9.9 per CHANGELOG.md]`

This turns a repo policy key into an outside-repo file read and partial log disclosure surface. The banner paths should reject absolute paths, `..`, and resolved paths outside `repo`.

PEER-2 — should-fix — scripts/llm-dev:1499

The default policy calls `_changelog_current_version()` before any policy file is merged, so a policy `current_version` cannot actually override an underivable `CHANGELOG.md`. That contradicts both the preserved override behavior and the diagnostic that says to “declare one in a live-docs policy file to override.”

Evidence run:

With `CHANGELOG.md` containing no released heading, `README.md` naming `v9.9.9`, and `.llm-dev/live-docs-policy.yaml` containing `current_version: "9.9.9"`, `scripts/llm-dev verify-live-docs` exited 1 with:

`verify-live-docs: no \`## vX.Y.Z — ... (released ...)\` heading in CHANGELOG.md — cannot derive current_version (declare one in a live-docs policy file to override)`

Load policy files before deriving, or derive lazily only when no merged `current_version` exists.

## Verification Notes

Direct runs passed for the intended happy-path suite: `bash examples/live-docs-version-fixture.sh`, `bash examples/tag-parity-fixture.sh`, `bash scripts/verify-version-bump.sh`, `scripts/llm-dev verify-live-docs`, and `bash scripts/verify-all.sh`.

## Verdict

Request changes

The core implementation is directionally solid and the shipped fixtures cover the stated acceptance matrix, but the new banner policy key needs path containment, and the current-version override path should match the documented behavior before this lands.
