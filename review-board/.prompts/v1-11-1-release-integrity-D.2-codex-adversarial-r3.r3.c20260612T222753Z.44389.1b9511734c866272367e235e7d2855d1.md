# D.2 Adversarial Closure Check (Round 3) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 3, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 2
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r2.md`)
closed D3-2/D3-3/D3-4 and the original D3-1 reproductions, with one
residual: ADV-R2-1 — the banner boundary regex's lookahead omitted `.`,
so `v<current>.1` passed by prefix. The fix adds `.` to the lookahead —
see the "Round 2 (ADV-R2-1)" section of
`review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and the
latest commit touching `scripts/llm-dev`.

## Your job (narrow closure check; direct-run evidence cap)

1. Re-run your round-2 ADV-R2-1 reproduction (`v<cur>.1` dotted longer
   token) — confirm it now fails.
2. Confirm the round-1/round-2 closures still hold (HTML-comment mask,
   prerelease suffix, one spot-check each).
3. Probe the final regex `(?<![0-9A-Za-z.\-])v<cur>(?![0-9A-Za-z.\-])`
   for any remaining DEMONSTRABLE evasion where the first visible line
   does NOT name the exact current version yet passes. The two
   round-2 hardening notes (non-title visible line naming the current
   version; lowercase bare `— released` parity heading) are recorded
   as accepted scope — do not re-raise them.
4. Confirm `bash examples/live-docs-version-fixture.sh` (10 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r3.md`
(round 3 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section for ADV-R2-1 with re-run evidence, then any NEW
   findings with IDs `ADV-R3-n` (speculation cannot block).
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
