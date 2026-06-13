# D.2 Adversarial Review — v1-12-0-lib-consolidation

You are the ADVERSARIAL lens (failure stance). BREAK the extraction.

The slice under review is the v1.12.0 consolidation on branch
`feat/v1-12-0-lib-consolidation` (cwd is the repo root) — read
`git log -3 --oneline` and `git show` the implementation commit
(5c5c35a) plus the ceremony commit. Read the spec first:
`docs/specs/v1.12.0-lib-consolidation-spec.md` (problem, § 2 change
table, § 3 compat argument, § 4 acceptance criteria). Manifest:
`manifest/v1.12.0-lib-consolidation.yaml`. The author family (claude)
is excluded from this board (P3).

## Attack surface (construct and RUN concrete probes)

1. **Behavior divergence**: diff the extracted functions against the
   removed copies (`git show 5c5c35a^:<file>`) and hunt for inputs
   where old and new disagree — especially the literal tier at
   pre-1.11.1 versions (None/empty/odd families, stems not in the
   table) and verify-lifecycle-claim's provider() alias (it used
   `family.split` without str() — probe non-string YAML keys like
   numbers/booleans in family positions).
2. **Resolution**: does _lib import resolve in BOTH layouts — the
   framework repo itself and a copied-wrapper adopter layout (the
   live-docs fixture simulates one; can you construct a layout where
   sys.path resolution picks a WRONG _lib)?
3. **NFKC over-reach**: any legitimate family name that NFKC folding
   would misclassify on the gated tier?
4. **Heredoc scoping**: the aliases live at different nesting levels
   in verify-p3.sh — any path where an alias is referenced before
   assignment (pre-1.2.0 manifests skip the block that defines them)?
5. Confirm the five spec § 4 ACs by running them.
Frontmatter: phase "D.2", role "adversarial", family "codex". IDs ADV-n.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout: (1) YAML frontmatter fenced by
`---` lines with keys `phase`, `role`, `family`,
`deliverable_id: "v1-12-0-lib-consolidation"`, `status: "completed"`
(values per your assignment); (2) an H1 title; (3) findings with stable
IDs, severities (`blocker`/`should-fix`/`nit`), file:line, concrete
evidence (run your probes — direct-run cap; speculation cannot block);
(4) a `## Verdict` heading whose first non-blank line is EXACTLY one
bare word/phrase from: `Approve` | `Request changes` | `Reject`.
Nothing before the frontmatter or after the verdict section.
