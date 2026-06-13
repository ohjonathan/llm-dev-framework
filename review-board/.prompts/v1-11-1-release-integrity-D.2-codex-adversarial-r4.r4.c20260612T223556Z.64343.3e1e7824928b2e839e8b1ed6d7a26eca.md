# D.2 Adversarial Closure Check (Round 4) — v1-11-1-release-integrity

You are the ADVERSARIAL lens, round 4 (final closure round), for the
llm-dev-framework deliverable `v1-11-1-release-integrity`. Round 3
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r3.md`)
closed ADV-R2-1 and demonstrated ADV-R3-1: hidden-Markdown-syntax
evasions (link destination after a stale title; `[//]: # (v<cur>)`
reference-comment line). The fix approximates RENDERED text — read the
"Round 3 (ADV-R3-1)" section of
`review-board/v1-11-1-release-integrity-D.4-fix-summary.md` (including
its explicit SCOPE STATEMENT) and the latest commit touching
`scripts/llm-dev`.

## Your job (narrow closure check; direct-run evidence cap)

1. Re-run your round-3 reproductions (link-destination mask;
   reference-comment mask) — confirm both now fail.
2. Confirm the positive control: a legitimate title with a trailing CI
   badge whose VISIBLE text names the current version still passes.
3. Probe within the stated scope: the guard's contract is "first
   visible (rendered-text approximation) line names the exact current
   version", where stripped syntax = HTML comments, raw HTML tags,
   inline link/image destinations+titles, link-reference definitions.
   An evasion is a finding ONLY if hidden (non-rendered) content
   satisfies the matcher within that approximation. Evasions requiring
   a full Markdown rendering engine (autolinks, entity references,
   setext underlines, etc.) are HARDENING NOTES per the recorded scope
   statement — report them as such, not blockers; do not re-raise the
   two earlier accepted notes.
4. Confirm `bash examples/live-docs-version-fixture.sh` (13 assertions)
   and `bash scripts/verify-all.sh` pass.

Your review artifact will be captured to
`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r4.md`
(round 4 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section for ADV-R3-1 with re-run evidence, then any NEW
   in-scope findings with IDs `ADV-R4-n` (speculation and out-of-scope
   rendering exotica cannot block).
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
