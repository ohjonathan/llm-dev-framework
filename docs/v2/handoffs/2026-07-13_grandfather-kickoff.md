# Grandfathered Verifier Compatibility (#149 + #153) — Kickoff

You are one **fresh Claude-family implementation-orchestrator session**. Own
the `grandfather` slice in the dedicated worktree named below. Activate Ontos
first. Do not resume, edit, dispatch, or merge the terminal i205, gem-retire,
i127, i198-readj, or i198-remediation worktrees, and do not start `i150-token`
or any later backlog slice.

This is the sole active slice under the maintainer's strict-sequential ruling.
The author family is Claude. Every counted B.1, D.2, or D.5 seat therefore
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

The controlling authority is the Post-v2.0.2 backlog-close plan, the
maintainer's 2026-07-12 strict-sequential ruling, the maintainer's 2026-07-13
i198-remediation deferral, and shared-control commit
`bc02fe2f8012019e35b6456e46e55639445cdc3a`. Because this slice starts from
`origin/main`, read the authoritative tracker directly from the shared control
checkout at:

`/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/trackers/post-v2.0.1-sequencing-roadmap.md`

The tracker records `i198-remediation: maintainer_deferred` and advances the
single-slice gate to Move 3 `grandfather`. No second slice, design lane, or
review board may overlap this one.

After activation, read these inputs in order:

1. `AGENTS.md`, `Ontos_Context_Map.md`, and this kickoff.
2. The authoritative shared-control tracker above, especially the strict
   sequential ruling, the #149/#153 register rows, the Move-2 substrate
   finding, and the Move-3 `grandfather` row.
3. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
4. GitHub issues #149 and #153, including #153's 2026-07-09 urgency comment;
   the local doctrinal records in `CHANGELOG.md` lines naming those known
   limitations; `ROADMAP.md`; `docs/v2/handoffs/2026-07-03_wave-2-closure-report.md`;
   and `docs/v2/retros/v2-wave-2-retrospective.md`.
5. The #145/G1 precedent:
   `manifest/redaction-at-rest-exemptions.yaml`,
   `scripts/_lib/route_redaction.py`,
   `examples/v2-wave2-rp4-at-rest-exemption-fixture.py`, and
   `examples/v2-wave2-rp4-at-rest-registry-closed-set-fixture.py`.
6. The production and historical witness surfaces named in the Phase-0
   charter below, including `manifest/v2-wave1-RP4.yaml` and all three
   `v2-wave1-RP4` dispatch bundles.
7. `docs/review-board-archival-policy.md` and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

Every pre-existing `v2-wave1-RP4` manifest, intent, result, receipt, review,
prompt, raw capture, stderr sidecar, and route-attestation sidecar is immutable
historical evidence. Do not edit, restamp, normalize, copy over, or append to
those files.

The Meta Orchestrator lints this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_grandfather-kickoff.md
```

## Worktree Isolation

Shared/root checkout:
`/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta/control-plane
only. Do not implement, dispatch a board, rebase, push, or run lifecycle
verification there. Preserve its unrelated untracked files.

Dedicated slice worktree:
`/Users/jonathanoh/Developer/workspaces/wt-grandfather` on branch
`codex/grandfather`. The branch is created from exact `origin/main`
`5bdace4daf36ddb510cca20c65209dafc80f41fd`; the route message supplies the
exact kickoff-only branch commit. The exact changed-path base is
`5bdace4daf36ddb510cca20c65209dafc80f41fd`.

If the worktree is missing and the branch does not yet exist, run from the
shared/root checkout only:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-grandfather -b codex/grandfather 5bdace4daf36ddb510cca20c65209dafc80f41fd
```

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those operations
are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push, or lifecycle verification, run in the dedicated worktree:

```bash
git status --short --branch
test "$(git branch --show-current)" = "codex/grandfather"
git merge-base --is-ancestor origin/main HEAD
```

Confirm the expected branch and HEAD before proceeding. Before push, fetch and
repeat the ancestry/status checks. If `origin/main` advances after a review
target is frozen, do not rebase or merge blindly: first determine whether a
governed blob changed. Any governed-surface drift invalidates target-bound
concurrence. Never force-push without new explicit authority. Lock files are
secondary coordination aids; the dedicated worktree is the concurrency
boundary.

## 1. Deliverable id

deliverable_id: `grandfather`

Create `manifests/grandfather.yaml` with
`manifest_version: "2.1.0"`. Record Claude as the deliverable author family
and implementation-orchestrator family. Record Codex/GPT, Gemini via AGY, and
attested GLM as the only counted non-author families.

## 2. User goal

Restore truthful backward compatibility for frozen historical verifier
evidence without weakening any rule for new evidence. The strict lifecycle
arbiter must honor the existing hash-pinned redaction exemptions at the same
three committed-file re-scan boundaries as the family-dispatch arbiter, and
R30-B must admit only the three exact pre-rule GLM `worker_file` result rows
through a separate hash-pinned, closed-set registry. Historical registered
bytes must pass unchanged; edited, copied, unregistered, malformed, or
post-cutoff equivalents must still fail. Complete the full strict-P3 lifecycle
and return a draft PR with exact machine status so the maintainer can decide
merge and later closure of #149 and #153.

## Phase 0 fresh-scope charter

### Baseline witnesses (record before edits)

At the routed base, preserve first-hand baseline results in the slice tracker
or Phase-A spec:

- `bash scripts/verify-lifecycle.sh manifest/v2-wave1-RP4.yaml --mode strict-p3`
  exits 1 with 68 issues: 62 `route-redaction`, three
  `dispatch-verify-failed`, and three `dispatch-verifier-output` groups.
- Each of the B.1, D.2, and D.5 manifest-aware family-dispatch checks exits 1
  on exactly the corresponding historical GLM row because R30-B rejects
  `artifact_source: worker_file`.
- The three exact historical result-file hashes at the routed base are:
  `297223699a6db8ccd02839ea48bea2913993672446b0e165439bc1afb081ad27`
  (`v2-wave1-RP4-B.1-dispatch-result.yaml`),
  `57c40a6abbcf9e40b28d62549f8b416b0b804df77b8ae41430061b3e5ff58dd9`
  (`v2-wave1-RP4-dispatch-result.yaml`), and
  `04a6edd67e8a2253637d6dc10eea00c607fa8c778f1fd667799b32228de760fa`
  (`v2-wave1-RP4-D.5-dispatch-result.yaml`).

These are defect witnesses, not evidence for this new lifecycle. Re-run them
first-hand; do not merely copy the numbers into the tracker.

### #153 — lifecycle committed-file re-scan parity

`scripts/verify-lifecycle.sh` imports `scan_text_for_secrets` from
`scripts/_lib/route_redaction.py` and calls it directly at its three
receipt-bound committed-file re-scan sites:

1. output artifact after `output_artifact_sha256` matches;
2. transcript/log after the referenced file is resolved; and
3. optional stderr after `stderr_sha256` matches.

Route all three sites through the existing
`route_redaction.scan_committed_artifact` entry point. Pass the canonical
repo-relative path, the decoded content, the current diagnostic label, the
detected adopter/repository root as `bundle_root`, and the existing
`allowed_high_entropy_tokens`. Keep each call behind its existing file and
hash integrity gates. Do not add a fourth exemption entry point and do not
consult the registry before integrity validation.

The existing redaction registry and its exact 13-entry closed-set pin are
read-only witnesses for this slice. Do not add, remove, rehash, or restamp an
entry. Preserve these invariants verbatim in the spec and code comments:

- **AT-REST-ONLY:** only committed historical artifact re-validation may
  consult the registry; capture-time dispatch scanning, cache/run-state
  persistence, and all new evidence remain on the ordinary scanner.
- **VOID-ON-EDIT:** any byte change misses the pinned hash and fails; the
  registry is not an integrity primitive and never overrides the receipt's
  raw-byte hash binding.
- **NO RESTAMP:** historical artifacts and receipts remain byte-for-byte
  unchanged.

The integration witness
`bash scripts/verify-lifecycle.sh manifest/v2-wave1-RP4.yaml --mode strict-p3`
must become green only after both #153 and #149 are correctly implemented.
An edited registered artifact, the same bytes at an unregistered path, and a
new secret-shaped artifact must still fail the lifecycle re-scan.

### #149 — separate R30-B historical-result registry

Do **not** implement the issue's loose version/cutoff alternative. Add a
separate registry at:

`manifest/r30b-worker-file-exemptions.yaml`

The registry is security-relevant and closed-set. It contains exactly three
entries, one for each known pre-#120 GLM row:

- `v2-wave1-RP4-B.1-glm-peer` in
  `review-board/v2-wave1-RP4-B.1-dispatch-result.yaml`;
- `v2-wave1-RP4-D.2-glm-peer` in
  `review-board/v2-wave1-RP4-dispatch-result.yaml`; and
- `v2-wave1-RP4-D.5-glm-verifier` in
  `review-board/v2-wave1-RP4-D.5-dispatch-result.yaml`.

Each entry must bind at minimum the canonical repo-relative result path, the
raw result-file SHA-256, and the exact dispatch ID. It may also freeze the
expected family/CLI/source literals, but it must never use only a manifest
version, date, tag, commit-age test, directory prefix, family-wide exception,
or substring match. The R30-B exemption is eligible only when all of these are
true:

- the current check is the manifest-aware R30-B committed-result validation;
- the result is completed and would otherwise fail only because a must-capture
  `glm` + `opencode` row records exact `artifact_source: worker_file`;
- the canonical path, whole-file raw SHA-256, and dispatch ID equal one exact
  registry entry; and
- every ordinary intent/result/artifact/receipt/hash/trust check remains green.

A missing, malformed, duplicate, path-traversing, or mismatched registry must
fail closed to **no exemption**. The mechanism must not excuse a missing
`artifact_source`, another family or CLI, another R30-B error, an edited result
file, copied bytes at another path, an added fourth entry, or any new/post-rule
GLM `worker_file` row. The producer and capture-time paths never consult this
registry. No existing manifest, result, receipt, or sidecar may be edited.

Add an independent closed-set drift fixture which freezes exact set and exact
count (three). Any addition, removal, path/ID/hash change, duplicate, or schema
shape drift must fail until that fixture itself receives a reviewed change.

### Mandatory deterministic fixture matrix

Use production entry points or their exact production boundary. A copied
test-only oracle is not sufficient. Add these dedicated fixtures unless an
equally narrow existing fixture is extended and the manifest/spec record the
replacement explicitly:

- `examples/grandfather-lifecycle-rescan-fixture.py`
- `examples/grandfather-r30b-worker-file-fixture.py`
- `examples/grandfather-r30b-registry-closed-set-fixture.py`

Together they must prove:

1. the registered historical Wave-1 RP4 bytes pass unchanged through both
   `verify-family-dispatch --require-complete --manifest` and
   `verify-lifecycle --mode strict-p3`;
2. editing any registered artifact/result voids its exemption and fails;
3. identical bytes/content at an unregistered path fail;
4. an unregistered fourth/post-rule GLM OpenCode `worker_file` row fails
   R30-B;
5. missing/malformed registry input never becomes a broad skip;
6. capture-time `scan_text_for_secrets` still flags exempt-shaped content;
7. the existing 13-entry redaction registry and its closed-set fixture remain
   unchanged and green; and
8. every historical witness file is byte-identical to the routed base.

Mutation-test both new production boundaries. Replacing any one lifecycle
call back with `scan_text_for_secrets` must make the lifecycle fixture fail.
Disabling the new R30-B registry lookup must make the historical positive fail;
broadening it to an unregistered fourth row must make the negative fail.

### Exact governed implementation surface

- `scripts/verify-lifecycle.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/_lib/route_redaction.py` (only to align the existing
  `scan_committed_artifact` caller documentation/adapter contract with both
  certification arbiters; `scan_text_for_secrets` behavior stays frozen)
- `manifest/r30b-worker-file-exemptions.yaml` (new)
- `examples/grandfather-lifecycle-rescan-fixture.py` (new)
- `examples/grandfather-r30b-worker-file-fixture.py` (new)
- `examples/grandfather-r30b-registry-closed-set-fixture.py` (new)
- `scripts/verify-all.sh` (sequential registration only)

`manifest/redaction-at-rest-exemptions.yaml`, both existing Wave-2 at-rest
fixtures, `manifest/v2-wave1-RP4.yaml`, and all `review-board/v2-wave1-RP4*`
paths are read-only regression witnesses. In `route_redaction.py`, do not
change scanner algorithms, exemption loading semantics, or the existing
registry; only keep the already-public committed-artifact entry point and its
caller documentation truthful. If implementation truly requires a new shared
helper file rather than a verifier-local closed-set loader, stop as
`scope-violation` and present the exact proposed path and reason; do not widen
the surface silently.

### Exact lifecycle write surface

- `docs/v2/handoffs/2026-07-13_grandfather-kickoff.md` (frozen Meta input;
  byte-identical to the routed kickoff commit)
- `manifests/grandfather.yaml`
- `docs/specs/grandfather-spec.md`
- `docs/trackers/grandfather.md`
- `docs/reviews/grandfather-*.md`
- `docs/retros/grandfather-retro.md`
- `docs/logs/2026-07-13_grandfather.md`
- `review-board/grandfather/**`
- `review-board/.prompts/grandfather-*`
- `review-board/.raw/grandfather-*`
- `review-board/.route-attestation/grandfather-*`

The manifest allowlist must cover only those lifecycle paths and the exact
governed implementation surface above. Nonempty
`scope.allowed_path_patterns` and `scope.cleanliness` are mandatory.

### Explicit exclusions

Do not weaken or rename R30-B, alter its wrapper-capture allowlist, make
`worker_file` generally valid for OpenCode, add a version/date cutoff, change
`manifest_version` semantics, edit `strict_p3_core`, change provider/trust
equivalence, expand artifact-source enums, change receipt schemas, touch
capture-time sanitization, or add redaction exemptions. Do not modify any
historical evidence byte. Do not absorb i198-remediation, #150/#207, or any
later backlog item.

Do not edit `ROADMAP.md`, `CHANGELOG.md`, the global sequencing tracker,
release metadata, issue state, or PR state from the slice session. The Meta
Orchestrator owns those control-plane surfaces.

## Phase order and evidence discipline

Execute the complete lifecycle in order:

1. Phase 0: create and commit the 2.1.0 manifest and slice tracker.
2. Phase A: create and commit the exact spec/acceptance contract, baseline
   results, immutable historical hash inventory, and target/blob freeze.
3. B.1: after read-only readiness preflights for all three counted providers,
   run one fresh coordinated three-family design wave, verify it mechanically,
   commit all wrapper-owned evidence promptly, and produce canonical B.3.
4. Phase C: implement only the authorized surface and fixtures after B.1
   permits implementation; commit promptly.
5. D.2: run one fresh coordinated three-family code wave against the committed
   Phase-C target, commit evidence, and produce canonical D.3. If blockers are
   preserved, perform D.4 fixes, write the Template-14 fix summary with
   Regression Coverage, and rerun the required fresh scope.
6. D.5: run one fresh coordinated three-family verifier wave against the final
   frozen target and commit evidence.
7. Run post-board falsification after board concurrence and before D.6;
   adjudicate every reproduced blocker and return through D.4 plus the required
   rerun if one is live.
8. Run strict D.6 only after no reproduced blocker remains. Then write Phase E
   retro, tracker closeout, and Ontos session log.
9. Push the branch and open/update one draft PR, then return it to Meta for
   adjudication. Do not merge or close #149/#153.

Do not dispatch a partial wave after a failed readiness preflight. Do not
stitch seats across targets, phases, dates, or batches. Do not substitute an
advisory family. A provider-only failure does not authorize a same-round retry;
preserve it and return to Meta for a maintainer ruling. Finding-driven reruns
after committed D.4 changes follow the framework's normal whole-scope rules.

Because the implementation-orchestrator is Claude, any same-family Claude
B.3/D.3 artifact must declare `self_review: true`, and the manifest must carry
the matching phase-specific `self_review_caveats[]` entry before dispatch.
F34 failure is mechanical failure; never patch or restamp a captured artifact.

## 3. Exact artifact list through Phase E

- Phase 0: `manifests/grandfather.yaml` and
  `docs/trackers/grandfather.md`.
- Phase A: `docs/specs/grandfather-spec.md`, including the baseline defect
  reproduction, exact three-entry R30-B registry contract, immutable witness
  hashes, and the #153 three-call-site contract.
- B.1: fresh target-bound Codex/GPT peer, Gemini/AGY alignment, and attested
  GLM adversarial verdicts; prompts, intent/result files, raw captures, S6a
  sidecars, receipts; and canonical B.3 consolidation.
- Phase C: the two verifier edits, separate registry, three deterministic
  fixtures, and sequential `verify-all.sh` registrations listed above.
- D.2: fresh three-family code verdicts against the committed Phase-C target.
- D.3/D.4: canonical consolidation, reproduced-finding adjudication,
  conditional fixes, and Template-14 fix summary with Regression Coverage.
- D.5: fresh three-family verifier reports against the final frozen target.
- Post-board falsification: a fresh 2.1.0 request and orchestrator
  adjudication after board concurrence and before D.6.
- D.6: `docs/reviews/grandfather-final-approval.md` with strict-P3 gate
  evidence only after every real blocker is closed.
- Phase E: `docs/retros/grandfather-retro.md`,
  `docs/logs/2026-07-13_grandfather.md`, and the terminal slice-tracker row.
  The Meta Orchestrator separately owns shared tracker, ROADMAP, CHANGELOG,
  merge, and issue reconciliation.

Every wrapper-produced prompt, intent, result, artifact, receipt, raw capture,
and S6a sidecar is committed promptly before a later phase. Failed rows are
evidence and are never deleted or overwritten.

## 4. Strict-provider path

This is the only certifying path. Use one fresh coordinated wave per phase and
frozen target. The counted roster is exactly:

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
XDG data/state paths, serialized `/tmp/llm-dev-glm-dispatch.lock` mutex
ownership, same-capture S6a live-probe sidecar, and pre-transmission
route-redaction scans. The literal/provider/attestation fields must agree
across prompt, intent, result, receipt, and sidecar.

For every counted seat, create one intent and one result, use a fresh dispatch
ID, pass `--append-receipt`, `--phase`, `--template-id`, and
`--template-version`, and immediately run
`scripts/verify-family-dispatch.sh --require-complete`. Every counted verdict
starts with valid F35 frontmatter at byte zero and contains an ATX H1 plus
literal `## Verdict`. Prompts may name the governed attack surfaces and
commands, but must not embed prior model findings, conclusions, or expected
verdicts. A claims packet is not a direct-run review.

After B.1, D.2, and D.5 all have three real countable seats, run post-board
falsification before D.6, then:

```bash
bash scripts/verify-falsification-loop.sh --manifest manifests/grandfather.yaml --stage post_board
bash scripts/verify-lifecycle.sh --mode strict-p3 manifests/grandfather.yaml
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/grandfather.yaml --artifact docs/reviews/grandfather-final-approval.md
```

The only successful final-status string is exactly
`strict_p3_review_complete`. Do not emit it without all three real counted
families in B.1, D.2, and D.5, a green post-board falsification gate, the
historical positive and new-negative fixtures, and a green strict D.6 gate.

## 5. Provider-limited fallback path

Provider-limited fallback is forbidden for `grandfather`. Do not add fallback
declarations, fallback receipts, blocked-family exceptions, reduced rosters,
substitutions, or advisory models to counted evidence. The literal
`provider_limited_fallback_complete` must never be emitted for this slice.

If any counted family is unavailable or a wave is mechanically incomplete,
preserve the exact evidence, withhold downstream phases, and return to Meta for
a maintainer decision. Do not continue to D.6 or Phase E under fallback labels;
there is no fallback completion path for #149/#153.

## 6. Stop-only path

Stop-only means a required work prerequisite is missing or one of the narrow
integrity/authority failures below is present; ordinary implementation
difficulty is not a stop condition.

Stop and record a Template-00 class for any of:

- `input-missing`: a required governed file or controlling authority cannot be
  read;
- `historical-integrity`: any required fix would edit/restamp a frozen witness;
- `scope-violation`: the fix requires a path or behavior outside the charter;
- `spec-defect`: the exact closed-set/void-on-edit contract is contradictory;
- `framework-defect`: correctness requires weakening `strict_p3_core`, trust,
  receipt integrity, or capture-time redaction;
- `capability-mismatch`: the board cannot field three real non-author seats;
- `tool-gap`: a required local validation tool is genuinely unavailable;
- `process-substitution`: a counted provider/family/CLI would be replaced; or
- `circuit-breaker`: the framework's same-tuple halt limit fires.

Provider unavailability does not route to fallback for this slice. Preserve
evidence and report the exact phase, provider, target, command, and machine
status. No success string is permitted on a stop-only path.

## 7. Validation commands

At minimum, run from the dedicated worktree and record exact exits:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_grandfather-kickoff.md
bash -n scripts/verify-lifecycle.sh
bash -n scripts/verify-family-dispatch.sh
python3 -m py_compile scripts/_lib/route_redaction.py
python3 -m py_compile examples/grandfather-lifecycle-rescan-fixture.py examples/grandfather-r30b-worker-file-fixture.py examples/grandfather-r30b-registry-closed-set-fixture.py
python3 examples/grandfather-lifecycle-rescan-fixture.py
python3 examples/grandfather-r30b-worker-file-fixture.py
python3 examples/grandfather-r30b-registry-closed-set-fixture.py
python3 examples/v2-wave2-rp4-at-rest-exemption-fixture.py
python3 examples/v2-wave2-rp4-at-rest-registry-closed-set-fixture.py
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifest/v2-wave1-RP4.yaml --intent review-board/v2-wave1-RP4-B.1-dispatch-intent.yaml --result review-board/v2-wave1-RP4-B.1-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifest/v2-wave1-RP4.yaml --intent review-board/v2-wave1-RP4-dispatch-intent.yaml --result review-board/v2-wave1-RP4-dispatch-result.yaml
bash scripts/verify-family-dispatch.sh --require-complete --adopter-root "$PWD" --manifest manifest/v2-wave1-RP4.yaml --intent review-board/v2-wave1-RP4-D.5-dispatch-intent.yaml --result review-board/v2-wave1-RP4-D.5-dispatch-result.yaml
bash scripts/verify-lifecycle.sh manifest/v2-wave1-RP4.yaml --mode strict-p3
bash scripts/verify-schema.sh --manifest manifests/grandfather.yaml
bash scripts/verify-p3.sh --manifest manifests/grandfather.yaml
scripts/llm-dev review-seats --check manifests/grandfather.yaml
git diff --check 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
bash scripts/verify-changed-path-scope.sh --manifest manifests/grandfather.yaml --base 5bdace4daf36ddb510cca20c65209dafc80f41fd
bash scripts/verify-all.sh
scripts/llm-dev strict-p3-commands manifests/grandfather.yaml
```

Execute the emitted `strict-p3-commands` block as well; merely printing it is
not validation. Before handback, also run:

```bash
git status --short --branch
git diff --check
git diff --name-status 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
```

The tree must contain no untracked lifecycle evidence. A normal opt-in live
probe skip in `verify-all.sh` is not a failure; every non-opt-in verifier must
pass. The historical Wave-1 RP4 lifecycle command must emit exact
`strict_p3_review_complete` after the fix, and all negative fixtures must prove
their guards fire.

## 8. Commit / tag / push / merge / issue-closure policy

Release-action split:

| Action | Authority |
|---|---|
| Commit bounded Phase 0–E artifacts and evidence on `codex/grandfather` | session-authorized; commit code and each board wave promptly |
| Push that branch and open/update one draft PR | session-authorized by the standing cycle plan, after fetch/ancestry/cleanliness checks |
| Mark the PR ready or merge | maintainer-deferred; requires the exact recorded merge authorization |
| Close #149, #153, or any other issue | maintainer-deferred; propose closure only after strict success and merge adjudication |
| Create/push a tag or publish a release | maintainer-deferred and forbidden now |
| Force-push, rewrite historical evidence, or edit another slice/worktree | forbidden without new explicit authority |

No merge, issue closure, tag, or release is authorized by this kickoff.

## 9. Final response status language

Report the exact branch HEAD, changed-path base, frozen review target, fixture
exits, three historical manifest-aware verifier exits, historical lifecycle
status, full `verify-all` result, draft PR URL, and lifecycle phase table.

On strict success, emit exactly:

`strict_p3_review_complete`

If any required provider seat, mechanical board check, fixture, falsification
gate, or D.6 gate fails, do not paraphrase success. Emit the exact failing
machine status plus:

`grandfather: halted; strict P3 not certified; #149 and #153 remain open; maintainer decision required`

Never emit `provider_limited_fallback_complete` for this slice.

## 10. Lifecycle ownership / role split

The Meta Orchestrator remains control-plane unless this kickoff explicitly
delegates a named execution role.

- **Meta Orchestrator:** owns this kickoff, strict-sequential routing,
  freeze/merge gates, global tracker/ROADMAP/CHANGELOG reconciliation,
  maintainer decisions, and final PR adjudication. It stays control-plane and
  does not run the board unless this kickoff explicitly delegates a named
  execution exception.
- **Lifecycle dispatcher/operator and implementation-orchestrator:** this one
  fresh Claude-family session owns the slice lifecycle end-to-end: Phase 0/A,
  deterministic validation, external board dispatch, wrapper evidence and
  receipt collection, Phase C, finding fixes, required redispatch, post-board
  falsification, D.6 execution, Phase E, branch push, and draft PR.
- **Implementation author / fix-author:** Claude writes the bounded verifier,
  registry, and fixture changes plus any D.4 fixes.
- **External review / verifier / final-approval seats:** fresh Codex/GPT,
  Gemini via AGY, and
  attested GLM occupy B.1/D.2/D.5. D.6 is mechanical, executed by the lifecycle
  operator only after their receipts and post-board falsification are green; no
  model self-certifies it.
- **Own-family guard:** the implementation-orchestrator must not count its own
  family in any review/verifier seat. Claude is absent from every counted
  B.1/D.2/D.5 seat. Reviewer/author overlap is a hard failure. Codex and GPT
  share provider `openai` and never count as two families/providers.

The implementation orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat.

When the draft PR is ready, stop and return it to Meta. Do not begin
`i150-token` or any later slice before the maintainer resolves this PR.
