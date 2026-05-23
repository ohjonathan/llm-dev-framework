---
id: v1-9-5-framework-slice-self-receipting-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.9.5
source_release: v1.9.4
source_prompt: docs/handoffs/2026-05-23-v1-9-4-dispatch-lookup-and-self-receipts-orchestrator-prompt.md
issues: []
---

# v1.9.5 Framework-Slice Self-Receipting Orchestrator Prompt (Continuation)

This prompt is the continuation of the v1.9.4 orchestrator prompt
([docs/handoffs/2026-05-23-v1-9-4-dispatch-lookup-and-self-receipts-orchestrator-prompt.md](2026-05-23-v1-9-4-dispatch-lookup-and-self-receipts-orchestrator-prompt.md))
whose **Scope Split Rule** required splitting framework-slice
self-receipting out of v1.9.4 when any of its split-out criteria
applied. The v1.9.4 Phase A judged that three criteria applied:

1. self-receipting needs new lifecycle statuses (orchestrator-authored
   D.3 / D.4 / D.6 are not in the existing strict-P3 receipt model);
2. it requires broad template rewrites (07 / 08 / 15);
3. it cannot be dogfooded honestly in one slice (the slice's own D.2
   codex + D.5 verifier must exist before they can be receipted —
   bootstrapping in-flight creates a chicken-and-egg problem).

Per the v1.9.4 prompt's instruction, v1.9.4 shipped the dispatch lookup
helper alone (renaming itself to `v1.9.4-dispatch-entry-lookup-helper`
manifest / spec / tracker / retro slugs). This prompt is the v1.9.5
slice's authoritative kickoff.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from released main, after the v1.9.4 tag and release:

   ```bash
   git fetch origin --tags
   git checkout main
   git pull --ff-only
   git rev-parse --short HEAD
   git tag -l v1.9.4
   gh release view v1.9.4 --json tagName,url,publishedAt
   ```

3. Create a fresh branch:

   ```bash
   git checkout -b slice/v1.9.5-framework-slice-self-receipting
   ```

4. Inspect existing local dirt. Do not revert unrelated user or scratch
   files. Stage only files that belong to this slice.

## Load First

- `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md` § 10 (the
  v1.9.5 split-out rationale).
- `docs/retros/v1-9-4-dispatch-entry-lookup-helper-retro.md` (whatever
  v1.9.4's retro says about what self-receipting needs).
- `manifest/v1.9.3-fallback-hash-binding.yaml` — example of a
  framework-slice manifest WITHOUT `lifecycle_receipt_inventory_path`
  (the gap this slice closes).
- `manifest/lifecycle-receipt-inventory.schema.yaml` — current receipt
  schema. Phase A must decide whether self-receipting fits unchanged or
  needs a schema bump (v3?).
- `manifest/deliverable-manifest.schema.yaml` — top-level manifest schema
  to widen.
- `scripts/verify-lifecycle.sh` — the verifier whose `review_pending`
  discharge cascade the slice must extend.
- `examples/v1_8-fallback-fixtures/` — fixture pattern for
  framework-slice-style receipts.
- `manifest/issue-5-lifecycle-receipts.yaml` and
  `review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml` — the
  canonical strict-P3 receipt-inventory example.
- `templates/00-orchestrator-runbook.md`
- `templates/02-phase-dispatch-handoff.md`
- `templates/07-final-approval-gate.md`
- `templates/08-retrospective.md`
- `templates/15-verifier.md`

Also inspect current issue states:

```bash
gh issue view 26 --json number,title,state,url,updatedAt
gh issue view 27 --json number,title,state,url,updatedAt
gh issue view 28 --json number,title,state,url,updatedAt
gh pr view 34 --json number,state,mergedAt,mergeCommit,url
```

Expected context (carried from v1.9.4):

- #28 was closed by v1.9.3 — historical context only.
- #26 and #27 stay deferred to v1.10.0 unless the maintainer explicitly
  expands this slice.

## Mode And Authority

- Deliverable ID: `v1-9-5-framework-slice-self-receipting`
- Target release: `v1.9.5`
- Branch: `slice/v1.9.5-framework-slice-self-receipting`
- Mode: framework lifecycle
- Merge authority: `recommendation_only`

## Phase A questions to answer before implementation

These are the six questions the v1.9.4 prompt listed under "Workstream
B: Phase A Questions To Answer". v1.9.5 Phase A MUST produce written
answers for each before any implementation lands.

1. **Receipt tuple set.** What exact receipt tuples does a framework-
   slice manifest need? B.1 + D.2 + D.5 only? Or a framework-slice-
   specific subset (e.g., add a category for orchestrator-authored
   D.3 / D.4 / D.6)?
2. **Reuse vs. new evidence mode.** Does the convention reuse the
   existing `provider_limited_fallback` evidence mode, or does it only
   make existing provider-limited evidence ingestible by the verifier?
3. **Orchestrator artifact representation.** How are orchestrator-
   authored D.3 / D.4 / D.6 artifacts represented, if at all? Are they
   receipts, gate prerequisites, or neither?
4. **Schema change scope.** Is a schema change required, or can the
   existing `lifecycle_receipt_inventory_path` and receipt categories
   express the convention?
5. **Template scope.** Does this require changes to templates 07 / 08 /
   15, or only docs / specs?
6. **Minimum fixture.** What is the minimum fixture that proves a
   framework-slice manifest no longer exits `review_pending` when it
   has complete self-receipts?

## Acceptance criteria for the proof fixture

The v1.9.4 prompt's "Required Tests If In Scope" carry forward verbatim
as the v1.9.5 minimum:

1. **Self-receipted provider-limited framework slice passes.** A
   manifest declaring framework-slice assignments and
   `lifecycle_receipt_inventory_path` whose receipts point at real
   fixture artifacts with correct hashes makes
   `verify-lifecycle.sh --mode provider-limited-fallback` exit 0 with an
   existing honest status.
2. **No inventory remains `review_pending`.** A matching framework-
   slice manifest WITHOUT `lifecycle_receipt_inventory_path` still
   exits non-zero with `status=review_pending`.
3. **Self-receipts cannot certify strict-P3 when families overlap.** A
   same-family D.5 verifier remains non-strict unless strict-P3 rules
   are actually satisfied.
4. **Bad self-receipt hashes fail.** Mutating a self-receipt artifact
   hash must fail.
5. **D.6 wording becomes mechanically backed.** Add or update a D.6
   gate fixture if the convention changes final-approval language.

Wire these into `scripts/verify-all.sh`.

## Dogfooding guidance

If Phase A judges that v1.9.5 can dogfood self-receipting on its own
slice, do so honestly. The dogfood must use receipts generated from
real D.2 / D.5 artifacts produced during v1.9.5 — never backfill fake
receipts for v1.9.3 / v1.9.4 / earlier slices.

If dogfooding is not honest in this run (e.g., codex D.2 still requires
operator-execution due to the v1.9.3 sandbox-classifier blockage), use
fixtures only; document the dogfooding gap in the v1.9.5 retro and
queue it for v1.9.6 or v1.10.0.

## Guardrails (carried from v1.9.4)

- Do not weaken strict-P3.
- Do not use `--skip-dispatch-verification` for new regression cases.
- Preserve all v1.8 / v1.9.3 / v1.9.4 fixtures.
- Do not touch `scripts/verify-family-dispatch.sh`.
- If a new schema enum value is added, update:
  - `manifest/deliverable-manifest.schema.yaml`
  - `manifest/lifecycle-receipt-inventory.schema.yaml` (if receipt
    schema bumps to v3)
  - `CHANGELOG.md`
  - `README.md`
  - `ROADMAP.md`
  - `framework.md`
  - `scripts/verify-version-bump.sh` if logic needs changes.

## Release And Closure

Do not close #26 or #27 in this slice. They remain v1.10.0 candidates
unless the maintainer explicitly changes scope.

#28 was closed by v1.9.3 — historical context only.

At D.6:

- state whether strict-P3 is certified;
- state whether provider-limited fallback is certified for self-
  receipted framework slices;
- state which framework-slice convention questions are resolved vs.
  still open;
- list maintainer-deferred release actions separately from agent
  actions.
