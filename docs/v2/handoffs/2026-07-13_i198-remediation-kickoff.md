# Issue #198 AGY Input-Provenance Remediation — Kickoff

You are one **fresh Claude-family implementation-orchestrator session**. Own
the `i198-remediation` implementation lane in the dedicated worktree named
below. Activate Ontos first. Do not resume or modify the terminal i205,
gem-retire, i127, or i198-readj worktrees, and do not start `grandfather`,
`i150-token`, or any later backlog slice.

This is the sole active slice under the maintainer's strict-sequential ruling.
The author family is Claude. Any later counted B.1, D.2, or D.5 board therefore
excludes Claude and requires exactly Codex/GPT through the OpenAI Codex CLI,
Gemini through AGY, and attested GLM through OpenCode/NeuralWatt. Do not count
the implementation session as a reviewer or verifier.

The linked worktree does not initially contain the root checkout's untracked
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

The controlling authority is the maintainer ruling dated 2026-07-13 plus
commit `b738687b43855204f73f0fbfb7e75a47394a8c6f` in the shared control
checkout. Because this slice starts from `origin/main`, read the authoritative
tracker directly from the shared control checkout at:

`/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/trackers/post-v2.0.1-sequencing-roadmap.md`

The tracker inserts `i198-remediation` ahead of Move 3 and records the binding
Move-2 substrate finding. No second slice, design lane, or review board may
overlap this one.

### Post-handoff maintainer amendments (2026-07-13)

The maintainer subsequently selected option 2, the held strict-provider path.
Fresh readiness checks passed for Codex, AGY, and the locked fresh-XDG attested
GLM lane, so the B.1 hold is lifted and one fresh coordinated three-family wave
is authorized after the corrected target and packet are committed. This does
not authorize fallback, substitution, merge, issue closure, tag, or release.

The maintainer also authorized the previously defined receipt artifact-source
parity correction from `6a96fdee19dd6d47d62bfc315e40d99a03669af1`, limited to
adding only `agy_transcript_final` and `opencode_written_file_promoted` to the
closed enum, deterministic positive/negative fixtures, and sequential
`verify-all.sh` registration. No other runtime/schema expansion or historical
receipt edit is authorized. These amendments supersede only the stale quota
hold and the earlier blanket artifact-source/schema exclusion below; every
other scope and authority boundary remains binding.

After activation, read these inputs in order:

1. `AGENTS.md`, `Ontos_Context_Map.md`, and this kickoff.
2. The authoritative shared-control tracker above, especially the strict
   sequential ruling, the `i198-remediation` register row, the i198-readj
   outcome, and the Move-2 substrate finding.
3. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
4. `docs/specs/issue-198-agy-health-classification-spec.md`,
   `docs/trackers/issue-198-agy-health-classification.md`, and PR #200's
   historical issue-198 lifecycle record.
5. The merged i198-readj record: `docs/trackers/i198-readj.md`,
   `docs/reviews/i198-readj-B.3-canonical-verdict.md`,
   `docs/logs/2026-07-13_i198-readj.md`, and the preserved Round-1 intents,
   results, artifacts, receipts, prompts, and raw captures under
   `review-board/i198-readj/` and `review-board/.prompts/`.
6. The production and fixture surfaces named in the Phase-0 charter below.
7. `docs/review-board-archival-policy.md` and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

Historical issue-198 and i198-readj evidence is immutable diagnostic input,
not evidence for this slice. Do not restamp, edit, append to, supersede in
place, or count it.

The Meta Orchestrator lints this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md
```

## Worktree Isolation

Shared/root checkout:
`/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta/control-plane
only. Do not implement, dispatch a board, rebase, push, or run lifecycle
verification there. Preserve its unrelated untracked files.

Dedicated slice worktree:
`/Users/jonathanoh/Developer/workspaces/wt-i198-remediation` on branch
`codex/i198-remediation`. The branch is created from exact `origin/main`
`5bdace4daf36ddb510cca20c65209dafc80f41fd`; the route message supplies the
exact kickoff-only branch commit. The exact changed-path base is
`5bdace4daf36ddb510cca20c65209dafc80f41fd`.

If the worktree is missing and the branch does not yet exist, run from the
shared/root checkout only:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-i198-remediation -b codex/i198-remediation 5bdace4daf36ddb510cca20c65209dafc80f41fd
```

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those operations
are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push, or lifecycle verification, run in the dedicated worktree:

```bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i198-remediation"
git merge-base --is-ancestor origin/main HEAD
```

Confirm the expected branch and HEAD before proceeding.

Before push, fetch and repeat the ancestry/status checks. If `origin/main`
advances after a review target is frozen, do not rebase or merge blindly:
first determine whether a governed blob changed. Any governed-surface drift
invalidates target-bound concurrence. Never force-push without new explicit
authority. Lock files are secondary coordination aids; the dedicated
worktree is the concurrency boundary.

## 1. Deliverable id

deliverable_id: `i198-remediation`

Create `manifests/i198-remediation.yaml` with
`manifest_version: "2.1.0"`. Record Claude as the deliverable author family
and implementation-orchestrator family. Record Codex/GPT, Gemini via AGY, and
attested GLM as the only eligible future counted non-author families.

## 2. User goal

Repair the shipped AGY false-positive that treats a completed model review's
stdout prose as startup authentication diagnostics, without weakening real
startup-auth failure detection. Add a forward evidence-integrity guard that
rejects a cited full review-target SHA which is not a real commit in the
adopter repository. Preserve historical evidence and all unrelated classifier
semantics. Return an implementation-ready draft PR with truthful lifecycle
status so the maintainer can choose either an explicit advisory merge with
D.6 withheld or a held post-quota certifying board. Issue #198 remains open
unless a later strict certification or explicit maintainer disposition says
otherwise.

## Phase 0 fresh-scope charter

### Root cause and required behavior

The reproduced root cause is
`scripts/_lib/agy-health.sh:168-169` at the routed base:
`agy_text_matches_auth_unavailable` scans a completed dispatch's stdout. For
AGY review dispatches, stdout is the transported review itself. A valid review
which discusses `auth unavailable` or `auth-unavailable` therefore
self-classifies as `agy_dispatch_fatal_class: auth-unavailable`, even with
empty stderr, ordered log recovery, and a completed response stream.

Fix the **input provenance**, not the vocabulary. A stream proven to be the
completed response is not startup-diagnostic input for auth classification.
Genuine startup-diagnostic channels remain eligible, and the existing auth
patterns, class precedence, ordered log-recovery rule, and auth-login guidance
semantics must retain their true positives. The implementation must not solve
the regression by deleting, narrowing, or special-casing the literal phrases
`auth unavailable` / `auth-unavailable`.

The production wrapper must make the provenance decision from facts it owns.
Do not trust a model-authored claim that its output is complete. Do not create
an ambient environment bypass. Do not silently suppress an error-shaped
stdout that has not passed the existing completed-response/verdict-shape
boundary. The ordinary preflight classifier and real startup-auth failures
must remain fail-closed.

### Mandatory bidirectional AGY fixtures

Use the existing executable AGY substrate harness and its production entry
path. Add deterministic cases proving both directions:

1. A genuine AGY startup authentication failure still yields
   `agy_dispatch_fatal_class: auth-unavailable`, a failed dispatch, and the
   existing auth-login remediation behavior where applicable.
2. A completed F35-valid review response whose prose itself contains both
   `auth unavailable` and `auth-unavailable`, with empty stderr and an
   ordered-recovered wrapper log, completes and is **not** classified
   `auth-unavailable` (nor reclassified by a legacy generic auth matcher).

The second case is the self-referential regression pin. It must assert result
status, fatal-class absence, artifact provenance/content, and the relevant
log/stream facts. A copied classifier or text-only fixture is not sufficient.

### New-lifecycle review-target integrity guard

The i198-readj Round-1 intents cited the nonexistent 40-character value
`75a37e3fa5c3e73168758bc3a9e0901c82df6d84`; only its short prefix matched the
real commit `75a37e3f891e1595b8f86714754a14b291d7e06a`. Add a deterministic
production verifier guard for any present `review_target_commit`:

- require the exact full 40-hex form;
- resolve it as a commit in the detected adopter repository;
- reject a nonexistent lookalike rather than silently resolving its prefix;
- accept a real full commit;
- preserve omission compatibility for legacy intents which never declared
  this field; and
- do not edit or restamp the preserved i198-readj bytes.

The fixture must exercise the production verifier or its exact production
boundary, include a real-commit positive case and the nonexistent-prefix-
lookalike negative case, and be registered sequentially in `verify-all.sh`.
It must not implement a duplicate test-only oracle. This guard makes the old
i198-readj Round-1 target citation mechanically rejectable when that intent is
explicitly verified; that historical failure is intentional and remains
preserved.

### Exact governed implementation surface

- `scripts/_lib/agy-health.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/v1_10_0-agy-substrate-fixture.py`
- `examples/i198-remediation-target-commit-fixture.py` (new if a dedicated
  fixture is used)
- `scripts/verify-all.sh` (sequential registration only)

`scripts/cli-probe.sh` is a read-only regression surface. If the shared
classifier change affects it, prove compatibility with existing tests; do not
change it unless a concrete in-scope blocker is first recorded and escalated
as `scope-violation`.

### Exact lifecycle write surface

- `docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md` (frozen Meta
  input; byte-identical to the routed kickoff commit)
- `manifests/i198-remediation.yaml`
- `docs/specs/i198-remediation-spec.md`
- `docs/trackers/i198-remediation.md`
- `docs/reviews/i198-remediation-*.md`
- `docs/retros/i198-remediation-retro.md`
- `docs/logs/2026-07-13_i198-remediation.md`
- `review-board/i198-remediation/**`
- `review-board/.prompts/i198-remediation-*`
- `review-board/.raw/i198-remediation-*`
- `review-board/.route-attestation/i198-remediation-*`

The manifest's allowlist must cover only those lifecycle paths and the exact
governed implementation surface above. Nonempty `scope.allowed_path_patterns`
and `scope.cleanliness` are mandatory.

### Explicit exclusions

Do not change the auth vocabulary/pattern constants merely to make the
negative fixture pass. Do not change direct Gemini retirement, AGY fallback
policy, rate-limit/timeout semantics, listener/sandbox precedence, OpenCode
classification, strict-P3 core,
provider-equivalence rules, route trust/redaction, GLM grandfathering,
historical receipts, or any issue-198/i198-readj artifact. No runtime/schema
expansion beyond the two named fixes and the exact post-handoff closed-enum
parity amendment is authorized.

Do not edit `ROADMAP.md`, `CHANGELOG.md`, the global sequencing tracker,
release metadata, issue state, or PR state from the slice session. The Meta
Orchestrator owns those control-plane surfaces.

## Historical substrate exception and initial phase order

Ordinarily a certifying B.1 board precedes Phase C. The maintainer's
2026-07-13 ruling explicitly says **author the fix now** while Codex/GPT is
quota-exhausted until 2026-07-19. That is a narrow authorization to implement
after Phase 0 and Phase A without claiming a passed B.1 gate. It is not an
authorization to merge, fall back, reduce the roster, or certify.

The implementation session completed this original order before the
post-handoff strict-path amendment:

1. Phase 0: create and commit the 2.1.0 manifest and slice tracker.
2. Phase A: create and commit the exact design/acceptance contract, including
   the completed-response provenance boundary and forward target guard.
3. Record B.1 as `held_by_maintainer_substrate_ruling`; create no counted B.1
   evidence and do not dispatch a partial wave.
4. Phase C: implement only the authorized surface, add the mandatory fixtures,
   and commit promptly.
5. Run the focused fixtures, target-integrity regression, shell/Python syntax
   checks, `git diff --check`, changed-path scope verification, and full
   `bash scripts/verify-all.sh`.
6. Update the slice tracker/log with first-hand results and prepare an
   implementation-ready draft PR. Do not mark Phase E complete and do not
   create a terminal retrospective while the merge/certification path is
   undecided.
7. Stop before any certifying B.1, D.2, D.5, post-board falsification, or D.6
   dispatch. The Meta Orchestrator returns the draft PR to the maintainer for
   the explicit path choice.

Do not probe the exhausted Codex account merely to manufacture a failed
receipt. The quota fact is binding tracker evidence. Do not run an AGY or GLM
partial board and later stitch it to another date or target.

## 3. Exact artifact list through Phase E

The complete lifecycle, when eventually authorized, is:

- Phase 0: `manifests/i198-remediation.yaml` and
  `docs/trackers/i198-remediation.md`.
- Phase A: `docs/specs/i198-remediation-spec.md` with target/blob freeze and
  the two bidirectional contracts.
- B.1: fresh target-bound Codex/GPT peer, Gemini/AGY alignment, and attested
  GLM adversarial verdicts, their prompts/intents/results/raw captures/S6a
  sidecars/receipts, plus canonical B.3 consolidation.
- Phase C: the bounded production/fixture changes listed above.
- D.2: fresh three-family code verdicts against the committed Phase-C target.
- D.3/D.4: canonical consolidation, reproduced finding adjudication, fix
  rounds, and a fix summary with regression coverage.
- D.5: fresh three-family verifier reports against the final frozen target.
- Post-board falsification: a fresh request and orchestrator adjudication for
  the 2.1.0 manifest, after board concurrence and before D.6.
- D.6: `docs/reviews/i198-remediation-final-approval.md` with strict-P3 gate
  evidence only after all real blockers are closed.
- Phase E: `docs/retros/i198-remediation-retro.md`,
  `docs/logs/2026-07-13_i198-remediation.md`, and tracker/control-plane
  reconciliation by the authorized owners.

Only Phase 0, A, C, focused validation, and an in-progress tracker/log are
authorized in the initial implementation session. Later phases remain listed
so no advisory path can be mistaken for full lifecycle completion.

## 4. Strict-provider path

The maintainer selected this path on 2026-07-13 after fresh Codex, AGY, and
attested GLM readiness checks passed. Use one fresh coordinated wave per phase.
The counted roster is exactly:

- Codex/GPT through Codex CLI, provider `openai`;
- Gemini through AGY, provider `google`; and
- GLM through OpenCode/NeuralWatt, provider `neuralwatt`.

Claude is excluded as author. Qwen/Kimi are advisory only and cannot replace a
seat. Each dispatch must use `--adopter-root "$PWD"`, and `--lens` must equal
the intent's `role`. Commit each wave promptly. Never stitch seats across
targets or dates.

For GLM, use literal `--model glm-5.2`, `--expected-cli opencode`,
`evidence_trust_tier: attested-third-party`, profile
`neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, fresh wrapper-owned
XDG data/state paths, serialized mutex ownership, same-capture S6a live-probe
sidecar, and pre-transmission route-redaction scans. The literal/provider/
attestation fields must agree across prompt, intent, result, receipt, and
sidecar.

For every counted seat, create one intent and one result, use a fresh dispatch
ID, pass `--append-receipt`, `--phase`, `--template-id`, and
`--template-version`, and immediately run
`scripts/verify-family-dispatch.sh --require-complete`. Every counted verdict
starts with valid F35 frontmatter at byte zero and contains an ATX H1 plus
literal `## Verdict`.

After B.1, D.2, and D.5 all have three real countable seats, run post-board
falsification before D.6, then:

```bash
bash scripts/verify-falsification-loop.sh --manifest manifests/i198-remediation.yaml --stage post_board
bash scripts/verify-lifecycle.sh --mode strict-p3 manifests/i198-remediation.yaml
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i198-remediation.yaml docs/reviews/i198-remediation-final-approval.md
```

The only successful strict final-status string is exactly
`strict_p3_review_complete`. Do not emit it without all three real counted
families in B.1, D.2, and D.5 and a green strict D.6 gate.

## 5. Provider-limited fallback path

No provider-limited fallback is authorized. Do not add fallback declarations,
fallback receipts, blocked-family exceptions, substitutions, or an advisory
model to the counted roster. The literal
`provider_limited_fallback_complete` is forbidden for this slice unless the
maintainer later grants fresh explicit fallback authority; the current ruling
does not.

The offered advisory-merge path is **not** provider-limited fallback. It
requires explicit maintainer authorization at merge time, keeps B.1/D.2/D.5,
post-board falsification, and D.6 withheld, preserves the certification gap,
keeps #198 open, and must never emit either successful lifecycle string.

## 6. Stop-only path

Stop and record a Template-00 class for any of:

- `input-missing`: a required governed file or controlling authority cannot be
  read;
- `scope-violation`: the fix requires a path or behavior outside the charter;
- `spec-defect`: the provenance or target-binding contract is internally
  contradictory;
- `framework-defect`: the production verifier cannot enforce the target guard
  without breaking the stated historical compatibility boundary;
- `capability-mismatch`: the certifying roster cannot field three real
  non-author seats;
- `tool-gap`: a required local validation tool is genuinely unavailable; or
- `process-substitution`: a counted provider/family/CLI would be replaced.

A provider CLI being unavailable is not a stop-only prerequisite for Phase C;
the maintainer already chose implementation now and board hold. It becomes
`capability-mismatch` only at the certifying-board boundary. Preserve evidence
and do not improvise a fourth attempt, substitute, or fallback.

For the initial implementation handback only, the now-superseded status was:

`HALTED: capability-mismatch — i198-remediation implementation ready; certifying board held for maintainer path selection and three-seat availability; strict P3 not certified; B.1/D.2/D.5/post-board falsification/D.6 withheld; #198 remains open`

## 7. Validation commands

At minimum, run from the dedicated worktree and record exact exits:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md
bash -n scripts/_lib/agy-health.sh
bash -n scripts/dispatch-family-review.sh
bash -n scripts/verify-family-dispatch.sh
python3 -m py_compile examples/v1_10_0-agy-substrate-fixture.py
python3 examples/v1_10_0-agy-substrate-fixture.py
python3 examples/i198-remediation-target-commit-fixture.py
python3 examples/lifecycle-receipt-artifact-source-fixture.py
git diff --check 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
bash scripts/verify-changed-path-scope.sh --manifest manifests/i198-remediation.yaml --base 5bdace4daf36ddb510cca20c65209dafc80f41fd
bash scripts/verify-all.sh
```

If the implementation chooses an equally narrow existing fixture file rather
than creating `examples/i198-remediation-target-commit-fixture.py`, update the
manifest/spec and run the exact replacement. Do not omit the deterministic
positive/negative target guard or its sequential `verify-all.sh` registration.

Before handing back, also run:

```bash
git status --short --branch
git diff --check
git diff --name-status 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
```

The tree must contain no untracked lifecycle evidence. A normal opt-in live
probe skip in `verify-all.sh` is not a failure; every non-opt-in verifier must
pass.

## 8. Commit / tag / push / merge / issue-closure policy

Release-action split:

| Action | Authority |
|---|---|
| Commit bounded Phase 0/A/C artifacts and validation records on `codex/i198-remediation` | session-authorized; commit promptly |
| Push that branch and open/update one draft PR | session-authorized by the standing cycle plan, after fetch/ancestry/cleanliness checks |
| Mark the PR ready or merge | maintainer-deferred; requires the exact recorded merge authorization |
| Select advisory merge versus held post-quota certification | strict certification selected on 2026-07-13; no merge authority granted |
| Close #198 or any other issue | maintainer-deferred; #198 stays open now |
| Create/push a tag or publish a release | maintainer-deferred and forbidden now |
| Force-push, rewrite historical evidence, or edit another slice/worktree | forbidden without new explicit authority |

No merge, issue closure, tag, or release is authorized by this kickoff.

## 9. Final response status language

Report the exact branch HEAD, changed-path base, focused fixture exits,
`verify-all` result, draft PR URL, and lifecycle phase table. Do not say
“complete”, “certified”, or “done” for the lifecycle.

During the resumed strict path, use an explicit nonterminal `IN_PROGRESS` status
until every required phase and the strict D.6 gate has actually passed. Do not
reuse the historical quota-hold status after provider readiness is green.

If a later authorized strict wave succeeds, replace that only with the literal
`strict_p3_review_complete` plus the green D.6 result. Never emit
`provider_limited_fallback_complete` under the current authority. An advisory
merge, if later authorized, must instead say it is maintainer-directed,
advisory, D.6-withheld, not strict-P3, and leaves #198 open.

## 10. Lifecycle ownership / role split

- **Meta Orchestrator:** owns this kickoff, freeze/merge gates, global tracker
  reconciliation, maintainer path selection, and final adjudication. It stays
  on the control-plane and does not run the board unless it explicitly
  delegates a named exception.
- **Lifecycle dispatcher/operator and implementation-orchestrator:** this one
  fresh Claude-family implementation-orchestrator owns the slice lifecycle
  end-to-end, including Phase 0/A/C, bounded validation, evidence hygiene,
  commits, and the draft PR; if later explicitly continued, it coordinates
  the remaining lifecycle without counting itself.
- **Implementation author / fix-author:** Claude writes the bounded Phase-C
  production and fixture changes and any D.4 fixes.
- **External review / verifier / final-approval seats:** fresh Codex/GPT,
  Gemini via AGY, and attested GLM occupy B.1/D.2/D.5 only after the
  maintainer selects the strict path and readiness is real. D.6 is mechanical,
  executed by the lifecycle operator after those receipts and post-board
  falsification; no model self-certifies it.
- **Own-family guard:** the implementation-orchestrator must not count its own
  family in any review / verifier seat. Claude is the author family and is
  absent from every counted B.1/D.2/D.5 seat. Reviewer/author overlap is a
  hard failure. Codex and GPT share provider `openai` and never count as two
  families/providers.

When the initial implementation handback is ready, stop. Do not begin Move 3
or any other slice while this merge/certification decision remains open.
