# D.3 Meta-Consolidation — v1-11-1-release-integrity

You are the META-CONSOLIDATOR (codex, non-author) for the llm-dev-framework
deliverable `v1-11-1-release-integrity`. Three D.2 lens reviews of
commit `01ec4fd` are complete. Consolidate them into the single
canonical D.3 verdict.

## Inputs (read all three)

- `review-board/v1-11-1-release-integrity-D.2-codex-peer.md`
- `review-board/v1-11-1-release-integrity-D.2-codex-alignment.md`
- `review-board/v1-11-1-release-integrity-D.2-codex-adversarial.md`

Context if needed: `docs/specs/v1.11.1-release-integrity-spec.md`,
the diff (`git show 01ec4fd`).

## Consolidation rules

1. Dedupe findings raised by multiple lenses; keep the strongest
   statement and credit all raising lenses.
2. Resolve cross-lens conflicts explicitly with one-line rulings.
3. Classify every surviving finding: `blocker` (must fix before D.5),
   `should-fix`, `nit`. Findings labeled speculation by their own lens
   cannot be blockers.
4. If any blocker survives, the verdict is `Request changes` and a D.4
   fix round is required; otherwise `Approve`.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the canonical verdict artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.3"`, `role: "meta-consolidator"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A consolidated findings table (ID, severity, source lens(es),
   file:line, disposition), then a `## Preserved blockers` section that
   is EXPLICITLY `None.` if no blockers survive.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
