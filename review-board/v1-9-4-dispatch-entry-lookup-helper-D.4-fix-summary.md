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

## Verdict

D.4 closes all D.2 should-fix findings. Four D.2 nits deferred to the
v1.9.4 retro. Ready for D.5 with explicit reproduce-pre-fix protocol
(F3-PEER tier-inconsistency on v1.9.3 checkout; F2-ADV first-match
behavior on v1.9.3 checkout) and regression-post-fix (helper picks
hash-matching entries on v1.9.4 HEAD; new ambiguity diagnostic
preserved).
