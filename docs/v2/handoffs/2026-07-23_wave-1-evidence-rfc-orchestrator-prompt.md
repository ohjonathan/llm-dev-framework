# Wave 1 · Lane D — Evidence-Location RFC Implementation-Orchestrator Prompt

`deliverable_id: wave-1-evidence-rfc`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`

One-shot implementation-orchestrator handoff for the evidence-location RFC lane. Governed by
`docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`. **Design-only**: this lane
produces and lands an RFC; it ships no product relocation of the evidence corpus. Do not launch
until the Meta Orchestrator consumes the Wave-0 report and the applicable authorization gates are
satisfied.

## User goal

Close **#214** by merging a design-complete RFC to relocate the lifecycle evidence corpus out of the
product tree — keeping it in-repo and mechanically verifiable — addressing the recurring
receipt↔evidence-drift class where evidence is ~94% of an adopter's PR.

- **#214** — author the RFC (design-only, enhancement): a proposed evidence-relocation layout, the
  compatibility/migration story, and the mechanical-verifiability contract, with no product tree
  moved in this lane. Acceptance: RFC merged design-complete through its review; no evidence files
  relocated by this lane; issue closed design-complete.

## Artifact list through Phase E

Design-first lifecycle Phase 0 → A (RFC draft) → B (RFC review) → D (review adjudication / D.6
design-complete disposition) → E, with an Ontos session log at Phase E. Deliverables: the RFC
document; RFC review board evidence; the design-complete disposition; retro; and
`ontos log --title "wave-1-evidence-rfc"`. (No product code and no `verify-all` fixture ship from a
design-only RFC beyond the RFC doc itself; `scripts/verify-all.sh` and `scripts/verify-frontmatter.sh`
still gate the doc set.)

## Worktree Isolation

- shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta /
  control-plane only; it already contains unrelated user changes. Do not edit, stage, restore,
  clean, switch branches, or check out commits there.
- dedicated slice worktree: `/private/tmp/llm-dev-framework-wave-1-evidence-rfc` on branch
  `codex/wave-1-evidence-rfc`, based on the fresh live `origin/main` (`66425afb`); assert
  `git merge-base --is-ancestor origin/main HEAD` so the lane reviews merged cumulative interfaces.
- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before any board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and `git log -1 --oneline --decorate` to confirm the expected branch/head.
- A missing worktree routes to `git worktree add`; if creation fails, request the worktree from the user. Lock files are a secondary coordination aid, not the concurrency boundary.

## Strict-provider path

If ≥ 3 distinct eligible non-author families produce verifier-recognized evidence across the RFC
review board (via `scripts/dispatch-family-review.sh`,
`scripts/verify-family-dispatch.sh --require-complete`, `scripts/verify-lifecycle.sh --mode
strict-p3`), complete the design-complete D.6 disposition and E and emit the canonical terminal
status `strict_p3_review_complete`. The author family is excluded from every countable seat; no
same-provider adversarial review; three-round ceiling (no Round 4).

## Provider-limited fallback path

If fewer than three eligible non-author families are route-ready, this is fallback by definition:
record each exact per-route blockage, do not treat 2-of-3 as strict-P3, do not upgrade or relabel
evidence, still complete the D.6 design-complete disposition and E continuation (not optional), and
emit `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions
deferred`. All release actions remain maintainer-deferred and certification stays HELD.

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

Editing the scoped RFC file and committing scoped validated changes in the dedicated worktree are
authorized once the lane is dispatched.
Commit to shared history, tag, push, draft PR, mark-ready, merge, and closure of #214 are all maintainer-deferred / out of scope; tag, release, and force-push are forbidden.
Issue closure occurs only at the declared integration barrier under maintainer authority.

## Final response status language

Emit exactly one canonical terminal string: `strict_p3_review_complete` or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`,
or a `halted; <reason>` string. Never claim certification the recorded evidence does not support.

## Cross-lane dependencies

Lane D may implement in parallel with Lanes A/B/C in its isolated worktree, but **merge and
certification occur only at declared barriers** — integration is serialized through
`scripts/verify-all.sh`. Lane D is design-only and orthogonal to #129's shipped capture hygiene; it
does not block or gate the other lanes. Downstream boards review pinned cumulative commits (a fresh
immutable SHA cut after corrections, with `git merge-base --is-ancestor origin/main HEAD`).

## Lifecycle ownership and role split

The implementation orchestrator owns the slice lifecycle end-to-end (RFC through retro, board
dispatch, evidence adjudication, and the merge/closure recommendation). The Meta Orchestrator is the
control plane that authored this handoff and does not run the board unless it explicitly delegates.
Roles: lifecycle-dispatcher / operator (drives dispatches); implementation-author / fix-author
(writes the RFC); external-review / verifier / final-approval (the countable strict-P3 seats). The
implementation orchestrator may run external board dispatches as dispatcher, but must not count its
own family as a review / verifier seat.

## Version footer

Template 24 § 10.5 conformant; Wave 1 Lane D (evidence-location RFC; design-only); base `66425afb`; 2026-07-23.
