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

## Adversarial scope (deferred) — BLOCKED-outcome framing

The Slice 4 default flip is BLOCKED (Finding F-FALLBACK; PR #46
review). The adversarial lens for the slice should hunt these attack
surfaces against the FINAL STATE on `main`:

1. **Revert completeness.** Are the resolution-code changes truly
   reverted, or does any latent post-flip behavior survive on `main`?
   Expected behavior: `scripts/dispatch-family-review.sh` carries NO
   "Slice 4 default-flip auto-resolution" block
   (RG-v1.10.0-df-3 asserts grep-count 0); `scripts/cli-probe.sh`
   carries NO "AGY is preferred for Google-family dispatch when
   healthy" wording (manifest cardinality assertion line 60 asserts
   grep-count 0). A latent auto-resolution block or stale wording
   would invalidate the BLOCKED outcome.
2. **F-FALLBACK reproducibility.** Does the reviewer's failure
   reproduction (no `agy` on PATH, healthy stub `gemini`,
   `intent.expected_cli=agy` → exit 1 with intent cross-check failure)
   still apply to the pre-revert code path? It should — the gap is
   structural to the current exact `intent.expected_cli` ↔ derived
   `expected_cli` cross-check, not specific to my implementation. The
   adversarial lens should be able to redo the same reproduction
   independently with any AGY-substrate intent + broken AGY.
3. **Kill-switch invariant preserved.** Does `LLM_DEV_AGY_DISABLE=1`
   still force Gemini CLI for explicitly-requested AGY intents?
   Expected behavior: yes (Slice 2 kill-switch check at line 455
   unchanged). The cli-probe.sh SET-branch reading is also unchanged.
4. **AGY 1.0.x auth heuristic degeneracy (F-AUTH).** Per Finding F-AUTH
   in the direct-probes ledger, `agy auth status` is not a real
   subcommand on AGY 1.0.x — exits 0 with TTY error. Does the
   wrapper's auth preflight treat this as "healthy" and allow
   dispatches with `credential_class: unknown`? Expected behavior:
   yes, recorded honestly; restricted dispatches still fail closed
   via the existing intent-validation path. This is independent of
   F-FALLBACK; maintainer follow-up tracked separately.
5. **Forbidden-surface drift.** Does `git diff main..HEAD` on the
   forbidden surfaces (`verify-family-dispatch.sh`,
   `generate-overlays.sh`, `llm-dev`, `runtime-overlay-architecture.md`,
   schema, example manifests, `verify-all.sh`) come out empty?
   Expected behavior: yes (G-scope-4 regression guard).
6. **F14 post-flip-capture removal completeness.** Is
   `examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt`
   actually absent from `main`? Does
   [`F14-agy-kill-switch.yaml`](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)
   carry `slice_4_post_flip_capture_status: not-applicable-flip-blocked`
   with Slice 1 top-level provenance preserved verbatim? Does the
   AGY fixture-provenance loop in `scripts/verify-all.sh` still
   PASS for F14? Expected behavior: yes / yes / yes (RG-v1.10.0-df-7,
   RG-v1.10.0-df-10).
7. **`family: agy` introduction.** Does any new file in Slice 4 carry
   `family: agy` as an ACTIVE manifest or fixture key? Expected
   behavior: no — RG-v1.10.0-df-4 regression guard PASSes.
8. **Stale post-flip claims in lifecycle artifacts.** Sweep every
   Slice-4-authored artifact (manifest, tracker, retro, log, D.6,
   direct-probes, D.2/D.3/D.5 stubs, F14, Template 02, ROADMAP,
   CHANGELOG, README, tokens.md) for stale "flip proceeds" / "flip
   authorized" / "AGY is preferred" / "default_flip_performed: true"
   language that would contradict the BLOCKED outcome. PR #46 round-2
   review caught two such stale claims in D.6 (line 172) and
   direct-probes P6 row — both fixed. The adversarial lens should
   confirm no further stale claims survive.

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
