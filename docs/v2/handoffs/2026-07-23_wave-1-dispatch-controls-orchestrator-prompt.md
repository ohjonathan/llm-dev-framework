# Wave 1 · Lane B — Dispatch Controls Implementation-Orchestrator Prompt

`deliverable_id: wave-1-dispatch-controls`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`

One-shot implementation-orchestrator handoff for the dispatch-controls lane. Governed by
`docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`. Do not launch until the Meta
Orchestrator consumes the Wave-0 report and the applicable authorization gates are satisfied.

## User goal

Close **#228** and **#246** so the review machinery is bounded and its concurrency claims are
mechanically truthful — the controls under which later certification waves must run.

- **#228** — circuit breaker can treat an unbounded new-blocker review treadmill as convergence:
  add a mechanical bound so diminishing-value iterations on the same phase/role/family tuple cannot
  be represented as convergence. Acceptance: a guard + deterministic fixture proving an unbounded
  new-blocker treadmill is detected and halts rather than silently "converging"; issue closed.
- **#246** — make multi-model review waves concurrent by construction: ensure a unique
  `dispatch_batch_id` per concurrent wave (no auto-`auto-<deliverable>-<phase>-round-<n>` collision
  across separate sequential invocations) and a mechanically-truthful overlap proof. Acceptance: a
  fixture proving separate sequential invocations do not share a batch ID and that a claimed
  concurrent wave actually overlapped; issue closed. (Follow-up to #16 / F37.)

## Artifact list through Phase E

Standard product lifecycle Phase 0 → A → B → C → D (D.2/D.5/D.6) → E, with an Ontos session log at
Phase E. Deliverables: spec + spec-review evidence; the circuit-breaker bound and concurrency-by-
construction changes; deterministic fixtures registered in `scripts/verify-all.sh`; D.2/D.5/D.6
receipts; retro; and `ontos log --title "wave-1-dispatch-controls"`.

## Worktree Isolation

- shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta /
  control-plane only; it already contains unrelated user changes. Do not edit, stage, restore,
  clean, switch branches, or check out commits there.
- dedicated slice worktree: `/private/tmp/llm-dev-framework-wave-1-dispatch-controls` on branch
  `codex/wave-1-dispatch-controls`, based on the fresh live `origin/main` (`66425afb`); assert
  `git merge-base --is-ancestor origin/main HEAD` so the lane reviews merged cumulative interfaces.
- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before any board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and `git log -1 --oneline --decorate` to confirm the expected branch/head.
- A missing worktree routes to `git worktree add`; if creation fails, request the worktree from the user. Lock files are a secondary coordination aid, not the concurrency boundary.

## Strict-provider path

If ≥ 3 distinct eligible non-author families produce verifier-recognized evidence across B.1 / D.2 /
D.5 (via `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh --require-complete`,
`scripts/verify-lifecycle.sh --mode strict-p3`), complete D.6 and E and emit the canonical terminal
status `strict_p3_review_complete`. The author family is excluded from every countable seat; no
same-provider adversarial review; three-round ceiling (no Round 4).

## Provider-limited fallback path

If fewer than three eligible non-author families are route-ready, this is fallback by definition:
record each exact per-route blockage, do not treat 2-of-3 as strict-P3, do not upgrade or relabel
evidence, still complete D.6 and E continuation (not optional), and emit
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
All release actions remain maintainer-deferred and certification stays HELD.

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
Commit to shared history, tag, push, draft PR, mark-ready, merge, and closure of #228/#246 are all maintainer-deferred / out of scope; tag, release, and force-push are forbidden.
Issue closure occurs only at the declared integration barrier under maintainer authority.

## Final response status language

Emit exactly one canonical terminal string: `strict_p3_review_complete` or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`,
or a `halted; <reason>` string. Never claim certification the recorded evidence does not support.

## Cross-lane dependencies

Lane B may implement in parallel with Lanes A/C/D in its isolated worktree, but **merge and
certification occur only at declared barriers** — integration is serialized through
`scripts/verify-all.sh`. Lane B's outputs (bounded review treadmill + truthful concurrency)
**govern later certification waves**: the certification and grandfathering boards for the
cert-incomplete and implementation-required issues should run under these controls. Downstream
boards review pinned cumulative commits (a fresh immutable SHA cut after corrections, with
`git merge-base --is-ancestor origin/main HEAD`).

## Lifecycle ownership and role split

The implementation orchestrator owns the slice lifecycle end-to-end (spec through retro, board
dispatch, evidence adjudication, and the merge/closure recommendation). The Meta Orchestrator is the
control plane that authored this handoff and does not run the board unless it explicitly delegates.
Roles: lifecycle-dispatcher / operator (drives dispatches); implementation-author / fix-author
(writes the fixes); external-review / verifier / final-approval (the countable strict-P3 seats). The
implementation orchestrator may run external board dispatches as dispatcher, but must not count its
own family as a review / verifier seat.

## Version footer

Template 24 § 10.5 conformant; Wave 1 Lane B (dispatch controls); base `66425afb`; 2026-07-23.
