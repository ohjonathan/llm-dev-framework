You are the glm peer B.1 reviewer for eh15a-regfield. Author family is codex and is excluded.

CRITICAL OUTPUT RULES:
- First output byte must be - for YAML.
- No prose before YAML.
- No code fences.
- Do not write files.
- Do not run shell commands.
- Keep output concise.
- Do not quote long file paths, long script names, or long identifiers in your output. Use short aliases like template, gate, suite, D4 check, fixture dir, tracker.

Review goal: peer review the EH-15-A Tier-A design. The slice adds D4 regression coverage, a D4 check, a D6 gate hook, and self-test fixtures. It must stay Tier A only.

Read only what you need:
- the kickoff EH-15-A block and board roster
- the review hardening proposal section 5 and non-goals
- the EH tracker row
- the changed template, gate, suite script, D4 check, and fixture dir
- the EH-15 manifest

Peer checks:
- The design is clear and implementable.
- The fixture id is a real repo path or script that the suite visibly exercises.
- The D6 hook cannot be bypassed by running lifecycle cert alone.
- The forward-only rule is content based.
- The prose escape hatch is narrow and mechanically contradiction checked.
- The negative controls prove the gate can fail.
- The tracker does not overclaim B or C.

Output only:
---
phase: B.1
role: peer
family: glm
deliverable_id: eh15a-regfield
status: completed
evidence_labels_used: [static-inspection]
---

# Peer Review - eh15a-regfield / B.1 / glm

## Findings

### Blocking

| ID | Description | Evidence | Suggested action |
|----|-------------|----------|------------------|

### Should-fix

### Minor

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
