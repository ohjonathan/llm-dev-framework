# D.3 Meta-Consolidation — v1-11-1-verifier-correctness

You are the META-CONSOLIDATOR (codex, non-author) for the llm-dev-framework
deliverable `v1-11-1-verifier-correctness`. Three D.2 lens reviews of
commit `514507f` are complete. Consolidate them into the single canonical
D.3 verdict.

## Inputs (read all three)

- `review-board/v1-11-1-verifier-correctness-D.2-codex-peer.md`
- `review-board/v1-11-1-verifier-correctness-D.2-codex-alignment.md`
- `review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial.md`

Context if needed: `docs/specs/v1.11.1-verifier-correctness-spec.md`,
the diff (`git show 514507f`).

## Consolidation rules

1. Dedupe findings that multiple lenses raised; keep the strongest
   statement and credit all raising lenses (e.g. `PEER-2 / ADV-1`).
2. Resolve cross-lens conflicts explicitly (if one lens approves what
   another flags, rule on it with a one-line rationale).
3. Classify every surviving finding: `blocker` (must fix before D.5),
   `should-fix` (fix in this slice or queue with rationale), `nit`.
   Adversarial findings labeled speculation by their own lens cannot be
   blockers.
4. Rule on the overall disposition: if any blocker survives, the verdict
   is `Request changes` and a D.4 fix round is required; otherwise
   `Approve` (should-fixes may still be applied at D.4 before D.5).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the canonical verdict artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.3"`, `role: "meta-consolidator"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A consolidated findings table (ID, severity, source lens(es),
   file:line, disposition), then a `## Preserved blockers` section that
   is EXPLICITLY empty (`None.`) if no blockers survive — the D.6
   blocker-closure gate greps this section.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
