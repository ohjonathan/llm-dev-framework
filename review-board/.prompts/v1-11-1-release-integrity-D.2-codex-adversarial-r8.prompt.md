# D.2 Adversarial Closure Check (Round 8, final) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 8, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 7 CONFIRMED the
structural conflicting-version-token rule holds (your own probes
showed the stale-title class cannot be reopened) and found ADV-R7-1:
reference-style link LABELS ([docs][v3.1.0]) counted as visible text
in the versionless-title class. Fixed — _visible_text() now strips the
second label of full reference links while keeping shortcut-reference
text visible. Read the "Round 7 (ADV-R7-1)" section of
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

1. Re-run the round-7 reproduction ([docs][v3.1.0] versionless title)
   — confirm it now fails; confirm the positive control
   "# ... v<cur> [docs][ref]" still passes.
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
5. Confirm `bash examples/live-docs-version-fixture.sh` (23 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r8.md`
(round 8 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section with re-run evidence, then any NEW findings with
   IDs `ADV-R8-n` and honest severities per the scope statement.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
