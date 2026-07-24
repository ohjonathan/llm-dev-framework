# Wave 1 · Lane C — Production-Path Gate Implementation-Orchestrator Prompt

`deliverable_id: wave-1-production-path-gate`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`

One-shot implementation-orchestrator handoff for the production-path-gate lane. Governed by
`docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`. **Governance-sensitive**
(v2 Addendum 1 §7): design-first, strict-P3-capable board required, never the light track, additive
gate only. Do not launch until the Meta Orchestrator consumes the Wave-0 report and the applicable
authorization gates are satisfied.

## User goal

Close **#126** by adding a mandatory author-side adversarial production-path pass before D.6 — a
green strict-P3 D.5 board is not sufficient on its own. The new gate must **only add strictness and
must never relax `strict_p3_core`**.

- **#126** — design-first specification of the additive D.6 prerequisite, then a strict-P3-capable
  board, then merge. Acceptance: the gate is additive (it can fail a slice the D.5 board passed, but
  can never pass a slice the existing gates would fail); `strict_p3_core` accept/reject meaning is
  unchanged; a fixture proves the additive-only property; issue closed. This lane never ships
  through the light track.

## Artifact list through Phase E

Standard product lifecycle Phase 0 → A (design-first spec) → B (spec review) → C (implement) → D
(D.2/D.5/D.6) → E, with an Ontos session log at Phase E. Deliverables: the design-first spec + spec-
review evidence; the additive production-path gate implementation; an additive-only-property fixture
registered in `scripts/verify-all.sh`; strict-P3-capable D.2/D.5/D.6 receipts; retro; and
`ontos log --title "wave-1-production-path-gate"`.

## Worktree Isolation

- shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta /
  control-plane only; it already contains unrelated user changes. Do not edit, stage, restore,
  clean, switch branches, or check out commits there.
- dedicated slice worktree: `/private/tmp/llm-dev-framework-wave-1-production-path-gate` on branch
  `codex/wave-1-production-path-gate`, based on the fresh live `origin/main` (`66425afb`); assert
  `git merge-base --is-ancestor origin/main HEAD` so the lane reviews merged cumulative interfaces.
- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before any board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and `git log -1 --oneline --decorate` to confirm the expected branch/head.
- A missing worktree routes to `git worktree add`; if creation fails, request the worktree from the user. Lock files are a secondary coordination aid, not the concurrency boundary.

## Strict-provider path

This governance gate requires a strict-P3-capable board. If ≥ 3 distinct eligible non-author
families produce verifier-recognized evidence across B.1 / D.2 / D.5 (via
`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh --require-complete`,
`scripts/verify-lifecycle.sh --mode strict-p3`), complete D.6 and E and emit the canonical terminal
status `strict_p3_review_complete`. The author family is excluded from every countable seat; no
same-provider adversarial review; three-round ceiling (no Round 4).

## Provider-limited fallback path

If fewer than three eligible non-author families are route-ready, this is fallback by definition:
record each exact per-route blockage, do not treat 2-of-3 as strict-P3, do not upgrade or relabel
evidence, still complete D.6 and E continuation (not optional), and emit
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
Because #126 is governance-sensitive, a provider-limited outcome keeps the gate design HELD pending
maintainer decision; certification stays HELD and all release actions remain maintainer-deferred.

## Stop-only path

Stop only for a missing work **prerequisite** (`halt_input_missing`), a materially changed issue
scope (`halt_scope_changed`), a contaminated worktree (`halt_worktree_contaminated`), or a request
crossing transmission/publish/merge/tag/release authority (`halt_authority_required`). Provider
unavailability is not a missing prerequisite — **CLI unavailable is NOT a stop condition**; record
it through the provider-limited fallback path.

## Validation commands

Run from the dedicated worktree; a command "passes" only at exit 0:

```bash
git status --short --branch
git merge-base --is-ancestor origin/main HEAD && echo cumulative-ok
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
```

## Commit, tag, push, merge, and issue-closure policy

Editing scoped lane files and committing scoped validated changes in the dedicated worktree are
authorized once the lane is dispatched.
Commit to shared history, tag, push, draft PR, mark-ready, merge, and closure of #126 are all maintainer-deferred / out of scope; tag, release, and force-push are forbidden.
Issue closure occurs only at the declared integration barrier under maintainer authority.

## Final response status language

Emit exactly one canonical terminal string: `strict_p3_review_complete` or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`,
or a `halted; <reason>` string. Never claim certification the recorded evidence does not support.

## Cross-lane dependencies

Lane C may implement in parallel with Lanes A/B/D in its isolated worktree, but **merge and
certification occur only at declared barriers** — integration is serialized through
`scripts/verify-all.sh`. Lane C's additive production-path gate **governs later certification
waves**: subsequent certification and grandfathering boards run behind this gate once it merges.
Downstream boards review pinned cumulative commits (a fresh immutable SHA cut after corrections,
with `git merge-base --is-ancestor origin/main HEAD`).

## Lifecycle ownership and role split

The implementation orchestrator owns the slice lifecycle end-to-end (spec through retro, board
dispatch, evidence adjudication, and the merge/closure recommendation). The Meta Orchestrator is the
control plane that authored this handoff and does not run the board unless it explicitly delegates.
Roles: lifecycle-dispatcher / operator (drives dispatches); implementation-author / fix-author
(writes the fixes); external-review / verifier / final-approval (the countable strict-P3 seats). The
implementation orchestrator may run external board dispatches as dispatcher, but must not count its
own family as a review / verifier seat.

## Version footer

Template 24 § 10.5 conformant; Wave 1 Lane C (production-path gate; governance-sensitive); base `66425afb`; 2026-07-23.
