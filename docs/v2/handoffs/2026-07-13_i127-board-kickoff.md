# V2-I127 Falsification-Loop Hardening and Strict-P3 Board — Kickoff

You are one **fresh Claude-family implementation-orchestrator session**. Own
the `i127-board` slice end to end, from Phase 0 through Phase E, in the
dedicated worktree named below. Activate Ontos first. Do not start
`i198-readj`, `grandfather`, `i150-token`, or any later backlog slice. Do not
modify or resume the terminal i205 or gem-retire worktrees.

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

The controlling maintainer ruling is the **Strict sequential cycle ruling
(maintainer, 2026-07-12)** in
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`. Its execution ledger records
both i205 completion and gem-retire as terminal `maintainer_deferred` and
advances the sole active row to `i127-board`. One review board may run its
three seats as one coordinated wave, but only this slice and one board may be
active. Do not start `i198-readj` until this slice is adjudicated and the Meta
Orchestrator explicitly advances control.

After activation, read these inputs in order:

1. `AGENTS.md`, `Ontos_Context_Map.md`, and this kickoff.
2. `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, especially the strict
   sequential ruling, completion ledger, `V2-I127 debt`, `#206`, and PR #216
   residual rows.
3. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
4. The shipped V2-I127 contract and implementation:
   `docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md`,
   `docs/v2/falsification-review-charter.md`,
   `manifest/v2-i127-advisory-falsification-review-loop.yaml`, and PR #199's
   merge commit `a2832fb347626ca7124e728908f7cf9bafb283ab`.
5. Issue #206 and the current authority matcher, verifier, emitter, D.6, and
   redaction surfaces listed in the Phase-0 charter below.
6. PR #216's merge commit
   `5841ea006616c52a1266f34ca3185b5a173f30cb`, only to identify its
   verifier-adjacent residual and regression surfaces. Its issue-201 evidence
   is historical and is not transferable to this lifecycle.
7. `docs/review-board-archival-policy.md` and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

Do not treat PR #199's release, PR #216's advisory reviews, issue-201 receipts,
or either terminal prior slice as current `i127-board` evidence. Every counted
prompt, intent, result, verdict, receipt, and falsification artifact for this
slice must be fresh and target-bound.

The Meta Orchestrator lints this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i127-board-kickoff.md
```

## Worktree Isolation

Shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework`
— meta/control-plane only. Do not implement, dispatch a board, rebase, push, or
run lifecycle verification there. Preserve its unrelated untracked files.

Dedicated slice worktree: `/Users/jonathanoh/Developer/workspaces/wt-i127-board`
on branch `codex/i127-board`. The branch must start at the control commit that
introduces this kickoff; the route message supplies its exact SHA. If the
worktree is missing and the branch does not yet exist, run from the shared/root
checkout only:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-i127-board -b codex/i127-board HEAD
```

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those operations
are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push/force-push, or lifecycle verification, run in the dedicated worktree:

```bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i127-board"
git merge-base --is-ancestor origin/main HEAD
```

Confirm the expected branch and HEAD before proceeding. Before push, fetch,
reconcile any new `origin/main` ancestry in this worktree, repeat the status
check, and prove the branch still contains current `origin/main`. Do not
force-push without new explicit authority. If another session owns or has
drifted this worktree, stop instead of taking it over. Lock files such as
`/tmp/llm-dev-glm-dispatch.lock` are secondary coordination aids; the
dedicated worktree is the concurrency boundary.

## 1. Deliverable id

deliverable_id: `i127-board`

Create `manifests/i127-board.yaml` with
`manifest_version: "2.1.0"`. Record Claude as the deliverable author,
implementation author/fix-author, and structural lifecycle-operator family.
The counted non-author families for B.1, D.2, and D.5 are exactly Codex/GPT
through Codex CLI, Gemini through AGY, and attested GLM through
OpenCode/NeuralWatt. Claude does not count.

## 2. User goal

Close V2-I127's withheld strict-P3 board debt and harden issue #206 without
weakening the advisory boundary. Success means fixed-length negation lookback
is replaced by clause-local evaluation; semicolon and em-dash clause boundaries
cannot let one negated statement mask a later positive authority claim;
genuinely negated authority statements remain accepted even when their clause
is longer than 64 characters; PR #216's verifier-adjacent falsification and
redaction surfaces receive a fresh full strict-P3 board; the post-board
falsification loop closes before D.6; and the lifecycle emits exactly
`strict_p3_review_complete`. On strict success, propose clearing the V2-I127
debt, discharging PR #216's withheld D.6 residual, and closing #206. Do not
perform any of those maintainer actions.

## Phase 0 fresh-scope charter

### Provenance and frozen target

PR #199 shipped the advisory falsification loop through merge
`a2832fb347626ca7124e728908f7cf9bafb283ab`. PR #216 later hardened shared
authority detection and route-redaction-adjacent behavior through merge
`5841ea006616c52a1266f34ca3185b5a173f30cb`, but its D.6 remained withheld.
Those commits are lineage, not current review evidence.

Create and commit the fresh Phase-A spec before B.1, then freeze its exact
commit as the B.1 target SHA. Bind every B.1 prompt, intent, result, verdict,
and receipt to that target. If B.3 or a B.1 finding changes the spec or any
other B.1-reviewed input, commit and freeze a new B.1 target and rerun all
three B.1 seats; stale-target concurrence is not transferable.

After B.3 concurrence, implement Phase C, run the focused corpus, commit the
implementation, and freeze one exact implementation target SHA. Bind every
D.2 and D.5 prompt, intent, result, receipt, verdict, post-board falsification
artifact, and D.6 record to that target. If D.4 changes any reviewed
implementation, verifier, schema, fixture, emitter, D.6, template, or
redaction path, freeze a new implementation target and rerun every affected
full three-family wave. A prompt may identify an attack surface, but it must
not supply a prior finding, conclusion, expected verdict, or claimed approval.

### Acceptance contract

The Phase-A spec must re-derive and the implementation/boards must prove all
of these properties:

1. Remove fixed-length negation scoping. Deleting or renaming
   `NEGATION_LOOKBACK_CHARS` is insufficient if another arbitrary character
   window replaces it. The matcher must evaluate the complete local clause
   containing each candidate authority word.
2. A direct, same-clause negation remains effective regardless of distance.
   Add a passing noun/outcome fixture where the governing `no` is more than
   64 characters before the authority word, using grammar already supported
   by the matcher. Do not broaden direct-action grammar to accept arbitrary
   modifiers between an auxiliary negation and an active verb merely to make
   a long fixture. Add a programmatic assertion that the fixture's actual
   negator-to-authority distance remains greater than 64 characters.
3. A negation in one clause must never suppress a positive authority claim in
   the clause on the other side of a semicolon or em dash. For each boundary,
   add a failing fixture with the negated clause first and positive clause
   second, a failing fixture with the positive clause first and negated clause
   second, and a passing control in which each authority predicate is locally
   negated. Include punctuation without surrounding spaces where grammatical,
   and make at least one clause longer than 64 characters so the fixtures
   cannot pass merely because of the old cutoff.
4. Preserve the deliberately narrow handling of token-internal dash and
   invisible-format obfuscation. Re-derive how an em dash is distinguished as
   clause punctuation without reopening `appro-ved`, compact
   `D.6-passed`, format-control, Unicode-escape, or double-dash bypasses.
   Update `CLAUSE_BOUNDARY_RE` and `NON_OR_CLAUSE_BOUNDARY_RE` consistently;
   do not let their treatment of non-`or` boundaries drift.
5. Preserve #199's established valid negations and #216's regressions for
   direct negation, double negation and outer-falsity reversal, authority noun
   coordination, metadata-shaped claims, fenced-body scanning, canonical
   request stance handling, and fail-closed Unicode transport normalization.
   Existing pass fixtures must keep passing and fail fixtures must keep
   failing.
6. Advisory artifacts remain forward-only and non-authoritative:
   `lifecycle_effect: none`, `evidence_effect: none`, and
   `strict_p3_evidence: false`. They cannot approve, certify, authorize, or
   create lifecycle evidence.
7. `scripts/emit-falsification-artifact.py`, `scripts/llm-dev` emission,
   `scripts/verify-falsification-loop.sh`, `scripts/verify-d6-gate.sh`, and the
   D.6 template/integration must agree on the advisory-authority boundary and
   target-safe artifact flow. Separately, PR #216's
   `scripts/_lib/route_redaction.py` residual must preserve its own redaction
   invariant: `superseded_by_run_id` and `supersedes_run_ids` bypass only the
   generic entropy heuristic for deterministic run identifiers, while known
   secret shapes still fail. The initial implementation need not edit these
   already-shipped surfaces; the fresh boards must inspect them and run their
   focused checks.
8. Post-board falsification remains mandatory for a v2.1.0 manifest and must
   finish after D.5 and before D.6. No live/reproduced blocker, missing gate
   row, absent receipt, or provider-equivalence defect may be waived into
   `strict_p3_review_complete`.
9. Do not modify `strict_p3_core`, provider-equivalence cardinality,
   trust-tier semantics, receipt history, or the meaning of an existing
   artifact. Do not broaden the authority vocabulary or normalize unrelated
   prose unless a fresh reproduced blocker proves that change is required and
   Meta explicitly amends scope.
10. A real, truthful, mechanically countable Gemini/AGY leg must complete in
    this slice. It is a prerequisite for the later `i198-readj` slice. A
    direct Gemini CLI invocation, simulated transcript, stale receipt, or
    provider substitution does not satisfy it.

### Initial allowed writes and mandatory read-only board surface

The initial product implementation write surface is deliberately narrow:

- `scripts/_lib/falsification_authority.py`
- `examples/falsification-loop/pass/**`
- `examples/falsification-loop/fail/**`
- `examples/model-capability-assess-fixture.py`, only for a deterministic
  shared-helper regression and the mechanical greater-than-64 distance check

New passing Markdown fixtures must match the verifier's discovered
`request-*.md` or `adjudication-*.md` naming. New failing Markdown fixtures
must remain under `examples/falsification-loop/fail/`. A fixture whose name is
not discovered is not coverage.

The per-deliverable lifecycle write surface is:

- `docs/v2/handoffs/2026-07-13_i127-board-kickoff.md`
- `manifests/i127-board.yaml`
- `docs/specs/i127-board-spec.md`
- `docs/trackers/i127-board.md`
- `docs/reviews/i127-board-*.md`
- `docs/retros/i127-board-retro.md`
- `docs/logs/<date>_i127-board*.md`
- `review-board/i127-board/**`
- `review-board/.prompts/i127-board-*`
- `review-board/.raw/i127-board-*`
- `review-board/.route-attestation/i127-board-*`

The kickoff is in the manifest allowlist only so the changed-path verifier can
account for the Meta-authored control commit relative to
`eb3438393be3392fd9cbb168363ec6ee810b31b0`. It is a frozen Meta-owned input,
not a slice-owned write. Record a Phase-0 checksum or `git diff` gate that
requires it to remain byte-identical to the routed control commit through
Phase E.

The mandatory review surface comprises the paths below. Providers receive it
read-only. After Phase C freezes the target, the lifecycle operator also treats
every listed path as read-only unless an adjudicated finding enters an
authorized D.4 fix; this post-freeze rule includes the initial implementation
paths repeated in the list.

- `scripts/_lib/falsification_authority.py`
- `scripts/verify-falsification-loop.sh`
- `scripts/emit-falsification-artifact.py`
- `scripts/llm-dev`
- `scripts/verify-d6-gate.sh`
- `scripts/verify-lifecycle.sh`, specifically its D.6 delegation boundary
- `scripts/verify-schema.sh`
- the relevant V2-I127 and PR #216 registrations in `scripts/verify-all.sh`
- `scripts/_lib/route_redaction.py`
- `scripts/model-capability-assess.py`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/v2-i127-advisory-falsification-review-loop.yaml`
- `docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md`
- `docs/v2/falsification-review-charter.md`
- `templates/07-final-approval-gate.md`
- `templates/artifacts/bootstrap-falsification-request.md`
- `templates/artifacts/post-board-falsification-request.md`
- `templates/artifacts/falsification-adjudication.md`
- `templates/artifacts/falsification-rerun-request.md`
- all of `examples/falsification-loop/**`, including D.6 fixtures
- `examples/lifecycle-receipt-fixtures/manifest-v210-strict-happy-falsification.yaml`
- `examples/lifecycle-receipt-fixtures/manifest-v210-strict-live-blocker.yaml`
- `examples/model-routing-redaction-fixture.py`
- `examples/model-capability-assess-fixture.py`
- `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh`
- `examples/fix-summary-regression-fixtures/issue-187-route-redaction-regression.sh`

Do not edit any historical V2-I127 or issue-201 manifest, prompt, raw capture,
result, receipt, verdict, final approval, retro, or log. Do not edit
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`, `ROADMAP.md`, `CHANGELOG.md`,
or release metadata inside this slice. Return proposed reconciliation deltas
to the Meta Orchestrator after Phase E.

If B.1, D.2, D.5, or post-board falsification reproduces an in-scope defect
outside the initial three product paths, stop at D.3 and return the exact
proposed paths and invariant to Meta for a written scope amendment before D.4.
A path's presence in the read-only board surface is not write authority. Do
not silently skip, downgrade, or repair a finding outside the allowlist.

### Board and evidence mechanics

- B.1 counted seats: Codex/GPT peer, Gemini/AGY alignment, attested GLM
  adversarial.
- D.2 counted seats: Codex/GPT alignment, Gemini/AGY adversarial, attested GLM
  peer.
- D.5 counted seats: Codex/GPT verifier, Gemini/AGY verifier, attested GLM
  verifier.
- B.3, D.3, conditional D.4, prompt/result/receipt adjudication, D.6 mechanics,
  tracker work, and Phase E belong to the Claude lifecycle operator and never
  count as external seats.

Run read-only readiness preflights before each coordinated wave. Readiness may
check authentication, CLI availability, wrapper help, the GLM mutex, and a
fresh-XDG live route probe, but it must not mutate repository evidence or
consume a counted dispatch id. A healthy preflight is not lifecycle evidence.

Every counted D.2 and D.5 seat must receive bounded, commit-scoped,
target-bound direct checks of the relevant files and fixtures. B.1 must inspect
the complete proposed spec/charter rather than a claims-only summary. Every
artifact must truthfully distinguish direct-run commands from static
inspection and list exact exit statuses. A wrapper `status: completed` cannot
override a contradictory immutable transcript. Count a seat only when the
current manifest capability contract, result/receipt schemas, and strict
lifecycle verifiers accept its truthful evidence.

For every counted dispatch, pass `--append-receipt`, `--phase`,
`--template-id`, and `--template-version`. Use `--adopter-root "$PWD"` where
required. `--lens` must equal the intent role exactly. Validate every intent
before provider execution and every result/receipt immediately afterward.
Commit each completed B.1, D.2, and D.5 wave promptly; never leave a completed
wave only untracked. Preserve failed attempts and supersession links exactly.

Codex/GPT must route through Codex CLI using the current route contract.
Gemini must route through AGY with `family: gemini` and
`expected_cli: agy`; direct Gemini CLI and fallback are forbidden. GLM must
use literal `--model glm-5.2`, `--expected-cli opencode`,
`evidence_trust_tier: attested-third-party`, and
`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`, with
`advisory_only: false`. Use a fresh wrapper-owned XDG root per wave, serialize
OpenCode dispatch through the GLM mutex, bind the same-capture S6a live-probe
sidecar, and scan prompts/ids before transmission.

Post-board falsification is mandatory after D.5 concurrence and before D.6:

```bash
scripts/llm-dev falsification request post-board --manifest manifests/i127-board.yaml --out review-board/i127-board/post-board-falsification-request.md
scripts/llm-dev falsification adjudication --manifest manifests/i127-board.yaml --stage post_board --out review-board/i127-board/post-board-falsification-adjudication.md
```

Run one fresh non-author falsifier directly against the request as an advisory
capture outside `dispatch-family-review.sh` and outside lifecycle receipts.
Do not create a dispatch intent/result bundle or pass `--append-receipt` for
this advisory run. Its prompt, raw capture, review, request, and adjudication
must all declare or preserve the non-evidentiary boundary. Reproduce each
claimed blocker first-hand. Any reproduced blocker routes through D.3/D.4 and
the required fresh affected full-board rerun before D.6.

## 3. Exact artifact list through Phase E

Create and commit the exact named artifacts below. Runtime-generated capture
copies under `.prompts`, raw/stderr/transcript files under `.raw`, and GLM
route-attestation sidecars may additionally use the wrapper's immutable
capture-id suffix; do not invent or pre-create those dynamic names.

- Phase 0: `manifests/i127-board.yaml` and
  `docs/trackers/i127-board.md`. Record the frozen control base, family
  capabilities, exact lifecycle roles, `scope.cleanliness`, and nonempty
  `scope.allowed_path_patterns`; an absent/empty pattern list makes the
  changed-path verifier a no-op and is forbidden.
- Phase A: `docs/specs/i127-board-spec.md`, with a clause grammar,
  acceptance/rejection examples, compatibility contract, and explicit
  non-goals. Commit it and record that commit as the B.1 target.
- B.1 Codex/GPT peer:
  `review-board/.prompts/i127-board-B.1-gpt-peer.prompt.md`,
  `review-board/i127-board/B.1-gpt-dispatch-intent.yaml`,
  `review-board/i127-board/B.1-gpt-dispatch-result.yaml`, and
  `review-board/i127-board/B.1-gpt-peer.md`.
- B.1 Gemini/AGY alignment:
  `review-board/.prompts/i127-board-B.1-gemini-alignment.prompt.md`,
  `review-board/i127-board/B.1-gemini-dispatch-intent.yaml`,
  `review-board/i127-board/B.1-gemini-dispatch-result.yaml`, and
  `review-board/i127-board/B.1-gemini-alignment.md`.
- B.1 attested-GLM adversarial:
  `review-board/.prompts/i127-board-B.1-glm-adversarial.prompt.md`,
  `review-board/i127-board/B.1-glm-dispatch-intent.yaml`,
  `review-board/i127-board/B.1-glm-dispatch-result.yaml`, and
  `review-board/i127-board/B.1-glm-adversarial.md`.
- B.3: `docs/reviews/i127-board-B.3-canonical-verdict.md`, naming the
  countable capture and receipt for every B.1 seat.
- Phase C: the minimal matcher implementation, deterministic pass/fail
  fixtures, and `docs/reviews/i127-board-C-implementation.md` with exact test
  results and the frozen reviewed target SHA.
- D.2 Codex/GPT alignment:
  `review-board/.prompts/i127-board-D.2-gpt-alignment.prompt.md`,
  `review-board/i127-board/D.2-gpt-dispatch-intent.yaml`,
  `review-board/i127-board/D.2-gpt-dispatch-result.yaml`, and
  `review-board/i127-board/D.2-gpt-alignment.md`.
- D.2 Gemini/AGY adversarial:
  `review-board/.prompts/i127-board-D.2-gemini-adversarial.prompt.md`,
  `review-board/i127-board/D.2-gemini-dispatch-intent.yaml`,
  `review-board/i127-board/D.2-gemini-dispatch-result.yaml`, and
  `review-board/i127-board/D.2-gemini-adversarial.md`.
- D.2 attested-GLM peer:
  `review-board/.prompts/i127-board-D.2-glm-peer.prompt.md`,
  `review-board/i127-board/D.2-glm-dispatch-intent.yaml`,
  `review-board/i127-board/D.2-glm-dispatch-result.yaml`, and
  `review-board/i127-board/D.2-glm-peer.md`.
- D.3: `docs/reviews/i127-board-D.3-canonical-verdict.md`, naming the
  countable capture and receipt for every D.2 seat.
- D.4, only if D.3 or falsification preserves a blocker:
  `docs/reviews/i127-board-D.4-fix-summary.md`, the fix commit, focused
  regression evidence, a refrozen target, and fresh affected B.1/D.2/D.5
  artifacts using the same exact family path stems with an explicit round
  suffix. Record those conditional exact paths in
  `docs/trackers/i127-board.md` before dispatch. Obtain Meta scope amendment
  first for any path outside the initial allowlist.
- D.5 Codex/GPT verifier:
  `review-board/.prompts/i127-board-D.5-gpt-verifier.prompt.md`,
  `review-board/i127-board/D.5-gpt-dispatch-intent.yaml`,
  `review-board/i127-board/D.5-gpt-dispatch-result.yaml`, and
  `review-board/i127-board/D.5-gpt-verifier.md`.
- D.5 Gemini/AGY verifier:
  `review-board/.prompts/i127-board-D.5-gemini-verifier.prompt.md`,
  `review-board/i127-board/D.5-gemini-dispatch-intent.yaml`,
  `review-board/i127-board/D.5-gemini-dispatch-result.yaml`, and
  `review-board/i127-board/D.5-gemini-verifier.md`.
- D.5 attested-GLM verifier:
  `review-board/.prompts/i127-board-D.5-glm-verifier.prompt.md`,
  `review-board/i127-board/D.5-glm-dispatch-intent.yaml`,
  `review-board/i127-board/D.5-glm-dispatch-result.yaml`, and
  `review-board/i127-board/D.5-glm-verifier.md`.
- Shared board inventory: `review-board/i127-board/lifecycle-receipts.yaml`.
  It contains the hash-bound rows for every counted B.1/D.2/D.5 capture and no
  post-board advisory-falsifier row.
- Post-board falsification:
  `review-board/i127-board/post-board-falsification-request.md`,
  `review-board/.prompts/i127-board-post-board-gpt-falsifier.prompt.md`,
  `review-board/.raw/i127-board-post-board-gpt-falsifier.raw.txt`,
  `review-board/i127-board/post-board-gpt-falsifier.md`, and
  `review-board/i127-board/post-board-falsification-adjudication.md`. These are
  advisory artifacts with `lifecycle_effect: none`, `evidence_effect: none`,
  and `strict_p3_evidence: false`; none is a lifecycle receipt.
- D.6: `docs/reviews/i127-board-D.6-final-approval.md` with the mandatory
  falsification gate-table row, all strict-P3 prerequisites, and the exact
  emitted strict-P3 command results.
- Phase E: `docs/retros/i127-board-retro.md`, final per-deliverable tracker
  reconciliation, a proposed global tracker/ROADMAP/CHANGELOG delta returned
  to Meta without editing those files, and
  `docs/logs/2026-07-13_i127-board.md`, produced with
  `ontos log -e "i127-board"` and filled with Goal, Key Decisions,
  Alternatives Considered, Impacts, and Testing.

## 4. Strict-provider path

The strict-provider path is the only currently authorized completion path.
Dispatch all three non-author families in each of B.1, D.2, and D.5 through
`scripts/dispatch-family-review.sh`; validate each bundle with
`scripts/verify-family-dispatch.sh --require-complete`; append hash-bound
receipts; complete post-board falsification; and run D.6 only with no live
reproduced blocker. Run the exact block emitted by:

```bash
scripts/llm-dev strict-p3-commands manifests/i127-board.yaml
```

The emitted block is mandatory but does not currently add `--strict-p3` to its
D.6 invocation. Therefore it cannot replace the separately required strict
D.6 command in Section 7. Success requires both the complete emitted block and
the separately listed `verify-d6-gate.sh --strict-p3 --manifest ...` command
to exit 0, and:

```bash
bash scripts/verify-lifecycle.sh manifests/i127-board.yaml --mode strict-p3
```

to emit exactly `strict_p3_review_complete`. Do not paraphrase that status.
The status is invalid unless a real mechanically countable Gemini/AGY leg is
present in every required wave.

## 5. Provider-limited fallback path

No provider-limited fallback is authorized for this slice. If a counted route
is unavailable or uncountable after truthful mechanical adjudication, preserve
the failed receipt/capture, commit the evidence promptly, and return
`provider_limited_authorization_required` to the Meta Orchestrator. Do not
substitute Claude, Qwen, direct Gemini CLI, another model family, or two-of-three
cardinality, and do not claim strict-P3.

Only a new explicit maintainer authorization may activate the fallback path.
If that authority is later provided, amend the manifest with the exact blocked
families/providers and exception, create mechanical fallback receipts, finish
D.3/D.4/D.5/post-board falsification/D.6/Phase E honestly, and require the
literal lifecycle status
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
CLI unavailability by itself is not a free-form stop condition; it routes to
this authorization gate.

## 6. Stop-only path

Stop only for a missing or malformed work prerequisite; a scope violation;
another session owning or drifting this worktree; a defect in
`strict_p3_core`, trust-tier, provider-equivalence, receipt-history, or
redaction semantics outside this charter; a historical artifact that would
need editing; contradictory maintainer instructions; or the three-attempt
circuit breaker on one `(deliverable, phase, role, family)` tuple. A counted
provider failure while fallback remains unauthorized routes to Section 5's
exact `provider_limited_authorization_required` status, not this stop-only
path. Use Template-00 halt vocabulary and preserve the exact evidence. A CLI
being unavailable is not independently a stop-only reason; it first routes to
the provider-limited authorization gate above.

## 7. Validation commands

Run these exact commands in the dedicated worktree at the relevant gates and
again after the final evidence commit:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i127-board-kickoff.md
python3 -m py_compile scripts/_lib/falsification_authority.py scripts/emit-falsification-artifact.py scripts/model-capability-assess.py examples/model-capability-assess-fixture.py
bash -n scripts/verify-falsification-loop.sh scripts/verify-d6-gate.sh scripts/llm-dev scripts/verify-all.sh
bash scripts/verify-falsification-loop.sh
python3 examples/model-capability-assess-fixture.py
bash examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh
python3 examples/model-routing-redaction-fixture.py
bash examples/fix-summary-regression-fixtures/issue-187-route-redaction-regression.sh
bash scripts/verify-schema.sh --manifest manifests/i127-board.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/B.1-gpt-dispatch-intent.yaml --result review-board/i127-board/B.1-gpt-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/B.1-gemini-dispatch-intent.yaml --result review-board/i127-board/B.1-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/B.1-glm-dispatch-intent.yaml --result review-board/i127-board/B.1-glm-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.2-gpt-dispatch-intent.yaml --result review-board/i127-board/D.2-gpt-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.2-gemini-dispatch-intent.yaml --result review-board/i127-board/D.2-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.2-glm-dispatch-intent.yaml --result review-board/i127-board/D.2-glm-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.5-gpt-dispatch-intent.yaml --result review-board/i127-board/D.5-gpt-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.5-gemini-dispatch-intent.yaml --result review-board/i127-board/D.5-gemini-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifests/i127-board.yaml --intent review-board/i127-board/D.5-glm-dispatch-intent.yaml --result review-board/i127-board/D.5-glm-dispatch-result.yaml
scripts/llm-dev review-seats --check manifests/i127-board.yaml
bash scripts/verify-p3.sh --manifest manifests/i127-board.yaml
bash scripts/verify-falsification-loop.sh --manifest manifests/i127-board.yaml --stage post_board
bash scripts/verify-changed-path-scope.sh --manifest manifests/i127-board.yaml --base eb3438393be3392fd9cbb168363ec6ee810b31b0
scripts/llm-dev gate-preflight manifests/i127-board.yaml --all
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i127-board.yaml docs/reviews/i127-board-D.6-final-approval.md
bash scripts/verify-lifecycle.sh manifests/i127-board.yaml --mode strict-p3
scripts/llm-dev strict-p3-commands manifests/i127-board.yaml
bash scripts/clean-tree-scoped.sh --manifest manifests/i127-board.yaml
git diff --check eb3438393be3392fd9cbb168363ec6ee810b31b0...HEAD
git diff --check
bash scripts/verify-all.sh
```

Execute the emitted `strict-p3-commands` block as well; merely printing it is
not validation. The family dispatch checks become applicable only after their
phase artifacts exist, but no phase may be adjudicated complete without all
three applicable checks passing. If current CLI help proves an invocation
syntax differs, correct only the syntax, record the exact replacement and
reason, and do not weaken or omit the check.

## 8. Commit / tag / push / merge / issue-closure policy

| Action | Session authority | Rule |
|---|---|---|
| git commit | authorized | Commit Phase 0, the implementation target, and every completed evidence wave promptly. |
| git tag | maintainer-deferred | Do not tag. |
| git push | authorized | Push `codex/i127-board` after validation and ancestry checks. |
| draft PR | authorized | Open a draft PR and present the evidence adjudication. |
| PR ready/merge | maintainer-deferred | Requires exact separate maintainer merge authorization. |
| issue closure | maintainer-deferred | Propose #206 closure only after strict success; do not close it. |
| debt/residual disposition | maintainer-deferred | Propose clearing V2-I127 and PR #216 D.6 residual only after strict success. |
| GitHub release | maintainer-deferred | Do not publish a release. |

No merge, issue closure, tag, release, or global tracker reconciliation is
authorized by this kickoff.

## 9. Final response status language

On strict success, emit exactly:

`i127-board: strict_p3_review_complete; D.6 strict-p3 gate passed; V2-I127 debt-clearance proposed; PR #216 residual discharge proposed; #206 closure proposed; maintainer merge actions deferred`

If a counted route fails while fallback is unauthorized, emit exactly:

`i127-board: provider_limited_authorization_required; strict P3 not certified; evidence preserved; maintainer decision required`

If the user later authorizes and the mechanical fallback path completes, emit
exactly:

`i127-board: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

For a stop-only halt, emit:

`i127-board: HALTED — <Template-00 class>; <specific blocker>; no strict-P3 claim`

## 10. Lifecycle ownership and role split

The implementation orchestrator owns the slice lifecycle end-to-end. As the
lifecycle dispatcher/operator, it owns Ontos activation, Phase-0 manifest and
per-deliverable tracker, Phase-A spec, implementation, external board
dispatch, prompt/result/receipt collection, mechanical adjudication,
conditional finding fixes and redispatch, post-board falsification, D.6,
Phase E, commits, push, and draft PR. The Meta Orchestrator remains
control-plane unless this kickoff explicitly delegates an execution role; it
delegates none. Meta later adjudicates the returned evidence and does not
implement this slice.

Implementation author / fix-author: Claude. External review / verifier /
final-approval seats: Codex/GPT, Gemini-through-AGY, and attested GLM provide
the counted B.1/D.2 reviews and D.5 verification evidence. D.6 is the
mechanical final-approval gate executed by the lifecycle operator and cannot
self-create missing external evidence.

The implementation orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat.
Reviewer/author overlap or a Claude receipt in counted B.1/D.2/D.5 cardinality
is a hard failure.
