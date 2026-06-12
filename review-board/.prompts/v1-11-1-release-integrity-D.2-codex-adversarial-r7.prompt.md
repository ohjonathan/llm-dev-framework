# D.2 Adversarial Closure Check (Round 7, final) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 7, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 6 closed ADV-R5-1/R5-2
and found three stripping gaps (ADV-R6-1/R6-2/R6-3). The D.4 response
fixed all three AND inverted the matching strategy — read the
"Round 6 — structural convergence" section of
`review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and the
latest commit touching `scripts/llm-dev`.

The structural rule: in addition to the visible-text match, ANY
version-shaped token (`v\d+\.\d+\.\d+`, two-sided boundaries) on the
RAW banner line that differs from the current version now fails as
`conflicting-version-token`. The stale token in the drift class is by
definition visible on that line, so hidden current-version smuggling
no longer helps an attacker: their stale token fails the check
regardless of what else leaks.

## Your job (final convergence check; direct-run evidence cap)

1. Re-run the three round-6 reproductions — confirm all fail.
2. Confirm the structural rule: construct ANY hidden-syntax vector you
   like (in or out of the previous scope) that smuggles the current
   version onto a banner line whose visible title shows a STALE
   three-component version — verify it cannot pass (the stale token
   trips the conflicting-token rule).
3. The remaining theoretical surface is versionless-title masking
   (visible title shows NO version-shaped token while hidden syntax
   supplies the current one). Probe the post-round-6 scanners for it
   if you wish; per the recorded scope statement, findings here are
   should-fix at most (no stale claim is being masked — the title
   names no version at all), and rendering-engine exotica remain
   hardening notes.
4. Confirm positive controls (plain current title; title with trailing
   badge) and that a legitimate dual-version line like
   "v<cur> (formerly v<old>)" now FAILS by design (recorded
   consequence).
5. Confirm `bash examples/live-docs-version-fixture.sh` (21 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r7.md`
(round 7 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section with re-run evidence, then any NEW findings with
   IDs `ADV-R7-n` and honest severities per the scope statement.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
