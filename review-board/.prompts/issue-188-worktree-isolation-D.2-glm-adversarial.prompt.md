# D.2 Adversarial Review Dispatch: issue-188-worktree-isolation

You are the GLM-family Adversarial reviewer for `issue-188-worktree-isolation` at Phase D.2.

Review the pre-D.4 implementation commit `d3d47293` only. The current working tree may contain D.4 hardening created after review. Attack the implementation in Git history:

```bash
git diff --stat main...d3d47293
git diff main...d3d47293 -- scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff examples/v1_10_3-pr160-hardening-fixture.py templates/24-meta-orchestrator-kickoff.md templates/02-phase-dispatch-handoff.md templates/01-worker-session-contract.md templates/00-orchestrator-runbook.md templates/13-implementation-author.md playbook.md docs/v2/trackers/v2-execution-plan.md
git show d3d47293:scripts/check-meta-orchestrator-handoff.sh
git show d3d47293:examples/meta-orchestrator-handoff/good-full-checklist.md
```

Issue #188 acceptance criteria, summarized:

- Implementation-orchestrator templates include Worktree Isolation.
- One active slice/session equals one dedicated worktree.
- Shared/root checkout is meta/control-plane only when parallel sessions may be active.
- `git checkout` / `git switch` are forbidden in shared checkouts used by other active sessions.
- Before long-running board dispatch, provider-limited fallback, rebase, force-push, or lifecycle verification, the orchestrator verifies it is in the slice worktree and on expected branch/head.
- Missing worktree routes to `git worktree add` or request creation, not root-checkout reuse.
- Lock files are secondary; dedicated worktrees are the real concurrency boundary.

Adversarial lens: look for false passes in `scripts/check-meta-orchestrator-handoff.sh`, wording that lets a shared root checkout remain usable for execution, missing route coverage for provider-limited fallback / force-push / lifecycle verification, and places where prose says the right thing but the mechanical checker does not.

Return only the artifact markdown; no wrapper prose. Use this exact frontmatter and H1:

```markdown
---
id: issue-188-worktree-isolation-D.2-glm-adversarial
deliverable_id: issue-188-worktree-isolation
phase: D.2
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review - issue-188-worktree-isolation / D.2 / glm
```

After the H1, include: Attack-surface derivation table, Issues found with Blocking/Should-fix/Minor tables, Positive observations, Verdict, Notes.

If you find a concrete handoff that passes the checker while omitting the actual dedicated worktree path or expected branch/head confirmation, report it as a should-fix and include the reproduction logic.
