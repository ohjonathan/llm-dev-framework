---
id: i121-perms-spec
deliverable_id: i121-perms
role: spec-author
family: claude
version: 1.0
status: ready
---

# Spec v1.0 — `i121-perms`

> **Move 4 / row 1 — Light lifecycle.** Re-derived on fresh `origin/main`
> (`93db56bc5be7e7a32ca5e386456e48cf53fe832a`). The preserved parts-bin branch
> `wip/preserve-v2i95-v2i125-move6@414d85dc` is a **candidate input only** and is
> never merged. No strict-P3 board, no external transmission, no capability
> scores, no release/destructive authority. Closes the implementation half of
> issue #121; issue closure is a maintainer decision.

## 0. Problem (from issue #121)

Claude Code gates tool calls through (1) deterministic `permissions.allow`/`deny`
rules evaluated locally and (2) an auto-mode safety **model classifier** for
anything not matched by a rule. When the backend flaps, layer 2 **fails closed**
and blocks even the framework's trusted, repeatable lifecycle commands.
Deterministic `allow` rules bypass the classifier, so an explicit allowlist for
the framework's fixed command surface keeps governed builds running through an
outage. The framework command surface is identical across every adopter, so the
allowlist is write-once / reuse-everywhere and belongs in the framework.

## 1. Frozen scope (maintainer-locked)

In scope, and nothing more:

1. A versioned permission **template** `templates/claude-permissions.json`
   containing a **fixed positive enumeration** of framework command allow-rules.
2. An idempotent `scripts/llm-dev init-permissions` command that merges only the
   template's framework rules into an adopter's `.claude/settings.json`,
   preserving existing user configuration.
3. Positive / preservation / idempotence / fail-closed / exclusion fixtures,
   registered in `scripts/verify-all.sh`.

**Non-goals / out of scope** (surfaced, not implemented here): the optional
`scripts/llm-dev test` wrapper, a `doctor --permissions` fold-in, a kickoff
"First Moves" step in the meta-orchestrator handoff template, and adopter
upgrade-guide prose (issue #121 items 3–5). This slice is **not** a general
permission-policy redesign, command parser, or command-safety engine.

## 2. Allowlist contract — fixed positive enumeration

Exclusion of release/destructive/unsafe commands is achieved **by omission**, not
by a classifier or denylist. The template MUST contain only:

- Framework `verify-*` scripts, in both **self-checkout** (`bash scripts/verify-*.sh`)
  and **installed-adopter** (`bash .llm-dev/framework/scripts/verify-*.sh`) forms.
- The two required framework `check-*` handoff validators
  (`check-handoff.sh`, `check-meta-orchestrator-handoff.sh`), both path forms —
  demonstrated by the positive fixture.
- `dispatch-family-review.sh`, both path forms. (This permits *invoking* the
  dispatcher only; the separate maintainer-approval-before-external-transmission
  requirement is unaffected.)
- Exactly these safe `scripts/llm-dev` subcommands: `doctor`, `verify`,
  `verify-lifecycle`, `verify-staging`, `review-seats`, `gate-preflight`,
  `lint-artifact`, `strict-p3-commands`.

The template MUST NOT contain: `Bash(*)`, `Bash(scripts/llm-dev *)`, unrestricted
`.llm-dev/framework/scripts/*` or `scripts/*`, compound-shell (`&&`, `;`, `|`) or
environment-prefixed (`VAR=… cmd`) rules, or any `deny`/`ask` rule. Release and
destructive commands (`scripts/llm-dev update`, `git tag`, `git push`,
`gh pr merge`, `gh issue …`, release scripts, `rm -rf`, arbitrary `Bash`) are
excluded by not being enumerated; existing user/managed `deny` rules remain
untouched and continue to win.

## 3. `init-permissions` merge contract

Target: `.claude/settings.json` under the discovered repo root only. The command
MUST NOT read, write, copy, merge, normalize, or delete `.claude/settings.local.json`.

- **Absent** target → create a minimal JSON object carrying the framework
  `permissions.allow` rules.
- **Present** target → require valid JSON with an **object root**; otherwise fail
  closed without modifying the file.
- Preserve every unrelated top-level setting and all of `permissions.ask`,
  `permissions.deny`, `defaultMode`, hooks, plugins, and other configuration.
- Preserve existing `permissions.allow` entries **and their order**; append only
  the framework rules that are missing, by **exact-string** membership; never
  delete, reorder, rewrite, or globally deduplicate existing user entries.
- Fail **closed** (non-zero exit + diagnostic, file byte-unchanged) if
  `permissions` is present-but-not-an-object or `permissions.allow` is
  present-but-not-a-string-array. Never overwrite malformed/unfamiliar user data.
- Write **atomically** (`tempfile.mkstemp` + `os.replace`).
- **Idempotent:** when no framework rule is missing, make **no write at all** —
  a second invocation leaves the file byte-identical.

The framework PR MUST NOT commit a generated root `.claude/settings.json`; the
command is exercised against **temporary adopter repositories** in fixtures.

## 4. Acceptance matrix

| # | Case | Expected |
|---|---|---|
| A1 | Empty adopter repo (no `settings.json`) | file created with exactly the framework rules; valid JSON object |
| A2 | Pre-existing `settings.json` (user `allow`+dup, `ask`, `deny`, `defaultMode`, hooks, plugins, unrelated keys) | framework rules appended; every user entry + order + duplicates + unrelated setting preserved |
| A3 | Preservation | `.claude/settings.local.json` byte-unchanged after run |
| A4 | Idempotence | second invocation → byte-identical file (sha256 equal); no-op when nothing missing |
| A5 | Invalid JSON target | non-zero exit, diagnostic, file byte-unchanged |
| A6 | `permissions` present-but-not-object | non-zero exit, diagnostic, file byte-unchanged |
| A7 | `permissions.allow` present-but-not-string-array | non-zero exit, diagnostic, file byte-unchanged |
| A8 | Exclusion (non-match) | merged allow-rules match representative safe commands; match **none** of `scripts/llm-dev update --to …`, `git tag`, `git push`, `gh pr merge`, `gh issue …`, a release script, `rm -rf …`, arbitrary `Bash` |
| A9 | Template audit | every template entry is one of the enumerated safe families; no broad/compound/env/deny/ask rule present |

A1–A8 are proven by `examples/init-permissions-fixture.sh`; A8–A9 by
`examples/init-permissions-match-fixture.py`. Both are registered in
`scripts/verify-all.sh`.

## 5. Lifecycle & verification

Light lifecycle (execution-plan light track: no strict-P3 board). Gates: the two
new fixtures, `git diff --check`, changed-path scope (allowed paths only; assert
no root `.claude/settings.json`), applicable repository verifiers, and a final
`bash scripts/verify-all.sh` ending `PASSED`. Behavioral drive: run
`init-permissions` against a throwaway temp adopter repo and observe rules added /
`settings.local.json` untouched / second-run no-op / malformed input fails closed.
Lifecycle status is recorded honestly as light — never as strict-P3 certification.
