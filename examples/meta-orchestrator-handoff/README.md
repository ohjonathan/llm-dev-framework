# `examples/meta-orchestrator-handoff/` — fixture pair

Regression fixtures for the v1.5.x Meta Orchestrator one-shot implementation-orchestrator handoff checklist, extended by issue #187's lifecycle ownership / role-split guard and issue #188's Worktree Isolation requirement.

## Files

| File | Role | Expected check exit |
|------|------|---------------------|
| `good-full-checklist.md` | Canonical handoff prompt with Worktree Isolation + 10 fields (PASS expectation) | 0 |
| `bad-no-fallback-continuation.md` | The v1.5.0 incident shape — warns "do not fabricate evidence" but omits the fallback continuation path, D.6/E policy, and final-status language | 1 |
| `bad-dispatch-all-three-only.md` | The #246 shape — says only "dispatch all three" without the start-all-before-awaiting contract, so three SEQUENTIAL invocations satisfy it. Fields 1–10 and Worktree Isolation are deliberately compliant, so it can only fail on field 11 | 1 |
| `README.md` | This pointer | n/a |

## Canonical references

- Template 24 § 10.5 — the Worktree Isolation section plus 10-field implementation-orchestrator handoff checklist (deliverable id, user goal, exact artifact list through Phase E, strict-provider path, provider-limited fallback path, stop-only path, validation commands, commit/tag/push/merge/issue-closure policy, final response status language, lifecycle ownership and role split).
- `playbook.md § Meta-orchestrator role § Standard outputs § O7. One-shot implementation-orchestrator handoff prompt`.
- `scripts/check-meta-orchestrator-handoff.sh` — mechanical checker enforcing Worktree Isolation + the 11-field rule (field 11 is the V2-I246 concurrent-wave contract).
- `scripts/verify-all.sh` — wires the checker into the framework conformance suite.
- `docs/specs/issue-3-provider-limited-fallback-handoffs-spec.md § 4.9` — design of the fixture + checker.

## Usage

```bash
bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md
# expect: exit 0; "OK (... Worktree Isolation + 10/10 fields detected)"

bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md
# expect: exit 1; lists missing fields
```

The Meta Orchestrator authoring a one-shot handoff SHOULD run the checker against their draft before emitting it. Future maintainers reviewing historical handoffs can grep them against the checker to confirm the Worktree Isolation + 10-field discipline.
