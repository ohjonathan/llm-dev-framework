# D.2 Adversarial Review — v1-11-1-verifier-correctness

You are the ADVERSARIAL lens (skeptical / failure stance) on a three-lens
review board for the llm-dev-framework deliverable
`v1-11-1-verifier-correctness`. The author family (claude) is excluded.
Your provider (openai) is distinct from the author provider (anthropic)
per the v1.2+ adversarial-family invariant. Your job: BREAK this change.

## What to review

Commit `514507f` on branch `feat/v1-11-1-verifier-correctness` (cwd is
the repo root): `git show 514507f`. Spec:
`docs/specs/v1.11.1-verifier-correctness-spec.md`.

## Attack surface (probe each; direct-run evidence cap — construct and
run actual counterexamples where possible)

1. **A1 / verify-gate-commands.sh strict migration.** Find an input that
   STILL false-passes (e.g. a manifest whose extraction emits partial
   rows before failing; whitespace-only YAML; gate_env edge shapes), or
   a previously-passing configuration that now crashes (expected-fail
   gates with exotic exit codes, commands producing >64KB on stdout
   AND stderr, `expect:` shapes like `gte:` with non-numeric output,
   commands that read stdin, commands containing `||`/`&&`/heredocs).
   Check the new `|| exit_code=$?` and `|| rows_rc=$?` guards interact
   correctly with `set -e` in every branch.
2. **A2 / verify-p3.sh equivalence gate.** Can a same-vendor substitute
   still slip through at manifest_version >= 1.11.1? Probe: case
   variants (`GPT-4`), whitespace, multi-hyphen stems, unknown stems
   that share a class only via default-identity, substitutes equal to
   the primary, multiple substitutes, author_families empty. Does the
   WARN path ever leak a non-zero exit for pre-1.11.1 manifests?
3. **A3 / hollow-phase check.** Can a hollow B.1/D.2 still reach receipt
   verification at >= 1.7.1 (roles that are whitespace, unknown roles,
   duplicate phase entries where one is hollow, assignments maps with
   empty-string families)? Is the pre-1.7.1 path truly byte-identical
   (diff the stderr of a pre/post run on a 1.7.0 manifest)?
4. **A7 / schema gating.** Does the NOT-in-frozen-list `if` misfire on
   any historical enum value, or fail to fire at 1.11.1? Probe
   pre_a.entry values outside the enum, pre_a without entry, artifacts
   missing entirely.

Any finding you cannot demonstrate with a concrete input or exact code
path must be labeled as speculation, not a blocker.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. Findings with IDs like `ADV-1`, severities (`blocker` / `should-fix`
   / `nit`), file:line, the concrete attack input or code path, and what
   you observed when you ran it.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
