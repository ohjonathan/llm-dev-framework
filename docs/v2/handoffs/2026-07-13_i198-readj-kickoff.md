# Issue #198 Strict-P3 Re-Adjudication — Kickoff

You are one **fresh Codex-family lifecycle-operator session**. Own the
`i198-readj` evidence-only slice end to end, from Phase 0 through Phase E, in
the dedicated worktree named below. Activate Ontos first. Do not resume or
modify the terminal i205, gem-retire, or i127 worktrees, and do not start
`grandfather`, `i150-token`, or any later backlog slice.

This is a re-adjudication of a historically Codex-authored implementation.
Codex is therefore the excluded author family and holds **no counted seat**.
The counted non-author families are exactly fresh Claude, Gemini through AGY,
and attested GLM through OpenCode/NeuralWatt. The Codex-family lifecycle
operator creates only the new structural lifecycle artifacts, dispatches and
adjudicates the board, and executes D.6; it does not re-author the shipped
product surface and does not count.

This linked worktree does not initially contain the root checkout's untracked
Ontos configuration/context files. Before reading project context, stay in the
dedicated worktree and run:

```bash
test -f .ontos.toml || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/.ontos.toml .ontos.toml
test -f AGENTS.md || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/AGENTS.md AGENTS.md
ontos activate || python3 -m ontos activate
ontos map --sync-agents || python3 -m ontos map --sync-agents
```

If activation reports `usable_with_warnings`, continue and directly read the
task-critical documents. Treat copied/generated `.ontos.toml`, `AGENTS.md`,
and `Ontos_Context_Map.md` as local session infrastructure; do not stage them.

The controlling authority is the **Strict sequential cycle ruling
(maintainer, 2026-07-12)** plus the maintainer's 2026-07-13 disposition in
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`. The tracker records i205,
gem-retire, and i127 as terminal `maintainer_deferred`, proves the required
real Gemini/AGY precondition through i127, and advances the sole active row to
`i198-readj`. One review board may run its three seats as one coordinated wave,
but only this slice and one board may be active.

After activation, read these inputs in order:

1. `AGENTS.md`, `Ontos_Context_Map.md`, and this kickoff.
2. `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, especially the strict
   sequential ruling, Move-2 execution ledger, and #198 row.
3. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
4. PR #200's historical lineage: first parent
   `a2832fb347626ca7124e728908f7cf9bafb283ab`, merge commit
   `ec6674b906e56a68b55d476ca1632a01a2fa92f2`, and branch head
   `c3e9fe081e0963ccd068bdb1353f5250ed7bf096`. The merge and branch-head
   trees are identical (`28340cbb6801043b94d428e1ed0a4d6edd00bd4b`).
5. The immutable historical issue-198 spec, manifest, tracker, D.6, retro,
   receipts, reviews, raw captures, prompts, route-attestation sidecars, and
   four 2026-07-09 issue/PR logs listed below.
6. The current governed product surface and current verifier machinery listed
   in the Phase-0 charter below.
7. `docs/review-board-archival-policy.md` and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

The historical issue-198 board is lineage and the judgment being superseded;
it is **not current evidence**. Every counted prompt, intent, result, verdict,
receipt, and falsification artifact for `i198-readj` must be fresh,
target-bound, and stored under the new namespace.

The Meta Orchestrator lints this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-readj-kickoff.md
```

## Worktree Isolation

Shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework`
— meta/control-plane only. Do not implement, dispatch a board, rebase, push, or
run lifecycle verification there. Preserve its unrelated untracked files.

Dedicated slice worktree: `/Users/jonathanoh/Developer/workspaces/wt-i198-readj`
on branch `codex/i198-readj`. The branch must start at the control commit that
introduces this kickoff; the route message supplies its exact SHA. The exact
changed-path base, before this kickoff, is
`ac07e5d2eb61f284fbfebb032881e9d94ae252e9`.

If the worktree is missing and the branch does not yet exist, run from the
shared/root checkout only:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-i198-readj -b codex/i198-readj HEAD
```

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those operations
are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push/force-push, or lifecycle verification, run in the dedicated worktree:

```bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i198-readj"
git merge-base --is-ancestor origin/main HEAD
```

Confirm the expected branch and HEAD before proceeding. Before push, fetch and
recheck ancestry. If `origin/main` advances after a target is frozen, do not
rebase or merge blindly: first determine whether any governed product blob
changed. Any governed-surface drift invalidates target-bound concurrence and
requires a fresh target plus affected full-board rerun. Do not force-push
without new explicit authority. Lock files are secondary coordination aids;
the dedicated worktree is the concurrency boundary.

## 1. Deliverable id

deliverable_id: `i198-readj`

Create `manifests/i198-readj.yaml` with
`manifest_version: "2.1.0"`. Record the historical deliverable author family
and the structural lifecycle-operator family as Codex, excluded from counted
review. The counted non-author families for B.1, D.2, and D.5 are exactly
Claude through Claude CLI, Gemini through AGY, and attested GLM through
OpenCode/NeuralWatt.

## 2. User goal

Replace PR #200's historical provider/tool-limited judgment with a fresh,
truthful three-family strict-P3 re-adjudication of issue #198's shipped AGY
health-classification surface. Preserve the historical gated record byte for
byte. On `strict_p3_review_complete`, propose closing #198; do not close it.
If strict P3 is not reached, record the specific re-adjudication disposition
and keep #198 open. This slice is evidence-only: no product, schema, verifier,
wrapper, fixture, or historical evidence edit is authorized.

## Phase 0 fresh-scope charter

### Dual target binding

The re-adjudication has two mandatory, non-interchangeable views:

1. **Historical PR #200 lineage.** Review the exact change from
   `a2832fb347626ca7124e728908f7cf9bafb283ab` to
   `ec6674b906e56a68b55d476ca1632a01a2fa92f2`. Use:

   ```bash
   git diff --name-only a2832fb347626ca7124e728908f7cf9bafb283ab..ec6674b906e56a68b55d476ca1632a01a2fa92f2
   git diff a2832fb347626ca7124e728908f7cf9bafb283ab..ec6674b906e56a68b55d476ca1632a01a2fa92f2 -- <governed-paths>
   ```

2. **Current shipped behavior.** The route message supplies the exact control
   commit from which the worktree starts. Phase A records that SHA and a blob
   hash for every governed path; Phase C proves those blobs remain unchanged
   and freezes the D.2/D.5 target. Review the current blobs because #198 can be
   closed only against behavior that is actually shipped now. Also inspect the
   maintenance delta from `ec6674b9` to the routed target for its effect on the
   issue-198 invariants. Do not claim certification of unrelated later changes
   in these shared files.

A review of only PR #200's old claims packet is non-countable. A review of only
current HEAD without inspecting PR #200's historical diff and maintenance
delta is also non-countable.

### Historical gated record — immutable

Do not edit, restamp, append to, rename, or overwrite any of:

- `manifests/issue-198-agy-health-classification.yaml`
- `docs/specs/issue-198-agy-health-classification-spec.md`
- `docs/trackers/issue-198-agy-health-classification.md`
- `docs/reviews/issue-198-agy-health-classification-*`
- `docs/retros/issue-198-agy-health-classification-retro.md`
- `docs/logs/2026-07-09_issue-198-agy-health-classification.md`
- `docs/logs/2026-07-09_merge-pr-200-issue-198-provider-limited-closeout.md`
- `docs/logs/2026-07-09_run-issue-198-external-review-retry.md`
- `docs/logs/2026-07-09_run-issue-198-terra-falsification-review.md`
- `review-board/issue-198-agy-health-classification/**`
- `review-board/.prompts/issue-198-agy-health-classification-*`
- `review-board/.raw/issue-198-agy-health-classification-*`
- every matching historical route-attestation sidecar.

The historical record truthfully says B.1/D.2/D.5 lacked complete Claude and
Gemini/AGY evidence, GLM completed, post-board falsification closed one scope
finding, and D.6 stayed `status: gated` with
`strict_p3_certified: false`. It was a maintainer-approved provider/tool-limited
merge, not `provider_limited_fallback_complete`. The new evidence supersedes
that judgment only if the new strict lifecycle certifies; it never rewrites the
old bytes.

### Governed current product surface — read-only

The issue-198 product-facing surface is exactly:

- `scripts/_lib/agy-health.sh`
- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `examples/v1_10_0-agy-substrate-fixture.py`
- `examples/f36-wrapper-integration-fixture.py`
- `examples/gemini-wrapper-maintenance-fixture.py`
- `examples/post-cutoff-legacy-gemini-warning-fixture.py`
- `examples/redispatch-evidence-repair-fixture.py`
- `examples/v1_7_1-gemini-workspace-fixture.py`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md`
- `docs/adopter-v1-10-0-upgrade-guide.md`
- `README.md`
- `CHANGELOG.md`

Reviewers must assess the issue-198 invariants on the current blobs:

1. exact long-flag detection; `--print-timeout` cannot satisfy `--print`;
2. `agy auth status` is invoked only when advertised, and absent support is
   `UNOBSERVABLE_NO_STATUS_COMMAND`, never fabricated broken auth;
3. wrapper-owned `--log-file` capture is used when advertised;
4. startup-class precedence is listener denial, sandbox filesystem denial,
   then auth unavailable; unmatched output produces no auth remediation;
5. only auth-shaped output recommends `agy auth login`;
6. log-only recovered auth requires the ordered recovery markers after the
   final failure, while stdout/stderr auth failures remain fatal;
7. prompt delivery uses the supported canonical `@file` form with detached
   stdin and fail-closed version gating;
8. direct Gemini CLI and AGY-to-Gemini fallback remain retired.

No reviewer may treat a later unrelated OpenCode or receipt change in a shared
file as certified by this board. Findings must map to one of these invariants
or to the accuracy of the issue-198 docs/fixtures.

### Read-only verifier surface

- `manifest/deliverable-manifest.schema.yaml`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `scripts/verify-d6-gate.sh`
- `scripts/verify-falsification-loop.sh`
- `scripts/verify-changed-path-scope.sh`
- `scripts/verify-p3.sh`
- `scripts/verify-all.sh`
- `scripts/llm-dev`

Do not change strict-P3 core, route-trust, provider-equivalence, evidence-cap,
receipt-history, route-redaction, schema, or verifier semantics in this slice.

### New write surface

The manifest's exact allowed paths/patterns are limited to:

- `docs/v2/handoffs/2026-07-13_i198-readj-kickoff.md` (frozen Meta input)
- `manifests/i198-readj.yaml`
- `docs/specs/i198-readj-spec.md`
- `docs/trackers/i198-readj.md`
- `docs/reviews/i198-readj-*.md`
- `docs/retros/i198-readj-retro.md`
- `docs/logs/2026-07-13_i198-readj.md`
- `review-board/i198-readj/**`
- `review-board/.prompts/i198-readj-*`
- `review-board/.raw/i198-readj-*`
- `review-board/.route-attestation/i198-readj-*`

All governed product paths, historical issue-198 paths, global trackers,
`ROADMAP.md`, `CHANGELOG.md`, shared verifiers, schemas, and release metadata
are outside the slice write surface. `CHANGELOG.md` is a read-only governed
PR #200 doc here despite being a normal release file.

The manifest must declare nonempty `scope.allowed_path_patterns`,
`scope.cleanliness`, a new receipt inventory, the exact model assignments,
the current product-blob freeze, and advisory post-board falsification.

### Evidence rules and provider readiness

Run read-only readiness preflights before each coordinated wave. Readiness may
check Claude authentication/CLI availability, AGY availability/help, the GLM
mutex, and a fresh-XDG GLM route probe. A healthy preflight is not lifecycle
evidence. An unhealthy preflight is not itself a counted route failure: still
run the real wrapper attempt for truthful mechanical adjudication unless a
stop-only prerequisite is missing.

- Claude routes through Claude CLI and may use direct-run evidence.
- Gemini routes only through AGY with `family: gemini` and
  `expected_cli: agy`. Its declared cap is `static-inspection`; it must not
  claim shell or test execution. This cap is countable for this re-adjudication,
  as in the prior strict-P3 re-ratification precedent.
- GLM uses literal `--model glm-5.2`, `--expected-cli opencode`,
  `evidence_trust_tier: attested-third-party`, profile
  `neuralwatt-opencode-glm-5-2-v1`, and `advisory_only: false`, with fresh
  wrapper-owned XDG data/state, serialized mutex ownership, same-capture S6a
  live-probe sidecar, and pre-transmission route-redaction scans.
- Codex is excluded and must not appear in a counted B.1/D.2/D.5 receipt.

Use one intent and one result file per seat. Do not reuse the historical
aggregate bundles: a failed sibling in a shared result can invalidate an
otherwise valid seat. Every counted dispatch passes `--append-receipt`,
`--phase`, `--template-id`, and `--template-version`, uses the exact intent
role as `--lens`, and is validated immediately with
`scripts/verify-family-dispatch.sh --require-complete`.

Every counted verdict artifact begins with valid F35 frontmatter at byte zero,
contains an ATX heading and literal `## Verdict`, and truthfully distinguishes
direct-run from static inspection. YAML intents/results, prompts, raw captures,
and attestation sidecars retain their own governed formats. A wrapper
`status: completed` never overrides a contradictory transcript. Commit each
completed wave promptly.

## Lifecycle execution

### Phase 0

Create and commit `manifests/i198-readj.yaml` and
`docs/trackers/i198-readj.md`. Record the route SHA, changed-path base,
historical lineage, new namespace, current product surface, author exclusion,
capabilities, exact phase roles, immutable-history gate, and product-blob
freeze gate. The kickoff must remain byte-identical to the routed control
commit.

### Phase A and B.1

Create `docs/specs/i198-readj-spec.md` as a re-adjudication charter, not a new
product design. It must record:

- the historical PR #200 diff and exact merge/tree identity;
- the routed current target SHA and blob hashes for every governed path;
- the eight issue-198 invariants above;
- the maintenance delta from PR #200 to the current target, scoped only to its
  effect on those invariants;
- the historical gated record and the rule that it remains immutable;
- the evidence-only/no-product-edit boundary and exact test contract.

`docs/reviews/` is locally excluded in some linked-worktree configurations.
If a newly authored `i198-readj` review is ignored, stage only that named new
review with `git add -f`; never force-add an existing historical review.

Commit it and record that commit as the B.1 target. Run one coordinated B.1
wave against that exact target:

- Claude peer;
- Gemini/AGY alignment;
- attested GLM adversarial.

B.1 must inspect the full charter, historical diff, current governed blobs,
and maintenance delta. It may not review a claims packet. The lifecycle
operator writes `docs/reviews/i198-readj-B.3-canonical-verdict.md`, names every
seat's countable capture and receipt, and reproduces every claimed blocker
first-hand.

If B.1 finds only an ambiguity in the new charter, the lifecycle operator may
revise only that new charter, freeze a new target, and rerun all three B.1
seats. If a reproduced blocker is in the shipped product surface, do not edit
the product: emit the exact re-adjudication-blocked disposition below and stop.
The ordinary three-attempt circuit breaker applies per
`(deliverable, phase, role, family)` tuple.

### Phase C — frozen baseline, no implementation

Phase C is an explicit no-op on product code. Run the focused deterministic
checks and create `docs/reviews/i198-readj-C-baseline.md` containing exact
commands/statuses, the governed-path blob table, proof that product and
historical evidence match their Phase-0 hashes, and the frozen D.2/D.5 target
SHA. Commit the baseline report. If any deterministic check fails, record the
specific disposition and stop; do not repair product code in this slice.

### D.2, D.3, and conditional D.4

Run one coordinated D.2 wave against the frozen Phase-C target:

- Claude peer;
- Gemini/AGY alignment;
- attested GLM adversarial.

Claude and GLM receive bounded target-bound commands over the current product
surface and historical PR diff. Gemini performs truthful static inspection.
The lifecycle operator writes
`docs/reviews/i198-readj-D.3-canonical-verdict.md`, names every countable
capture/receipt, and reproduces findings.

No product D.4 is authorized. A reproduced product blocker produces the exact
`re_adjudication_blocked` disposition. D.4 may correct only new lifecycle
artifact mechanics (for example a malformed new prompt/result), documented in
`docs/reviews/i198-readj-D.4-fix-summary.md`, with a fresh affected full-board
rerun. It may never edit or restamp the governed or historical surface.

### D.5, post-board falsification, and D.6

Run three D.5 verifier seats against the unchanged frozen target: Claude,
Gemini/AGY, and attested GLM. Claude and GLM run the focused checks; Gemini
statically verifies the committed command evidence and invariants without
claiming execution.

After D.5 concurrence and before D.6, create:

```bash
scripts/llm-dev falsification request post-board --manifest manifests/i198-readj.yaml --out review-board/i198-readj/post-board-falsification-request.md
```

Run one fresh non-author Claude falsifier directly against the request as an
advisory capture outside `dispatch-family-review.sh` and outside lifecycle
receipts. Create the exact prompt/raw/review artifacts listed below. Every
post-board artifact declares or preserves `lifecycle_effect: none`,
`evidence_effect: none`, and `strict_p3_evidence: false`. Reproduce every
claimed blocker first-hand. Only after the falsifier capture has been
adjudicated and every claimed blocker has been reproduced, generate and
finalize the adjudication:

```bash
scripts/llm-dev falsification adjudication --manifest manifests/i198-readj.yaml --stage post_board --out review-board/i198-readj/post-board-falsification-adjudication.md
```

A reproduced product blocker stops D.6 and yields the specific blocked
disposition.

D.6 is mechanical final approval by the Codex-family lifecycle operator. It
cannot create missing external evidence. Run both the emitted strict-P3 block
and the separately required strict D.6 command. Success requires
`verify-lifecycle.sh --mode strict-p3` to emit exactly
`strict_p3_review_complete`.

### Phase E

Create the retro, reconcile the per-deliverable tracker, and archive with
`ontos log -e "i198-readj"`, filling Goal, Key Decisions, Alternatives
Considered, Impacts, and Testing. Return a proposed global tracker/ROADMAP/
CHANGELOG delta to the Meta Orchestrator; do not edit those global files in the
slice. Commit, validate, check ancestry, push the branch, and open a draft PR.
Do not merge or close #198.

## 3. Exact artifact list through Phase E

Create and commit these exact static paths; wrapper-generated prompt copies,
raw captures, and attestation sidecars may additionally carry immutable
capture-id suffixes:

- Phase 0: `manifests/i198-readj.yaml`, `docs/trackers/i198-readj.md`.
- Phase A: `docs/specs/i198-readj-spec.md`.
- B.1 Claude: `review-board/.prompts/i198-readj-B.1-claude-peer.prompt.md`,
  `review-board/i198-readj/B.1-claude-dispatch-intent.yaml`,
  `review-board/i198-readj/B.1-claude-dispatch-result.yaml`,
  `review-board/i198-readj/B.1-claude-peer.md`.
- B.1 Gemini: `review-board/.prompts/i198-readj-B.1-gemini-alignment.prompt.md`,
  `review-board/i198-readj/B.1-gemini-dispatch-intent.yaml`,
  `review-board/i198-readj/B.1-gemini-dispatch-result.yaml`,
  `review-board/i198-readj/B.1-gemini-alignment.md`.
- B.1 GLM: `review-board/.prompts/i198-readj-B.1-glm-adversarial.prompt.md`,
  `review-board/i198-readj/B.1-glm-dispatch-intent.yaml`,
  `review-board/i198-readj/B.1-glm-dispatch-result.yaml`,
  `review-board/i198-readj/B.1-glm-adversarial.md`.
- B.3: `docs/reviews/i198-readj-B.3-canonical-verdict.md`.
- Phase C: `docs/reviews/i198-readj-C-baseline.md`.
- D.2 Claude: `review-board/.prompts/i198-readj-D.2-claude-peer.prompt.md`,
  `review-board/i198-readj/D.2-claude-dispatch-intent.yaml`,
  `review-board/i198-readj/D.2-claude-dispatch-result.yaml`,
  `review-board/i198-readj/D.2-claude-peer.md`.
- D.2 Gemini: `review-board/.prompts/i198-readj-D.2-gemini-alignment.prompt.md`,
  `review-board/i198-readj/D.2-gemini-dispatch-intent.yaml`,
  `review-board/i198-readj/D.2-gemini-dispatch-result.yaml`,
  `review-board/i198-readj/D.2-gemini-alignment.md`.
- D.2 GLM: `review-board/.prompts/i198-readj-D.2-glm-adversarial.prompt.md`,
  `review-board/i198-readj/D.2-glm-dispatch-intent.yaml`,
  `review-board/i198-readj/D.2-glm-dispatch-result.yaml`,
  `review-board/i198-readj/D.2-glm-adversarial.md`.
- D.3: `docs/reviews/i198-readj-D.3-canonical-verdict.md`.
- Conditional D.4 mechanics only:
  `docs/reviews/i198-readj-D.4-fix-summary.md` and fresh round-suffixed new
  evidence paths recorded in the per-deliverable tracker before dispatch.
- D.5 Claude: `review-board/.prompts/i198-readj-D.5-claude-verifier.prompt.md`,
  `review-board/i198-readj/D.5-claude-dispatch-intent.yaml`,
  `review-board/i198-readj/D.5-claude-dispatch-result.yaml`,
  `review-board/i198-readj/D.5-claude-verifier.md`.
- D.5 Gemini: `review-board/.prompts/i198-readj-D.5-gemini-verifier.prompt.md`,
  `review-board/i198-readj/D.5-gemini-dispatch-intent.yaml`,
  `review-board/i198-readj/D.5-gemini-dispatch-result.yaml`,
  `review-board/i198-readj/D.5-gemini-verifier.md`.
- D.5 GLM: `review-board/.prompts/i198-readj-D.5-glm-verifier.prompt.md`,
  `review-board/i198-readj/D.5-glm-dispatch-intent.yaml`,
  `review-board/i198-readj/D.5-glm-dispatch-result.yaml`,
  `review-board/i198-readj/D.5-glm-verifier.md`.
- Shared receipt inventory: `review-board/i198-readj/lifecycle-receipts.yaml`.
- Post-board falsification:
  `review-board/i198-readj/post-board-falsification-request.md`,
  `review-board/.prompts/i198-readj-post-board-claude-falsifier.prompt.md`,
  `review-board/.raw/i198-readj-post-board-claude-falsifier.raw.txt`,
  `review-board/i198-readj/post-board-claude-falsifier.md`, and
  `review-board/i198-readj/post-board-falsification-adjudication.md`. None is a
  lifecycle receipt.
- D.6: `docs/reviews/i198-readj-D.6-final-approval.md`.
- Phase E: `docs/retros/i198-readj-retro.md` and
  `docs/logs/2026-07-13_i198-readj.md`.

## 4. Strict-provider path

The strict-provider path is the only authorized completion path. Dispatch all
three non-author families in B.1, D.2, and D.5; append nine fresh hash-bound
receipts; complete post-board falsification; pass strict D.6; and require the
literal lifecycle status `strict_p3_review_complete`. A real Gemini/AGY seat
must be mechanically countable in every required phase. Claude and GLM must
truthfully bind direct-run checks; Gemini must stay within static inspection.

Execute the exact block emitted by:

```bash
scripts/llm-dev strict-p3-commands manifests/i198-readj.yaml
```

The emitted block does not replace the separately required strict D.6 command
in Section 7. Both must pass.

## 5. Provider-limited fallback path

No provider-limited fallback is authorized. If a counted route is unavailable
or uncountable after truthful wrapper adjudication, preserve and commit the
failed capture/result, do not substitute Codex, Qwen, direct Gemini, another
family, or two-of-three cardinality, and return the exact
`provider_limited_authorization_required` status below.

Only a new explicit maintainer authorization may activate fallback. If later
authorized and mechanically completed, the only permissible lifecycle status
would be `provider_limited_fallback_complete`; strict P3 would remain
uncertified and #198 would remain open. CLI unavailability alone is not a
stop-only reason; it routes here.

## 6. Stop-only path

Stop only for a missing/malformed work prerequisite; worktree ownership or
ancestry drift; scope escape; attempted governed-product or historical-record
write; a defect in strict-P3 core, route trust, provider equivalence,
receipt-history, schema, verifier, or redaction semantics outside this
charter; contradictory maintainer instructions; or the three-attempt circuit
breaker. A reproduced issue-198 product blocker uses the specific
`re_adjudication_blocked` disposition below, not a silent fix. A counted
provider failure uses Section 5, not stop-only. Use Template-00 halt vocabulary
for a true stop-only halt and make no strict-P3 claim.

## 7. Validation commands

Run these exact commands at the relevant gates and again after the final
evidence commit:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-readj-kickoff.md
bash -n scripts/cli-probe.sh scripts/dispatch-family-review.sh scripts/_lib/agy-health.sh
python3 -m py_compile examples/v1_10_0-agy-substrate-fixture.py examples/f36-wrapper-integration-fixture.py examples/gemini-wrapper-maintenance-fixture.py examples/post-cutoff-legacy-gemini-warning-fixture.py examples/redispatch-evidence-repair-fixture.py examples/v1_7_1-gemini-workspace-fixture.py
python3 examples/v1_10_0-agy-substrate-fixture.py
python3 examples/f36-wrapper-integration-fixture.py
python3 examples/gemini-wrapper-maintenance-fixture.py
python3 examples/post-cutoff-legacy-gemini-warning-fixture.py
python3 examples/redispatch-evidence-repair-fixture.py
python3 examples/v1_7_1-gemini-workspace-fixture.py
bash scripts/verify-schema.sh --manifest manifests/i198-readj.yaml
bash scripts/verify-changed-path-scope.sh --manifest manifests/i198-readj.yaml --base ac07e5d2eb61f284fbfebb032881e9d94ae252e9
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/B.1-claude-dispatch-intent.yaml --result review-board/i198-readj/B.1-claude-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/B.1-gemini-dispatch-intent.yaml --result review-board/i198-readj/B.1-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/B.1-glm-dispatch-intent.yaml --result review-board/i198-readj/B.1-glm-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.2-claude-dispatch-intent.yaml --result review-board/i198-readj/D.2-claude-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.2-gemini-dispatch-intent.yaml --result review-board/i198-readj/D.2-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.2-glm-dispatch-intent.yaml --result review-board/i198-readj/D.2-glm-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.5-claude-dispatch-intent.yaml --result review-board/i198-readj/D.5-claude-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.5-gemini-dispatch-intent.yaml --result review-board/i198-readj/D.5-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i198-readj.yaml --intent review-board/i198-readj/D.5-glm-dispatch-intent.yaml --result review-board/i198-readj/D.5-glm-dispatch-result.yaml
scripts/llm-dev review-seats --check manifests/i198-readj.yaml
bash scripts/verify-p3.sh --manifest manifests/i198-readj.yaml
bash scripts/verify-falsification-loop.sh --manifest manifests/i198-readj.yaml --stage post_board
scripts/llm-dev gate-preflight manifests/i198-readj.yaml --all
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i198-readj.yaml docs/reviews/i198-readj-D.6-final-approval.md
bash scripts/verify-lifecycle.sh manifests/i198-readj.yaml --mode strict-p3
scripts/llm-dev strict-p3-commands manifests/i198-readj.yaml
bash scripts/clean-tree-scoped.sh --manifest manifests/i198-readj.yaml
git diff --quiet ac07e5d2eb61f284fbfebb032881e9d94ae252e9 -- scripts/_lib/agy-health.sh scripts/cli-probe.sh scripts/dispatch-family-review.sh examples/v1_10_0-agy-substrate-fixture.py examples/f36-wrapper-integration-fixture.py examples/gemini-wrapper-maintenance-fixture.py examples/post-cutoff-legacy-gemini-warning-fixture.py examples/redispatch-evidence-repair-fixture.py examples/v1_7_1-gemini-workspace-fixture.py docs/specs/v1.10.0-agy-google-dispatch-spec.md docs/specs/v1.10.0-agy-fallback-contract-spec.md docs/adopter-v1-10-0-upgrade-guide.md README.md CHANGELOG.md
git diff --quiet ac07e5d2eb61f284fbfebb032881e9d94ae252e9 -- manifests/issue-198-agy-health-classification.yaml docs/specs/issue-198-agy-health-classification-spec.md docs/trackers/issue-198-agy-health-classification.md docs/retros/issue-198-agy-health-classification-retro.md review-board/issue-198-agy-health-classification ':(glob)docs/reviews/issue-198-agy-health-classification-*' ':(glob)docs/logs/2026-07-09_*issue-198*' ':(glob)docs/logs/2026-07-09_*pr-200*' ':(glob)review-board/.prompts/issue-198-agy-health-classification-*' ':(glob)review-board/.raw/issue-198-agy-health-classification-*' ':(glob)review-board/.route-attestation/issue-198-agy-health-classification-*'
git diff --check ac07e5d2eb61f284fbfebb032881e9d94ae252e9...HEAD
git diff --check
bash scripts/verify-all.sh
```

Execute the emitted `strict-p3-commands` block as well; merely printing it is
not validation. Family checks become applicable only when their phase exists,
but no phase is complete until all three applicable bundles pass. Record any
syntax-only correction required by current CLI help without weakening a check.

## 8. Commit / tag / push / merge / issue-closure policy

| Action | Session authority | Rule |
|---|---|---|
| git commit | authorized | Commit Phase 0, Phase A, Phase C, each completed evidence wave, D.6, and Phase E promptly. |
| git tag | maintainer-deferred | Do not tag. |
| git push | authorized | Push `codex/i198-readj` only after validation and ancestry checks. |
| draft PR | authorized | Open a draft PR and present the adjudication. |
| PR ready/merge | maintainer-deferred | Requires exact separate maintainer merge authorization. |
| issue closure | maintainer-deferred | Propose #198 closure only on strict success; do not close it. |
| GitHub release | maintainer-deferred | Do not publish a release. |

No merge, issue closure, tag, release, or global tracker reconciliation is
authorized by this kickoff.

## 9. Final response status language

On strict success, emit exactly:

`i198-readj: strict_p3_review_complete; D.6 strict-p3 gate passed; PR #200 shipped surface re-adjudicated; #198 closure proposed; maintainer merge actions deferred`

If a counted route fails while fallback is unauthorized, emit exactly:

`i198-readj: provider_limited_authorization_required; strict P3 not certified; evidence preserved; historical gated record preserved; #198 remains open; maintainer decision required`

If a shipped-surface blocker is reproduced, emit exactly:

`i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required`

If fallback is later authorized and completes, emit exactly:

`i198-readj: provider_limited_fallback_complete; strict P3 not certified; historical gated record preserved; #198 remains open; maintainer release actions deferred`

For a stop-only halt, emit:

`i198-readj: HALTED — <Template-00 class>; <specific blocker>; no strict-P3 claim`

## 10. Lifecycle ownership and role split

The fresh Codex-family Implementation Orchestrator owns the slice lifecycle
end to end. As lifecycle dispatcher/operator it owns Phase 0, the
re-adjudication charter, prompt/result/receipt collection, B.3/D.3
consolidation, Phase-C baseline, mechanical adjudication, permitted
new-artifact corrections, post-board falsification adjudication, D.6, Phase E,
commits, push, and draft PR. Codex is also the historical implementation
author/fix-author family and therefore holds no external counted seat.

The Meta Orchestrator authored this handoff and remains control-plane; it does
not run the board unless this slice explicitly delegates a named execution
role back to it. No such delegation is made here.

External review/verifier/final-approval roles stay distinct: counted external
review/verifier seats are exactly Claude, Gemini-through-AGY, and attested
GLM, while final-approval is the mechanical D.6 role. The three external
families supply all counted B.1, D.2, and D.5 evidence. The Claude post-board
falsifier is advisory and non-receipted. D.6 cannot self-create missing
external evidence. The Implementation Orchestrator must not count its own
family as a review/verifier seat. A Codex receipt in counted B.1/D.2/D.5, a
direct-Gemini substitution, reviewer/author overlap, stale historical evidence
reuse, or family cardinality below three is a hard failure.
