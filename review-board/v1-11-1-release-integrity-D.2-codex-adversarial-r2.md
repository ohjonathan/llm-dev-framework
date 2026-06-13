---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# v1.11.1 Release Integrity Adversarial Closure Check R2

## Closure Table

| Item | Status | Re-run evidence |
|---|---|---|
| D.4 context | Reviewed | `git log -2 --oneline -- scripts/llm-dev` returned `20afe87 v1.11.1 R2 D.4: close D3-1 banner evasion + should-fixes D3-2..D3-4` above `01ec4fd v1.11.1 R2: release integrity...`; `git show 20afe87 -- scripts/llm-dev` confirms lazy `current_version`, `_first_visible_line()`, boundary regex, and repo-containment changes. |
| D3-1 | Not fully closed | Original R1 repros now fail: HTML-comment line above stale title exited `1` with `stale-version-banner: README.md:2`; `v3.1.0-beta` exited `1` with `stale-version-banner: README.md:1`. Fresh `_first_visible_line()` probes also behaved correctly for multi-line HTML comment wrapping current text above a stale visible title (`rc=1`, line 4), same-line `<!-- x --> # ... v3.0.0` (`rc=1`, line 1), and `xv3.1.0` (`rc=1`). However `# Fixture Framework — v3.1.0.1` exited `0` with `verify-live-docs: PASS`; see ADV-R2-1. A non-title first visible line `Current release v3.1.0` before a stale H1 also exited `0`; I am not filing that as a closure blocker because the stated implemented scope is "first visible line must name current version", not "first visible line must be an H1 title." |
| D3-2 | Closed | Underivable `CHANGELOG.md` plus `.llm-dev/live-docs-policy.yaml` containing `current_version: "3.0.0"` exited `0` with `verify-live-docs: PASS`; policy override now rescues derivation as promised. |
| D3-3 | Closed | Absolute banner path pointing at an outside file that would otherwise match exited `1` with `absolute path rejected`; `../` escaping path exited `1` with `escapes the repo`; in-repo symlink to an outside file exited `1` with `symlink-outside.md:0: banner path escapes the repo (rejected)`. The `resolve()+relative_to()` containment catches the symlink case before reading. |
| D3-4 | Closed | `bash examples/tag-parity-fixture.sh` passed all 6 assertions, including en-dash and capitalized `(Released ...)`. Additional plausible old-style probe `## v2.1.7 - Released 2026-06-05` exited `1` and named `no git tag: v2.1.7`, confirming ASCII hyphen/bare `Released` counts. Exotic lowercase bare `## v2.1.8 — released ...` was not counted (`rc=0`); I treat that as a hardening note, not a blocker, because it does not match the real CHANGELOG's old `— Released` or modern title `(released ...)` styles. |
| Required fixtures | Passed | `bash examples/live-docs-version-fixture.sh` passed 9 assertions; `bash examples/tag-parity-fixture.sh` passed 6 assertions; `bash scripts/verify-all.sh` exited `0` with `verify-all: PASSED`. |

## New Findings

**ADV-R2-1 — should-fix — `scripts/llm-dev:1646`**

The banner boundary regex still permits a dotted longer version token. The lookbehind excludes `.`, but the lookahead does not:

`(?<![0-9A-Za-z.\-])v<current>(?![0-9A-Za-z\-])`

Direct probe against a temp repo with `CHANGELOG.md` current `v3.1.0`:

```text
CASE longer-token-dotted-extension-vcur-dot-one
RC 0
OUT verify-live-docs: PASS
```

The README first visible line was `# Fixture Framework — v3.1.0.1`. That is not the current version `v3.1.0`, but it satisfies the check by prefix. This contradicts the D.4 claim that longer versions containing the needle no longer pass. The minimal fix is to include `.` in the negative lookahead as well, or parse the version token explicitly.

## Verdict

Request changes

The original D3-1 reproductions are closed, and D3-2/D3-3/D3-4 are closed with direct-run evidence. The remaining dotted-token false-pass is a demonstrated boundary-regex evasion in the same banner guard, so D3-1 is not fully closed yet.
