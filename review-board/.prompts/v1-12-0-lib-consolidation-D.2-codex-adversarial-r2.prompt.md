# D.2 Adversarial Closure Check (Round 2) — v1-12-0-lib-consolidation

You are the ADVERSARIAL lens, round 2, for `v1-12-0-lib-consolidation`.
Round 1 found a blocker (D3-1: a FOURTH PROVIDER_EQUIVALENCE copy in
scripts/append-supplemental-review.sh) plus should-fixes D3-2..D3-4
and nit D3-5. A one-round D.4 fix was applied — read
`review-board/v1-12-0-lib-consolidation-D.4-fix-summary.md` and the
latest commit (`git log -1 --oneline`, then `git show` it).

## Your job (narrow closure check; direct-run evidence cap)

1. D3-1: confirm `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts` returns
   ONLY `scripts/_lib/provider_equivalence.py`, AND that
   append-supplemental-review.sh still behaves correctly (run its
   fixture if one exists, or a supplemental-review smoke).
2. D3-3: re-run your adopter-shim reproduction — confirm
   verify-live-docs now FAILS CLOSED when the framework `_lib` is
   missing / a shim sits in the adopter root.
3. D3-4: confirm a non-string `reviewer_family` now fails closed with
   the `malformed-reviewer-family` diagnostic.
4. D3-2: confirm the archival policy no longer overstates
   rebind-artifact coverage.
5. Probe for any NEW divergence the D.4 wiring introduced (the
   append-supplemental import added sys.path/os usage — check it
   resolves and nothing shadows). Confirm `bash scripts/verify-all.sh`.

Your artifact will be captured to
`review-board/v1-12-0-lib-consolidation-D.2-codex-adversarial-r2.md`
(round 2).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact: (1) YAML frontmatter fenced by `---`
with keys `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
`deliverable_id: "v1-12-0-lib-consolidation"`, `status: "completed"`;
(2) an H1 title; (3) a closure table with re-run evidence, then any
NEW findings with IDs `ADV-R2-n`; (4) a `## Verdict` heading whose
first non-blank line is EXACTLY one bare word/phrase from:
`Approve` | `Request changes` | `Reject`. Nothing before the
frontmatter or after the verdict section.
