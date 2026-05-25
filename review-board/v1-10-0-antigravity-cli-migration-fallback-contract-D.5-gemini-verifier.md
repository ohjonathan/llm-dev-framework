---
id: v1-10-0-antigravity-cli-migration-fallback-contract-D.5-gemini-verifier
deliverable_id: v1-10-0-antigravity-cli-migration-fallback-contract
phase: D.5
role: verifier
family: gemini
author_family: claude
status: blocked
provider_limited_fallback: true
blocker_reason: single-session-strict-p3-dispatch-unavailable
captured_at: 2026-05-25T03:10:00Z
---

# D.5 Verifier — v1-10-0-antigravity-cli-migration-fallback-contract (gemini verifier) — BLOCKED

**Status:** `blocked` under provider-limited fallback. Single Claude
session cannot land a genuine gemini verifier dispatch.

## Verifier scope (deferred) — Slice 5 invariants

When the maintainer dispatches this verifier review, the canonical
prompt should attest the following Slice 5 invariants:

1. **No `family: agy` introduced.** The Slice 5 surface does not add
   `family: agy` to any active manifest, intent, result, or fixture.
   The `^family:[[:space:]]*agy` invariant scan from the orchestrator
   prompt §9 must return only intentional negative/invariant prose
   (F23 negative cases, spec §12 non-goals, retro findings).
2. **No `cli_capability_matrix.agy`.** The manifest schema's
   `propertyNames.not.const: "agy"` guard at
   `manifest/deliverable-manifest.schema.yaml:601-603` remains
   unchanged.
3. **Gemini CLI preserved.** No removal of Gemini CLI; all
   "legacy fallback" wording preserved in tokens / Template 02 /
   README / CHANGELOG / ROADMAP.
4. **AGY + Gemini CLI = one google/gemini provider slot.** Strict-P3
   cardinality unchanged; the verifier's `is_gemini_via_agy_substrate`
   predicate is not relaxed.
5. **Backwards compatibility.** No-policy intents preserve pre-
   Slice-5 exact-check semantics bit-for-bit. F22 (explicit legacy
   gemini) + F4 (reframed) both exercise this path.
6. **Forged-fallback rejection.** `fallback_policy_applied: true`
   without intent policy is rejected. F19 negative case + verifier
   diagnostic.
7. **Scope-creep guards.** `allowed_clis` other than `[gemini]` and
   unknown reason codes are rejected at arg-time AND intent-parse
   time. F23 + F24 cover these.
8. **Restriction laundering blocked.** F25 exercises the snapshot-
   keyed-on-intent invariant; the snapshot recompute at
   `scripts/verify-family-dispatch.sh:2143-2187` is unchanged.
9. **Forbidden-surface diff is empty.** No edits to
   `scripts/verify-all.sh`, `scripts/generate-overlays.sh`,
   `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`,
   `framework.md`, `docs/v1.10.0-antigravity-cli-migration-proposal.md`.

## Deferred verifier prompt

```
bash scripts/dispatch-family-review.sh \
  --deliverable v1-10-0-antigravity-cli-migration-fallback-contract \
  --phase D.5 --role verifier --family gemini
```

The intent should declare `expected_cli: gemini` (the gemini verifier
is a non-AGY-substrate review of the AGY contract surface itself).
Alternatively the maintainer may exercise the AGY substrate path
explicitly via `expected_cli: agy` — provider cardinality is
unchanged either way.

## Why this is honest, not laundered

Same as the D.2 stubs: the blocker is structural and named
`single-session-strict-p3-dispatch-unavailable`. The closure path is
a maintainer multi-CLI dispatch.
