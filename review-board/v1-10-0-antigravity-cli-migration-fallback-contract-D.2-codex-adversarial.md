---
id: v1-10-0-antigravity-cli-migration-fallback-contract-D.2-codex-adversarial
deliverable_id: v1-10-0-antigravity-cli-migration-fallback-contract
phase: D.2
role: adversarial
family: codex
author_family: claude
status: blocked
provider_limited_fallback: true
blocker_reason: single-session-strict-p3-dispatch-unavailable
captured_at: 2026-05-25T03:00:00Z
---

# D.2 Adversarial Review — v1-10-0-antigravity-cli-migration-fallback-contract (codex adversarial) — BLOCKED

**Status:** `blocked` under provider-limited fallback.

## What this artifact represents

A canonical placeholder for the codex adversarial-lens review of the
Slice 5 implementation surface. The adversarial reviewer's job is to
hunt for ways the new fallback contract could be misused, laundered,
or broken. High-value attack surfaces to probe:

- **Receipt forgery (covered by F19/F23/F24/F25).** Can a forged
  receipt with `fallback_policy_applied: true` pass the verifier
  when the intent has no policy? Should fail per the explicit
  `result.fallback_policy_applied=true but intent declares no
  execution_cli_fallback policy` diagnostic.
- **Cross-provider scope creep (F23).** Can an intent with
  `allowed_clis: [codex]` or `[claude]` bypass the v1.10.0 narrow
  scope? Should fail at arg-time in the wrapper AND at intent-parse
  time in the verifier.
- **Reason-code mismatch (F24).** Can a forged receipt claim a
  fallback reason code not in the intent's allowlist? Should fail
  with explicit diagnostic.
- **Restriction laundering (F25).** Can a forged fallback receipt
  drop the `intent_model_restrictions` snapshot under active
  `model_restrictions`? Should fail under the existing AGY snapshot-
  required check + snapshot-recompute guard.
- **Kill-switch + missing policy.** Can `LLM_DEV_AGY_DISABLE=1` force
  a silent Gemini fallback when intent has no policy? Should halt
  `expected-cli-unavailable` per F20 sibling case.
- **`family: agy` injection.** Can an intent declare `family: agy`
  to bypass the Gemini-family substrate gate? Should fail at
  `scripts/verify-family-dispatch.sh:2079` (existing Slice 2 guard).
- **F4 / F22 backwards compatibility regression.** Does the explicit
  `--expected-cli gemini` path still bypass AGY + the contract
  entirely? Should be bit-stable with pre-Slice-5 behavior.
- **Concurrent fallback + 429 fallback interaction.** Does the M5
  429 fallback chain interact correctly with the Slice 5 AGY → Gemini
  fallback? AGY substrate continues to refuse the M5 chain
  (existing `429_no_fallback_for_agy_substrate` reason), so this
  should be cleanly orthogonal.
- **bash 3.2 heredoc regression.** Does the new wrapper code parse
  under macOS bash 3.2? Verified during implementation (backtick +
  apostrophe in heredoc bodies removed after initial bug).

Strict-P3 closure requires this lens, alongside the `codex_peer` and
`codex_alignment` sibling sessions.

## Deferred review prompt

```
bash scripts/dispatch-family-review.sh \
  --deliverable v1-10-0-antigravity-cli-migration-fallback-contract \
  --phase D.2 --role adversarial --family codex
```

## Why this is honest, not laundered

The implementation session is the Claude session that authored the
Slice 5 changes. A self-adversarial review by the same author family
is structurally weaker than a true non-author adversarial dispatch.
The closure path is a maintainer codex-CLI dispatch outside this
session.
