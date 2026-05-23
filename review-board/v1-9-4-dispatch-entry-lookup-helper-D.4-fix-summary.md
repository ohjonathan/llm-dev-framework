---
id: v1-9-4-dispatch-entry-lookup-helper-D.4-fix-summary
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.4
role: implementation-author
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.4
---

# D.4 fix summary — v1.9.4 dispatch-entry lookup helper

## Scope (per D.3 verdict)

D.4 closes three should-fix findings (F1-PEER + F1-ADV same root,
F1-ALIGN, F2-ALIGN) and defers four nits to the v1.9.4 retro.

| Finding | Source | Severity | D.4 disposition | Evidence |
|---|---|---|---|---|
| F1-PEER / F1-ADV | peer + adversarial (same root) | should-fix | **FIXED** | strict site now consults `info["ambiguous"]` and emits "multiple completed entries... none hash-match the strict receipt" flavor of `dispatch-entry-not-found` |
| F1-ALIGN | alignment | should-fix | **FIXED** | spec § 4.1 pseudocode now uses positional `_select` calls + explicit `nonlocal rejected_status_first` callout |
| F2-ALIGN | alignment | nit | **FIXED** | manifest cardinality_assertion `helper scores candidate hash-matches` no longer references stale `hash_match_score` |
| F2-PEER (helper docstring score-field exclusion) | peer | nit | DEFERRED to v1.9.4 retro | retro note added |
| F3-PEER (`_select` unreachable fallthrough) | peer | nit | DEFERRED to v1.9.4 retro | retro note added |
| F2-ADV (`_dispatch_entry_score` does not score `dispatch_method`) | adversarial | nit | DEFERRED to v1.9.4 retro | retro note added |
| F3-ALIGN (CHANGELOG "Released" tagging convention) | alignment | informational | NO FIX (maintainer step) | retro note added |

## Per-finding fix detail

### F1-PEER + F1-ADV (SHOULD-FIX → FIXED)

**Diagnosis.** The strict site at
`scripts/verify-lifecycle.sh:1639` bound `matching, _strict_info =
_match_dispatch_entry(...)` and discarded `_strict_info`. The
expected-fallback site and covering-fallback site both consult
`info_fp` / `info_k` to emit a specific "multiple entries... none
hash-match" flavor of `dispatch-entry-not-found` when
`info["ambiguous"]` is True; the strict site previously emitted only
the generic "no completed entry with family/role" message even when
the helper had detected ambiguity. The asymmetry was minor in
practice (strict's `accepted_statuses == {"completed"}` makes
multi-candidate ambiguous cases unusual) but the helper's contract
explicitly returns the info dict so all three sites should use it
symmetrically.

**Fix (`scripts/verify-lifecycle.sh`, STRICT site).** Renamed
`_strict_info` to `strict_info` (no underscore prefix; the dict is
now used). Added a guard immediately after the `matching is None`
check:

```python
if strict_info.get("ambiguous"):
    problems.append(
        f"dispatch-entry-not-found: receipt {key} round={rnd} "
        f"multiple completed entries in {result_path.name} with "
        f"family={fam!r} role={role!r} but none hash-match the "
        f"strict receipt (prompt/artifact/path)"
    )
else:
    problems.append(
        f"dispatch-entry-not-found: receipt {key} round={rnd} "
        f"no completed entry in {result_path.name} with family={fam!r} role={role!r}"
    )
```

No new diagnostic name — both branches use `dispatch-entry-not-found`.
The "multiple completed entries... strict receipt" suffix
distinguishes the strict-flavor message from the
expected-fallback/covering-fallback "multiple entries... receipt"
form. Verified by `bash scripts/verify-all.sh` PASS (no regression
in the strict-P3 issue-5 production fixture or the v1.9.x fallback
loop).

### F1-ALIGN (SHOULD-FIX → FIXED)

**Diagnosis.** `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md`
§ 4.1 "Algorithm — precise" pseudocode used keyword-argument notation
for `_select(candidates, info_tier="exact")` calls while the
implementation uses positional `_select(candidates, "exact")`. The
pseudocode also presented `_select` as if `rejected_status_first` were
a parameter, while the implementation captures it via `nonlocal`.

**Fix (`docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md`,
§ 4.1).** Changed all three call sites in the pseudocode to use
positional notation (`_select(candidates, "exact")`,
`_select(candidates, "legacy_prefix")`, `_select(candidates,
"family_role")`). Rewrote the `_select` function header pseudocode to
include the explicit `nonlocal rejected_status_first` closure capture
in the preceding prose: "It takes two positional arguments —
`candidates` and `tier_label` — and closes over the enclosing
function's `rejected_status_first` via `nonlocal` rather than
receiving it as an explicit parameter."

### F2-ALIGN (NIT → FIXED)

**Diagnosis.** Manifest cardinality_assertion `helper scores candidate
hash-matches` greps `_dispatch_entry_score\|hash_match_score`.
`hash_match_score` is an early-drafting placeholder that never landed;
only `_dispatch_entry_score` exists. The alternation made the pattern
misleading.

**Fix (`manifest/v1.9.4-dispatch-entry-lookup-helper.yaml`).**
Dropped `\\|hash_match_score` from the grep. New command:
`grep -c '_dispatch_entry_score' scripts/verify-lifecycle.sh`. Still
returns 2 (gte:1 satisfied). Added a clarifying comment that records
the D.2 F2-ALIGN closure for future readers.

### F2-PEER / F3-PEER / F2-ADV / F3-ALIGN (NIT → DEFERRED)

Carried to the v1.9.4 retro's "Concrete v(N+1) recommendations" list:

- **F2-PEER.** Helper docstring could note the deliberate exclusion
  of `dispatch_method` / `fallback_reason` from scoring.
- **F3-PEER.** `_select`'s trailing `return (None, ...)` is
  unreachable; an `# unreachable` comment would clarify.
- **F2-ADV.** `_dispatch_entry_score` could deterministically tiebreak
  on `dispatch_method` agreement (low-impact; no security issue).
- **F3-ALIGN.** CHANGELOG / ROADMAP / framework.md / README don't
  say "Released" for v1.9.3 / v1.9.4 because tagging is a maintainer
  step. Worth a retro note that this is intentional.

## Post-fix adversarial matrix (regression check)

Re-ran the v1.9.4 D.2 adversarial probe matrix against the D.4 HEAD.
Every vector and probe still passes with the same exit code and
diagnostic as before; no new vector slipped through.

| Vector | Pre-D.4 expected | Post-D.4 observed | Status |
|---|---|---|---|
| V1 wrong-first/correct-second | exit 0, PASS | exit 0, PASS | unchanged |
| V2 correct-first/wrong-after | exit 0, PASS | exit 0, PASS | unchanged |
| V3 correct-hash-wrong-basename | exit 1, `dispatch-artifact-path-mismatch` | exit 1, `dispatch-artifact-path-mismatch` | unchanged |
| V4 correct-basename-wrong-hash | exit 1, `dispatch-artifact-hash-mismatch` | exit 1, `dispatch-artifact-hash-mismatch` | unchanged |
| V5 missing-artifact-sha | exit 1, `dispatch-entry-not-found ... artifact_sha256 is missing` | exit 1, same | unchanged |
| V6 covering-wrong-first | exit 0, PASS | exit 0, PASS | unchanged |
| V7 strict no-regression | `verify-all: PASSED` | `verify-all: PASSED` | unchanged |
| ambiguity diagnostic | exit 1, `dispatch-entry-not-found ... multiple entries ... none hash-match` | exit 1, same | unchanged |
| non-string status | exit 1, `dispatch-entry-not-found ... status=1 not in recognized completion set` | exit 1, same | unchanged |
| YAML int artifact_sha256 | exit 1, `dispatch-entry-not-found ... artifact_sha256 is missing, empty, or non-string/non-hex: 0` | exit 1, same | unchanged |

## Verification

- `bash scripts/verify-all.sh` → `verify-all: PASSED` (full suite,
  10 v1.9.x fallback fixtures + issue-5 strict-P3 + all other
  loops; no regression).
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` → OK.
- `bash scripts/verify-gate-categories.sh --manifest manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` → OK.
- `bash scripts/verify-version-bump.sh` → OK (latest released v1.9.2 in
  enum; all 13 historical preserved including 1.9.3 + 1.9.4).
- `grep -c '_dispatch_entry_score' scripts/verify-lifecycle.sh` → 2
  (manifest assertion still gte:1).
- `git diff --check` → OK.

## Files touched in D.4

- `scripts/verify-lifecycle.sh` (strict site: `_strict_info` →
  `strict_info`, added ambiguity branch — F1 closure)
- `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md` (§ 4.1
  pseudocode reword — F1-ALIGN closure)
- `manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` (cardinality
  assertion drop — F2-ALIGN closure)

## D.4 round 2 — PR #35 reviewer P1 (tier-terminal-on-structural-match)

After the v1.9.4 PR (#35) opened, adopter review on the same day
([commit `70a54dd`](https://github.com/ohjonathan/llm-dev-framework/commit/70a54dd))
surfaced a **soundness regression I introduced in this slice**:

> "Rejected exact dispatch entries can be bypassed by a looser
> completed entry." — reviewer

### Reproduction (pre-round-2 fix)

```
PRE-FIX (PR #35 HEAD `70a54dd`):
  Mutate the v1.9.1 positive fixture's D.5 verifier dispatch_result:
    - Change Entry 1 (exact dispatch_id, status=completed) to status=failed.
    - Append Entry 2 (dispatch_id="unrelated-good-entry", family/role match,
      status=completed, hash-matches receipt).
  EXPECTED: verifier rejects the receipt (the exact-id entry failed; an
            unrelated completed entry should not back the receipt).
  OBSERVED: EXIT=0, status=provider_limited_fallback_complete. BYPASS.
```

### Root cause

My v1.9.4 helper applied the status filter INSIDE each tier's lookup
loop:

```python
# pre-round-2:
exact_candidates = []
for entry in result_entries:
    if not _family_role_ok(entry): continue
    if dispatch_id != expected_did: continue
    if not _status_ok(entry):
        _record_rejected(entry)
        continue
    exact_candidates.append(entry)
if exact_candidates:
    return _select(exact_candidates, "exact")
# Falls through to legacy_prefix and family_role tiers!
```

When tier 1's only exact-id entry has `status: failed`, the
`exact_candidates` list ends up empty and the helper falls through
to tier 2 / tier 3 — which can pick a completed entry whose
dispatch_id is unrelated to the receipt's run_id. The receipt's own
`(family, role)` slot is `failed` in the dispatch result, but the
verifier silently certifies completion.

v1.9.3's lookup did NOT have this bug because its status filter ran
AFTER lookup (status mismatch fired downstream as
`dispatch-entry-not-found`). My v1.9.4 helper moved the status
filter into the lookup loop without preserving the "structural match
exists in this tier ⇒ tier-terminal" property.

### Fix (round 2)

Refactor `_match_dispatch_entry` to collect **structural matches**
per tier FIRST (regardless of status), then resolve via a shared
`_tier_resolve(structural_matches, tier_label)` helper:

```python
def _tier_resolve(structural_matches, tier_label):
    if not structural_matches:
        return (None, None, False)  # tier did not fire; caller falls through
    accepted = [e for e in structural_matches if _status_ok(e)]
    for e in structural_matches:
        if not _status_ok(e):
            _record_rejected(e)
    if accepted:
        entry, info = _select(accepted, tier_label)
        return (entry, info, True)  # tier fired, candidate selected
    # Tier fired but all structural matches status-rejected — TERMINAL.
    # Do NOT fall through; return None with rejected_status_first.
    return (None, {tier: tier_label, ambiguous: False,
                   rejected_status_first: rejected_status_first}, True)
```

Caller loop:

```python
entry, info, terminal = _tier_resolve(exact_structural, "exact")
if terminal:
    return (entry, info)   # tier fired — never look at looser tiers
# (else fall through to tier 2)
```

Behavior after round 2:

```
POST-FIX (PR #35 round 2):
  EXIT=1
  ↳ dispatch-entry-not-found: covering receipt ('D.5', 'verifier',
    'claude-sonnet') round=1 entry status='failed' not in recognized
    completion set ['completed', 'operator-judged-fallback-complete',
    'provider-limited-fallback-complete']
  verify-lifecycle: status=provider_limited_fallback_incomplete
```

### Regression pin

New fixture
`examples/v1_8-fallback-fixtures/manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
encodes the reviewer's exact reproduction. Wired into the
`v1_9x_fallback_fixtures` loop in `scripts/verify-all.sh` (without
`--skip-dispatch-verification`). Verified end-to-end:
`verify-all: PASSED` (the fixture's expected exit is 1).

### Symmetric strict-site update

The strict site previously emitted only the generic "no completed
entry" message when the helper returned None. The round-2 fix adds a
`rejected_status_first` branch to the strict caller for symmetry
with expected-fallback and covering-fallback. If the tier-terminal
path returns None because the receipt-aligned strict entry exists
with status≠"completed", the strict caller now emits:

```
dispatch-entry-not-found: receipt ... entry status='failed' not in
recognized strict completion set ['completed']
```

This was previously silent in v1.9.4 (and reasonable in v1.9.3
because v1.9.3 didn't have this code path).

### Adversarial probe extended

[`.scratch-v1-9-4/adversarial_probe.py`](../.scratch-v1-9-4/adversarial_probe.py)
predates the round-2 fix and exercises the 7 mandatory vectors
plus 3 additional probes. The reviewer's bypass is the new V8 vector
(exact-failed-loose-completed) that the D.2 adversarial pass
**missed** — see the v1.9.4 retro for the framework lesson.

### Files touched in D.4 round 2

- `scripts/verify-lifecycle.sh` — `_match_dispatch_entry` refactored
  via `_tier_resolve`; strict site adds `rejected_status_first`
  branch
- `examples/v1_8-fallback-fixtures/_build_fixtures.py` — adds the
  new fixture emitter
- `examples/v1_8-fallback-fixtures/manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
  + matching receipts + dispatch intent/result pair (generated)
- `scripts/verify-all.sh` — appends the new fixture to
  `v1_9x_fallback_fixtures` loop
- `manifest/v1.9.4-dispatch-entry-lookup-helper.yaml` — adds
  cardinality_assertion for the new fixture, bumps G-cardinality-1
  to eq:11, adds G-test-8 pinning the bypass closure, adds
  RG-pr35-p1-tier-terminal regression guard, updates G-test-7 to
  gte:4
- `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md` — § 4
  Helper API doc + § 4.1 algorithm pseudocode updated for
  tier-terminal-on-structural-match
- `docs/retros/v1-9-4-dispatch-entry-lookup-helper-retro.md` — adds
  PR-#35-P1 narrative + lesson under "What broke"
- `review-board/v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md`
  — adds the round-2 reproduce-pre-fix evidence
- `review-board/v1-9-4-dispatch-entry-lookup-helper-D.6-orchestrator-gate.md`
  — adds the round-2 closure addendum

## Verdict

D.4 closes all D.2 should-fix findings AND the PR #35 reviewer P1
bypass. Four D.2 nits deferred to the v1.9.4 retro. Round-2 fix
preserves all v1.9.3 hash-binding semantics and the v1.9.1 G-scope-1
invariant; no new diagnostic names. Ready for D.5 round-2
reproduce-pre-fix (the bypass on PR #35 HEAD `70a54dd`).
