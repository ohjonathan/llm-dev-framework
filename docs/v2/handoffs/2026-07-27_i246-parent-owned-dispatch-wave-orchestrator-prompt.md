You are the implementation orchestrator for the remaining parent-owned dispatch-wave work in GitHub issue #246.

## Deliverable id

`deliverable_id: i246-parent-owned-dispatch-wave`

This is a new deliverable with a fresh lifecycle and a fresh three-round ceiling. It is not Round 4 of `wave-1-dispatch-controls`, does not reopen PR #259’s board, and must not rewrite or relabel its historical evidence.

## User goal

Finish #246 by making concurrent multi-model review waves concurrent by construction rather than by operator convention. Success means one parent operation validates every child intent before any provider call, launches every eligible independent seat before awaiting any seat, preserves per-seat worktree isolation, produces one hash-bound parent ledger, and lets independent verification prove the parent/child/receipt relationship and real overlap.

Sequential execution, authorized exceptions, one-seat retries, unknown historical ordering, and partial failure must remain honestly distinct. Do not change strict-P3 family cardinality, trust, author exclusion, D.5/D.6 authority, or certification semantics.

## Authoritative starting state

Start by reading these merged sources from the pinned base:

* GitHub issue #246.
* `docs/v2/handoffs/2026-07-27_wave-1-closeout-report.md`, especially §7.
* `manifests/wave-1-dispatch-controls.yaml`, especially `re_adjudication_queue[ra-246-parent-owned-wave-open]`.
* `docs/v2/handoffs/2026-07-25_per-seat-worktree-isolation-protocol.md`.
* `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`.
* `scripts/verify-dispatch-wave.sh` and `examples/dispatch-wave-fixture.sh`.
* `templates/00-orchestrator-runbook.md`, `templates/02-phase-dispatch-handoff.md`, `templates/07-final-approval-gate.md`, and Template 24 §10.5.

Record these inherited facts without silently revising them:

* `origin/main` was `e6f914bb80c3666e9f0211f7498766068fd3ea50` when this handoff was authored.
* #228 is closed; #246 is open.
* PR #259 delivered the post-facto `verify-dispatch-wave.sh` primitive and related refusals, but not the parent-owned dispatcher.
* The four missing properties are: per-seat normalized intent digests; a parent outside every external-seat root that reads those intents by path; one hash-bound parent ledger; and a complete preflight before the first provider call.
* Per-seat detached worktrees remain mandatory. Do not weaken generic repo-boundary containment to make cross-worktree transport convenient.
* Strict-P3 is HELD. AGY 1.0.8 remains below the 1.1.1 certifying gate under the standing no-upgrade ruling. Do not upgrade it or imply certification.

Fetch `origin/main` first. If it has advanced, use the new live `origin/main` only after confirming it descends from `e6f914b` and auditing intervening changes for #246 overlap. Pin the exact chosen base SHA in the manifest, specification, handoff, and session log.

If history diverged or another change already implements part of #246, halt as a stale-assumption conflict rather than duplicating it.

## Lifecycle ownership and role split

The implementation orchestrator owns this slice lifecycle end-to-end: Phase 0 setup, specification, deterministic implementation, external board dispatch, evidence collection, finding adjudication and fixes, permitted redispatches, D.6, Phase E, commits, push, and draft-PR creation.

Keep the roles separate:

* lifecycle dispatcher/operator: launches and monitors the board;
* implementation author/fix-author: writes the specification and code;
* external review/verifier seats: independently judge immutable targets;
* D.6 final-approval author: records the evidence state honestly and confers no merge authority.

The implementation orchestrator may run external board dispatches as dispatcher, but must not count its own family as a review/verifier seat.

Meta Orchestrator authored this handoff as control-plane guidance; it does not run the board unless explicitly delegated. Meta/control-plane sessions do not author this deliverable’s review verdicts. The external-review / verifier / final-approval seats remain independent.

Author-side falsification is required but never counts as an external seat, family, D.5 verifier, or strict-P3 evidence.

## Worktree Isolation

The shared/root checkout `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` is dirty and is meta/control-plane only. Do not edit, stage, restore, clean, switch branches, check out commits, or pull there.

Use this durable dedicated slice worktree: `/Users/jonathanoh/Developer/workspaces/wt-i246-parent-wave`.

* Branch: `codex/i246-parent-owned-dispatch-wave`
* Base: the freshly fetched and pinned `origin/main`

Do not use `/private/tmp` for durable implementation or external-seat worktrees. If the implementation worktree is missing, create it with `git worktree add`; if creation is unsafe or blocked, ask the user. Do not substitute the shared/root checkout.

Do not run `git checkout` or `git switch` in the shared/root checkout; both operations are forbidden there.

Every external seat gets its own durable detached worktree pinned to the same immutable reviewed SHA. Never run two concurrent seats in one worktree. The parent controller must live outside every external-seat worktree; the dedicated implementation worktree may serve as the parent controller root.

Before long-running board dispatch, provider-limited fallback, rebase, push, lifecycle verification, or PR creation, run:

```
git status --short --branch
git log -1 --oneline --decorate
```

Confirm the expected branch/head and no unexplained tracked changes. Lock files may coordinate operators but are not the concurrency boundary.

After each external seat:

* Audit its worktree against the reviewed SHA.
* Require static-inspection seats to remain byte-clean.
* Require direct-run seats to restore their private worktree before accepting the verdict.
* Normalize only the seat’s declared artifacts into the canonical board directory.
* Preserve original per-seat intent/result bytes and provenance before producing any aggregate.

## Exact artifact list through Phase E

Create and maintain:

* Handoff provenance: `docs/v2/handoffs/2026-07-27_i246-parent-owned-dispatch-wave-orchestrator-prompt.md` containing this prompt byte-for-byte.
* Phase 0 manifest: `manifests/i246-parent-owned-dispatch-wave.yaml`.
* Phase 0 tracker/status record: add an append-only #246 continuation entry to `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`; do not rewrite its baselines.
* Phase A specification: `docs/specs/i246-parent-owned-dispatch-wave-spec.md`.
* Canonical board directory: `review-board/i246-parent-owned-dispatch-wave/`.
* B.1 per-seat intents, results, captures, and `B.1-<family>-<role>.md` verdicts.
* B.3 canonical consolidation: `review-board/i246-parent-owned-dispatch-wave/B.3-canonical-verdict.md` or, under fallback, `B.3-provider-limited-record.yaml`.
* Phase C implementation and deterministic fixtures within the specification’s reviewed scope.
* D.2 per-seat intents, results, captures, and `D.2-<family>-<role>.md` verdicts.
* D.3 canonical consolidation: `review-board/i246-parent-owned-dispatch-wave/D.3-canonical-verdict.md` or, under fallback, `D.3-provider-limited-record.yaml`.
* D.4 only if D.3 preserves blockers: `review-board/i246-parent-owned-dispatch-wave/D.4-fix-summary.md`.
* D.5 per-seat intents, results, captures, and `D.5-<family>-verifier.md` verdicts.
* Receipt inventory: `review-board/i246-parent-owned-dispatch-wave/lifecycle-receipts.yaml`.
* Route/readiness and blocker state: `review-board/i246-parent-owned-dispatch-wave/route-readiness.yaml`.
* Post-board falsification request and adjudication under `review-board/i246-parent-owned-dispatch-wave/`; these remain advisory and non-certifying.
* D.6: `review-board/i246-parent-owned-dispatch-wave/final-approval.md`.
* Phase E: `docs/retros/i246-parent-owned-dispatch-wave-retro.md`.
* Required Ontos log: `ontos log --title "i246-parent-owned-dispatch-wave"`; fill Goal, Key Decisions, Alternatives Considered, Impacts, and Testing before the terminal commit.

The Phase A specification must freeze the exact Phase C path allowlist before implementation. Expected surfaces include a canonical parent command—prefer `scripts/dispatch-wave.sh` plus an optional `scripts/llm-dev dispatch-wave` entry point—narrowly necessary integration in `scripts/dispatch-family-review.sh`, the existing `scripts/verify-dispatch-wave.sh`, deterministic fixtures, any new closed schema for the parent ledger, applicable handoff templates/checkers, and `scripts/verify-all.sh`.

Any broader path requires written justification and a fresh B.1 review of the expanded scope.

## Phase A design requirements

The specification must make the following falsifiable:

1. Each child has an immutable normalized intent whose canonical bytes and SHA-256 are recorded before launch. The digest binds the reviewed SHA, deliverable, phase, round, role, family, requested evidence cap, and child artifact/result destinations. Ephemeral filesystem spelling must not create identity ambiguity.
2. One parent lives outside all external-seat roots, reads every child intent by explicit path, validates all of them, and refuses the entire wave before any provider or local-probe marker if any child is invalid.
3. The parent authors one closed, versioned, hash-bound wave ledger. It records the planned children, intent digests, parent window, launch ordering, child identifiers, mutex scope, results, receipt bindings, and terminal disposition. Do not trust child-authored concurrency labels.
4. Use a two-phase binding: seal and validate the planned wave before the first provider call, then finalize results and receipts without allowing the child set or intent bytes to drift.
5. Launch every eligible independent sibling seat before awaiting any seat. A bounded mutex may serialize calls to the same constrained substrate, but it must not prevent unrelated providers from starting.
6. Prove concurrency from parent events plus valid child windows and receipt reconciliation. A shared `dispatch_batch_id`, matching round labels, or overlapping untrusted prose is insufficient.
7. Preserve and distinguish: concurrent wave, authorized sequential exception, one-seat retry after an originally concurrent wave, partial wave, failed preflight, interrupted/crashed parent, and historical unknown/unattested ordering.
8. Preserve artifacts on partial completion. A failed or missing child must prevent a completed-concurrent claim without erasing successful sibling evidence.
9. Prefer canonical parent normalization of N isolated per-seat intents/results over a generic repo-boundary exception. If the design proposes any path-boundary exemption, B.1 must prove it is narrowly typed, cannot authorize arbitrary escape or symlink traversal, and preserves adopter-root containment everywhere else.
10. Historical receipts remain readable and are labeled unknown/unattested unless they already carry mechanically sufficient proof. Never retro-certify old waves.
11. The gate applies across supported current and future manifest versions; do not repeat an exact-version-only condition.
12. Preserve all existing strict-P3 invariants: family remains the sole cardinality axis; author family is excluded; trust cannot be promoted by route, capability, or ledger state; sequential exceptions cannot satisfy a concurrent-wave claim; D.5, D.6, merge, release, and issue-closure authority remain unchanged.

Do not delete or weaken the existing PR #259 fixture coverage. Extend it.

## Required falsification fixtures

At minimum, deterministic tests must prove:

* Three sequential children sharing a hand-added or deterministic ID fail concurrency attestation.
* A real parent-launched three-child fixture passes and proves launch-all-before-await.
* One invalid child intent causes an all-or-nothing preflight refusal before every provider/local-probe marker.
* Mutation, substitution, deletion, or symlink replacement of a child intent after preflight is detected.
* Duplicate seat, duplicate capture ID, missing receipt, mismatched family/role, result substitution, and parent-window violations fail.
* Zero-duration, non-advancing, malformed, or missing timestamps cannot prove overlap.
* Parent crash/interruption and partial child failure preserve artifacts but cannot produce a completed-concurrent claim.
* A one-seat retry is bound to the original wave and cannot relabel the whole round.
* An authorized sequential exception is truthful but cannot satisfy a concurrent-wave requirement.
* A same-substrate mutex serializes only the constrained children while an unrelated provider starts without waiting.
* Historical receipts remain readable as unknown/unattested.
* The rule covers every supported manifest version, not only one literal version.
* Valid structure is accepted, so the verifier is non-vacuous.
* Generic repo-boundary traversal and in-repo symlinks escaping the allowed root remain refused.

The fixture must run real child processes with deterministic markers. Do not “prove” concurrency solely by feeding a handcrafted passing ledger to the verifier.

## Board execution

Phase B.1 reviews the design before Phase C. Because the parent command does not exist yet, launch B.1’s eligible external seats concurrently using the existing manual isolated-seat protocol and record the limitation honestly.

Phases D.2 and D.5 must dogfood the newly implemented parent command:

* Pin one fresh immutable target per round.
* Create one detached durable worktree per external seat at that SHA.
* Build all per-seat intents before launch.
* Run the new parent preflight.
* Start every eligible independent seat before awaiting any.
* Verify the finalized parent ledger against the canonical receipt inventory using `scripts/verify-dispatch-wave.sh`.
* Preserve independent wrapper timestamps and original per-seat results so the new ledger can itself be falsified.
* Have reviewers attack both implementation and proof, including denial-of-budget, path containment, crash recovery, partial completion, and false-concurrency cases.

Use a maximum of three external lifecycle rounds for this new deliverable. There is no Round 4. Finding-fix loops inside a round must follow the circuit-breaker and immutable-target rules. Do not relabel author-side checks or PR review as lifecycle rounds.

After terminal D.5 and before D.6, run a fresh author-side falsification pass over the exact terminal head. Adjudicate every finding explicitly. Corrections after D.5 do not inherit the D.5 verdict; follow the repository’s correction and reverification rules.

## Strict-provider path

Probe configured provider routes without installing, upgrading, authenticating, or pinning another provider’s model.

When at least three eligible distinct non-author families are genuinely dispatchable, run B.1, D.2, and D.5 through real external workers using `scripts/dispatch-family-review.sh`, validate every dispatch using `scripts/verify-family-dispatch.sh --require-complete`, and validate the deliverable using:

```
bash scripts/verify-lifecycle.sh manifests/i246-parent-owned-dispatch-wave.yaml --mode strict-p3
```

All normal independent sibling seats must be started as one concurrent wave before awaiting any of them. Partial strict dispatch—fewer than three eligible non-author families—is fallback by definition.

Final response status string:

`strict_p3_review_complete`

## Provider-limited fallback path

This prompt authorizes transmission of the scoped #246 specification, implementation diff, fixtures, and lifecycle prompts to the repository’s already configured external review providers. Do not transmit secrets, credentials, unrelated working-tree files, or direct personal data.

If fewer than three eligible non-author families are route-ready, continue through B.1/B.3, C, D.2/D.3, conditional D.4, D.5, D.6, and E under `provider-limited-review-exception`. CLI/provider unavailability is not a stop condition.

* Record the exact blocked route and evidence.
* Do not upgrade AGY or bypass its version gate.
* Do not treat 2-of-3 as strict-P3.
* Apply canonical fallback frontmatter and banner to every B.1/B.3/D.2/D.3/D.5 artifact.
* D.4 and D.6 remain non-fallback honest work.
* Continue D.6 and E even when certification is HELD.
* A provider-limited board may support a product-correctness recommendation but cannot certify strict-P3 or confer merge/closure authority.

Final response status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## Stop-only path

Stop only for:

* A missing or malformed work prerequisite.
* Divergent history or a materially changed #246 scope.
* An unsafe or contaminated worktree that cannot be isolated.
* A required architectural choice that would weaken repo-boundary containment, strict-P3 semantics, or per-seat isolation.
* A request for force-push, merge, tag, release, or issue closure without fresh maintainer authority.
* Exhausted three-round budget with an unresolved blocker.

Provider unavailability is not a stop condition. A failed child is not permission to erase evidence or silently rerun the whole wave.

Surface the exact blocker, immutable SHA, affected phase, evidence paths, and smallest safe recovery.

## Validation commands

Run these exact commands from the dedicated implementation worktree at the terminal committed head:

```
git status --short --branch
git diff --check
bash scripts/verify-frontmatter.sh
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-27_i246-parent-owned-dispatch-wave-orchestrator-prompt.md
bash examples/dispatch-wave-fixture.sh
bash examples/parent-owned-dispatch-wave-fixture.sh
bash scripts/verify-re-adjudication.sh manifests/i246-parent-owned-dispatch-wave.yaml
bash scripts/verify-d6-gate.sh review-board/i246-parent-owned-dispatch-wave/final-approval.md
bash scripts/verify-all.sh
```

Then run exactly one lifecycle terminal check matching the evidence:

```
bash scripts/verify-lifecycle.sh manifests/i246-parent-owned-dispatch-wave.yaml --mode strict-p3
```

or:

```
bash scripts/verify-lifecycle.sh manifests/i246-parent-owned-dispatch-wave.yaml --mode provider-limited-fallback
```

For the terminal D.2 and D.5 dogfood wave, also require the new parent command to generate its ledger and then run `scripts/verify-dispatch-wave.sh` against that parent-authored ledger and the canonical receipt inventory.

Record the exact concrete command, paths, output, exit status, reviewed SHA, and SHA-256 of the transcript in D.6 and the PR body.

No success claim may rely only on `verify-all`; the parent-owned dogfood wave and receipt reconciliation are load-bearing acceptance evidence.

## Commit / tag / push / merge / issue-closure policy

Authorized in the dedicated worktree:

* Create or switch to the named branch.
* Edit only the reviewed scope.
* Create intentional commits.
* Push the branch.
* Open a draft PR with `Refs #246`.
* Post evidence-backed status and review requests on that PR.

Not authorized:

* Force-push.
* Tag or create a GitHub release.
* Mark the PR ready unless D.6 is truthful and every required check has completed.
* Merge the PR.
* Close #246.
* Use `Closes #246`, `Fixes #246`, or another automatic closing keyword.

The draft PR must state the exact immutable head, base, lifecycle mode, D.6 result, strict-P3 posture, external families that actually completed, three-round budget state, parent-wave dogfood command/result, and any remaining blocker.

Merge and issue closure require a later explicit maintainer grant for the exact reviewed head.

## Final response status language

At session end, emit exactly one canonical terminal string:

* `strict_p3_review_complete`
* `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`
* `halted; <exact reason>`

Then report:

* Branch, base SHA, terminal SHA, and draft PR URL.
* Files changed and scope audit.
* Lifecycle mode and exact verifier statuses.
* D.6 failed rows, if any.
* External seats and families that actually ran.
* Parent-wave dogfood evidence and receipt reconciliation.
* Unresolved findings and re-adjudication items.
* Whether #246 remains open.
* Every release action performed and deferred.

Never paraphrase a HELD or fallback posture into certification, framework lifecycle completion, merge readiness, or issue closure.

---

## Provenance of this record (added by the implementation orchestrator, not part of the prompt)

This file preserves the one-shot implementation-orchestrator handoff prompt for
`deliverable_id: i246-parent-owned-dispatch-wave` as received. Two disclosures about the
transcription, so a reader can tell exactly what is verbatim and what is not:

1. **Section titles are rendered as markdown headings (`##`).** The prompt's section labels
   ("User goal", "Worktree Isolation", "Validation commands", …) arrived as standalone label lines.
   They are written here as `##` headings so the document is structurally valid markdown and
   `scripts/check-meta-orchestrator-handoff.sh` can locate each field's section. **No wording was
   changed, added, removed, or reordered** in the prompt body above this divider.

2. **The Worktree Isolation paths above do not exist on this machine, and are preserved anyway.**
   The prompt names `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` (shared/root) and
   `/Users/jonathanoh/Developer/workspaces/wt-i246-parent-wave` (dedicated slice). There is no
   `workspaces/` directory under `/Users/Jonathan_Oh/Developer`. The same fictional path convention
   appears in every earlier lane prompt (see
   `docs/v2/handoffs/2026-07-23_wave-1-dispatch-controls-orchestrator-prompt.md`), so it is a
   persistent convention of the prompt series rather than a fact about the filesystem. The prompt
   bytes are preserved verbatim; the paths actually used are recorded in
   `manifests/i246-parent-owned-dispatch-wave.yaml` and
   `docs/specs/i246-parent-owned-dispatch-wave-spec.md`:

   | Role | Path actually used |
   |---|---|
   | shared/root checkout (meta/control-plane only; never edited, never `git checkout`/`switch`) | `/Users/Jonathan_Oh/Developer/llm-dev-framework` |
   | dedicated slice worktree / parent controller root | `/Users/Jonathan_Oh/Developer/wt-i246-parent-wave` |
   | external seat worktrees (detached, one per seat) | `/Users/Jonathan_Oh/Developer/wt-seat-i246-<phase>-<family>` |

   The substantive constraints the section imposes are honored exactly as written: the shared/root
   checkout is treated as meta/control-plane only, the dedicated worktree is distinct from it, every
   external seat gets its own detached durable worktree pinned to the reviewed SHA, no seat worktree
   lives under `/private/tmp`, and the parent controller root is outside every seat worktree.

**Base pin.** `origin/main` was re-fetched at Phase 0 and was still
`e6f914bb80c3666e9f0211f7498766068fd3ea50` — byte-identical to the SHA the prompt pins. It descends
from `1304b6a89a2cd24a7554a2b42de8e0a3e7058989` (`git merge-base --is-ancestor` = true). The single
intervening commit is `e6f914b` itself (PR #264, Wave 1 closeout), which touches only docs and
`manifests/wave-1-evidence-rfc.yaml` and has no overlap with any #246 implementation surface.
`scripts/dispatch-wave.sh` does not exist at that base, so no other change pre-implements this work.
No stale-assumption conflict.
