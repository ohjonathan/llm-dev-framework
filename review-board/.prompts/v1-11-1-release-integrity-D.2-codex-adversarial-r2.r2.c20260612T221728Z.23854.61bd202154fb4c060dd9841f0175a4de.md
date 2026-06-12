# D.2 Adversarial Closure Check (Round 2) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 2, for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 1 found ADV-1 (promoted
to blocker D3-1 by the D.3 verdict) plus should-fixes; a D.4 fix round
was applied — read `review-board/v1-11-1-release-integrity-D.4-fix-summary.md`
and the latest commit touching `scripts/llm-dev`
(`git log -2 --oneline -- scripts/llm-dev`, then `git show` it).

## Your job (narrow closure check; direct-run evidence cap — run your probes)

1. **D3-1 closure**: re-run your round-1 reproductions (HTML-comment
   line above a stale visible title; prerelease-substring banner like
   `v<cur>-beta`) — confirm both now fail. Then probe the new
   `_first_visible_line()` + boundary regex for fresh evasions:
   multi-line HTML comments wrapping the title, a comment and visible
   text on the SAME line (`<!-- x --> # Title — v<stale>`), version
   strings embedded in longer tokens (`xv<cur>`, `v<cur>.1`), and a
   current-version match in a line that is not a title at all (is that
   acceptable per the check's stated scope?).
2. **D3-2/D3-3 closure**: policy `current_version` now rescues an
   underivable CHANGELOG; absolute and `..`-escaping banner paths are
   rejected without being read. Probe symlinks inside the repo pointing
   outside (does resolve()+relative_to catch it?).
3. **D3-4 closure**: en-dash and capital-`(Released` headings now count
   at all four regex sites. Probe further variants you consider
   release-like ONLY if schema-plausible in a real CHANGELOG; label
   exotic ones as hardening notes, not blockers.
4. Confirm `bash examples/live-docs-version-fixture.sh` (9 assertions),
   `bash examples/tag-parity-fixture.sh` (6 assertions), and
   `bash scripts/verify-all.sh` pass.

Report D3-1 (and the should-fix closures) as closed / not-closed with
re-run evidence, plus any NEW demonstrated finding with IDs `ADV-R2-n`
(speculation cannot block).

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r2.md`
(round 2 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure table with re-run evidence, then any NEW findings.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
