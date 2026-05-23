---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.2-codex-alignment
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.2
role: alignment
family: codex
status: completed
evidence_labels_used: [direct-run]
---

# D.2 Review — v1.9.1 Provider-Limited Fallback Verifier Repair (codex, alignment lens)

This is the alignment-lens slice of a single-family three-role review pass run via `codex exec` against the current branch.

## Summary

Reject: spec adherence drift in the no-reason predicate and recovery sub-class wiring.

## Alignment review (doctrine + spec adherence)

The implementation does not match the spec's `external-cli -> non-CLI fallback requires fallback_reason` rule. The fixture also encodes the negative case as `external-cli -> external-cli`, so it does not protect the promised invariant.

No schema enum widening was made in `verify-family-dispatch.sh`, which is good. However, the lifecycle check accepts unknown `dispatch_method` values with a `fallback_reason` under an `external-cli` intent, so method canonicalization is still loose inside the new path.

## Findings (alignment lens)

- **F3** (should-fix): The no-reason negative fixture does not exercise the promised bad case. It emits `dispatch_method="external-cli"` instead of a non-CLI fallback method without `fallback_reason`, masking F1. Location: `examples/v1_8-fallback-fixtures/_build_fixtures.py:1058`, `examples/v1_8-fallback-fixtures/_build_fixtures.py:1068`.
- **F5** (should-fix): Promised recovery sub-classes are not wired through to the diagnostics the new fixtures produce. Missing dispatch result reports `missing-dispatch-result`/`true-no-evidence`; output-hash reports legacy `hash-mismatch`; the transcript fixture is path-missing rather than hash-mismatch. Either the diagnostics need to fire the new fallback-specific recovery class, or the spec and fixture names need to be honest about reusing legacy diagnostics. Location: `scripts/verify-lifecycle.sh:1996`, `scripts/verify-lifecycle.sh:2175`, `scripts/verify-lifecycle.sh:1835`, `scripts/verify-lifecycle.sh:1887`.

## Verdict

reject (alignment); see D.4 fix summary.
