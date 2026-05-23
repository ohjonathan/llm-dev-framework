---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.2-codex-adversarial
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.2
role: adversarial
family: codex
status: completed
evidence_labels_used: [direct-run]
---

# D.2 Review — v1.9.1 Provider-Limited Fallback Verifier Repair (codex, adversarial lens)

This is the adversarial-lens slice of a single-family three-role review pass run via `codex exec` against the current branch.

## Summary

Reject: two reproducible bypasses surfaced under adversarial probing.

## Adversarial review (attack surface)

A covering fallback receipt can omit `dispatch_result_path` and still discharge a missing blocked family. Reproduced by deleting the D.5 covering receipt's `dispatch_result_path`; verification still exited 0 with `provider_limited_fallback_complete`.

A receipt can also record `dispatch_method: operator-judged-fallback` without `fallback_reason` under an `external-cli` intent and pass; reproduced by removing the D.5 fallback reason from the positive fixture result.

No fictitious `blocked_family_ref` bypass found in the existing family/provider lookup.

## Findings (adversarial lens)

- **F2** (blocker): Covering receipts can omit dispatch path fields and skip the new check entirely. The current loop only errors when a non-null path is present but missing; when the field is absent the code silently falls through. Discharge then counts the receipt as fallback coverage. Location: `scripts/verify-lifecycle.sh:2109`, `scripts/verify-lifecycle.sh:2175`, `scripts/verify-lifecycle.sh:2217`.
- **F1** (blocker, also cited under peer): Reproduced — removing `fallback_reason` from a result that says `operator-judged-fallback` under an `external-cli` intent does not fail verification.

## Verdict

reject (adversarial); see D.4 fix summary.
