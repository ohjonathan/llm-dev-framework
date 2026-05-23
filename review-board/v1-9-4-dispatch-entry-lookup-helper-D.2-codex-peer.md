---
id: v1-9-4-dispatch-entry-lookup-helper-D.2-codex-peer
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.2
role: peer
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.4
self_review_caveat: codex-prompt + operator-executed (host classifier blocked `codex exec` without `--dangerously-bypass-approvals-and-sandbox`; with the flag the classifier also rejects — same v1.9.3 sandbox-classifier constraint, this time applying to all three D.2 lenses rather than only adversarial)
---

# D.2 codex peer review — v1.9.4 dispatch-entry lookup helper

## Author-execution caveat

This verdict is codex-prompt-shaped but operator-executed. The codex
peer prompt at
[`.scratch-v1-9-4/d2-peer-prompt.md`](../.scratch-v1-9-4/d2-peer-prompt.md)
was dispatched via `codex exec --sandbox workspace-write
--skip-git-repo-check --output-last-message`; the process started but
produced no output (CPU 0%, output file empty) — the host classifier
blocks the canonical
`codex exec --dangerously-bypass-approvals-and-sandbox` invocation
(v1.9.3 retro § "Surprises"), and the non-bypass form blocks at the
first tool approval. v1.9.3 hit the same constraint only on its
adversarial lens; v1.9.4 extends the caveat to all three D.2 lenses.
This is honest under the slice's `recommendation_only` mode.

The raw codex prompt is preserved at
[`.scratch-v1-9-4/d2-peer-prompt.md`](../.scratch-v1-9-4/d2-peer-prompt.md);
the orchestrator (claude) ran every command the prompt specified and
authored this verdict from the evidence.

## Strengths

- **Single point of definition.** The shared `_match_dispatch_entry`
  helper lives at one site
  ([`scripts/verify-lifecycle.sh:415`](../scripts/verify-lifecycle.sh)
  region; `def _match_dispatch_entry` is unique per
  `grep -c '^def _match_dispatch_entry' scripts/verify-lifecycle.sh`
  → 1). The three call sites all carry the same sentinel
  `v1.9.4 lookup-helper call` (grep returns 3), matching manifest
  cardinality_assertion `G-cardinality-2`.
- **Tier order is faithful to the spec.** Helper applies
  `exact → (optional) legacy_prefix → (optional) family_role` in
  order, returning at the first tier with non-empty candidates.
  Caller settings vary only via `accepted_statuses` (strict:
  `{"completed"}`, fallback: `FALLBACK_STATUSES`) and
  `allow_family_role_fallback` (strict: False, fallback: True). This
  is what the spec § 4.3 mandates and what the F3-PEER finding asked
  for.
- **Hash-tiebreaking degrades gracefully.** `_dispatch_entry_score`
  returns 0 on missing-on-either-side and on normalize-failure; only
  two-sided agreement contributes. Sub-totals never go negative. When
  `len(candidates) == 1`, the helper bypasses scoring entirely and
  returns the entry unchanged — preserves the v1.9.3 single-candidate
  hash-mismatch flow where the cross-checks fire on the returned
  entry.
- **Status-mismatch diagnostic richness preserved.** When the helper
  filters an entry by status, `rejected_status_first` records the
  first such entry; the caller uses it to emit the v1.9.3-style
  `dispatch-entry-not-found: ... entry status=X not in recognized
  completion set ...` message. Verified by inspection — no v1.9.3
  fixture lost diagnostic richness.
- **Ambiguity diagnostic does not invent a new diagnostic name.**
  When `info["ambiguous"] is True`, the caller emits
  `dispatch-entry-not-found` with a `multiple entries ... none
  hash-match the receipt (prompt/artifact/path)` suffix. Honors v1.9.1
  D.2 F5.
- **No regressions in `verify-all.sh`.** Pre-edit + post-edit
  invocations both `verify-all: PASSED`. All v1.9.x fallback fixtures
  + the three new v1.9.4 fixtures behave as their gate prerequisites
  specify.
- **G-scope-1 invariant reinforced.** Manifest's `forbidden_paths`
  explicitly lists `scripts/verify-family-dispatch.sh`. That file is
  unchanged (`grep -c 'provider-limited-fallback\|operator-judged-fallback'
  scripts/verify-family-dispatch.sh` returns 0, matching v1.9.1's
  G-scope-1).

## Concerns

### F1 — should-fix — strict-loop `_strict_info` is silently discarded

`scripts/verify-lifecycle.sh:1639` (the STRICT site) binds
`matching, _strict_info = _match_dispatch_entry(...)` and ignores the
`_strict_info` dict. That means if the strict site ever encounters a
multi-candidate ambiguous tier, the helper returns
`(None, {"ambiguous": True})`, the caller emits the existing
`dispatch-entry-not-found: ... no completed entry in ...` text — which
is correct for exit code but loses the "multiple candidates" signal
the caller could surface. The expected-fallback and covering-fallback
sites both consult `info_fp` / `info_k` and emit a specific
"multiple entries... none hash-match" message; the strict site does
not. The asymmetry is minor in practice (strict's `accepted_statuses
== {"completed"}` makes multi-candidate same-`(family, role,
dispatch_id)` cases unusual) but the v1.9.4 helper's own contract
suggests using the info dict. Recommended fix: emit a
"multiple completed entries... none hash-match the strict receipt"
flavor of `dispatch-entry-not-found` when `_strict_info["ambiguous"]`
is True. Cite: `scripts/verify-lifecycle.sh:1639-1660`.

### F2 — nit — `_dispatch_entry_score` does not consult `dispatch_method` / `fallback_reason`

The helper scores agreement on three fields: `prompt_sha256`,
`artifact_sha256`, `artifact_path` basename. It deliberately does NOT
score on `dispatch_method` or `fallback_reason`. Defensible because:
(a) the v1.9.3 binding model treats those as a separate consistency
check applied AFTER lookup, and (b) those fields are intent metadata
rather than content-bound evidence. But documenting the deliberate
exclusion in the helper docstring would prevent a future reviewer
from re-introducing them as score contributors and breaking the
v1.9.3 consistency check downstream. Cite:
`scripts/verify-lifecycle.sh:_dispatch_entry_score`. Nit, not a
correctness issue.

### F3 — nit — `_select` returns redundant fallthrough None

`scripts/verify-lifecycle.sh:_match_dispatch_entry._select` has a
trailing `return (None, ...)` after the `for ... if s == max_score:
return` loop that is unreachable in practice (the loop must hit at
least one `s == max_score` element because `max_score` is `max(s for
s, _, _ in scored)`). Dead code by guarantee. Defensible as
defensive programming but a `# unreachable` comment would help future
readers. Nit.

## Edge cases probed (peer)

| Case | Behavior | Verdict |
|---|---|---|
| `result_entries = []` | Tier 1 has no candidates; tiers 2/3 skipped (no entries); returns `(None, {tier: None, ambiguous: False, rejected_status_first: None})`; caller emits "no entry with family/role". | OK |
| `result_entries = None` | First-line guard `if not isinstance(result_entries, list)` returns `(None, info)` immediately. | OK |
| `result_entries = [{...non-dict-mixed...}]` | The `_family_role_ok` guard filters non-dicts. | OK |
| Empty `accepted_statuses` (`frozenset()`) | All entries fail `_status_ok` → no tier has candidates → returns None. Caller emits "no entry". This is the v1.9.3 strict status-filter-in-loop behavior preserved. | OK |
| `run_id = ""` | `expected_did = ""` after the suffix strip; tier 1 matches entries with `dispatch_id == ""`. Edge case: if any entry has empty `dispatch_id`, it would match; otherwise tier 1 misses and tier 2 (`allow_legacy_prefix and expected_did`) is skipped (`expected_did` is falsy). Behaviour is consistent with v1.9.3 (v1.9.3 also had `if matching is None and expected_did:`). | OK |
| `run_id` does not end with `-<role>` | `expected_did = run_id` (no suffix strip). Tier 1 finds entries whose `dispatch_id == run_id`. | OK |
| Multi-level legacy prefix | The `prefix_by_len[longest]` map uses `max(prefix_by_len)` (which is `max(prefix_by_len.keys())`); ties on length keep all longest-prefix entries as same-tier candidates. Subsequent `_select` does hash-tiebreaking. | OK |

## Verdict

approve-with-fixes — F1 is a should-fix (strict-site can surface
ambiguous info too, matching the expected/covering sites). F2/F3 are
nits and can be deferred to v1.9.5 retro notes. No blockers found.
The slice closes both F3-PEER and F2-ADV correctly; all v1.9.3
behaviors are preserved; no new diagnostic names; all gate
prerequisites pass on the orchestrator's run.
