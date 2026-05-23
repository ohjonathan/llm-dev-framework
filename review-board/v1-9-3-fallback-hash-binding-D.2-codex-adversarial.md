---
id: v1-9-3-fallback-hash-binding-D.2-codex-adversarial
deliverable_id: v1-9-3-fallback-hash-binding
phase: D.2
role: adversarial
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.3
self_review_caveat: codex-prompt + operator-executed (sandbox bypass blocked)
---

# D.2 codex adversarial review — v1.9.3 fallback hash-binding

## Author-execution caveat

This verdict is codex-authored from a codex adversarial prompt, but the reproduction commands were operator-executed because direct dispatch was blocked by the host classifier on `--dangerously-bypass-approvals-and-sandbox`. That caveat is honest under this slice's `recommendation_only` mode: the review can reject from supplied reproduction evidence without claiming a clean self-executed dispatch.

## P1 reproduce-pre-fix evidence

At v1.9.1 tip `4d5e49a`, the pre-fix P1 reproduction exited 0 and still certified the mutated fallback as:

```text
verify-lifecycle: status=provider_limited_fallback_complete
```

The v1.9.3 P1 reproduction exited 1 and emitted the expected dispatch binding diagnostics:

```text
↳ dispatch-artifact-hash-mismatch: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt.output_artifact_sha256=112577e02f12267a0c07931118983c749afe46fd231d0828f4cb4757326b5353 dispatch_result.artifact_sha256=cafebabecafebabecafebabecafebabecafebabecafebabecafebabecafebabe
↳ dispatch-artifact-path-mismatch: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt='artifacts/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier.md' dispatch_result='artifacts/adversarial-bogus-artifact.md'
```

## Adversarial vector matrix

| Vector | Mutation | Exit | Diagnostic | Assessment |
|---|---|---:|---|---|
| P1 | `artifact_sha256: cafebabe…` plus `artifact_path: artifacts/adversarial-bogus-artifact.md` in D.5 dispatch result | 1 | `dispatch-artifact-hash-mismatch` plus `dispatch-artifact-path-mismatch` | caught |
| (a) | `prompt_sha256: deadbeef…beef` in D.5 dispatch result | 1 | `dispatch-prompt-hash-mismatch` | caught |
| (b) | `status: unknown-completion` in D.5 dispatch result | 1 | `dispatch-entry-not-found` | caught |
| (c) | Appended a second result entry with same `(family, role, dispatch_id)` but wrong hash and path | 0 | none | slipped through; first correct entry wins and duplicate is ignored |
| (d) | Removed `artifact_sha256` entirely from D.5 dispatch result | 0 | none | blocker; same P1-class missing-field bypass remains |
| (e) | Shipped `manifest-v18-fallback-dispatch-artifact-mismatch.yaml` unmodified | 1 | `dispatch-artifact-hash-mismatch` plus `dispatch-artifact-path-mismatch` | caught; negative fixture works |

## Blockers found

- F1 — `scripts/verify-lifecycle.sh:1609` and `scripts/verify-lifecycle.sh:2334` missing-field bypass. A status-complete fallback dispatch-result entry can omit `artifact_sha256` and still certify `provider_limited_fallback_complete` when the receipt side has a real `output_artifact_sha256`. The failure mode is structural: `normalize_sha(None)` returns `None`, and the guarded comparison `if r_artifact_hash and e_artifact_hash` silently short-circuits. Non-string YAML values rejected by `normalize_sha` have the same shape. Fix by requiring the dispatch-result side to normalize successfully whenever the receipt has a hash; emit `dispatch-entry-not-found` or `dispatch-artifact-hash-mismatch` for missing, empty, or non-string result hashes instead of treating them as absent optional evidence.

## Should-fix

- F2 — vector (c) extra-entry-precedence: ordering-dependent silent acceptance. Extra noise entries do not break the current lookup because the first correct entry wins, but that behavior is fragile. When the loose match falls back to `(family, role)` only, prefer the entry whose `artifact_sha256` or `artifact_path` matches the receipt; otherwise surface `dispatch-entry-not-found` if there are multiple `(family, role)` entries with conflicting hashes.

## Verdict

reject. Vector (d) is a P1-class regression; v1.9.3 must close it before D.6.