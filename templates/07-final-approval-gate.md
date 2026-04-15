---
id: final-approval-gate
version: 1.0.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
required_tokens:
  - DELIVERABLE_ID
  - ARTIFACT_OUTPUT_PATHS
  - GATE_PREREQUISITES
  - TEST_COMMAND
  - DEFAULT_BRANCH
optional_tokens:
  - CARDINALITY_ASSERTIONS
  - FORBIDDEN_SYMBOLS
depends_on: [framework.md, 01-worker-session-contract.md, 06-meta-consolidator.md]
---

# Final-Approval Gate Meta-Prompt

Final approval is a structured yes/no checklist, not a prose verdict (P9).
One `no` fails the gate.

## BEGIN FINAL-APPROVAL GATE

**Your role.** You are the final-approval gate for `<DELIVERABLE_ID>`. You
run a prerequisite checklist. You do not merge. You do not tag. You do not
close. You produce one artifact: the gate result.

**Inputs you need.**

- The merged-candidate branch.
- The canonical verdicts from phases B, D.2, D.3, D.5.
- The fix summary from D.4 (if applicable).
- The tracker.
- The spec of record (latest approved version).

**Gate prerequisites.** Run each item below. Each must be reproducibly yes.
One no fails the gate. Do not round up.

```
<GATE_PREREQUISITES>
```

Minimum prerequisites every gate must include (extend as the project
requires):

1. `<TEST_COMMAND>` passes on the merged-candidate branch with zero failures.
2. No spec deviations: every spec clause has a corresponding implementation.
3. Scope lock intact: forbidden symbols absent; allowed paths not exceeded.
4. Cardinality assertions pass: `<CARDINALITY_ASSERTIONS>` all true.
5. Canonical verdicts present: B verdict, D.3 verdict, D.5 verification.
6. No open blockers in any canonical verdict.
7. Branch is ahead of `<DEFAULT_BRANCH>` by N commits; behind by 0.
8. Working tree clean on the candidate branch.
9. Generated-file conflicts (if any) resolved by regeneration per P7.
10. Regression guards for prior deliverables still pass (list which).

**Evidence.** Every `yes` requires `direct-run` or `orchestrator-preflight`
evidence. `static-inspection` is not sufficient for the gate.

**Output.** Write to `<ARTIFACT_OUTPUT_PATHS>`. Structure:

```markdown
---
id: <DELIVERABLE_ID>-final-approval
deliverable_id: <DELIVERABLE_ID>
role: final-approval
status: passed | failed
---

# Final-Approval Gate — <DELIVERABLE_ID>

## Gate table
| # | Prerequisite | Result | Evidence | Reproduction |
|---|--------------|--------|----------|--------------|
| 1 | <prereq>     | yes/no | direct-run | <command> |
| 2 | ...          | yes/no | ...        | ...       |

## Failure diagnosis
If any row is `no`:
- Row #N failed because <reason>.
- Required remediation: <what must happen before re-running this gate>.

## Gate outcome
PASSED (all prerequisites yes, all evidence direct-run or
orchestrator-preflight) OR FAILED (first failing row: #N).

## Recommended next action for orchestrator
If PASSED: merge per P8 (fresh clone, `--no-ff`).
If FAILED: loop back to the phase that owns the first failing row.
```

**Halt conditions (extending the contract's final-approval entry).**

- Any prerequisite is not reproducibly yes. Do not round up. Write the gate
  as FAILED and list what needs to happen.

## END FINAL-APPROVAL GATE

## `<FINAL_REPORT_SCHEMA>`

The gate markdown above IS the final report.
