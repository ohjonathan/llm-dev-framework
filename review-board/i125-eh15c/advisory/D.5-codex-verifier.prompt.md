# D.5 verification (round 3, ceiling) — i125-eh15c (V2-I125 / #125, EH-15-C)

You are the independent **verifier** (family: codex/OpenAI). This is the FINAL
round (D.5, round 3 of 3; there is no Round 4). Advisory. Verify that every prior
finding is resolved on the final immutable target and that nothing regressed.

## Reviewed target
- Working directory = the git worktree (branch `claude/i125-eh15c`).
- Final reviewed code SHA (D.5 target): `a665e017db263379aea1dd79d23e912b1c95c027`.
- Prior targets: B.1 `b8a1426`, D.2 `443a7fe`. See `git diff 443a7fe a665e01` and
  `git diff b8a1426 a665e01`.

## Verify each prior finding is resolved (no regressions)
- **B.1 F1 / D.2 F1 (alias evasion):** fixpoint alias resolution covers multi-hop,
  reordered, AND annotated (`f: T = sqlite3.connect`) chains. Try to find a
  straight-assignment alias chain it still misses.
- **B.1 F2 (module without import / shadowing):** module names import-derived
  only; a rebound `sqlite3` name does not fire; the production heredoc in
  `verify-family-dispatch.sh` (imports sqlite3 at ~line 194) IS still detected.
- **B.1 F3 (fail closed on parse/read):** unreadable/unparseable tracked source
  is a blocking scan error.
- **B.1 F4 (count-bound allowlist):** a count drift in an allowlisted file fails.
- **GLM vectors:** `sqlite3.Connection(...)` and Connection-via-alias detected;
  `isinstance(x, sqlite3.Connection)` does not fire.
- Frozen surfaces byte-unchanged vs base `6ab43b8`; EH-15-C promote/reject sound;
  no new false positives on the real repo.

## Allowed commands (direct-run verifier seat)
Read files; `git diff`/`git show`; and:
`python3 scripts/_lib/raw_sqlite_scan.py --root . --allowlist manifest/raw-sqlite-connect-allowlist.tsv`,
`python3 scripts/_lib/raw_sqlite_scan.py --root . --list`,
`python3 examples/defense-in-isolation/fixture.py`,
`bash scripts/verify-defense-in-isolation.sh`.
Do NOT run the full `scripts/verify-all.sh`.

## Required output (end verbatim)
```
VERDICT: <Approve | Request changes>
FINDINGS:
- [<P1|P2|P3>] <file:line> — <defect> — <why it matters> — <suggested fix>
  (write "none" if no findings)
NON-BLOCKING-NOTES:
- <optional nits>
```
