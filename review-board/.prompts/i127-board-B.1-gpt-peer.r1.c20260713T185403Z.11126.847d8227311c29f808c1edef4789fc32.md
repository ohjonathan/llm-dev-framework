# B.1 peer review — i127-board — clause-local authority negation spec

You are the **Codex/GPT peer reviewer** for deliverable `i127-board`, phase
`B.1`. You are a counted non-author seat on a strict-P3 review board. The
author family is Claude; you are independent of it.

## Frozen target

Review the repository exactly at commit
`c23741dd9aef8b76b8809ed89a5175fabd56f038`. Every claim you make must be bound
to that commit. Do not review any other revision.

## What you are reviewing

The proposed Phase-A spec: `docs/specs/i127-board-spec.md`.

Read it **completely**. A claims-only summary is not a review. The spec
proposes replacing a fixed-length negation lookback in the shared advisory
authority matcher with clause-local evaluation, and making dash punctuation
readable as a clause boundary.

You have shell and git. Run bounded, commit-scoped, direct checks. Distinguish
truthfully between what you **ran** and what you **inspected statically**, and
report exact exit statuses for anything you ran.

## Required reading (read-only; do not modify any file)

- `docs/specs/i127-board-spec.md` — the document under review
- `scripts/_lib/falsification_authority.py` — the matcher the spec targets
- `manifests/i127-board.yaml` — scope lock, cardinality assertions, guards
- `examples/falsification-loop/` — the existing pass/fail corpus
- `scripts/verify-falsification-loop.sh` — how fixtures are discovered and judged
- `docs/v2/falsification-review-charter.md` and
  `docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md` — the
  shipped advisory-authority boundary this spec must not weaken

## Peer-lens questions

Assess the spec on its own terms as a peer would assess a colleague's design:

1. **Soundness of the clause grammar.** Is "the complete local clause" a
   well-defined, implementable negation scope given the boundary set in §3.2?
   Are there clause constructions where it gives an obviously wrong answer?
2. **The union argument in §3.3.** The spec claims that adding a transport view
   can only add claims and never suppress one, and leans on that to assert every
   existing obfuscation defense is preserved by construction. Is that argument
   actually valid against the shipped code, or does it have a gap?
3. **The dash rule.** Is the em/en/horizontal-bar-or-doubled rule the right cut?
   Consider both directions: prose that should split into clauses but will not,
   and hyphenated tokens that must not split but might.
4. **The controls.** §4.2 examples 5 and 8 must stay CLEAN. Are the stated
   fixtures sufficient to prove the fix did not merely trade a false negative
   for a false positive? Is any proposed fixture vacuous — i.e. would it pass
   even if the matcher stopped matching the sentence entirely?
5. **Compatibility and non-goals.** Does §5 miss any invariant the shipped loop
   depends on? Do the §6 non-goals leave a hole the implementation could walk
   through?
6. **Mechanical coverage.** Are the §7 marker counts sufficient to *enforce* the
   contract, or can an implementation satisfy the counts while violating the
   grammar?

Report anything you find. If you find nothing material, say so plainly. Do not
manufacture findings, and do not soften a real one.

## Output contract

Write your review to `review-board/i127-board/B.1-gpt-peer.md`.

It must begin with YAML frontmatter fenced by `---` lines, containing exactly
these keys with non-empty string values:

```
---
phase: B.1
role: peer
family: codex
deliverable_id: i127-board
status: completed
---
```

After the frontmatter, include at least one `# ` heading and a `## Verdict`
heading. The first non-blank line under `## Verdict` must be the **bare verdict
word** with no label, punctuation, or prefix — exactly one of:

`Approve` | `Request changes` | `Reject` | `Concur`

Include a section that lists every command you actually ran with its exact exit
status, and separately what you only inspected statically. Do not claim to have
run anything you did not run.
