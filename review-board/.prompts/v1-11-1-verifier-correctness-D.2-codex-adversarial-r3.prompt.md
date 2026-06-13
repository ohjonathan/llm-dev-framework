# D.2 Adversarial Closure Check (Round 3) — v1-11-1-verifier-correctness

You are the ADVERSARIAL lens, round 3, for the llm-dev-framework
deliverable `v1-11-1-verifier-correctness`. Round 2
(`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r2.md`)
closed the original blockers but escalated ADV-R2-1: the DIRECT
adversarial-assignment path of the v1.2+ provider-equivalence invariant
accepted schema-valid case variants (`GPT-4: adversarial` vs codex
author) at manifest_version 1.11.1. A fix was applied — see the
"Round 2 (ADV-R2-1)" section of
`review-board/v1-11-1-verifier-correctness-D.4-fix-summary.md` and the
latest commit touching `scripts/verify-p3.sh`
(`git log -2 --oneline -- scripts/verify-p3.sh`, then `git show` it).

## Your job (narrow closure check; direct-run evidence cap)

1. Re-run the round-2 ADV-R2-1 reproduction (`GPT-4: adversarial`
   direct assignment, codex author, manifest_version 1.11.1) — confirm
   it now exits 1 with an equivalence diagnostic.
2. Confirm additive compat: the identical manifest at 1.10.3 still
   exits 0.
3. Probe `_same_provider_versioned()` for fresh bypasses at 1.11.1:
   whitespace-padded direct families, mixed case in the AUTHOR family
   (`CODEX-cli: spec-author` + `gpt-4: adversarial`), case variants in
   the `cross_provider_adversarial_passes[].provider` field, and the
   escape-hatch interaction (does a valid waiver still authorize an
   advisory same-provider adversarial at 1.11.1?).
4. Confirm `bash examples/p3-substitute-equivalence-fixture.sh` and
   `bash scripts/verify-all.sh` pass.

This is a closure check: report ADV-R2-1 as closed / not-closed with
re-run evidence, plus any NEW demonstrated finding (label speculation
as such — speculation cannot block).

Your review artifact will be captured to
`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r3.md`
(round 3 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section for ADV-R2-1 with re-run evidence, then any NEW
   findings with IDs `ADV-R3-n`, severities, file:line, attack input,
   observed behavior.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
