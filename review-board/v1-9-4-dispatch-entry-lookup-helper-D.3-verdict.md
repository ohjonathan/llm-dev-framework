---
id: v1-9-4-dispatch-entry-lookup-helper-D.3-verdict
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.3
role: consolidator
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.4
consolidation_mode: external
self_review_caveat: claude orchestrator consolidating codex-prompt + operator-executed D.2 verdicts (v1.9.3 precedent under recommendation_only; v1.9.4 manifest's self_review_caveats declares all three D.2 lenses ran in this mode due to host classifier blocking codex exec dispatch)
---

# D.3 canonical verdict — v1.9.4 dispatch-entry lookup helper

## Consolidation scope

Three D.2 codex-prompt-shaped, operator-executed verdicts consolidated:

- [D.2 codex peer](v1-9-4-dispatch-entry-lookup-helper-D.2-codex-peer.md) — verdict: **approve-with-fixes**.
- [D.2 codex alignment](v1-9-4-dispatch-entry-lookup-helper-D.2-codex-alignment.md) — verdict: **approve-with-fixes**.
- [D.2 codex adversarial](v1-9-4-dispatch-entry-lookup-helper-D.2-codex-adversarial.md) — verdict: **approve-with-fixes**.

All three lenses ran in codex-prompt + operator-executed mode due to
host classifier extension of the v1.9.3 sandbox-classifier constraint
(declared in [manifest self_review_caveats](../manifest/v1.9.4-dispatch-entry-lookup-helper.yaml)).

## Findings inventory

| ID | Source lens | Severity | Category | Disposition |
|---|---|---|---|---|
| F1-PEER | peer | should-fix | strict-loop symmetry | **D.4 fix** — emit ambiguous flavor from strict site too |
| F2-PEER | peer | nit | helper docstring (score field exclusion) | deferred to v1.9.5 retro |
| F3-PEER | peer | nit | dead-code `_select` fallthrough | deferred to v1.9.5 retro |
| F1-ALIGN | alignment | should-fix | spec § 4.1 pseudocode arity vs impl | **D.4 fix** — reword spec |
| F2-ALIGN | alignment | nit | manifest cardinality_assertion stale alt name | **D.4 fix** — drop `hash_match_score` |
| F3-ALIGN | alignment | nit / informational | CHANGELOG "Released" tagging convention | no fix (maintainer step) |
| F1-ADV | adversarial | should-fix | confirms peer F1 (same root) | **D.4 fix** — same fix as F1-PEER |
| F2-ADV | adversarial | nit | helper does not score `dispatch_method` | deferred to v1.9.5 retro |

**No blockers.** All three lenses' verdicts approve with fixes; the
adversarial pass empirically demonstrates the seven mandatory attack
vectors are caught with the expected exit codes and diagnostics.

## Per-finding consolidation

### F1-PEER + F1-ADV (SHOULD-FIX → D.4) — Strict-loop info dict discarded

Peer and adversarial both flagged the asymmetry: the expected-fallback
and covering-fallback sites consult `info_fp` / `info_k` (the helper's
returned `{tier, ambiguous, rejected_status_first}` dict) and emit a
specific "multiple entries... none hash-match" message when the helper
returns ambiguous=True, but the strict site at
[`scripts/verify-lifecycle.sh:1639`](../scripts/verify-lifecycle.sh)
binds `_strict_info` and discards it. In practice strict's
`accepted_statuses == {"completed"}` makes multi-candidate ambiguous
cases unusual, but the v1.9.4 helper's contract says the info dict is
available; the strict site should consult it for symmetry.

**D.4 fix direction.** Bind the info dict at the strict site too;
when `info["ambiguous"] is True`, emit a strict-flavored ambiguity
diagnostic via the existing `dispatch-entry-not-found` name (no new
diagnostic). Mirrors the expected/covering sites in shape.

### F1-ALIGN (SHOULD-FIX → D.4) — Spec § 4.1 pseudocode arity vs impl

The spec's § 4.1 "Algorithm — precise" section uses keyword-argument
notation for the inline `_select(candidates, info_tier="exact")` calls
while the implementation calls `_select(candidates, "exact")`
positionally. The pseudocode also passes `info_tier` as the second arg
of the function signature while the implementation actually closes
over `rejected_status_first` via `nonlocal` rather than passing it as
a parameter. The prose is otherwise byte-faithful; the inconsistency
is purely in the pseudocode sample.

**D.4 fix direction.** Reword the spec's § 4.1 pseudocode to (a)
use positional calls consistently, and (b) explicitly call out the
`nonlocal rejected_status_first` closure capture so future readers
don't try to add a third parameter that doesn't exist in the impl.

### F2-ALIGN (NIT → D.4) — Drop `hash_match_score` alt name

`manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` cardinality
`helper scores candidate hash-matches` greps for
`_dispatch_entry_score\|hash_match_score`. `hash_match_score` doesn't
exist (early drafting placeholder); only `_dispatch_entry_score` does.
The grep still returns 2 (gte:1 satisfied) so it's not broken — just
misleading.

**D.4 fix direction.** Drop the alternation; assertion pattern
becomes plain `_dispatch_entry_score` and remains gte:1.

### F2-PEER / F3-PEER / F2-ADV / F3-ALIGN (NIT) — Deferred to v1.9.5 retro

These are documentation / dead-code-comment / informational nits:

- F2-PEER: helper docstring could note the deliberate exclusion of
  `dispatch_method` / `fallback_reason` from scoring.
- F3-PEER: `_select`'s trailing `return (None, ...)` is unreachable
  but acts as defensive programming; an `# unreachable` comment would
  help.
- F2-ADV: `_dispatch_entry_score` could deterministically tiebreak
  on `dispatch_method` agreement (low-impact; no security issue).
- F3-ALIGN: CHANGELOG / ROADMAP / framework.md / README don't say
  "Released" for v1.9.3 / v1.9.4 because tagging is a maintainer step;
  the convention is correct but worth noting in the retro.

Each can be addressed in v1.9.5 without blocking v1.9.4.

## D.4 fix scope (canonical)

D.4 MUST:

1. **Close F1-PEER + F1-ADV** by making the strict site at
   `scripts/verify-lifecycle.sh:1639` consult the helper's info dict
   and emit a "multiple completed entries... none hash-match the
   strict receipt" flavor of `dispatch-entry-not-found` when
   `info["ambiguous"] is True`. No new diagnostic name.
2. **Close F1-ALIGN** by rewording `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md`
   § 4.1 pseudocode to use positional `_select` calls + explicit
   `nonlocal rejected_status_first` callout.
3. **Close F2-ALIGN** by dropping `\\|hash_match_score` from the
   manifest's `helper scores candidate hash-matches` cardinality
   pattern.

D.4 MAY defer F2-PEER, F3-PEER, F2-ADV, F3-ALIGN to the v1.9.4 retro.

## D.4 acceptance criterion for D.6 promotion

D.6 will re-run the full validation suite. All v1.9.x fallback
fixtures must continue to behave as in their gate prerequisites; the
new ambiguous-strict diagnostic must reuse `dispatch-entry-not-found`
(no new diagnostic name; F5-v191 invariant); the spec § 4.1 reword
must not change the helper's actual behavior.

## Verdict

**Approve-with-fixes for D.4.** Three should-fixes (F1-PEER + F1-ADV
same root, F1-ALIGN, F2-ALIGN) to close. Four nits deferred to retro.
After D.4 closes these, D.5 can verify reproduce-pre-fix on a v1.9.3
checkout and D.6 can promote.
