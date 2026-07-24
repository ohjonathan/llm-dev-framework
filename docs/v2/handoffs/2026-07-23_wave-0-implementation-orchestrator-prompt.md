# Wave 0 — Issue-Closure Implementation-Orchestrator Prompt (persisted record)

`deliverable_id: issue-closure-wave-0`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`

This is the persisted, §10.5-conformant record of the Wave-0 implementation-orchestrator kickoff.
It is adapted from the dispatched kickoff with two corrections verified against live main: the
`issue-187` fixture path (the runnable path is `examples/fix-summary-regression-fixtures/…`, not the
bare `examples/…` path) and the pinned base SHA (`66425afb`, the live tip after fetch; the earlier
`0fa1a85`/`66425afb`-baseline note is reconciled here). Wave 0 opens **no** product Phase A–D.6 and
is **never** strict-P3 certified.

## User goal

Establish a truthful, current, execution-ready foundation for closing every remaining GitHub issue:
reconcile the live 18-issue inventory, supersede the stale 11-issue continuation inventory with a
new execution ledger, close already-resolved issue **#218** with evidence, record local provider
tooling without exposing secrets, and emit four isolated Wave-1 handoffs — without implementing any
Wave-1 product change or claiming certification.

## Artifact list through Phase E

Wave 0 produces control-plane artifacts, not product Phases A–D; its **Phase E equivalent** is an
Ontos session log. Exact outputs:

- This persisted prompt: `docs/v2/handoffs/2026-07-23_wave-0-implementation-orchestrator-prompt.md`
- Superseding ledger: `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`
- Provider preflight: `review-board/issue-closure-wave-0-provider-capability-preflight.md`
- Wave-1 routing plan: `docs/v2/handoffs/2026-07-23_wave-1-parallel-routing-plan.md`
- Four Wave-1 orchestrator prompts: route-reliability, dispatch-controls, production-path-gate,
  evidence-rfc (`docs/v2/handoffs/2026-07-23_wave-1-*-orchestrator-prompt.md`)
- Tracker updates: `docs/trackers/post-v2.0.1-sequencing-roadmap.md`,
  `docs/v2/trackers/implementation.md`
- **Phase E equivalent:** Ontos session log via `ontos log --title "issue-closure-wave-0-preflight"`

## Worktree Isolation

- shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta /
  control-plane only; it already contains unrelated user changes. Do not edit, stage, restore,
  clean, switch branches, or check out commits there.
- dedicated slice worktree: `/private/tmp/llm-dev-framework-wave-0` on branch
  `codex/issue-closure-wave-0`, based on the fresh live `origin/main` (`66425afb`).
- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before any board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and `git log -1 --oneline --decorate` to confirm the expected branch/head.
- A missing worktree routes to `git worktree add`; if creation fails, request the worktree from the
  user. Lock files are a secondary coordination aid, not the concurrency boundary.

## Strict-provider path

Wave 0 does not itself run a certifying board and **never emits `strict_p3_review_complete`** — that
canonical string is the terminal status of the **downstream Wave-1 lifecycle lanes** this prompt
hands off. If bounded external transmission is later authorized and **≥ 3 distinct eligible
non-author families** produce verifier-recognized route evidence, Wave 0 records strict-P3 quorum as
**feasible** and authorizes the routing plan to proceed; the Wave-1 lanes then pursue
`strict_p3_review_complete` under the required wrappers (`scripts/dispatch-family-review.sh`,
`scripts/verify-family-dispatch.sh --require-complete`, `scripts/verify-lifecycle.sh --mode
strict-p3`). Wave 0's own terminal string on this path is
`wave_0_preflight_complete; strict_p3_quorum_feasible; wave_1_launch_ready`.

## Provider-limited fallback path

If transmission is authorized but fewer than three eligible non-author families are route-ready,
Wave 0 records each exact blockage, does not treat 2-of-3 as strict-P3, and does not relabel
evidence. The downstream Wave-1 fallback terminal status is
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`;
Wave 0's own terminal string on this path is
`wave_0_preflight_complete; provider_limited; certification_held; maintainer_decision_required`, and
all certifying boards remain HELD pending a maintainer decision.

## Stop-only path

Stop only for a genuine work **prerequisite** that is missing (`halt_input_missing`), a materially
changed live scope (`halt_scope_changed`), a #218 evidence mismatch
(`halt_issue_218_evidence_mismatch`), a contaminated worktree (`halt_worktree_contaminated`), or a
requested action crossing transmission/publish/merge/tag/release/non-#218 issue-write authority
(`halt_authority_required`). Provider unavailability is **not** a missing prerequisite — **CLI
unavailable is NOT a stop condition**; record it through the provider-limited path.

## Validation commands

Run from the dedicated Wave-0 worktree; a command "passes" only at exit 0:

```bash
ontos activate
git status --short --branch
git log -1 --oneline --decorate
git rev-parse origin/main
agy --version; opencode --version; codex --version
python3 examples/model-routing-redaction-fixture.py
python3 examples/verdict-shape-predicate-fixture.py
bash examples/grep-code-only-comment-aware-fixture.sh
python3 examples/strip-comments-invariant-fixture.py
bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-23_wave-0-implementation-orchestrator-prompt.md
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
```

## Commit, tag, push, merge, and issue-closure policy

Creating the dedicated worktree/branch, editing scoped Wave-0 files, committing scoped validated
Wave-0 changes, and closing issue **#218** are authorized.
Commit to shared history, tag, push, draft PR, mark-ready, merge, and closure of any non-#218 issue are all maintainer-deferred / out of scope; tag, release, and force-push are forbidden.
Stage only Wave-0 files; never include unrelated changes from the shared checkout.

## Final response status language

Emit exactly one Wave-0 terminal string:
`wave_0_preflight_complete; strict_p3_quorum_feasible; wave_1_launch_ready` ·
`wave_0_preflight_complete; provider_limited; certification_held; maintainer_decision_required` ·
`wave_0_local_preflight_complete; external_transmission_authorization_required` · or a
`wave_0_halted; <reason>` string. The downstream Wave-1 lanes emit the canonical lifecycle strings
`strict_p3_review_complete` or `provider_limited_fallback_complete`; Wave 0 itself never emits those
and is never "certified".

## Lifecycle ownership and role split

The implementation orchestrator owns the slice lifecycle end-to-end (repository preflight, inventory
reconciliation, scoped documentation, deterministic validation, #218 evidence + closeout, provider
recording, and Wave-1 handoff preparation). The Meta Orchestrator is the control plane that authored
this handoff and does not run the board unless it explicitly delegates. Roles: lifecycle-dispatcher
/ operator (drives dispatches); implementation-author / fix-author (writes the artifacts and fixes);
external-review / verifier / final-approval (the countable strict-P3 seats). The implementation
orchestrator may run external board dispatches as dispatcher, but must not count its own family as a
review / verifier seat; capability probes are not lifecycle reviews and never count as strict-P3
evidence.

## Version footer

Template 24 § 10.5 conformant; Wave 0 issue-closure; base `66425afb`; 2026-07-23.
