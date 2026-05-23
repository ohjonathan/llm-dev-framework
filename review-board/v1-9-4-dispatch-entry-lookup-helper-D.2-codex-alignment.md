---
id: v1-9-4-dispatch-entry-lookup-helper-D.2-codex-alignment
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.2
role: alignment
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.4
self_review_caveat: codex-prompt + operator-executed (same host classifier constraint as the D.2 peer verdict; same v1.9.3 sandbox-classifier extension)
---

# D.2 codex alignment review — v1.9.4 dispatch-entry lookup helper

## Author-execution caveat

This verdict is codex-prompt-shaped but operator-executed. See
[D.2 codex peer verdict § Author-execution caveat](v1-9-4-dispatch-entry-lookup-helper-D.2-codex-peer.md)
for the host-classifier reasoning. The raw codex alignment prompt is
preserved at
[`.scratch-v1-9-4/d2-alignment-prompt.md`](../.scratch-v1-9-4/d2-alignment-prompt.md).

## Strengths

- **CHANGELOG / ROADMAP / README / framework.md / v1.8 spec amendment
  agree.** All five live docs carry a v1.9.4 block; all five name the
  same artifact (`_match_dispatch_entry` helper) and the same closure
  targets (F3-PEER + F2-ADV); none of them claim v1.9.4 closes
  framework-slice self-receipting; all of them point at
  [`docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md`](../docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md)
  for the deferred work.
- **Live-doc identifier discipline preserved.** `v1.9.x_fallback_fixtures`
  (with dots) appears 0 times in CHANGELOG, ROADMAP, README,
  framework.md, and the v1.8 spec amendment (`grep -c
  'v1\\.9\\.x_fallback_fixtures' ...` returns 0 for all five). The
  bash array name is `v1_9x_fallback_fixtures`; the v1.9.3 D.2
  F2-ALIGN doc-typo fix continues to hold across v1.9.4 additions.
- **Manifest cardinality_assertions are all empirically satisfied.**
  Each assertion's command was executed against the post-edit tree:
  - `test -f docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md`
    → `OK` (literal:OK)
  - `grep -c '_match_dispatch_entry\\|Lookup tiers' scripts/verify-lifecycle.sh`
    → 7 (gte:2 ✓)
  - `grep -c 'v1.9.4 lookup-helper call' scripts/verify-lifecycle.sh`
    → 3 (eq:3 ✓)
  - `grep -c '_dispatch_entry_score\\|hash_match_score' scripts/verify-lifecycle.sh`
    → 2 (gte:1 ✓)
  - three fixture-exists asserts → `OK` each
  - `grep -c 'lookup-wrong-first-correct-second\\|lookup-no-match-ambiguous\\|lookup-covering-wrong-first' scripts/verify-all.sh`
    → 3 (gte:3 ✓)
- **Manifest gate_prerequisites cover all six categories.**
  `verify-gate-categories.sh --manifest manifest/v1.9.4-dispatch-entry-lookup-helper.yaml`
  → `OK (all six categories covered)`.
- **Schema enum widening is additive and historically complete.**
  `verify-version-bump.sh` → OK with all 13 historical versions
  preserved; "1.9.4" appears 3 times in the schema (1 in the comment
  preamble line, 1 in the v1.9.4 description, 1 in the enum itself).
- **Spec § 4 algorithm matches the implementation.** The peer
  verdict's edge-case probes confirmed each behavior the spec claims
  (tier order, status filter inside the helper, hash-tiebreaker
  scoring rules, ambiguous-None return). Spec § 4.3 caller settings
  table corresponds 1:1 to the actual call-site signatures in
  `scripts/verify-lifecycle.sh` (strict: `STRICT_STATUSES`,
  `allow_legacy_prefix=True`, `allow_family_role_fallback=False`;
  expected + covering: `FALLBACK_STATUSES`, both True).
- **Slice scope honors the split rule.** Manifest summary +
  spec § 10 + CHANGELOG/ROADMAP/README/framework.md all say
  framework-slice self-receipting is deferred to v1.9.5 with the
  same three reasons (new lifecycle statuses needed, broad template
  rewrites, honest-dogfood infeasibility). The continuation prompt
  exists and frontmatter-validates as `type: reference, status: draft`.

## Concerns

### F1-ALIGN — should-fix — spec § 4.1 algorithm comment vs. implementation `_select` arity

The spec's § 4.1 pseudocode for `_select(candidates, info_tier)`
takes the rejected entry as a captured-closure variable (the
implementation closes over `rejected_status_first` via `nonlocal`);
the spec's pseudocode passes `info_tier` as the second arg but the
real `_select` only takes `(candidates, tier_label)` (i.e., it's a
two-arg call, with `rejected_status_first` resolved via closure).
This is consistent with the surrounding text but the pseudocode
arity reads as `_select(candidates, info_tier_label)` only in the
"Algorithm — precise" subsection; the inline call sites in the
text show `_select(candidates, info_tier="exact")` etc. as keyword
notation. The implementation uses positional only (`return
_select(exact_candidates, "exact")`). Suggested fix: drop the
keyword-style `info_tier="..."` notation in the pseudocode and use
positional throughout, or call out the closure-capture of
`rejected_status_first` explicitly. Cite:
`docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md` § 4.1, near
"_select(candidates, info_tier)`". Should-fix because the prose is
otherwise byte-faithful.

### F2-ALIGN — nit — manifest cardinality_assertion for `hash_match_score`

`manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` cardinality
`helper scores candidate hash-matches` greps for
`_dispatch_entry_score\|hash_match_score`. The implementation only
uses `_dispatch_entry_score`; `hash_match_score` is a stale
alternative name. The grep still returns 2 (gte:1 satisfied) so the
assertion isn't broken, but a future reader would expect either name
to exist. Suggested fix: drop `hash_match_score` from the assertion
pattern. Nit.

### F3-ALIGN — nit — `manifest_version` enum count vs. assertion expectation

`verify-version-bump.sh` confirms the enum widening; the last
released version in CHANGELOG is still 1.9.2 (v1.9.3 and v1.9.4 are
both draft / pre-release-tag), so the script reports
`CHANGELOG latest '1.9.2'`. This is correct under the post-merge
release model (v1.9.3 / v1.9.4 entries say `## v1.9.X — ...`, NOT
`## v1.9.X — Released ...`). No fix needed but worth noting in the
v1.9.4 retro that the release model deliberately keeps "Released"
tagging as a maintainer step. Nit / informational.

## Verdict

approve-with-fixes — F1-ALIGN is the only meaningful gap (spec
pseudocode vs. implementation arity / closure-capture). F2-ALIGN /
F3-ALIGN are nits and can be deferred to v1.9.5 retro notes or
addressed during D.4. No blockers found.
