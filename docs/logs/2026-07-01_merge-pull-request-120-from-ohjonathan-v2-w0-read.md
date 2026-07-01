---
id: log_20260701_merge-pull-request-120-from-ohjonathan-v2-w0-read
type: log
status: active
event_type: v2-artifact-library-proposal
source: cli
branch: codex/v2-artifact-library-proposal
created: 2026-07-01
---

# V2 Artifact Library proposal

## Goal

Register Artifact Library as a docs-only V2 proposal slice (`V2-I95`) so
artifact accelerators can be implemented later as thin, non-gating templates
for repetitive model-authored outputs.

## Key Decisions

- Added a proposal-only slice rather than implementing the first accelerator
  templates in this PR.
- Scoped the first future tranche to the GitHub boundary six: PR description,
  PR review comment, review response matrix, issue intake, issue closeout, and
  changelog entry.
- Kept `V2-I95` outside lifecycle certification: accelerators must declare
  `lifecycle_effect: none` and must not create evidence, certify review, claim
  strict-P3 evidence, or authorize release actions.
- Recorded the proposal PR itself as the execution handle until a dedicated
  GitHub issue exists.

## Alternatives Considered

- Folding Artifact Library into `V2-I94` handoff-template state. Rejected
  because adapter artifacts are broader than handoff state and should not
  overload route-state carryover work.
- Folding Artifact Library into `V2-I90` retro-shaped artifact work. Rejected
  because non-gating adapters should not be coupled to the verdict-shape fix.
- Shipping the first six accelerator templates in this PR. Deferred so this PR
  remains a proposal/tracker wiring change only.

## Impacts

- Adds `docs/v2/artifact-library-proposal.md`.
- Wires the proposal into `docs/v2/README.md` and
  `docs/v2/trackers/implementation.md`.
- Does not add `templates/artifacts/` or any accelerator template files.
- Does not modify lifecycle templates `00` through `24`, strict-P3 semantics,
  D.6 gates, receipt semantics, or release authority.

## Testing

- `git diff --check` passed.
- `rg -n "V2-I95|Artifact Library|artifact accelerator" docs/v2 docs/v2/trackers/implementation.md` found the expected proposal/tracker references.
- `rg -n "lifecycle_effect: none|strict-P3|release authority" docs/v2/artifact-library-proposal.md` found the boundary language.
- `find templates -path 'templates/artifacts*' -print` returned no files,
  confirming the proposal-only PR did not add accelerator templates.
- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-portability.sh` passed.
- `bash scripts/verify-all.sh` ran to completion but failed on the known
  environment-sensitive live probe
  `model-routing-neuralwatt-opencode-live-probe.py` with
  `malformed-output`; deterministic fixtures around this docs change passed.
