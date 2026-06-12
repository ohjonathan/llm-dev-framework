# D.2 Adversarial Closure Check (Round 6) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 6 (final convergence gate), for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Round 5 closed ADV-R4-1/ADV-R4-2 and found two CommonMark-semantics
details (ADV-R5-1 backslash-escaped paren closing a link span early;
ADV-R5-2 inline HTML comments terminated at the first `>` instead of
`-->`). Both scanners were fixed — read the "Round 5" section of
`review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and the
latest commit touching `scripts/llm-dev`.

## Your job (strictly narrow closure check; direct-run evidence cap)

1. Re-run the two round-5 reproductions (escaped-paren destination; embedded-gt inline comment) — confirm both now fail.
2. Confirm the positive controls still pass: plain current title;
   current title with trailing CI badge.
3. Probe the two scanners (`_strip_link_spans`, `_strip_html_tags`)
   ONLY for in-scope evasions: hidden (non-rendered) content within
   the recorded approximation (HTML comments, raw HTML tags, inline
   link/image destinations+titles, link-reference definitions) that
   still satisfies the matcher. The recorded scope statement stands:
   rendering-engine exotica beyond the approximation (autolinks,
   entities, setext, nested reference resolution, etc.) are HARDENING
   NOTES and cannot block; do not re-raise accepted notes.
4. Confirm `bash examples/live-docs-version-fixture.sh` (17 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r6.md`
(round 6 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section for ADV-R5-1/ADV-R5-2 with re-run evidence, then
   any NEW in-scope findings with IDs `ADV-R6-n`.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
