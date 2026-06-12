# D.2 Adversarial Closure Check (Round 9, final under queue ruling) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 9, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 8 re-confirmed the
structural stale-title closure and found ADV-R8-1 (image ALT text in
the versionless class). Fixed — whole image spans are stripped via
shared escape/quote/depth-aware consume helpers. CRITICALLY, read the
"Round 8 ... queue ruling" section of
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

1. Re-run the round-8 reproduction (![v<cur>](badge.svg) versionless
   title) — confirm it now fails; confirm the positive control
   "# ... v<cur> ![build](badge.svg)" still passes.
2. Confirm the structural rule: construct ANY hidden-syntax vector you
   like (in or out of the previous scope) that smuggles the current
   version onto a banner line whose visible title shows a STALE
   three-component version — verify it cannot pass (the stale token
   trips the conflicting-token rule).
3. THE QUEUE RULING GOVERNS THIS ROUND: further versionless-class
   vectors are QUEUED to the v1.12.0 shared visible-text module, not
   fixed in-slice. If you find one, report it as `queued-hardening`
   (NOT a verdict-affecting finding) so it lands in the v1.12.0
   backlog with your reproduction attached. Your verdict should turn
   ONLY on: (a) the round-8 closure holding, (b) the stale-title
   structural closure holding, and (c) any NEW finding outside the
   versionless class.
4. Confirm positive controls (plain current title; title with trailing
   badge) and that a legitimate dual-version line like
   "v<cur> (formerly v<old>)" now FAILS by design (recorded
   consequence).
5. Confirm `bash examples/live-docs-version-fixture.sh` (25 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r9.md`
(round 9 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section with re-run evidence, then any NEW findings with
   IDs `ADV-R9-n` (or `queued-hardening` per the ruling) and honest severities per the scope statement.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
