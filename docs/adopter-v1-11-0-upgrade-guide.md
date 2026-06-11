---
id: adopter-v1-11-0-upgrade-guide
type: reference
status: active
target_release: v1.11.0
date: 2026-06-10
audience: adopters
purpose: client-facing-upgrade-guide
---

# v1.11.0 Upgrade Guide

This guide walks an existing adopter through the v1.11.0 release —
**Adopter Retro Ergonomics**, which closes the issue #64 Phase E retro
backlog. It covers what changes, what stays the same, and the new
opt-ins, item by item.

For exact field shapes and verifier diagnostics, read the contract
spec:

- [`docs/specs/v1.11.0-adopter-retro-ergonomics-spec.md`](specs/v1.11.0-adopter-retro-ergonomics-spec.md)

For the per-version release history, read
[`CHANGELOG.md`](../CHANGELOG.md).

## Who needs this guide?

- You run an `llm-dev-framework` adopter install (v1.7.x–v1.10.x) and
  want to know what — if anything — v1.11.0 requires from you.

**Short answer: nothing is required.** Every v1.11.0 surface is
additive and opt-in. Your existing manifests, receipt inventories,
dispatch results, and gates validate and behave unchanged. Upgrade
with:

```bash
scripts/llm-dev update --to v1.11.0
```

## What stays the same

- Strict-P3 semantics, receipt hashing, dispatch wrapper evidence
  paths, and all existing verifier exit codes/output for existing
  inputs.
- v1–v3 receipt inventories validate unchanged. (Do NOT stamp
  `schema_version: 4` until the whole team is on bundle ≥ v1.11.0 —
  older verifiers fail closed on v4, by design.)
- Manifests without the new fields get zero new enforcement.

## New opt-ins, by retro pain point

### 1. Clean-tree gates that ignore your neighbors' mess

If you run multiple deliverable sessions in one repo, replace
repo-wide `git status --porcelain` branch gates with:

```yaml
scope:
  cleanliness:
    pathspecs: []                       # empty = derived from scope + artifacts
    exclude_pathspecs: ["review-board/.external/"]
```

```yaml
- id: G-branch-1
  category: branch
  verification:
    command: "bash scripts/clean-tree-scoped.sh --manifest <your-manifest>"
    expect: "exit-0"
```

The helper derives deliverable-owned pathspecs (slug-bound artifact
globs, not shared dirnames). Once your manifest stamps
`manifest_version: "1.11.0"` AND declares `sibling_deliverable_ids`,
`verify-cleanliness-scope.sh` rejects the unscoped form.

### 2. No more shape-guessing re-dispatches

Before re-dispatching or appending a receipt, lint the artifact (or
pipe candidate stdout):

```bash
scripts/llm-dev lint-artifact --family gemini review-board/<artifact>.md
scripts/llm-dev lint-artifact --print-contract     # for prompt authors
```

The wrapper now names the expected shape at dispatch start and prints
the full 6-requirement F35 contract on every shape failure. Remember
the two prompt rules that cost the retro re-dispatches: Gemini must
stream FRONTMATTER + H1 (not a bare H1), and every review prompt must
pin the `## Verdict` first line to a bare verdict word.

### 3. Declare your gate environment

```yaml
gate_env:
  - name: STUDIO_RENDER_PORT
    description: "Port the preview-render gate binds; override when 8130 is busy."
    example: "STUDIO_RENDER_PORT=8131"
    default: "8130"
    scope: gate
  - name: PYTHONPATH
    description: "App src dirs for CLI smoke tests; uv does not editable-install app packages."
    example: "PYTHONPATH=src:apps/your-cli/src"
    scope: both
```

`verify-gate-commands.sh` prints the table first and fails closed with
an `environment-setup` classification (before running anything) when a
required variable is unset — an environment failure can no longer be
misread as a product failure. Standalone preflight:
`bash scripts/verify-gate-environment.sh --manifest <path>`.

### 4. Forbidden-symbol gates that survive comments and fixtures

- Never write a forbidden literal in a comment — cite the gate id
  instead ("no direct GitHub SDK — see G-scope-1", not "NO octokit").
- Keep fake credentials non-secret-shaped
  (`test-token-0000-not-a-credential`, never `ghp_…`).
- For genuinely safe paths (recorded cassettes, token fixtures),
  declare narrow exemptions and switch the gate to the helper:

```yaml
scope:
  forbidden_symbol_exemptions:
    - path: "tests/fixtures/"
      reason: "Recorded cassettes are non-runtime fixture data."
      symbols: ["httpx."]
```

```bash
bash scripts/grep-forbidden-symbols.sh --manifest <path>   # suppressed counts always printed
scripts/llm-dev gate-preflight <path>                      # run the greps BEFORE D.6
```

### 5. Review real runnable code (code-fix-then-lifecycle)

For small, locally verifiable changes, you can implement + verify
first and run the review fanout on the real diff — with an explicit,
auditable user gate:

```yaml
implementation_sequencing:
  mode: code-first-user-gated
  user_gate_ref: "docs/logs/2026-06-09_code-first-gate.md"
  implementation_ref: "feature/my-fix @ 0123abc"
```

Every phase still runs (B.2 re-reviews after the spec incorporates
B.1; C reconciles the diff against the approved spec). The Template 08
retro must mirror the declaration; `verify-lifecycle-claim.sh`
enforces it. See playbook § Code-fix-then-lifecycle (user-gated).

### 6. See your review-seat bill up front

```bash
scripts/llm-dev review-seats manifests/<id>.yaml
scripts/llm-dev doctor --manifest manifests/<id>.yaml
```

`llm-dev new` now prints the seat table at scaffold time and warns
that `user_facing: true` adds a Product reviewer to BOTH design rounds
(B.1 AND B.2) plus D.2 — a full B.2 round is mandatory even for a
small fix.

### 7. Record same-provider passes honestly

A same-provider variant review (e.g. your claude-sonnet product pass
on a claude-opus-authored deliverable) is legitimate evidence but
never a strict-P3 receipt. Record it separately:

```bash
scripts/llm-dev append-supplemental-review \
  --inventory review-board/<id>-lifecycle-receipts.yaml \
  --manifest manifests/<id>.yaml \
  --result review-board/<dispatch-result>.yaml \
  --capture-id <id> \
  --provider-overlap-basis claude-opus \
  --rationale "Product lens from a distinct model of the author provider."
```

This requires inventory `schema_version: 4` (bundle ≥ v1.11.0).
`verify-lifecycle.sh` reports these on a separate line — "supplemental
same-provider reviews: M (non-gating; excluded from strict-P3 receipt
counts)" — and rejects cross-provider entries (those belong in
`receipts[]`).

## Rollback

All surfaces are opt-in: remove the new manifest fields and any
`schema_version: 4` stamp (after removing `supplemental_reviews[]`)
and behavior reverts to v1.10.3 semantics. `scripts/llm-dev update
--to v1.10.3` restores the previous bundle wholesale.
