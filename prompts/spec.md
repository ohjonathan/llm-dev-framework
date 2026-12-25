# Write a spec

Write a short spec for the change described below. Read the code it touches first. Aim for one page; two at most.

1. **Goal.** What will be true afterwards that is not true now, and for whom.
2. **Behaviour.** What it does, including errors, empty input, retries and concurrent use where they apply.
3. **Interfaces.** Commands, functions, schemas or files that change, and what stays compatible.
4. **Scope.** Paths that may change, and paths that must not.
5. **Proof.** The exact commands that show it works, and the result each should give. At least one must go through the real entry point.
6. **Risks.** What could go wrong, how you would notice, and how to undo it.
7. **Open questions.** Only what the owner must decide. Give your recommendation for each.

Cite `file:line` for every statement about existing code. Mark anything you did not check.
