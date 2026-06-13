---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-12-0-lib-consolidation"
status: "completed"
---
# D.2 Adversarial Closure Check Round 2 — v1-12-0-lib-consolidation

## Closure Table

| Item | Result | Re-run evidence |
|---|---|---|
| D3-1 provider-equivalence copy | Partially closed | `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts` returns only `scripts/_lib/provider_equivalence.py`. However, the required supplemental append smoke failed with `NameError: name '_equivalence_class' is not defined` and `append_smoke_rc=1`. |
| D3-3 adopter-root shim fail-open | Closed | Copied-wrapper adopter with root `visible_text.py` / `semver.py` shims and a fake framework missing `scripts/_lib` now exits `1` with `verify-live-docs: framework _lib module missing: ... refusing to import from elsewhere`. |
| D3-4 non-string `reviewer_family` | Closed | Postmortem probe with `reviewer_family: 456` exits `1` and emits `malformed-reviewer-family: non_author_attestations[0].reviewer_family must be a string family name`. |
| D3-2 archival policy overstatement | Closed | `docs/review-board-archival-policy.md:19-26` now states `rebind-artifact` rebinds `DISPATCH-RESULT` rows only, receipts bind path/hash independently, no receipt-rebinding command exists, and receipt-citing artifacts are unarchivable until follow-up tooling ships. |
| New D.4 wiring / shadowing probe | Failed | `scripts/append-supplemental-review.sh:219-222` imports only `provider_of` and `same_provider`, but lines 326-328 and 459 still call `_equivalence_class`; the supplemental smoke reaches line 459 and crashes. |
| Full suite | Passed | `bash scripts/verify-all.sh` completed with `verify-all: PASSED`. The suite does not exercise the append-supplemental success path that crashed in the focused smoke. |

## New Findings

ADV-R2-1 — blocker — `scripts/append-supplemental-review.sh:219`

The D.4 rewrite removed the local provider-equivalence copy but did not import the replacement `equivalence_class` symbol under the old local `_equivalence_class` name. The script still calls `_equivalence_class` in the cross-provider diagnostic and in the success path provider derivation. A same-provider supplemental smoke using a completed `claude-sonnet` fixture row reaches the success path and crashes:

`NameError: name '_equivalence_class' is not defined`

This means D3-1's literal-copy cardinality is fixed, but `append-supplemental-review.sh` no longer behaves correctly. `verify-all` passing is insufficient because it validates existing supplemental inventory fixtures, not the append tool's success path.

## Verdict

Request changes
