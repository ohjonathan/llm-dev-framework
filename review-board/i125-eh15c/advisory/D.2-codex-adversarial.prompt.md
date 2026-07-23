# D.2 adversarial code review (round 2) — i125-eh15c (V2-I125 / #125, EH-15-C)

You are the independent **adversarial** reviewer (family: codex/OpenAI). This is
**round 2 (D.2)** on a fresh immutable target after your B.1 findings were
addressed. Advisory. Verify the fixes actually hold AND hunt for regressions or
new gaps the fixes introduced.

## Reviewed target
- Working directory = the git worktree (branch `claude/i125-eh15c`).
- Reviewed code SHA (D.2 target): `443a7fe744673e9e376deb7971159801ef556aad`.
- B.1 target was `b8a1426`. See what changed: `git diff b8a1426 443a7fe`.

## Your B.1 findings and the claimed fixes — verify each
- **F1 (multi-hop / reordered alias evasion):** `_connect_bindings` now iterates
  alias resolution to a FIXPOINT. Confirm `f = sqlite3.connect; g = f; g(...)`
  and the REORDERED form are now detected; try to find a chain it still misses.
- **F2 (`sqlite3` treated as module without import / shadowing false positive):**
  module names are now derived ONLY from an actual `import sqlite3` (incl. comma
  imports). Confirm `sqlite3 = SomeClient(); sqlite3.connect()` (no import) no
  longer fires, and that the production heredoc in `verify-family-dispatch.sh`
  (which does `import ...sqlite3...` at line ~194) is STILL detected.
- **F3 (parse/read failures did not fail closed):** a tracked source file that
  cannot be read or parsed is now a BLOCKING scan error. Confirm; try to find a
  path where a bad file still slips through.
- **F4 (file-granular authorization / laundering):** the allowlist now has a 4th
  field, an expected connect count per path; a count drift fails closed. Confirm
  adding a 2nd connect to an allowlisted file now fails; check the count logic.
- **GLM vector:** `sqlite3.Connection(...)` is now detected; `isinstance(x,
  sqlite3.Connection)` must NOT fire. Confirm both.

Also re-confirm: frozen surfaces byte-unchanged vs base `6ab43b8`; the EH-15-C
promote/reject reasoning; no new false positives on the real repo.

## Allowed commands (direct-run seat)
Read files; `git diff`/`git show`; and the TARGETED checks:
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
