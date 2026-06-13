# D.2 Alignment Review — v1-12-0-lib-consolidation

You are the ALIGNMENT lens.

The slice under review is the v1.12.0 consolidation on branch
`feat/v1-12-0-lib-consolidation` (cwd is the repo root) — read
`git log -3 --oneline` and `git show` the implementation commit
(5c5c35a) plus the ceremony commit. Read the spec first:
`docs/specs/v1.12.0-lib-consolidation-spec.md` (problem, § 2 change
table, § 3 compat argument, § 4 acceptance criteria). Manifest:
`manifest/v1.12.0-lib-consolidation.yaml`. The author family (claude)
is excluded from this board (P3).

## Alignment-lens focus

1. Spec § 2 change table vs the diff; scope discipline (dispatch
   wrapper untouched).
2. Compat argument § 3: is the literal tier really byte-identical
   (compare the module functions against the removed per-file copies
   in git history: `git show 5c5c35a^:scripts/verify-p3.sh` etc.)?
   Are normalized-tier changes truly confined to >= 1.11.1 gated
   paths?
3. **RATIFY OR REJECT the NFKC decision** (fullwidth lookalikes
   resolve to ASCII vendor classes on gated paths — supersedes the
   v1.11.1 R1 round-2 unknown-vendor ruling; the spec records why).
4. Policy fit: the embedded-python ceiling vs the verdict_shape.py
   precedent; the archival policy vs the evidence model (does
   relocation-with-rebinding actually preserve verifiability per
   scripts/llm-dev rebind-artifact's contract?).
Frontmatter: phase "D.2", role "alignment", family "codex". IDs ALIGN-n.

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
