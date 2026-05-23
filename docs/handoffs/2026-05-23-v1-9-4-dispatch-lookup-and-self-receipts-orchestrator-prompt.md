---
id: v1-9-4-dispatch-lookup-and-self-receipts-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.9.4
source_release: v1.9.3
source_pr: https://github.com/ohjonathan/llm-dev-framework/pull/34
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/28
  - https://github.com/ohjonathan/llm-dev-framework/issues/26
  - https://github.com/ohjonathan/llm-dev-framework/issues/27
---

# v1.9.4 Dispatch Lookup Helper + Framework-Slice Self-Receipts Orchestrator Prompt

Use this prompt to run the next `llm-dev-framework` implementation slice as a
full lifecycle deliverable. The slice starts from `main` after the v1.9.3 tag
and release. v1.9.3 closed issue #28 by repairing provider-limited fallback
hash-binding and verify-all coverage; this prompt addresses the two v1.9.4
candidates left in the v1.9.3 retro.

Primary candidate:

- **F3-PEER + F2-ADV lookup helper refactor.** Refactor
  `scripts/verify-lifecycle.sh` so strict, expected fallback, and covering
  fallback dispatch-result entry matching all use one shared helper. The helper
  must prefer hash/path-matching entries when multiple `(family, role)` entries
  exist.

Secondary candidate:

- **Framework-slice self-receipting convention.** Define how framework slices
  that run their own D.2/D.5 review-board dispatches can record those artifacts
  in a lifecycle receipt inventory so `verify-lifecycle.sh` can discharge
  `review_pending` natively, rather than relying only on gate prerequisites and
  D.6 prose.

This prompt intentionally includes a split rule. If Phase A shows that
framework-slice self-receipting requires broad schema, template, or doctrine
work, ship the lookup helper as v1.9.4 and write a continuation prompt for
self-receipting as v1.9.5. Do not blur the narrow dispatch-entry correctness
repair with an under-specified lifecycle doctrine change.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Make sure you are starting from released main, not an old slice branch:

   ```bash
   git fetch origin --tags
   git checkout main
   git pull --ff-only
   git rev-parse --short HEAD
   git tag -l v1.9.3
   gh release view v1.9.3 --json tagName,url,publishedAt
   ```

3. Create a fresh branch:

   ```bash
   git checkout -b slice/v1.9.4-dispatch-lookup-self-receipts
   ```

4. Inspect existing local dirt. Do not revert unrelated user or scratch files.
   Stage only files that belong to this slice.

## Load First

Read these before Phase 0:

- `docs/retros/v1-9-3-fallback-hash-binding-retro.md`
- `review-board/v1-9-3-fallback-hash-binding-D.6-orchestrator-gate.md`
- `review-board/v1-9-3-fallback-hash-binding-D.3-verdict.md`
- `review-board/v1-9-3-fallback-hash-binding-D.2-codex-peer.md`
- `review-board/v1-9-3-fallback-hash-binding-D.2-codex-adversarial.md`
- `review-board/v1-9-3-fallback-hash-binding-D.4-fix-summary.md`
- `docs/specs/v1.9.3-fallback-hash-binding-spec.md`
- `docs/specs/v1.8-provider-limited-fallback-spec.md`
- `manifest/v1.9.3-fallback-hash-binding.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `scripts/verify-lifecycle.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-all.sh`
- `examples/v1_8-fallback-fixtures/_build_fixtures.py`
- `manifest/issue-5-lifecycle-receipts.yaml`
- `review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml`
- `templates/00-orchestrator-runbook.md`
- `templates/02-phase-dispatch-handoff.md`
- `templates/07-final-approval-gate.md`
- `templates/08-retrospective.md`
- `templates/15-verifier.md`

Also inspect the current issue states:

```bash
gh issue view 26 --json number,title,state,url,updatedAt
gh issue view 27 --json number,title,state,url,updatedAt
gh issue view 28 --json number,title,state,url,updatedAt
gh pr view 34 --json number,state,mergedAt,mergeCommit,url
gh pr view 31 --json number,state,isDraft,url,updatedAt
```

Expected context:

- #28 should be closed by v1.9.3.
- PR #31 should be closed without merge as superseded.
- #26 and #27 stay deferred to v1.10.0 unless the maintainer explicitly
  expands this slice. Do not pull them into v1.9.4 by accident.

## Mode And Authority

- Deliverable ID: `v1-9-4-dispatch-lookup-self-receipts`
- Target release: `v1.9.4`
- Branch: `slice/v1.9.4-dispatch-lookup-self-receipts`
- Mode: framework lifecycle
- Merge authority: `recommendation_only`
- Certification target: depends on Phase A scope.
  - Lookup-helper-only slice may certify normal framework lifecycle gate
    completion, with strict-P3 not claimed unless real lifecycle receipts prove
    it.
  - If self-receipting is dogfooded, D.6 must report both the gate
    prerequisite status and the actual `verify-lifecycle.sh` result on the
    v1.9.4 manifest.
- Never forge receipts, dispatch results, transcripts, raw logs, hashes, review
  artifacts, issue comments, or release artifacts.

## Scope Split Rule

At the end of Phase A, decide whether this is one slice or two.

Keep both candidates in v1.9.4 only if all are true:

- The lookup helper can be implemented without changing
  `verify-family-dispatch.sh`.
- Self-receipting can be specified as an additive convention using existing
  `lifecycle_receipt_inventory_path` semantics or a very small schema/template
  addition.
- At least one self-receipting fixture can prove the convention without
  inventing synthetic success statuses.
- D.2 can review both surfaces coherently in one pass.

Split self-receipting to v1.9.5 if any are true:

- It needs new lifecycle statuses.
- It changes strict-P3 requirements.
- It requires broad template rewrites.
- It requires migration of old framework slice manifests.
- It cannot be dogfooded honestly in this run.

If split, v1.9.4 scope is only the dispatch lookup helper plus docs that
explain self-receipting is deferred.

## Phase 0 Artifacts

Create:

- `manifest/v1.9.4-dispatch-lookup-self-receipts.yaml`
- `docs/specs/v1.9.4-dispatch-lookup-self-receipts-spec.md`
- `docs/trackers/v1-9-4-dispatch-lookup-self-receipts.md`

Use schema-valid fields only. If you need schema fields that do not exist
(`supersedes`, `supersession` category, richer `regression_guards` with
`id/description/expect`), either add them deliberately in this slice with
schema fixtures, or do not use them.

The manifest gate prerequisites must include:

- `bash scripts/verify-all.sh`
- `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py`
- targeted lookup-helper fixtures
- targeted framework-slice self-receipting fixture only if in scope
- `git diff --check`
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.4-dispatch-lookup-self-receipts.yaml`
- `bash scripts/verify-gate-categories.sh --manifest manifest/v1.9.4-dispatch-lookup-self-receipts.yaml`
- `bash scripts/verify-version-bump.sh`

## Workstream A: Shared Dispatch Entry Matcher

### Problem

v1.9.3 fixed fallback hash-binding, but matching logic remains duplicated and
inconsistent:

- strict receipt entry-binding path: exact dispatch id, then legacy prefix
- expected fallback path: exact dispatch id, then family/role only
- covering fallback path: exact dispatch id, then legacy prefix, then
  family/role only

The v1.9.3 D.2 review preserved two should-fix findings:

- **F3-PEER:** lookup-order inconsistency between expected and covering loops.
- **F2-ADV:** when multiple `(family, role)` entries exist, first-match-wins is
  fragile. The helper should prefer the entry whose prompt/artifact hash/path
  matches the receipt.

### Required Design

Add one helper inside the embedded Python in `scripts/verify-lifecycle.sh`.
Suggested shape:

```python
def match_dispatch_entry(
    result_entries,
    *,
    family,
    role,
    run_id,
    accepted_statuses,
    receipt_prompt_sha=None,
    receipt_artifact_sha=None,
    receipt_artifact_path=None,
    allow_legacy_prefix=True,
    allow_family_role_fallback=True,
):
    ...
```

The helper should:

- derive `expected_dispatch_id` from `run_id` by removing trailing `-<role>`;
- filter only dict entries with matching family and role;
- filter status through the caller-provided accepted status set;
- try exact `dispatch_id == expected_dispatch_id`;
- try legacy prefix fallback when allowed, choosing the longest matching
  dispatch id;
- try `(family, role)` fallback only when allowed;
- when multiple candidates remain in any tier, prefer entries whose normalized
  `prompt_sha256`, `artifact_sha256`, and `artifact_path` basename match the
  receipt side;
- avoid silently choosing a wrong entry when multiple same-tier candidates
  conflict and none hash-match;
- return enough metadata for callers to emit the existing diagnostics without
  inventing a broad new diagnostic vocabulary.

Do not weaken the existing diagnostics. Reuse:

- `dispatch-entry-not-found`
- `dispatch-prompt-hash-mismatch`
- `dispatch-artifact-hash-mismatch`
- `dispatch-artifact-path-mismatch`

You may add a narrow ambiguity diagnostic only if Phase A specifies it and
fixtures prove it.

### Required Tests

Add fixtures that fail or pass for the right reason:

1. **Expected fallback: wrong first, correct second.**
   - Dispatch result has two same `(family, role)` entries.
   - The first has wrong hash/path.
   - The second hash/path matches the receipt.
   - Old first-match behavior would pick wrong or fail inconsistently.
   - New helper must pick the hash-matching entry and pass.

2. **Expected fallback: multiple same `(family, role)` entries, none match.**
   - Must fail with `dispatch-entry-not-found` or the specified ambiguity
     diagnostic.

3. **Covering fallback mirrors expected fallback.**
   - Same candidate shape as above, but the receipt is a covering receipt for a
     blocked strict slot.
   - Expected-loop and covering-loop must choose the same entry under the same
     rules.

4. **Strict receipts preserve strict behavior.**
   - The production strict-P3 issue-5 regression in `verify-all.sh` must still
     pass.

Use `examples/v1_8-fallback-fixtures/_build_fixtures.py` unless Phase A gives a
strong reason to add a new fixture family. Wire the new cases into
`scripts/verify-all.sh`.

## Workstream B: Framework-Slice Self-Receipting Convention

### Problem

v1.9.3 honestly says its D.6 certification is bounded by gate prerequisites and
fixtures. Running:

```bash
bash scripts/verify-lifecycle.sh manifest/v1.9.3-fallback-hash-binding.yaml --mode provider-limited-fallback
```

exits non-zero with `status=review_pending` because the framework slice has no
`lifecycle_receipt_inventory_path`. That is consistent with v1.9.0, v1.9.1
PR #31, and v1.9.2, but it is weaker than the framework should be.

### Desired End State

Define a convention by which a framework slice can:

- declare `lifecycle_receipt_inventory_path` on its own manifest;
- record real D.2 and D.5 review evidence as receipts;
- keep strict-P3 honest when the review mix is not strict;
- allow `verify-lifecycle.sh` to discharge `review_pending` natively when the
  receipt inventory is complete for the declared mode.

Do not backfill fake v1.9.3 receipts. Use fixtures first. Dogfood v1.9.4 only
if the receipts are generated from real artifacts produced during this slice.

### Phase A Questions To Answer

Specify answers before implementation:

- What exact receipt tuples does a framework-slice manifest need: B.1, D.2,
  D.5, or a framework-slice-specific subset?
- Does the convention reuse `provider_limited_fallback_complete`, or does it
  only make existing provider-limited evidence ingestible?
- How are orchestrator-authored D.3/D.4/D.6 artifacts represented, if at all?
- Is a schema change required, or can the existing
  `lifecycle_receipt_inventory_path` and receipt categories express the
  convention?
- Does this require changes to templates 07, 08, 15, or only docs/specs?
- What is the minimum fixture that proves a framework-slice manifest no longer
  exits `review_pending` when it has complete self-receipts?

### Required Tests If In Scope

Add a minimal fixture family, for example under
`examples/framework-slice-self-receipts/`, or reuse lifecycle receipt fixtures
if that stays cleaner.

Required cases:

1. **Self-receipted provider-limited framework slice passes.**
   - Manifest declares framework-slice assignments and
     `lifecycle_receipt_inventory_path`.
   - Receipts point at real fixture artifacts with correct hashes.
   - `verify-lifecycle.sh --mode provider-limited-fallback` exits 0 with an
     existing honest status.

2. **No inventory remains review_pending.**
   - A matching framework-slice manifest without
     `lifecycle_receipt_inventory_path` still exits non-zero with
     `status=review_pending`.

3. **Self-receipts cannot certify strict-P3 when families overlap.**
   - A same-family D.5 verifier remains non-strict unless strict-P3 rules are
     actually satisfied.

4. **Bad self-receipt hashes fail.**
   - Mutating a self-receipt artifact hash must fail.

5. **D.6 wording becomes mechanically backed.**
   - Add or update a D.6 gate fixture if the convention changes final approval
     language.

Wire these into `scripts/verify-all.sh` only if Workstream B is in v1.9.4.

## Phase C Implementation Guardrails

- Keep edits scoped. Do not touch `scripts/verify-family-dispatch.sh` for the
  lookup helper unless Phase A proves it is necessary.
- Do not weaken strict-P3.
- Do not use `--skip-dispatch-verification` for new v1.9.4 regression cases.
- Preserve all v1.8 and v1.9.3 fixtures.
- If a new schema enum value is added, update:
  - `manifest/deliverable-manifest.schema.yaml`
  - `CHANGELOG.md`
  - `README.md`
  - `ROADMAP.md`
  - `framework.md`
  - `scripts/verify-version-bump.sh` expectations only if the script itself
    needs logic changes.
- If Workstream B is split out, record the deferral in CHANGELOG, ROADMAP, the
  v1.9.4 D.6 gate, and the retro.

## Phase D.2 Review Requirements

Dispatch at least three review lenses. If full multi-family dispatch is
blocked, use the same honesty pattern as v1.9.3:

- declare the limitation in manifest self-review caveats;
- preserve all raw prompts/results that exist;
- require at least one adversarial review to run the exploit fixtures directly;
- do not claim strict-P3.

D.2 adversarial must probe:

- a duplicate wrong entry before the correct entry;
- a duplicate wrong entry after the correct entry;
- a correct hash but wrong basename;
- a correct basename but wrong artifact hash;
- a missing artifact hash on the dispatch-result side;
- covering receipt behavior, not only expected receipt behavior;
- strict receipt behavior to ensure no regression in the strict branch.

## Phase D.5 Verification Requirements

D.5 must not merely run the manifest gate commands. It must reproduce the
pre-fix weakness on a pre-v1.9.4 checkout or an intentionally mutated copy:

- Show old lookup selects first same `(family, role)` entry or behaves
  inconsistently between expected and covering paths.
- Show the v1.9.4 helper selects the hash-matching entry or fails closed.
- Show `bash scripts/verify-all.sh` catches the new fixture.
- If Workstream B is in scope, show the self-receipting fixture flips from
  `review_pending` without inventory to an honest non-strict completion with
  complete inventory.

The D.5 artifact must include exact commands and exit codes for the critical
pre-fix and post-fix reproductions.

## Acceptance Checklist

Minimum for lookup-helper-only v1.9.4:

```bash
python3 examples/v1_8-fallback-fixtures/_build_fixtures.py
bash scripts/verify-all.sh
bash scripts/verify-schema.sh --manifest manifest/v1.9.4-dispatch-lookup-self-receipts.yaml
bash scripts/verify-gate-categories.sh --manifest manifest/v1.9.4-dispatch-lookup-self-receipts.yaml
bash scripts/verify-version-bump.sh
git diff --check
```

Plus targeted fixture commands for:

- positive fallback still passes;
- strict mode still refuses fallback evidence;
- duplicate wrong-first/correct-second entry passes by selecting the matching
  entry;
- duplicate same-role/no matching hash fails closed;
- covering fallback mirrors expected fallback;
- issue-5 production strict-P3 still passes inside `verify-all.sh`.

Additional for self-receipting in v1.9.4:

```bash
bash scripts/verify-lifecycle.sh <self-receipted-framework-slice-fixture> --mode provider-limited-fallback
bash scripts/verify-lifecycle.sh <same-fixture-without-inventory> --mode provider-limited-fallback || true
bash scripts/verify-lifecycle.sh <self-receipted-same-family-fixture> --mode strict-p3 || true
```

Expected outcomes must be specified in Phase A and copied into D.6.

## Deliverables

If both workstreams ship:

- `manifest/v1.9.4-dispatch-lookup-self-receipts.yaml`
- `docs/specs/v1.9.4-dispatch-lookup-self-receipts-spec.md`
- `docs/trackers/v1-9-4-dispatch-lookup-self-receipts.md`
- `docs/retros/v1-9-4-dispatch-lookup-self-receipts-retro.md`
- `review-board/v1-9-4-dispatch-lookup-self-receipts-D.*.md`
- implementation and fixtures
- live docs updates

If self-receipting is split:

- use `v1.9.4-dispatch-entry-lookup-helper` naming instead;
- write a separate continuation prompt for self-receipting;
- keep self-receipting out of the implementation diff except for deferral
  notes.

## Release And Closure

Do not close #26 or #27 in this slice. They remain v1.10.0 candidates unless
the maintainer explicitly changes scope.

#28 is already closed by v1.9.3. Reference it only as historical context.

At D.6:

- state whether strict-P3 is certified;
- state whether provider-limited fallback is certified;
- state whether framework-slice self-receipting is implemented or deferred;
- list maintainer-deferred release actions (`git tag v1.9.4`, push tag,
  GitHub release, issue/PR comments) separately from actions performed by the
  agent.

Final response after implementation should include:

- branch name;
- commit hash if committed;
- PR URL if opened;
- certification statement;
- exact test commands and results;
- any deferred items, especially #26/#27 and self-receipting if split.
