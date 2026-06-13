# D.2 Adversarial Review — v1-11-1-docs-truth

You are the ADVERSARIAL lens (failure stance; docs-only slice).

The slice under review is commit `7a3958a` on branch
`feat/v1-11-1-docs-truth` (cwd is the repo root): `git show 7a3958a`.
This is a DOCS-ONLY slice. Read the spec first:
`docs/specs/v1.11.1-docs-truth-spec.md` (problem, § 2 change table,
§ 3 acceptance criteria). Manifest: `manifest/v1.11.1-docs-truth.yaml`.
The author family (claude) is excluded from this board (P3).

## Attack surface — factual claims vs reality (direct-run evidence cap)

Hunt for claims in the CHANGED docs (README.md, framework.md,
playbook.md, tokens.md, the receipts-enum comment) that contradict the
code or evidence:
1. Commands/flags documented that do not exist or behave differently
   (run them); claims that a verifier enforces something it does not
   (read the verifier); the release-status block's claims about
   mechanical enforcement (does verify-live-docs actually check what
   the README says it checks?).
2. Links/paths to files that do not exist; anchors that do not match.
3. Stale-version statements the mechanical rules miss (the banner +
   conflicting-token rules check line 1 of README only — sweep the
   rest of the changed prose).
4. The new playbook receipt-flag documentation vs the wrapper's actual
   diagnostics; the tokens grammar paragraph vs verify-tokens.sh's
   actual normalization.
Frontmatter: phase "D.2", role "adversarial", family "codex". IDs ADV-n.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout: (1) YAML frontmatter fenced by
`---` lines with keys `phase`, `role`, `family`,
`deliverable_id: "v1-11-1-docs-truth"`, `status: "completed"` (values
per your assignment); (2) an H1 title; (3) findings with stable IDs,
severities (`blocker`/`should-fix`/`nit`), file:line, and concrete
evidence (undemonstrated claims are speculation and cannot block);
(4) a `## Verdict` heading whose first non-blank line is EXACTLY one
bare word/phrase from: `Approve` | `Request changes` | `Reject`.
Nothing before the frontmatter or after the verdict section.
