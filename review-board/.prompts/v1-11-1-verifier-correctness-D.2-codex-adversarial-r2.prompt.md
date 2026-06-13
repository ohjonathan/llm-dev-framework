# D.2 Adversarial Re-Review (Round 2) — v1-11-1-verifier-correctness

You are the ADVERSARIAL lens, round 2, for the llm-dev-framework
deliverable `v1-11-1-verifier-correctness`. Round 1
(`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial.md`)
found two blockers; the D.3 verdict
(`review-board/v1-11-1-verifier-correctness-D.3-verdict.md`) preserved
them; a D.4 fix round was applied as commit `a5e36d6`
(`review-board/v1-11-1-verifier-correctness-D.4-fix-summary.md`).

## Your job

Read `git show a5e36d6` (fixes) on top of `git show 514507f` (original
slice), then attack the FIXED code (cwd is the repo root, direct-run
evidence cap — run your attack inputs):

1. **D3-1 closure** (`scripts/verify-lifecycle.sh`,
   `_engineering_role_present`): re-run your round-1 empty-family
   reproduction and confirm it now fails closed. Then try fresh
   bypasses: whitespace-only family keys ("  "), None-like YAML keys
   (`~: peer`), duplicate B.1 entries where one entry is hollow and
   another carries only non-engineering roles, families that are valid
   strings but whose ROLE is whitespace-padded ("  peer  ").
2. **D3-2 closure** (`scripts/verify-p3.sh` substitute block): re-run
   your round-1 `GPT-4` reproduction and confirm it now fails at
   manifest_version 1.11.1. Then try fresh bypasses of `_norm_stem`/
   `_norm_class`: mixed case (`Gpt-4`, `cOdEx-x`), leading/trailing
   whitespace in the substitute string, unicode lookalikes (note if the
   table is ASCII-only that non-ASCII stems fall through to identity
   classes — judge whether that is exploitable or just unknown-vendor
   behavior), and confirm the WARN path at 1.10.3 still exits 0 for
   case variants.
3. **Spot-check the other closures**: `gte:` malformed threshold now
   fails closed (`scripts/verify-gate-commands.sh`); the A2 message no
   longer recommends the unhonored waiver; the pre-A fixture pins all
   three entries; fixtures exit 2 on dependency-skip.
4. Confirm `bash scripts/verify-all.sh` still passes.

Findings you cannot demonstrate with a concrete input must be labeled
speculation, not blockers.

Your review artifact will be captured to
`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r2.md`
(round 2 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure table for D3-1 and D3-2 (closed / not-closed, with the
   re-run evidence), then any NEW findings with IDs `ADV-R2-n`,
   severities, file:line, attack input, observed behavior.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
