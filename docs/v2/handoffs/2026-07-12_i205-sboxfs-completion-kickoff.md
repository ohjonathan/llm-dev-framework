# Issue #205 Strict-P3 Lifecycle Completion — Implementation-Orchestrator Kickoff

You are one **fresh Claude implementation-orchestrator session**. Complete the
withheld lifecycle for the already-merged `i205-sboxfs` surface end to end in
this slice only. Activate Ontos first. Do not start `gem-retire`, `i127-board`,
`i198-readj`, or any later slice. Do not rerun or rewrite the certified B.1
Round-8 board. Do not treat any D.2 Round-1 through Round-7 artifact, finding,
or approval as current evidence.

The controlling maintainer ruling is the **Strict sequential-execution
ruling (maintainer, 2026-07-12)** in
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`. It supersedes all earlier
parallel-eligibility wording. One coordinated board may run its seats as one
wave, but only this slice and one board may be active.

Read these inputs in order:

1. `AGENTS.md`, `Ontos_Context_Map.md`, and this kickoff.
2. `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, especially the strict
   sequential ruling and the `PR #219 completion` register row.
3. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
4. `docs/logs/2026-07-12_merge-pr-219-advisory-authorization.md`.
5. `manifests/i205-sboxfs.yaml`, `docs/specs/i205-sboxfs-spec.md`, and
   `docs/trackers/i205-sboxfs.md`.
6. `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md` and only the three
   normative B.1 Round-8 family verdicts it cites.
7. `docs/reviews/i205-sboxfs-D.2-r7-failed-gate-adjudication.md` for the
   historical failure boundary only; do not seed its review content into the
   new board.
8. Templates 00, 03, 04, 05, 06, 07, 08, 14, and 15 plus
   `docs/review-board-archival-policy.md`.
9. GitHub issue #205.

The Meta Orchestrator lints this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-12_i205-sboxfs-completion-kickoff.md
```

## Worktree Isolation

Shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework`
— meta/control-plane only. Do not implement, dispatch a board, rebase, push, or
run lifecycle verification there. Do not touch its three unrelated untracked
files.

Dedicated slice worktree: `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`
on branch `codex/i205-sboxfs-completion`, created fresh from
`origin/main@8666971d`. If it is missing and the branch does not yet exist, use:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs -b codex/i205-sboxfs-completion origin/main
```

If the branch already exists but the worktree is missing, attach that exact
branch with `git worktree add`; never repurpose another worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those operations
are forbidden there.

Before a long-running board dispatch, provider-limited fallback, rebase,
push/force-push, or lifecycle verification, run in the dedicated worktree:

```bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i205-sboxfs-completion"
git merge-base --is-ancestor origin/main HEAD
```

Confirm the expected branch and HEAD before proceeding.

Before push, fetch and rebase in the dedicated worktree, repeat the status
check, and prove the branch still contains current `origin/main`. Do not
force-push without new explicit authority. If another session owns or has
drifted this branch/worktree, stop rather than taking it over. Lock files such
as `/tmp/llm-dev-glm-dispatch.lock` are secondary coordination aids; the
dedicated worktree is the concurrency boundary.

## 1. Deliverable id

deliverable_id: `i205-sboxfs`

This is the completion lifecycle of the existing deliverable, not a new
manifest identity. Keep `manifest_version: "2.1.0"`. The deliverable author
family remains `claude`; the counted non-author families are `codex`,
`gemini` via AGY, and attested `glm` via OpenCode/NeuralWatt.

## 2. User goal

Turn PR #219's honest advisory merge into a complete strict-P3 record on the
merged surface. Success means B.1 Round 8 remains intact, a fresh D.2 board
has three genuinely direct-run and countable non-author seats, D.5 has a
complete three-family verifier board, the mandatory post-board falsification
pass has no live reproduced blocker, strict D.6 passes, and
`verify-lifecycle.sh` emits exactly `strict_p3_review_complete`. Issue #205
must remain open until the maintainer separately authorizes closure.

## Phase 0 completion charter

The frozen merged-surface review target is:

```text
3849a742477177e721eac0971a94c9e8f36f821f
```

The seven product paths in that merge tree are byte-identical to the shipped
product target `2d7442b572525dc001542482ef4d0658b5480a2e`. Review the merged
tree, not a claims packet. Before dispatch, prove the seven product paths at
HEAD and in the worktree match the frozen merge target. The seven paths are:

- `CHANGELOG.md`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixture.py`
- `scripts/_lib/opencode_capture.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`

The completion session may update lifecycle-only artifacts, the manifest's
completion bookkeeping/capability declarations, trackers, and the kickoff.
Do not change product code unless D.2, D.5, or post-board falsification
reproduces a real blocker. If a real blocker requires product work, record it
in D.3, fix it as Claude-family D.4 work, freeze a new target commit, and run a
fresh full D.2 board against that target before continuing. Do not silently
fold a fix into an already-reviewed target.

### Standing evidence facts

- B.1 Round 8 stands certified as the three-family Phase-C gate. Do not
  redispatch it and do not alter its intents, results, receipts, captures,
  sidecars, verdicts, or gate adjudication.
- D.2 Rounds 1–7 remain immutable historical evidence. Round 7 was
  mechanically invalid for certification and 0/3 countable. Preserve it.
- PR #219's advisory merge authority applies only to that completed merge. It
  is not authority to merge a completion PR or close #205.
- No provider-limited exception is currently authorized.

### D.2 direct-run requirement

Create a fresh D.2 Round-8 intent, result ledger, prompts, and three-seat
wave. Seed the new result ledger as a byte-identical copy of the finalized
Round-7 result ledger; the wrapper may add supersession metadata and append
new rows, but Round 7 itself is immutable. Prompts must contain no prior-round
review finding, verdict, or approval.

Every D.2 seat must actually execute bounded repository commands against the
frozen target and must emit `evidence_labels_used: [direct-run]`. A
claims-packet-only or `static-inspection` seat is honest but **non-countable**
for this completion. Result-side label inference cannot override the
artifact's truthful frontmatter and command report.

Each D.2 prompt must require, at minimum:

1. commit existence and ancestry binding for the frozen merge target;
2. a bounded name-status/product-path comparison from the pre-product base to
   that target;
3. bounded commit-scoped source inspection using explicit product paths and
   explicit line ranges or commit-scoped searches;
4. target-to-HEAD and target-to-worktree equality over the seven product
   paths before active checks;
5. direct execution of shell syntax, manifest schema, and the deterministic
   OpenCode fixture exactly once; and
6. read-only post-run target binding, `git diff --check`, and repository
   status.

Do not give a seat suite outcomes, coverage conclusions, or a product
correctness summary. It must derive those itself. Do not overconstrain normal
tool narration into a new evidence failure; the persisted verdict still must
begin with valid frontmatter and pass F35. If a required command cannot run or
the fixture does not reach a normal terminal exit, the seat must self-downgrade
and return a non-approving verdict. Preserve that wave and do not count it.

Run the three D.2 dispatches as one coordinated board wave after all prompts,
intent rows, result seed, host pins, and the fresh GLM XDG root are ready.
There is no same-wave retry or cross-round stitching. Use empty fallback
lists. A later round is allowed only after preserving/adjudicating the failed
wave or after an accepted D.4 fix. The three-halt circuit breaker applies to
each `(deliverable, phase, role, family)` tuple.

For the GLM seat, use exactly `--family glm --model glm-5.2 --expected-cli
opencode` semantics, `advisory_only: false`, trust tier
`attested-third-party`, profile `neuralwatt-opencode-glm-5-2-v1`, a same-capture
live-probe binding, and the global GLM mutex. Pre-scan its prompt for secrets.
For Gemini, use AGY and require frontmatter-first terminal output plus actual
shell execution. For Codex, verify the usable code-mode host before the wave;
operator route pins are provenance, not reviewer evidence.

After the wave, run `verify-family-dispatch.sh --require-complete`, verify all
three artifacts and receipts first-hand, verify the GLM S6a sidecar, and
adjudicate countability before writing D.3. Three wrapper-complete rows are
not enough: all three seats must be direct-run, eligible, and substantively
approving/concurrent under the strict rules.

### Final Round-11 maintainer amendment (2026-07-13)

This section supersedes the D.2 fixture and transition requirements above for
**exactly one final Round-11 wave** against frozen target
`3849a742477177e721eac0971a94c9e8f36f821f`. It does not alter or restamp any
Round-8, Round-9, or Round-10 evidence.

- The Codex seat must run every direct check required above, including the full
  deterministic OpenCode fixture exactly once to a normal terminal exit.
- The Gemini/AGY and attested-GLM seats may omit the deterministic fixture.
  Each must instead run every amended direct check below successfully and
  report the commands and terminal exit codes truthfully. Such a seat is
  `direct-run` and may count when its artifact, result, receipt, and (for GLM)
  S6a sidecar are mechanically valid.
- The amended Gemini/GLM checks are: prove the frozen target exists and is an
  ancestor of HEAD; run the bounded seven-path name-status comparison from
  pre-product base `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` to the frozen
  target; prove target-to-HEAD and target-to-worktree byte equality for all
  seven product paths; inspect the relevant frozen-target source with explicit
  paths and bounded line ranges or commit-scoped searches; run `bash -n` on
  the two shell product paths; run the i205 manifest schema check; and finish
  with read-only target binding, `git diff --check`, and repository status.
  Gemini must use the absolute dedicated-worktree path for every repository
  command because AGY does not inherit the launcher's working directory.
- Every prompt may name, and may ask the reviewer to attack, only these four
  newly authorized surfaces without supplying a prior finding, conclusion, or
  expected verdict: signal arrival between capture-stable and first
  persistence; protected/XDG environment-key collisions; runtime-root
  identity replacement during final cleanup; and helper-boundary environment
  overrides. Reviewers must derive all conclusions from the frozen target.
- A truthful `Request changes` artifact remains a countable review seat. The
  Round-11 transition to D.3 requires three mechanically complete, eligible,
  truthful, direct-run seats; D.3 then adjudicates every finding. An accepted
  blocker follows normal D.4, freezes a new product target, and requires the
  normal post-fix D.2 review before the remaining lifecycle may continue.
- Dispatch the three seats once as one fresh coordinated wave. There is no
  same-wave retry, no cross-round stitching, and no evidence-only Round 12.
  If Round 11 is mechanically incomplete or has fewer than three countable
  seats, record issue #205 as `maintainer_deferred` and open, perform no
  further evidence-only retry, and advance sequentially to `gem-retire`.

No provider-limited fallback, merge, issue closure, tag, or release is
authorized by this amendment.

### Round-11 terminal outcome (2026-07-13)

The one authorized wave ran and is terminal at **2 of 3 countable seats**.
Codex and GLM count. Gemini does not: its immutable AGY transcript records a
mandatory schema invocation exiting 1 before the same command was rerun with
sandbox bypass and exited 0, while the final artifact omitted the failed exit,
retained `[direct-run]`, and approved. Its appended receipt additionally uses
`artifact_source: agy_transcript_final`, which is absent from the receipt
schema's closed enum. See
`docs/reviews/i205-sboxfs-D.2-r11-incomplete-gate-adjudication.md`.

The amendment's hard stop therefore applies. #205 is `maintainer_deferred` and
open. No D.3, D.4, D.5, post-board falsification, D.6, provider-limited
fallback, or evidence-only Round 12 may run in this cycle. The active
sequential row advances to `gem-retire`.

### D.5, falsification, and D.6

Only after D.3 has no blocker (and any D.4 loop plus fresh D.2 re-review is
complete), route one fresh D.5 three-family board. Its Codex, Gemini/AGY, and
attested-GLM seats must directly run their declared focused verification
commands, report terminal exit codes, and remain non-author family seats. Run
D.5 after D.2; the two boards must not overlap.

After D.5 concurrence, generate the required request with:

```bash
scripts/llm-dev falsification request post-board --manifest manifests/i205-sboxfs.yaml --out review-board/i205-sboxfs/post-board-falsification-request.md
```

Route at least one fresh non-author advisory falsifier against the reviewed
tree, requiring a runnable reproduction for any finding. Then write the
implementation-orchestrator disposition with:

```bash
scripts/llm-dev falsification adjudication --manifest manifests/i205-sboxfs.yaml --stage post_board --out review-board/i205-sboxfs/post-board-falsification-adjudication.md
```

Reproduce each alleged blocker. If one is real, fix it in D.4 and rerun the
affected review/verification surface honestly; a core-invariant change
requires a fresh full D.2 board. Run strict D.6 only after
`verify-falsification-loop.sh` passes with no live reproduced blocker. The
D.6 gate table must contain the exact advisory-falsification row and the
strict-P3 lifecycle-receipt row required by the current templates.

## 3. Exact artifact list through Phase E

Preserve all historical i205 artifacts. Add or update only these lifecycle
surfaces (round suffixes advance only after a preserved failed wave):

- Phase 0: `manifests/i205-sboxfs.yaml`, `docs/trackers/i205-sboxfs.md`,
  `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, and this kickoff.
- Standing B.1 evidence: the existing Round-8 intent/result/prompts,
  three family verdicts, receipt rows, raw captures, GLM sidecar, and
  `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md` — read-only.
- D.2 Round 8: `review-board/i205-sboxfs/D.2.r8-dispatch-intent.yaml`,
  `review-board/i205-sboxfs/D.2.r8-dispatch-result.yaml`, the three
  `review-board/i205-sboxfs/prompts/D.2-*.r8.prompt.md` files, the three
  `review-board/i205-sboxfs/D.2-*.r8.md` family artifacts, wrapper-owned raw
  captures, the GLM route-attestation sidecar, appended rows in
  `review-board/i205-sboxfs/lifecycle-receipts.yaml`, byte-identical
  `docs/reviews/i205-sboxfs-D.2-*.r8.md` copies, and a Round-8 gate
  adjudication.
- D.3: `docs/reviews/i205-sboxfs-D.3-canonical-verdict.md`.
- D.4, only if D.3 or falsification preserves a blocker:
  `docs/reviews/i205-sboxfs-D.4-fix-summary.md`, the fix commit, targeted
  regression evidence, and a fresh full D.2 round when required.
- D.5: `review-board/i205-sboxfs/D.5-dispatch-intent.yaml`,
  `review-board/i205-sboxfs/D.5-dispatch-result.yaml`, three D.5 prompt
  files, three `review-board/i205-sboxfs/D.5-*-verifier.md` artifacts,
  wrapper captures, the GLM sidecar, appended receipt rows, and byte-identical
  `docs/reviews/i205-sboxfs-D.5-*-verifier.md` copies.
- Post-board falsification:
  `review-board/i205-sboxfs/post-board-falsification-request.md`, the
  falsifier's review artifact and wrapper provenance, and
  `review-board/i205-sboxfs/post-board-falsification-adjudication.md`.
- D.6: `docs/reviews/i205-sboxfs-D.6-final-approval.md`.
- Phase E: `docs/retros/i205-sboxfs-retro.md`, final i205 tracker and global
  register updates, and Ontos log
  `docs/logs/2026-07-12_i205-sboxfs-completion.md` with Goal, Key Decisions,
  Alternatives Considered, Impacts, and Testing completed.
- Publication: intentional commits, a pushed
  `codex/i205-sboxfs-completion` branch, and one draft PR for maintainer
  adjudication. Do not merge or close the issue.

Commit wrapper-produced evidence promptly after each completed wave so it
cannot be lost as untracked state. Never hand-author a result row, receipt,
capture, or S6a sidecar.

## 4. Strict-provider path

The authorized/default path is the strict board: Codex + Gemini via AGY +
attested GLM, with Claude excluded from every counted B.1/D.2/D.5 seat. Use
`scripts/dispatch-family-review.sh` for every counted dispatch and append a
receipt with the exact `--phase`, `--template-id`, `--template-version`, and
round. Verify each completed wave with
`scripts/verify-family-dispatch.sh --require-complete`.

After D.2, D.5, post-board falsification, and D.6 are genuinely complete, run
`scripts/verify-lifecycle.sh --mode strict-p3`. The only successful strict
terminal status is:

```text
strict_p3_review_complete
```

## 5. Provider-limited fallback path

No `provider-limited-review-exception` is authorized now. If a counted leg
later fails, preserve the evidence and request fresh maintainer authorization
before selecting fallback. CLI unavailability by itself is not permission to
fabricate, relabel, stitch, or silently stop; it is a routing decision point.

Only if the maintainer supplies a fresh explicit provider-limited
authorization may the session add the canonical fallback declaration and
banners, continue B.1/B.3/D.2/D.3/D.5 honestly under the fallback rules, and
still complete D.4, D.6, and Phase E. Fewer than three eligible non-author
families is fallback by definition and never strict-P3. The exact authorized
fallback terminal string is:

```text
provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```

Without fresh authorization, report the preserved failed leg and
`provider_limited_authorization_required` to the Meta Orchestrator; do not
claim either completion string.

## 6. Stop-only path

Stop-only conditions are limited to a missing work prerequisite or controlling input, malformed
manifest that cannot be repaired inside the declared lifecycle scope,
inability to prove the frozen merge target, ownership conflict in the branch
or worktree, or a required action that would escape the manifest and needs new
authority. A provider/CLI failure is not itself a stop-only condition: first
preserve and classify it, then follow the strict reroute/circuit-breaker rules
or the separately authorized provider-limited path. If no fallback authority
exists, return the authorization gate to the Meta Orchestrator with exact
evidence; do not invent a terminal status.

## 7. Validation commands

Run the focused checks, `git diff --check`, the full suite, post-board
falsification verification, lifecycle verification, and D.6 gate from the
dedicated worktree. The final strict attestation commands are:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-12_i205-sboxfs-completion-kickoff.md
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml
bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh
python3 -m py_compile scripts/_lib/opencode_capture.py examples/model-routing-opencode-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py
python3 examples/model-routing-opencode-fixture.py
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/D.2.r8-dispatch-intent.yaml --result review-board/i205-sboxfs/D.2.r8-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/D.5-dispatch-intent.yaml --result review-board/i205-sboxfs/D.5-dispatch-result.yaml
bash scripts/verify-falsification-loop.sh --manifest manifests/i205-sboxfs.yaml --stage post_board
git diff --check
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
bash scripts/verify-lifecycle.sh manifests/i205-sboxfs.yaml --mode strict-p3
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i205-sboxfs.yaml docs/reviews/i205-sboxfs-D.6-final-approval.md
```

If a later D.2 or D.5 round becomes the final honest board, substitute that
committed final-round intent/result pair in the two corresponding
`verify-family-dispatch.sh` commands and record the exact pair in D.6 and the
retro. Do not run D.6 against a failed older pair.

## 8. Commit / tag / push / merge / issue-closure policy

| Action | Policy |
|---|---|
| `git commit` | Perform in session; commit the kickoff/scope lock and each completed evidence wave promptly. |
| `git tag` | Maintainer-deferred; forbidden in this slice. |
| `git push` | Perform after validation; push only `codex/i205-sboxfs-completion`. No force-push without new authority. |
| Draft PR | Open one draft PR after publication and return its number/URL for adjudication. |
| Mark PR ready / merge | Maintainer-deferred. The old PR #219 grant does not transfer. Merge requires the exact new action grant `yes, mark PR #N ready and merge via merge commit`. |
| GitHub release | Maintainer-deferred; forbidden. |
| Issue #205 closure | Maintainer-deferred and separate from merge. Do not close it without a separate explicit closure grant. |

## 9. Final response status language

On strict success, the final response must contain the literal standalone
status `strict_p3_review_complete`, followed by the final branch commit, draft
PR number/URL, D.2 and D.5 intent/result pairs, strict D.6 result, full-suite
result, and the explicit statement that #205 remains open pending separate
maintainer authorization.

On an authorized fallback completion, emit exactly
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
If fresh fallback authority is required but absent, emit
`provider_limited_authorization_required` and identify the failed tuple and
preserved evidence. Never paraphrase a machine status and never claim strict
completion from a non-countable or static-inspection D.2 seat.

## 10. Lifecycle ownership and role split

The fresh Claude implementation orchestrator owns this slice lifecycle end to
end: scope-lock maintenance, deterministic preflight, prompt and intent
authoring, external dispatch, receipt/artifact collection, first-hand
adjudication, D.3, any required D.4 fix loop, D.5, post-board falsification,
D.6, Phase E, commits, push, and draft PR. The Meta Orchestrator remains the
control plane and does not run the board unless this slice explicitly
delegates an execution role; no such delegation is made here.

Keep the roles explicit:

- lifecycle dispatcher/operator: this fresh Claude implementation
  orchestrator;
- implementation-author / fix-author: Claude family, only if a reproduced blocker
  requires an authorized product fix;
- counted external-review / verifier / final-approval seats: Codex, Gemini through AGY, and
  attested GLM through OpenCode/NeuralWatt;
- meta-consolidator/final-approval artifact author: the lifecycle operator,
  non-counting and unable to replace any external receipt.

The implementation orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat. No
review family may substitute for another, no orchestrator-authored artifact
may fill a missing receipt tuple, and no same-family prose may be relabeled as
foreign-family evidence.
