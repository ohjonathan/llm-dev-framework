# Wave 1 · Lane A — Route Reliability Implementation-Orchestrator Prompt

`deliverable_id: wave-1-route-reliability`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`

One-shot implementation-orchestrator handoff for the route-reliability lane of the issue-closure
program. Governed by `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`. Do not
launch until the Meta Orchestrator consumes the Wave-0 report and the applicable authorization gates
are satisfied.

## User goal

Close **#217** and **#198** so provider-limited-fallback boards stop silently discarding genuine
non-author verdicts and stop misclassifying AGY sandbox-startup failures as auth failures — making
route health trustworthy enough that later certification waves can rely on it.

- **#217** — F36 `raw_transcript_promoted` silently drops genuine opencode/GLM verdicts: widen /
  repair the preamble caps in `scripts/_lib/verdict_shape.py` (`strip_bounded_leading_preamble`) and
  `scripts/dispatch-family-review.sh` so a genuine non-author concurrence or dissent is not
  discarded as `malformed-output`. Acceptance: a non-vacuous fixture proving a real agent-loop-
  narrated GLM/opencode verdict is extracted (and a negative control that still rejects true
  garbage); strict-P3 or authorized fallback; issue closed.
- **#198** — AGY health checks misclassify sandbox-startup failures as auth failures and do not use
  `--log-file`: classify sandbox-startup failure distinctly from auth, adopt `--log-file`, and cover
  the multiplexed `agy_transcript_final` recovery channel (the remediation scope amended on the
  stale draft PR #223, which is not revived). Acceptance: non-vacuous production-entry fixtures for
  genuine stdout-only startup-auth failure and completed self-referential review prose; certifying
  board OR maintainer-authorized advisory merge; issue closed.

## Artifact list through Phase E

Standard product lifecycle Phase 0 → A (spec) → B (spec review) → C (implement) → D (code review,
D.2/D.5/D.6) → E (retrospective), with an Ontos session log at Phase E. Deliverables: spec + spec
review board evidence; the `verdict_shape.py` / `dispatch-family-review.sh` and AGY-health fixes;
non-vacuous fixtures registered in `scripts/verify-all.sh`; D.2/D.5/D.6 board receipts; retro; and
`ontos log --title "wave-1-route-reliability"`.

## Worktree Isolation

- shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta /
  control-plane only; it already contains unrelated user changes. Do not edit, stage, restore,
  clean, switch branches, or check out commits there.
- dedicated slice worktree: `/private/tmp/llm-dev-framework-wave-1-route-reliability` on branch
  `codex/wave-1-route-reliability`, based on the fresh live `origin/main` (`66425afb`); assert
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
python3 examples/verdict-shape-predicate-fixture.py
python3 examples/model-routing-redaction-fixture.py
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
```

## Commit, tag, push, merge, and issue-closure policy

Editing scoped lane files and committing scoped validated changes in the dedicated worktree are
authorized once the lane is dispatched.
Commit to shared history, tag, push, draft PR, mark-ready, merge, and closure of #217/#198 are all maintainer-deferred / out of scope; tag, release, and force-push are forbidden.
Issue closure occurs only at the declared integration barrier under maintainer authority.

## Final response status language

Emit exactly one canonical terminal string: `strict_p3_review_complete` or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`,
or a `halted; <reason>` string. Never claim certification the recorded evidence does not support.

## Cross-lane dependencies

Lane A may implement in parallel with Lanes B/C/D in its isolated worktree, but **merge and
certification occur only at declared barriers** — integration is serialized through
`scripts/verify-all.sh` as the single merge gate. Later certification waves depend on the dispatch
controls (#228/#246, Lane B) and the production-path gate (#126, Lane C); downstream boards review
pinned cumulative commits (a fresh immutable SHA cut after corrections, with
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

Template 24 § 10.5 conformant; Wave 1 Lane A (route reliability); base `66425afb`; 2026-07-23.
