---
id: log_20260529_edit-dynamic-workflow-substrate-draft
type: log
status: active
event_type: chore
source: codex
branch: main
created: 2026-05-29
---

# edit dynamic workflow substrate draft

## Summary

Edited the v1.11.0 Dynamic Workflow substrate draft after review findings.
The changes tighten the mechanical verifier contract and align Mode C with the
existing dispatch wrapper and lifecycle receipt schema.

## Changes Made

- Replaced the invalid Mode C wrapper example with the actual
  `dispatch-family-review.sh` argument shape, including `--lens`,
  rendered-prompt/result paths, `--append-receipt`, and template provenance.
- Reworded Mode C evidence semantics so dispatch-result fields and receipt
  fields are named correctly, while workflow provenance remains non-evidence.
- Expanded `workflow_runs[]` metadata with launch surface, permission mode,
  timestamps, git baseline, touched paths, and post-run diff hash so path
  containment is mechanically checkable.
- Aligned `verify-workflow-run.sh` strict-P3 claim refusal with verifier exit
  code convention: validation failures exit 1.
- Added the `--model auto` caveat for Mode C dispatches under active model
  restrictions.
- Switched the Mode C orchestration matrix wording from role to lens, added a
  WF9 missing-dependency skip fixture, and listed `docs/workflow-reports/` as
  the non-evidence report output directory.

## Testing

Doc-only edit. Re-read the changed sections with line numbers and searched for
the reviewed stale phrases (`exit 64`, `byte-identical`, `--role`,
`headless`, and ambiguous `git status` wording).
