# Tracker fixture — post-rebase-tracker-restamp.sh regression target

Fixture consumed by `verify-all.sh` regression of
`scripts/post-rebase-tracker-restamp.sh`. Deliberately uses a
**deliberately-unreachable** SHA (`deadbeefdeadbeefdeadbeefdeadbeefdeadbeef`
— not a real git commit). The script's flow on this input:

1. `grep -oE '\b[0-9a-f]{7,40}\b'` extracts the hex token.
2. `git merge-base --is-ancestor <sha> HEAD` returns non-zero (not
   an ancestor of HEAD; SHA is unreachable).
3. `git cat-file -e <sha>^{commit}` returns non-zero (object not in
   store).
4. Script treats the token as an incidental-hex false-positive and
   skips silently.
5. Exit status 0 with `rewrites=0 unresolved=0` — confirms the
   script RUNS without errors against a portable fixture (no
   dependency on repo-specific SHAs).

| phase | evidence |
| ----- | -------- |
| 0     | deadbeefdeadbeefdeadbeefdeadbeefdeadbeef |
| A     | deadbeef |

## Why this regression matters

Prior to the v1.3 fix (commit closing CLAUDE-BLK-3), the script used
`sed -i.bak "s/\b${sha}\b/..."` which BSD sed on macOS does not
interpret as a word boundary — the script reported `rewrites=N` even
when the file was byte-unchanged. Post-fix, the substitution runs
through Python's `re.sub` (consistent cross-platform) and the
rewrite counter only increments when the file content hash changes.
This fixture exercises the runs-cleanly-on-unmatchable-input path;
end-to-end rewrite behavior is covered by the ad-hoc test in the
fix commit's message.
