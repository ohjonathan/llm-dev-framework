---
id: log_20260717_address-pr-229-claude-sql-falsification
type: log
status: complete
event_type: implementation
source: codex
branch: codex/i150-token
created: '2026-07-17'
---

# address-pr-229-claude-sql-falsification

## Goal

Review Claude's advisory falsification comment on PR #229, reproduce and
classify every finding against the PR diff, correct the applicable regression,
and update the draft PR without upgrading any lifecycle evidence.

## Key Decisions

- Accepted B1, the PR-introduced suppression of a column-zero `#` inside an
  open multiline SQL string.
- Corrected B2 at the same time because it is the same missing SQL string-state
  root and remains within the authorized bounded SQL-client surface.
- Left the pre-existing grep-engine, shell-substitution, and YAML findings out
  of this correction rather than silently broadening scope.
- Preserved the frozen 49/49 Phase-C matrix and its target `0bc87a5d` as
  historical evidence. New regression labels use `[post-D.5]`, and the newer
  PR head remains uncertified.

## Alternatives Considered

- Classifying only `#` lines by looking backward was rejected because it would
  duplicate state logic and leave the same-root `--` suppression intact.
- Broad SQL parsing was rejected as outside the bounded scanner design.
- Reopening a B or D board was not attempted; no new round or board-plan
  authority was granted by the feedback-fix instruction.

## Impacts

`_SQL_LIKE` now carries single-quote state. Lines beginning inside an open SQL
string force-count before SQL client or ordinary comment classification, and
the state closes normally so later top-level comments still drop. The D.5
halt, held certification, open issues #150/#207, and absence of D.6 authority
remain unchanged.

## Testing

- `PYTHONDONTWRITEBYTECODE=1 python3 examples/strip-comments-invariant-fixture.py`
  — PASS, including two new direct pins.
- `bash scripts/verify-grep-gates.sh` — PASS, including both new end-to-end
  regressions and all frozen A1-A49 cases.
- `git diff --check` — PASS.
- `bash scripts/verify-all.sh` — changed scanner gates passed; the run was
  interrupted later in the unrelated CLI-probe bounded-completion fallback
  fixture after it stopped making progress. No full-suite PASS is claimed.
