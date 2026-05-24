---
id: v1-9-6-self-receipting-dogfood-readjudication-D.3-verdict
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
phase: D.3
role: canonical-consolidator
author_family: claude
status: completed
captured_at: 2026-05-23T23:45:00Z
---

# D.3 Canonical Verdict — v1.9.6 Self-Receipting Dogfood Re-Adjudication

Consolidates the three v1.9.6 D.2 lenses
([codex peer](v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-peer.md),
[codex alignment](v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-alignment.md),
[codex adversarial](v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-adversarial.md))
into a single verdict.

## D.2 dispatch summary

| Lens | Family | Verdict | Findings |
|---|---|---|---|
| peer | codex (gpt-5.5) | Approve | none |
| alignment | codex (gpt-5.5) | Request Further Fixes | F1-ALIGN (should-fix in slice) |
| adversarial | codex (gpt-5.5) | Request Further Fixes | F1-ADV, F2-ADV, F3-ADV (all should-fix-deferred) |

All three lenses dispatched via native `codex exec` (Codex CLI 0.133.0,
default model `gpt-5.5`). This is a real cross-family D.2 dispatch
(claude orchestrator, codex reviewer) — distinct from the v1.9.5
operator-executed codex pattern. The host sandbox classifier did not
block codex CLI dispatch for v1.9.6.

## Findings table

| ID | Lens | Severity | Description | Disposition |
|---|---|---|---|---|
| F1-ALIGN | alignment | should-fix | manifest cardinality_assertion for `same_provider` re-adjudication site uses too-narrow grep context (returns 0 when it should return ≥1) | **Fix in slice (D.4)** |
| F1-ADV | adversarial | should-fix-deferred | `_ver_tuple()` returns `(0,0,0)` for malformed semver (`"1.9.6-rc1"`, `"v1.9.6"`), silently downgrading every version-gated rule. Pre-existing layering issue, not introduced by v1.9.6. | **Defer to v1.9.7**; document doctrine that `verify-schema.sh` must run before `verify-lifecycle.sh` in any canonical pipeline (already true in `verify-all.sh`) |
| F2-ADV | adversarial | should-fix-deferred | `verify-lifecycle.sh` validates `re_adjudication_ref` resolution but not queue-item integrity; that's deferred to `verify-re-adjudication.sh`. Operators running only `verify-lifecycle.sh` would miss it. | **Defer to v1.9.7**; doctrine note: canonical pipeline requires both scripts (already true in `verify-all.sh`) |
| F3-ADV | adversarial | caveat | Gemini transcript SHA-256s are tamper-evidence anchored by operator discipline + git history, not cryptographic anti-forgery provenance. | **Acknowledged**; already disclosed in the rerun artifact's "What this artifact does NOT do" section |

## D.4 actions

Exactly one D.4 fix is required to close the slice:

- **D.4.1 (F1-ALIGN):** Widen the grep context (or restructure the
  assertion) so the manifest's `same_provider`-at-re-adjudication-site
  cardinality_assertion actually proves the load-bearing claim.

The three F*-ADV findings route to the v1.9.6 retro's
"Deferred follow-ups" section as v1.9.7 candidates. They are pre-
existing layering concerns at the framework level, not regressions
introduced by v1.9.6. The orchestrator prompt's scope-split rule
applies (criteria 1/2 — none of these unblock the v1.9.5 dogfood
caveat closure, which IS v1.9.6's load-bearing scope).

## Verdict

**Needs Fixes.** Route F1-ALIGN to D.4. Re-verify after fix lands.

Strict-P3 is NOT under consideration — v1.9.6 is recommendation-only
under framework-lifecycle mode, expected final status
`provider_limited_fallback_complete`.
