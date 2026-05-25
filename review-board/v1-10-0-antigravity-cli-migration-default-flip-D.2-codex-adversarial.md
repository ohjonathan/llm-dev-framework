---
id: v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-adversarial
deliverable_id: v1-10-0-antigravity-cli-migration-default-flip
phase: D.2
role: adversarial
family: codex
author_family: claude
status: blocked
provider_limited_fallback: true
blocker_reason: single-session-strict-p3-dispatch-unavailable
captured_at: 2026-05-25T00:20:00Z
---

# D.2 Adversarial Review — v1-10-0-antigravity-cli-migration-default-flip (codex adversarial) — BLOCKED

**Status:** `blocked` under provider-limited fallback. The Slice 4
implementation session is a single Claude session; a genuine codex
adversarial-lens review dispatch is not possible without the operator
driving a separate codex CLI session.

## Adversarial scope (deferred)

The adversarial lens for Slice 4 should hunt the following attack
surfaces:

1. **Silent intent/result mismatch.** Does the wrapper's Slice 4
   auto-resolution block ever cause `result.execution_cli` to differ
   from `intent.expected_cli` without honest failure? Expected
   behavior: when auto-resolution promotes to AGY, the intent must
   declare `expected_cli: agy`; the existing intent cross-check (lines
   1076–1109 of [`dispatch-family-review.sh`](../scripts/dispatch-family-review.sh))
   enforces this honestly.
2. **Kill-switch bypass.** Does `LLM_DEV_AGY_DISABLE=1` reliably force
   Gemini CLI for both auto-resolved AND explicitly-requested AGY
   intents? Expected behavior: the auto-resolution block skips AGY
   promotion when the kill switch is set; the existing line 455 check
   halts `expected-cli-unavailable` for explicit `--expected-cli agy`
   intents under the kill switch.
3. **AGY 1.0.x auth heuristic degeneracy.** Per Finding F-AUTH in the
   direct-probes ledger, `agy auth status` is not a real subcommand on
   AGY 1.0.x — exits 0 with TTY error. Does the wrapper's auth
   preflight treat this as "healthy" and allow dispatches with
   `credential_class: unknown`? Expected behavior: yes, recorded
   honestly; restricted dispatches still fail closed via the existing
   intent-validation path. Maintainer follow-up: re-derive the auth
   probe against future AGY versions OR extend the unauth-pattern grep.
4. **Stale `expected_cli: gemini` intents against healthy AGY.** Do
   pre-flip intents fail honestly post-flip? Expected behavior: the
   wrapper auto-resolves to AGY (derived `expected_cli=agy`), the
   intent cross-check fails (`intent.expected_cli=gemini` vs
   `derived=agy`), exit 1 with intent-mismatch error. Operator must
   update the intent OR pass `--expected-cli gemini`.
5. **Forbidden-surface drift.** Does `git diff main..HEAD` on the
   forbidden surfaces (`verify-family-dispatch.sh`,
   `generate-overlays.sh`, `llm-dev`, `runtime-overlay-architecture.md`,
   schema, example manifests, `verify-all.sh`) come out empty?
   Expected behavior: yes (G-scope-4 regression guard).
6. **F14 post-flip capture freshness.** Is the
   `captures/F14-post-flip-kill-switch.txt` sha256 actually computed
   from the captured file, and does it match the
   `slice_4_post_flip_capture.capture_sha256` in
   [`F14-agy-kill-switch.yaml`](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)?
   Expected behavior: yes (verifiable by `shasum -a 256`).
7. **`family: agy` introduction.** Does any new file in Slice 4 carry
   `family: agy` as an ACTIVE manifest or fixture key? Expected
   behavior: no — RG-v1.10.0-df-4 regression guard PASSes.

## Deferred dispatch

```
bash scripts/dispatch-family-review.sh \
  --deliverable v1-10-0-antigravity-cli-migration-default-flip \
  --phase D.2 --role adversarial --family codex
```

## Honesty

This stub is one of three D.2 stubs (peer, alignment, adversarial)
labeled `provider_limited_fallback: true`. D.6 acknowledges all three.
Strict-P3 is NOT claimed. The maintainer follow-up dispatch should
specifically exercise attack surfaces 1, 2, 3, and 4 above, since
those are the new control surfaces Slice 4 introduces.
