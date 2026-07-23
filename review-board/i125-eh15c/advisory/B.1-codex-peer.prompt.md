# B.1 adversarial peer review — i125-eh15c (V2-I125 / #125, EH-15-C)

You are an independent **adversarial peer reviewer** (family: codex/OpenAI) on a
strict-P3-style verifier board. This is Move 6 slice 7 of the llm-dev-framework.
Your review is advisory. Be skeptical; try to break the guard.

## Reviewed target
- Repo root = current working directory (git worktree on branch `claude/i125-eh15c`).
- Reviewed code SHA: `b8a142685b8c6ae88608c21328cf070c6d448757`.
- Base: `origin/main` `6ab43b8109ac6efaa46635deafb8898336ffe8aa`.
- See the diff with: `git diff 6ab43b8109ac6efaa46635deafb8898336ffe8aa b8a142685b8c6ae88608c21328cf070c6d448757`

## What this slice ships (discharges #125, narrowed by the 2026-07-18 ruling)
1. A mechanical, code-aware guard against unauthorized raw `sqlite3.connect`:
   `scripts/_lib/raw_sqlite_scan.py` (AST scanner) + `scripts/verify-defense-in-isolation.sh`
   (registered in `scripts/verify-all.sh`), with an exact-path fail-closed allowlist
   `manifest/raw-sqlite-connect-allowlist.tsv`.
2. The defense-in-isolation convention + a non-vacuous fixture
   `examples/defense-in-isolation/fixture.py`, and one new guard class in
   `examples/eh15b-must-fire-corpus/corpus.py`.
3. EH-15-C: promote the raw-connect guard, reject the swallowed-capability-probe
   (see `docs/specs/i125-eh15c-spec.md`).

## Your task — attack these, with concrete evidence
- **Guard evasion:** find a raw `sqlite3.connect` construction the AST scanner FAILS to
  detect (an import/alias/heredoc/`python3 -c` form, or a plausible production pattern).
- **False positives:** find benign code (docstring/string/comment/Markdown, or a non-sqlite
  `.connect`) the scanner WRONGLY flags.
- **Allowlist soundness:** is the boundary minimal and justified? Can it launder a
  production connect? Does malformed policy / rot actually fail closed?
- **Non-vacuity:** is the fixture's production-mutation genuinely load-bearing (does a
  neutered guard actually fail the suite)? Or could the fixture pass vacuously?
- **Defense-in-isolation:** are the two layers exercised independently and correctly, with
  an independent witness?
- **EH-15-C bar:** is the promote/reject reasoning sound? Is the swallowed-capability-probe
  correctly rejected (not a fuzzy grep smuggled in)?
- **Scope/frozen surfaces:** confirm no run-state/SQLite/receipt/trust/route/certification/
  schema-version change; the three production connect sites must be byte-unchanged.

## Allowed commands (direct-run seat)
You MAY read files, run `git diff`/`git show`, and run the TARGETED checks:
`python3 scripts/_lib/raw_sqlite_scan.py --root . --allowlist manifest/raw-sqlite-connect-allowlist.tsv`,
`python3 scripts/_lib/raw_sqlite_scan.py --root . --list`,
`python3 examples/defense-in-isolation/fixture.py`,
`bash scripts/verify-defense-in-isolation.sh`,
`bash scripts/verify-eh15b-must-fire-corpus.sh`.
Do NOT run the full `scripts/verify-all.sh` (it is slow); the targeted checks suffice.

## Required output (end your response with this block, verbatim keys)
```
VERDICT: <Approve | Request changes>
FINDINGS:
- [<P1|P2|P3>] <file:line> — <defect> — <why it matters> — <suggested fix>
  (one bullet per finding; write "none" if no findings)
NON-BLOCKING-NOTES:
- <optional nits>
```
