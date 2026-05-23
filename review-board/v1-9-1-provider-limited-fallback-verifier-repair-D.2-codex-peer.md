---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.2-codex-peer
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.2
role: peer
family: codex
status: completed
evidence_labels_used: [direct-run]
---

# D.2 Review — v1.9.1 Provider-Limited Fallback Verifier Repair (codex, peer lens)

This is the peer-lens slice of a single-family three-role review pass run via `codex exec` against the current branch. Author family is claude (operator); codex is the non-author reviewer family.

## Summary

Reject: the core fallback consistency check misses the specified bad case, and covering receipts can still skip dispatch provenance.

## Peer review (correctness)

The strict-P3 routing branch is still present and `verify-family-dispatch.sh` is not weakened. I did not find a strict-P3 regression.

The fallback path has two correctness holes: the no-reason predicate is inverted for non-CLI fallback methods, and the covering-receipt loop treats absent dispatch paths as acceptable. Recovery subclass wiring also drifts from the spec: several new fixture names fail, but not with the promised fallback-specific diagnostics.

## Findings (peer lens)

- **F1** (blocker): The no-reason predicate is backwards for the case the spec promises. `external-cli` intent plus `provider-limited-fallback` / `operator-judged-fallback` result without `fallback_reason` should fail; the current predicate only fails when `result_method not in FALLBACK_METHODS`. Location: `scripts/verify-lifecycle.sh:1598`, `scripts/verify-lifecycle.sh:2162`.
- **F4** (should-fix): Expected-loop and covering-loop dispatch matching drift. Expected fallback matching derives `dispatch_id`; covering matching accepts the first `(family, role)` entry, so a multi-entry result file can hide the receipt-specific entry. Location: `scripts/verify-lifecycle.sh:1533`, `scripts/verify-lifecycle.sh:2126`.

## Verdict

reject (peer); see D.4 fix summary.
