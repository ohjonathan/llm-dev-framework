# I150 Tokenizer and Issue-187 Fixture Portability — Kickoff

You are one fresh Claude-family implementation-orchestrator session. Own the
i150-token slice end to end, from Phase 0 through Phase E, in the dedicated
worktree named below. Activate Ontos first. Do not resume, modify, dispatch,
push, or merge the terminal i205, gem-retire, i127, i198-readj,
i198-remediation, or grandfather worktrees. Do not start any Move 4, 5, or 6
slice.

This is the sole active slice under the maintainer's strict-sequential ruling.
The author family is Claude. Every counted B.1, D.2, or D.5 seat therefore
excludes Claude and requires exactly Codex/GPT through the OpenAI Codex CLI,
Gemini through AGY, and attested GLM through OpenCode/NeuralWatt. Do not count
the implementation session as a reviewer or verifier.

The linked worktree does not initially contain the root checkout's untracked
Ontos configuration/context files. Before reading project context, stay in the
dedicated worktree and run:

~~~bash
test -f .ontos.toml || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/.ontos.toml .ontos.toml
test -f AGENTS.md || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/AGENTS.md AGENTS.md
ontos activate || python3 -m ontos activate
ontos map --sync-agents || python3 -m ontos map --sync-agents
~~~

If activation reports usable_with_warnings, continue and directly read every
task-critical document. Treat copied/generated .ontos.toml, AGENTS.md, and
Ontos_Context_Map.md as local session infrastructure; do not stage them.

The controlling authority is the Post-v2.0.2 backlog-close plan, the
maintainer's 2026-07-12 strict-sequential ruling, the maintainer's 2026-07-14
authorization to mark grandfather maintainer-deferred and advance
sequentially, and shared-control commit
806efef5604856bf5570a0cb7d71c0cebb04a3f3. Because this slice starts from
origin/main, read the authoritative tracker directly from the shared control
checkout:

/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/trackers/post-v2.0.1-sequencing-roadmap.md

That tracker records grandfather as maintainer_deferred and names i150-token
as the only next slice. No second slice, design lane, or review board may
overlap this one.

After activation, read these inputs in order:

1. AGENTS.md, Ontos_Context_Map.md, and this kickoff.
2. The authoritative shared-control tracker above, especially the
   strict-sequential ruling, the #150 and #207 rows, and the Move-3 execution
   ledger.
3. docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md.
4. GitHub issues #150 and #207.
5. The shipped tokenizer and its existing fixtures:
   scripts/grep-code-only.sh, scripts/_lib/strip_comments.py,
   examples/grep-code-only-comment-aware-fixture.sh, and
   examples/strip-comments-invariant-fixture.py.
6. The issue-187 regression fixture and its existing ordered registration:
   examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
   and the EH-15-A table in scripts/verify-all.sh.
7. The parts-only comparison at exact read-only WIP ref
   414d85dcefd3d3fcdc369d2698b068b71d68b8a7.
8. docs/review-board-archival-policy.md and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

The WIP branch is a parts bin, not an integration base. Inspect only the
three #150 path diffs named below and manually re-derive the needed behavior.
Never merge or rebase the WIP branch, never cherry-pick its commits wholesale,
and never import its unrelated Move-4/5/6 work.

The Meta Orchestrator lints this handoff with:

~~~bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-14_i150-token-kickoff.md
~~~

## Worktree Isolation

Shared/root checkout:
`/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta/control-plane
only. Do not implement, dispatch a board, rebase, push, or run lifecycle
verification there. Preserve its unrelated modified and untracked files.

Dedicated slice worktree:
`/Users/jonathanoh/Developer/workspaces/wt-i150-token` on branch
`codex/i150-token`. The branch is created from exact `origin/main`
`5bdace4daf36ddb510cca20c65209dafc80f41fd`; the route message supplies the
exact kickoff-only branch commit. The exact changed-path base is
`5bdace4daf36ddb510cca20c65209dafc80f41fd`.

If the worktree is missing and the branch does not yet exist, run from the
shared/root checkout only:

~~~bash
slice_worktree=/Users/jonathanoh/Developer/workspaces/wt-i150-token
slice_branch=codex/i150-token
slice_base=5bdace4daf36ddb510cca20c65209dafc80f41fd
git worktree add "$slice_worktree" -b "$slice_branch" "$slice_base"
~~~

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those
operations are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push, or lifecycle verification, run `git status --short --branch` in the
dedicated worktree, then execute the full checkpoint:

~~~bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i150-to""ken"
git merge-base --is-ancestor origin/main HEAD
~~~

Confirm the expected branch and HEAD before proceeding. Before push, fetch and
repeat the ancestry/status checks. If origin/main advances after a review
target is frozen, do not rebase or merge blindly: first determine whether a
governed blob changed. Any governed-surface drift invalidates target-bound
concurrence. Never force-push without new explicit authority. Lock files are
secondary coordination aids; the dedicated worktree is the concurrency
boundary.

## 1. Deliverable id

deliverable_id: i150-token

Create manifests/i150-token.yaml with manifest_version: "2.1.0". Record
Claude as the deliverable author family and implementation-orchestrator
family. Record Codex/GPT, Gemini through AGY, and attested GLM as the only
counted non-author families.

## 2. User goal

Close the two remaining verifier-correctness gaps without weakening any
existing gate. First, make the code-only tokenizer retain a real gate hit
inside a multiline shell string or JavaScript/TypeScript template literal.
Second, make the issue-187 stale-field-count regression portable when ripgrep
is absent and expand it to README, ROADMAP, and active documentation while
excluding immutable historical/evidence records. Preserve the absolute
fail-toward-firing invariant, legacy behavior, existing registrations, and
all historical bytes. Complete the full strict-P3 verifier lifecycle and
return a draft PR with exact machine status so the maintainer can decide the
merge and later closure of #150 and #207.

## Phase 0 fresh-scope charter

### Baseline defect witnesses

Before editing, create deterministic temporary inputs and preserve first-hand
baseline results in the Phase-A spec or slice tracker:

1. A shell file whose quoted string opens on one physical line and whose next
   line begins with # followed by the gate token. Current main incorrectly
   treats that body line as a shell comment and drops the real string/code
   hit.
2. A JavaScript file whose template literal opens on one physical line and
   whose next line begins with // followed by the gate token. Current main
   incorrectly treats that body line as a JavaScript comment and drops the
   real string/code hit.
3. The issue-187 fixture with ripgrep hidden from PATH. Current main must
   demonstrate the unguarded rg dependency rather than silently treating the
   environment as clean.
4. A temporary active-doc surface containing stale 9-field wording in
   README.md, ROADMAP.md, and an active doc. Current main's narrow root list
   misses at least the omitted surfaces.

Do not cite only the issue body or the WIP diff. Execute the shipped production
entry points and record commands, exits, and salient output. Keep temporary
baseline data outside the committed tree.

### #150 tokenizer correction

The public entry point remains scripts/grep-code-only.sh --code-only (alias
--strip-comments). It runs git grep with POSIX ERE, then sends matched
path:line:content rows to scripts/_lib/strip_comments.py. The defect is that
find_code_region initializes quote state for every physical line while
precompute_line_states currently carries only Python triple-string, shell
heredoc, and C/SQL block-comment state.

Re-derive the narrow stateful correction from the three permitted WIP paths:

- scripts/_lib/strip_comments.py
- examples/grep-code-only-comment-aware-fixture.sh
- examples/strip-comments-invariant-fixture.py

Required behavior:

- Bash/sh/zsh/ksh carry single-quote, double-quote, and backtick state across
  physical lines.
- JS/MJS/CJS/TS/TSX/JSX carry backtick template-literal state across physical
  lines.
- YAML/YML/TOML/CFG/INI/CONF retain their present boundary-aware hash-comment
  behavior but do not inherit shell heredoc or multiline-quote semantics.
- A matched line which starts inside one of the authorized open string
  regions is string/code and must count.
- Quote state is opened only from a proven code region. Quote-like text inside
  an ordinary comment must not seed state for later lines.
- Escaped delimiters in double-quoted shell strings and backtick regions do
  not close state; shell single-quote behavior remains literal.
- Closing state restores ordinary comment recognition on later lines.
- Existing Python triple strings, shell heredocs, C/SQL block comments,
  parameter expansion, shebang, inline-string, POSIX-ERE parity, file-read
  fallback, exit-code, and legacy non-code-only behavior remain green.

This is conservative gate tokenization, not a complete shell or JavaScript
parser. When grammar is ambiguous, count the row. Do not claim complete
nested-template or interpolation parsing. If the re-derived implementation
changes how existing triple-string or heredoc openers are detected, add a
deterministic regression for that exact boundary; otherwise preserve the
existing behavior byte-for-behavior.

Mandatory non-vacuous end-to-end cases:

- multiline shell string body containing # TOKEN counts and emits the line;
- a real # TOKEN comment after the shell string closes does not count;
- multiline JS template body containing // TOKEN counts and emits the line;
- a real // TOKEN comment after the template closes does not count;
- quote-like text inside a real comment cannot cause a later comment to count;
- escaped delimiters preserve then close state deterministically; and
- mutation removal of the new carried shell state and the new carried
  template state independently makes the corresponding positive fail.

The direct-import invariant fixture must bind representative language routing:
shell enables its three delimiters, JS/TS enables template backticks only, and
YAML-like files retain hash comments without shell state.

### #207 portable active-doc sweep

Modify only:

examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh

Preserve its stale wording pattern family and three-way exit contract:
search match means fixture failure, search no-match means clean success, and
an operational search error propagates as failure.

Required behavior:

- Select rg when command -v rg succeeds; otherwise select a recursive,
  line-numbered extended-regex grep path.
- Both backends evaluate the same pattern and the exact same path set.
- Scan the existing live roots plus README.md, ROADMAP.md, and a deterministic
  active-doc set.
- Active docs must include current specs and current live trackers. Historical
  handoffs, closure reports, logs, reviews, retros, archived migration
  trackers, and review-board/evidence trees are excluded. CHANGELOG.md remains
  outside this sweep because its matching text is historical release
  doctrine.
- Do not fix this by rewriting truthful historical 9-field records.
- Do not let a missing path or backend error masquerade as a clean scan.

At the routed base, a naive all-docs sweep is invalid because historically
accurate matches remain in May handoffs, Wave closure reports, a Wave-0
registration record, and an old migration tracker. Use one explicit,
reviewable active-doc inventory or equally deterministic include/exclude
rules. The spec and fixture comments must state that boundary truthfully.

Keep the existing single EH-15-A shell registration in scripts/verify-all.sh.
Make the existing fixture execute deterministic self-tests before its live
tree scan so no second shared registration is needed. The self-tests must
prove:

- clean live surfaces pass;
- stale wording in README.md, ROADMAP.md, and one active doc each fails;
- the same wording in every excluded historical/evidence category does not
  fail;
- forced rg and forced grep modes agree on matching and clean inputs;
- an environment without rg actually executes the grep path; and
- an operational grep error greater than 1 fails closed with a backend-specific
  diagnostic.

Test seams may be local to this fixture and must not create an ambient bypass
for the normal live-tree invocation.

### Exact governed implementation surface

- scripts/_lib/strip_comments.py
- examples/grep-code-only-comment-aware-fixture.sh
- examples/strip-comments-invariant-fixture.py
- examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh

Read-only regression and registration surfaces:

- scripts/grep-code-only.sh
- scripts/verify-grep-gates.sh
- scripts/verify-all.sh
- scripts/verify-fix-summary-regressions.sh

No scripts/verify-all.sh edit is authorized: all four governed paths already
run through existing sequential registrations. If a concrete registration
defect is reproduced, stop as scope-violation and present it to Meta rather
than editing the shared verifier.

### Exact lifecycle write surface

- docs/v2/handoffs/2026-07-14_i150-token-kickoff.md, frozen Meta input
- manifests/i150-token.yaml
- docs/specs/i150-token-spec.md
- docs/trackers/i150-token.md
- docs/reviews/i150-token-*.md
- docs/retros/i150-token-retro.md
- docs/logs/2026-07-14_i150-token.md
- review-board/i150-token/**
- review-board/.prompts/i150-token-*
- review-board/.raw/i150-token-*
- review-board/.route-attestation/i150-token-*

The manifest allowlist must cover only those lifecycle paths and the exact
governed implementation surface. Nonempty scope.allowed_path_patterns and
scope.cleanliness are mandatory.

### Explicit exclusions

Do not change scripts/grep-code-only.sh's interface, git-grep scope, ERE
engine, exit semantics, or legacy mode. Do not weaken the absolute rule that
ambiguity counts. Do not add an AST/parser dependency or unrelated language
grammar. Do not change schemas, runtime/provider behavior, receipt formats,
route redaction, lifecycle verification, strict_p3_core, provider
equivalence, or historical evidence. Do not import any WIP artifact-library,
permission, timeout, raw-SQLite, route-state, telemetry, receipt, or other
backlog work.

Do not edit ROADMAP.md, README.md, CHANGELOG.md, the global sequencing
tracker, release metadata, issue state, or PR state from the slice session.
Those are scan inputs or Meta-owned control-plane surfaces, not implementation
outputs.

## Phase order and evidence discipline

Execute the complete lifecycle in order:

1. Phase 0: create and commit the 2.1.0 manifest and slice tracker.
2. Phase A: reproduce both defects, write and commit the exact
   spec/acceptance contract, define the active-doc inventory, and freeze the
   target and governed blobs.
3. B.1: run read-only readiness preflights for all three counted providers,
   then one fresh coordinated three-family design wave. Verify it
   mechanically, commit every wrapper-owned evidence file promptly, and
   produce canonical B.3.
4. Phase C: only after B.1 permits implementation, manually re-derive the
   authorized tokenizer correction and implement #207. Run focused fixtures
   and mutation checks, then commit.
5. D.2: run one fresh coordinated three-family code wave against the committed
   Phase-C target. Commit evidence and produce canonical D.3. For preserved
   blockers, execute D.4, write the Template-14 fix summary with Regression
   Coverage, and rerun the required fresh scope.
6. D.5: run one fresh coordinated three-family verifier wave against the
   final frozen target and commit evidence.
7. Run post-board falsification after board concurrence and before D.6;
   adjudicate every reproduced blocker and return through D.4 plus required
   fresh review if any blocker is live.
8. Run strict D.6 only after all counted seats, receipts, targeted checks,
   mutations, full verification, and falsification are green. Then write
   Phase E retro, tracker closeout, and Ontos session log.
9. Push the branch and open or update one draft PR, then return it to Meta for
   adjudication. Do not merge or close #150/#207.

Do not dispatch a partial wave after a failed readiness preflight. Do not
stitch seats across targets, phases, dates, or batches. Do not substitute an
advisory family. A provider-only failure does not authorize a same-round
retry; preserve it and return to Meta for a maintainer ruling. Finding-driven
reruns after committed D.4 changes follow the framework's normal whole-scope
rules.

Because the implementation-orchestrator is Claude, any same-family Claude
B.3 or D.3 artifact must declare self_review: true, and the manifest must
carry the matching phase-specific self_review_caveats entry before dispatch.
F34 failure is mechanical failure; never patch or restamp a captured artifact.

## 3. Exact artifact list through Phase E

- Phase 0: manifests/i150-token.yaml and docs/trackers/i150-token.md.
- Phase A: docs/specs/i150-token-spec.md with direct baseline witnesses,
  exact active-doc inventory, conservative tokenizer contract, scope lock,
  fixture/mutation matrix, and frozen target/blob hashes.
- B.1: fresh target-bound Codex/GPT peer, Gemini/AGY alignment, and attested
  GLM adversarial verdicts; their prompts, intents, results, raw captures,
  receipts, S6a sidecars, and canonical B.3.
- Phase C: the four governed implementation paths and focused/mutation
  evidence.
- D.2: fresh three-family code verdicts against the committed Phase-C target.
- D.3/D.4: canonical consolidation, reproduced-finding adjudication,
  conditional fixes, and Template-14 fix summary with Regression Coverage.
- D.5: fresh three-family verifier reports against the final frozen target.
- Post-board falsification: one fresh manifest-2.1.0 request and orchestrator
  adjudication after board concurrence and before D.6.
- D.6: docs/reviews/i150-token-final-approval.md with strict-P3 gate evidence
  only after every real blocker is closed.
- Phase E: docs/retros/i150-token-retro.md,
  docs/logs/2026-07-14_i150-token.md, Ontos archive, and terminal slice
  tracker row. Meta separately owns the shared tracker, ROADMAP, CHANGELOG,
  merge, and issue reconciliation.

Commit every wrapper-produced prompt, intent, result, artifact, receipt, raw
capture, and route-attestation sidecar promptly before a later phase. Failed
rows are evidence and are never deleted or overwritten.

## 4. Strict-provider path

This is the only currently authorized certifying path. Use one fresh
coordinated wave per phase and frozen target. The counted roster is exactly:

- Codex/GPT through the OpenAI Codex CLI;
- Gemini through AGY; and
- GLM through OpenCode/NeuralWatt, literal model glm-5.2, trust tier
  attested-third-party, route-attestation profile S6a.

Claude is the author family and cannot count. Qwen and any other family are
advisory only. No family, provider, target, phase, or round stitching.

For every dispatch:

- dispatch --lens must equal intent.role;
- run with --adopter-root "$PWD" from the dedicated worktree;
- freeze the exact target commit before creating prompts;
- use bounded target-bound direct checks and require truthful artifacts;
- keep fallback_models empty unless a later maintainer ruling says otherwise;
- run family verification with --require-complete and the manifest; and
- preserve wrapper-owned raw files and receipts exactly.

Every counted dispatch command must also pass:

~~~text
--append-receipt review-board/i150-token/lifecycle-receipts.yaml
--phase B.1|D.2|D.5
--template-id <the role's canonical template id>
--template-version <that template's canonical version>
~~~

Do not hand-author a result or receipt. The wrapper owns every append and
supersession field. Validate each intent before transmission and each
result/receipt immediately after capture.

For GLM, the dispatch command must include the exact flags
`--family glm --model glm-5.2 --expected-cli opencode`. Its intent row must
contain all of these exact fields:

~~~yaml
family: glm
expected_cli: opencode
expected_model: glm-5.2
advisory_only: false
evidence_trust_tier: attested-third-party
route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
~~~

Before transmission, use the production
scripts/_lib/route_redaction.py `scan_text_for_secrets` function to scan both
the exact GLM dispatch/board ID and the full prompt bytes. Any finding is a
hard stop. Then use the wrapper's fresh per-dispatch XDG data/state homes,
literal glm-5.2, the global mutex /tmp/llm-dev-glm-dispatch.lock, and the
same-capture S6a attestation sidecar. Do not reuse an ambient OpenCode process
or a stale sidecar. A mutex, readiness, attestation, capture, redaction, or
provider failure makes the seat incomplete.

After D.5 concurrence, generate and complete the post-board falsification
artifacts before D.6:

~~~bash
scripts/llm-dev falsification request post-board --manifest manifests/i150-token.yaml --out review-board/i150-token/post-board-falsification-request.md
scripts/llm-dev falsification adjudication --manifest manifests/i150-token.yaml --stage post_board --out review-board/i150-token/post-board-falsification-adjudication.md
bash scripts/verify-falsification-loop.sh --manifest manifests/i150-token.yaml --stage post_board
~~~

Run one fresh non-author falsifier against the request as advisory,
non-receipted evidence; reproduce each claimed blocker first-hand before
finalizing the adjudication. Any live blocker returns through D.4 and the
required fresh affected board. The D.6 table must include the row
`Advisory falsification blockers resolved` with evidence class
`command-exit-0`, bound to the exact verify-falsification-loop command above.

Strict success requires three mechanically complete, countable non-author
families at B.1, D.2, and D.5; canonical consolidations; no live blocker;
green post-board falsification; and strict D.6. The only success string is:

strict_p3_review_complete

## 5. Provider-limited fallback path

Provider-limited fallback is not authorized by this kickoff. If a counted
family is unavailable or a wave is incomplete, preserve the failure and stop
for a fresh maintainer ruling. Do not silently reduce the roster, substitute
a provider, or claim strict completion.

Only if the maintainer later supplies explicit slice-specific fallback
authority may the lifecycle operator follow the framework's provider-limited
path and emit its canonical terminal string:

provider_limited_fallback_complete

That status never equals strict-P3, never authorizes D.6 strict certification,
and never authorizes issue closure. Until such a ruling exists, an incomplete
provider wave is a halt, not fallback completion.

## 6. Stop-only path

Stop, preserve evidence, and return to Meta when any of these occurs:

- a required work prerequisite is missing or cannot be proven;
- a required provider readiness preflight fails before a wave;
- a dispatched row is missing, failed, mechanically invalid, untruthful,
  wrong-target, wrong-role, wrong-family, or non-countable;
- the GLM mutex, fresh-XDG, literal-model, capture, or S6a binding fails;
- a scope change outside the four governed implementation paths is required;
- the WIP would need to be merged/rebased/cherry-picked wholesale;
- a historical/evidence document would need rewriting to make #207 green;
- a mutation fails to prove either new production boundary;
- a B.1, D.2, D.5, falsification, strict-P3, or full-verification blocker
  remains; or
- origin/main changes a governed blob after target freeze.

CLI unavailability is not permission to fabricate evidence or self-approve.
Do not delete a failed row, repair model-authored bytes, restamp a receipt, or
start another slice. Return the exact failing machine status and request a
maintainer decision.

## 7. Validation commands

Run focused checks after the implementation and after every D.4 change:

~~~bash
bash examples/grep-code-only-comment-aware-fixture.sh
python3 examples/strip-comments-invariant-fixture.py
bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
bash scripts/verify-grep-gates.sh
bash scripts/verify-fix-summary-regressions.sh --manifest manifests/i150-token.yaml
python3 -m py_compile scripts/_lib/strip_comments.py
git diff --check
bash scripts/verify-all.sh
scripts/llm-dev strict-p3-commands manifests/i150-token.yaml
~~~

Execute the emitted strict-p3-commands block as well; merely printing it is
not validation. Verify each phase with the manifest-aware family-dispatch
checker using --require-complete. Run strict D.6 only at the proper point:

~~~bash
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i150-token.yaml docs/reviews/i150-token-final-approval.md
~~~

Before handback also run:

~~~bash
git status --short --branch
git diff --check
git diff --name-status 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
~~~

The tree must contain no untracked lifecycle evidence other than explicitly
ignored local Ontos infrastructure. A normal opt-in live probe skip is not a
failure; every non-opt-in verifier must pass.

## 8. Commit / tag / push / merge / issue-closure policy

Release-action split:

| Action | Authority |
|---|---|
| Commit bounded Phase 0-E artifacts and evidence on codex/i150-token | Session-authorized; commit implementation and each board wave promptly |
| Push that branch and open or update one draft PR | Session-authorized by the standing cycle plan after fetch, ancestry, and cleanliness checks |
| Mark the PR ready or merge | Maintainer-deferred; requires the exact recorded merge authorization |
| Close #150, #207, or any other issue | Maintainer-deferred; propose closure only after strict success and merge adjudication |
| Create or push a tag, or publish a release | Maintainer-deferred and forbidden now |
| Force-push, rewrite evidence, or edit another slice/worktree | Forbidden without new explicit authority |

No merge, issue closure, tag, or release is authorized by this kickoff.

## 9. Final response status language

Report the exact branch HEAD, changed-path base, frozen review target, focused
fixture and mutation exits, family-board mechanical counts, falsification
result, full verify-all result, strict D.6 result, draft PR URL, and lifecycle
phase table.

On strict success, emit exactly:

strict_p3_review_complete

If any required provider seat, mechanical board check, fixture, mutation,
falsification gate, or D.6 gate fails, do not paraphrase success. Emit the
exact failing machine status plus:

i150-token: halted; strict P3 not certified; #150 and #207 remain open; maintainer decision required

Never emit provider_limited_fallback_complete without fresh explicit
maintainer authority.

## 10. Lifecycle ownership / role split

The Meta Orchestrator remains control-plane unless this kickoff explicitly
delegates a named execution role.

The implementation-orchestrator owns the slice lifecycle end-to-end within
the delegated worktree and authority below.

- Meta Orchestrator: owns this kickoff, strict-sequential routing,
  freeze/merge gates, global tracker/ROADMAP/CHANGELOG reconciliation,
  maintainer decisions, and final PR adjudication. It does not implement the
  slice in the shared/root checkout.
- Lifecycle dispatcher/operator and implementation-orchestrator: this one
  fresh Claude-family session owns Phase 0/A, provider preflights, external
  board dispatch, evidence/receipt collection, Phase C, finding fixes,
  required redispatch, post-board falsification, D.6 execution, Phase E,
  branch push, and draft PR.
- Implementation author / fix-author: Claude writes only the bounded
  tokenizer and fixture corrections plus any in-scope D.4 fixes.
- External review / verifier / final-approval seats: fresh Codex/GPT, Gemini
  through AGY, and attested GLM occupy B.1, D.2, and D.5. D.6 is mechanical
  and runs only after their receipts and post-board falsification are green;
  no model self-certifies it.
- Own-family guard: the implementation-orchestrator must not count its own
  family in any review/verifier seat. Claude is absent from every counted
  B.1/D.2/D.5 seat. Reviewer/author overlap is a hard failure. Codex and GPT
  share provider openai and never count as two families/providers.

The implementation-orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat.

When the draft PR is ready or the slice halts, stop and return it to Meta. Do
not begin any later slice before the maintainer resolves this one.
