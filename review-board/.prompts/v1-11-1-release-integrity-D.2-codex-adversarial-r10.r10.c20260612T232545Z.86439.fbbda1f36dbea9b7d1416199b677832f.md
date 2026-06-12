# D.2 Adversarial Closure Check (Round 10, final under queue ruling) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 10, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 9 honored the queue
ruling and correctly escalated ADV-R9-1 (a script line selected as the
banner line shielded the real stale title — a SELECTION-side reopen of
the stale-title class). The D.4 response restructured selection to use
rendered-text semantics: _strip_blocks() removes comments and
script/style elements INCLUDING bodies block-level, and
_first_visible_line() skips any line whose _visible_text is empty — a
hidden line can never be the banner line. Your round-9 queued
versionless vector was closed by the same change. Read the "Round 9
... selection-semantics restructure" section of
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

1. Re-run the round-9 reproductions (single-line script shield;
   your queued script-content versionless vector) — confirm both now
   fail; also probe multi-line script/style bodies and confirm an
   image-only first line yields to a CURRENT title beneath it
   (positive control).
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
   ONLY on: (a) the round-9 closures holding, (b) BOTH structural
   closures holding (same-line conflicting-token rule; rendered-text
   line selection), and (c) any NEW demonstrable finding outside the
   versionless class.
4. Confirm positive controls (plain current title; title with trailing
   badge) and that a legitimate dual-version line like
   "v<cur> (formerly v<old>)" now FAILS by design (recorded
   consequence).
5. Confirm `bash examples/live-docs-version-fixture.sh` (29 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r10.md`
(round 10 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section with re-run evidence, then any NEW findings with
   IDs `ADV-R10-n` (or `queued-hardening` per the ruling) and honest severities per the scope statement.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
