# D.5 Verification — v1-11-1-verifier-correctness

You are the independent VERIFIER (google family) for the llm-dev-framework
deliverable `v1-11-1-verifier-correctness`. You are not the author
(claude) and not a D.2 reviewer (codex sessions). Your job: verify that
the five acceptance criteria in
`docs/specs/v1.11.1-verifier-correctness-spec.md` § 4 actually hold for
the implementation as committed.

## What to verify

Commits `514507f` (slice) and `a5e36d6` (D.4 fix round closing the D.3
blockers — see review-board/v1-11-1-verifier-correctness-D.4-fix-summary.md)
on branch `feat/v1-11-1-verifier-correctness` (cwd is the repo root).
Read the diffs (`git show` if available in your sandbox, otherwise read
the files directly):

- `scripts/verify-gate-commands.sh` (A1), `scripts/verify-lifecycle.sh`
  (A1+A3), `scripts/verify-p3.sh` (A2),
  `manifest/deliverable-manifest.schema.yaml` (A7),
  `scripts/verify-all.sh` (fixture wiring), and the four
  `examples/*-fixture.sh` files.

For each AC, trace the code path that makes it true and cite file:line.

## Evidence cap — IMPORTANT

Your evidence cap is `static-inspection` (sandboxed). You verify by
READING code and fixtures, not by executing them. For each AC, state
one of:
- `verified-static` — the code path provably produces the AC behavior,
  with file:line citations; or
- `should-verify-dynamic` — plausible but requires execution to confirm
  (say exactly what command would confirm it).
Never claim execution results you did not produce.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the verification artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.5"`, `role: "verifier"`, `family: "gemini"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. One section per acceptance criterion (AC-1 … AC-5) with the
   verified-static / should-verify-dynamic label and citations, plus a
   section for any regression risk you found while reading.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
