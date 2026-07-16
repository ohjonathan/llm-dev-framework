---
id: log_20260713_merge-pr-222-i198-blocked-readjudication
type: log
status: complete
event_type: decision
source: codex
branch: main
created: 2026-07-13
---

# merge-pr-222-i198-blocked-readjudication

## Context

PR #222 preserves the `i198-readj` evidence-only re-adjudication and its
specific terminal disposition. Strict P3 is not certified: B.1 Round 1 had one
mechanically countable seat, Phase C and all later review phases did not open,
and a shipped input-provenance/specification-completeness blocker keeps issue
#198 open. The final reviewed branch head is
`a8df25d27c1f42d47969beffe4000982524682ab`.

The maintainer supplied the exact action grant:

`yes, mark PR #222 ready and merge via merge commit`

This authorizes the ready transition and merge-commit merge of PR #222 only.
It does not authorize issue #198 closure, strict-P3 certification, a tag, or a
release.

## Goal

Record the exact maintainer authorization, merge the truthful evidence and
disposition record without overstating certification, preserve all control
history and unrelated files, and clean up only the completed i198 worktree and
branch.

## Decision

PR #222 was marked ready and merged with GitHub's merge-commit method, pinned
to the reviewed head SHA above. The resulting merge commit is
`5bdace4daf36ddb510cca20c65209dafc80f41fd`. #198 remains open under the exact
terminal status:

`i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required`

## Rationale

The two advisory PR falsification comments independently reproduced the
load-bearing evidence and found no blocker against the PR's truthful terminal
record. Claude's valid minor framing correction was applied: the reproduced
gap is input provenance/specification completeness, while the numbered
precedence and matched-pattern remediation rules remain correct. GLM's only
useful note was PR ancestry disclosure, which was added to the PR body without
rewriting the validated branch.

## Key Decisions

- Merge the record, not a strict-P3 or provider-limited certification.
- Keep #198 open and require a separately authorized remediation scope.
- Preserve Round-1 evidence and the historical PR #200 record byte-for-byte.
- Reconcile local `main` with the GitHub merge without discarding the committed
  control-plane history.
- Delete only the clean `wt-i198-readj` worktree and `codex/i198-readj` branch;
  preserve unrelated untracked files and every sibling worktree.

## Alternatives Considered

- Run another evidence-only board: rejected because the reproduced shipped
  gap requires a new remediation charter, not an evidence retry.
- Rebase or rewrite PR #222 to remove earlier control commits: rejected because
  the PR body now discloses the ancestry and all scope checks pass against the
  declared `ac07e5d2` base.
- Close #198 with the PR merge: rejected because strict P3 is not certified and
  the blocker remains shipped.
- Tag or release: outside the maintainer grant.

## Consequences

- PR #222 merged as the evidence-backed blocked disposition record at
  `5bdace4daf36ddb510cca20c65209dafc80f41fd`.
- GitHub issue #198 was verified open after merge.
- Local `main` was merged with `origin/main` without discarding its existing
  control commits.
- The clean `wt-i198-readj` worktree, local `codex/i198-readj` and `pr-222`
  branches, and remote `codex/i198-readj` branch were removed. All sibling
  worktrees and the three unrelated untracked files were preserved.
- Strict sequential control may advance to Move 3 `grandfather`; no Move 3
  slice was started by this closeout.

## Impacts

The merge makes the failed re-adjudication and remediation requirement durable
on `main` without changing product behavior or trust semantics. Local control
commits remain available for the next sequential kickoff, and the completed
i198 workspace no longer occupies a route slot.

## Testing

- Comment-addressing head `a8df25d2`: kickoff lint, manifest schema,
  changed-path scope, range/worktree diff checks, focused fixtures, and full
  `verify-all.sh` passed.
- Round-1 `review-board/` evidence remained byte-identical through the framing
  correction.
- PR #222 was open, draft, and mergeable before the authorized transition;
  GitHub reported no configured checks on the branch.
- GitHub returned `merged: true` at merge commit `5bdace4d`; a subsequent fetch
  verified that exact two-parent merge on `origin/main`, and #198 remained open.
- Post-merge `bash scripts/verify-all.sh`: passed; the normal opt-in
  NeuralWatt/OpenCode live probe was skipped.
