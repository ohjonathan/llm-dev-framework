---
id: i205-d2-r11-maintainer-amendment
deliverable_id: i205-sboxfs
phase: D.2
role: meta-orchestrator
family: codex
status: completed
---

# D.2 Round-11 maintainer amendment

## Machine state

- Authorization state: `authorized`
- Authorized round: `D.2 Round 11 only`
- Frozen target: `3849a742477177e721eac0971a94c9e8f36f821f`
- Authorized wave: `one fresh coordinated three-family wave`
- Provider-limited fallback: `not authorized`
- Merge, issue closure, tag, and release: `not authorized`

## Exact control effect

The maintainer amended the i205 completion kickoff on 2026-07-13. Codex must
run the full deterministic fixture. Gemini/AGY and GLM may instead run a
closed set of bounded, commit-scoped, frozen-target-bound direct checks and
may count as direct-run seats only when every amended check succeeds and the
persisted lifecycle artifacts are truthful and mechanically valid.

Round-11 prompts may name these attack surfaces without supplying any prior
finding, conclusion, or expected verdict:

1. signal arrival between capture-stable and first persistence;
2. protected/XDG environment-key collisions;
3. runtime-root identity replacement during final cleanup; and
4. helper-boundary environment overrides.

This authorization creates exactly one fresh coordinated Round-11 wave. It
does not authorize a same-wave retry, cross-round stitching, an evidence-only
Round 12, or mutation of prior evidence.

## Transition rule

If Round 11 yields three mechanically complete and countable direct-run seats,
the slice continues through normal D.3/D.4 and the remaining lifecycle. A
truthful Request-changes verdict is countable and must be adjudicated in D.3;
an accepted product blocker follows the normal D.4 and post-fix review loop.

If the Round-11 mechanical gate is incomplete or fewer than three seats are
countable, issue #205 must be recorded as `maintainer_deferred` and remain
open. No further evidence-only retry may be routed, and sequential execution
advances to `gem-retire`.

## Preserved boundaries

- The Round-10 capability-mismatch halt remains an accurate historical record
  of the pre-amendment contract and observed route.
- B.1 Round 8 remains certified and immutable.
- D.2 Rounds 1–10 remain immutable and non-certifying.
- No provider-limited fallback, merge, issue closure, tag, or release is
  authorized.
