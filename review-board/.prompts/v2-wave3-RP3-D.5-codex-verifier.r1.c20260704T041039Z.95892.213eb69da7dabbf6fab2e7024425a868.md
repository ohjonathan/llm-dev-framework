# D.5 Verifier — v2-wave3-rp3 route-resolution FSM (codex)

You are the **codex** D.5 verifier (final code, after any D.4 fixes). Author family = anthropic (excluded). Narrow scope (Template 15): confirm the board's D.2 findings were addressed and there is NO regression — this is NOT a fresh review. This is a Board-C strict-P3 slice.

RUN this verification command and confirm it is GREEN: `bash scripts/verify-route-resolver.sh`

Also confirm the executable fixture corpus passes: `python3 examples/route-resolver-fixture.py` (the S2 §6 nine dispatch-failure / certifying-fallback negatives, the S3 §11.9 invariant walk, the RP-3 one-directionality wall, and Falsifier-B all fail-closed / pinned).

Confirm the frozen-contract cardinality assertions hold (the resolver READS trust, never widens it):
- `git diff origin/main..HEAD -- scripts/_lib/route_trust.py | wc -l` is 0 (route_trust accept/reject logic byte-unchanged)
- `git diff origin/main..HEAD -- manifest/route-profile.schema.yaml | wc -l` is 0
- `git diff origin/main..HEAD -- manifest/run-state.schema.yaml | wc -l` is 0
- `grep -cEi 'INSERT[[:space:]]+INTO[[:space:]]+route_resolutions|UPDATE[[:space:]]+route_resolutions|write_route_resolution|put_route_resolution' scripts/_lib/route_resolver.py` is 0 (no resolver->route_resolutions write path — one-directional)

For any preserved D.2 blocker, reproduce the original failure pre-fix and confirm the regression test fails pre-fix / passes post-fix (use `git show <pre-sha>:<path>` swap if a fix landed). Inspect the diff for touches outside the scope-lock allowed paths — any such touch is a regression finding. If there were no preserved blockers (a clean D.2), confirm no regression and Approve.

VERDICT SHAPE (frontmatter-first; this exact shape avoids the F35 prose-narration shape-invalid failure): Begin your output with YAML frontmatter with EXACTLY these keys —
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave3-rp3
status: completed
evidence_mode: direct-run
— then a single H1 title, then a brief no-regression / cardinality table, then a `## Verdict` heading whose FIRST non-blank line is exactly one bare word — `Approve` (or `Request changes` if a fix regressed). Use `Approve` when the command + fixtures pass, the cardinality assertions hold, and no regression is found.
