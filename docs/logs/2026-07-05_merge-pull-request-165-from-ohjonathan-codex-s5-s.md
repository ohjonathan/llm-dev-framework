---
id: log_20260705_merge-pull-request-165-from-ohjonathan-codex-s5-s
type: log
status: active
event_type: post-spine-backlog-implementation
source: cli
branch: codex/post-spine-backlog-implementation
created: 2026-07-05
---

# Post-Spine Backlog Implementation

## Goal

Implement the approved post-spine backlog plan without pulling C5 authority
flip, #66 signing, full LCP/FSM runtime, full 1M bakeoff, or standalone #124
into V2 close-critical scope.

## Key Decisions

- Treat Wave 4 close as C4 Board E -> Phase E retro -> tracker/CHANGELOG/ROADMAP
  closeout; keep backlog items post-spine.
- Grandfather historical verifier receipts only through pinned, at-rest
  mechanisms: #153 reuses the `verify-family-dispatch` exemption path inside
  `verify-lifecycle`; #149 era-gates R30-B for pre-cutoff receipts only.
- Implement #87 as route-derived `prompt_shape` from effective route capability,
  evidence cap, and time budget rather than a manual lean-prompt flag.
- Keep #124 folded into S2/RP-3 unless a concrete post-RP-3 gap is found.

## Alternatives Considered

- Did not add signing APIs for #66; left signing design-only.
- Did not implement C5 scheduling authority flip; it remains after C4 proof and
  strict-P3-capable authorization.
- Did not build full LCP/FSM runtime or #126 production-path gate; both remain
  design-first post-spine work.

## Impacts

- Added `scripts/llm-dev init-permissions` and a narrow Claude permissions
  template.
- Added `dispatch-family-review.sh --timeout <duration>` with process-group
  timeout handling and advisory duration telemetry.
- Added raw sqlite defense-in-isolation lint, artifact-library lint, Artifact
  Library templates, EH-9 fixture coverage, and EH-12 light fixture-runner
  ergonomics.
- Updated v2 and engineering-health trackers to remove stale Wave 2/3 open
  state and mark folded/deferred work explicitly.

## Testing

- Focused fixtures passed: grep-code-only comment-aware, strip-comments
  invariant, R30-B, route-resolver #87, defense-in-isolation, init-permissions,
  dispatch-timeout, artifact-library, strict-P3 attestation append receipt, and
  historical Wave-1 RP4 lifecycle grandfathering.
- `bash -n`, Python compile checks, `git diff --check`, and
  `verify-shellcheck.sh` passed.
- `bash scripts/verify-all.sh` was rerun after fixes. Current tree has one
  non-green: the known operator-local
  `model-routing-neuralwatt-opencode-live-probe.py` local-cli-error. Branch
  checks passed.
