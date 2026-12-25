# The method

One idea: a model from another vendor tries to break the work, and only evidence counts.

## Steps

1. **Agree the goal.** Write down what should be true, which paths may change, and the commands that prove it works. The owner agrees.
2. **Write a short spec** ([prompt](prompts/spec.md)). Skip it for small changes you can check locally. For a large or risky change, have the spec reviewed before writing code.
3. **Implement** in its own worktree, inside the agreed paths. Run the proof commands.
4. **Review** ([prompt](prompts/review.md)). One reviewer from a vendor other than the author's. For a risky change, use two, from different vendors.
5. **Combine the findings** ([prompt](prompts/consolidate.md)) if there was more than one review.
6. **Fix or rebut** each blocker in writing. Every fix gets a test that fails without it.
7. **Check the fixes** ([prompt](prompts/verify.md)). Re-review only what changed.
8. **Go through the merge list** ([prompt](prompts/gate.md)). The owner approves the merge.

## Rules

- **Evidence, not votes.** A finding needs a `file:line` and a reproduction. One reproduced blocker outweighs any number of approvals.
- **The author never reviews its own work.** Count vendors, not model names: two models from one vendor are one voice.
- **Never tell a reviewer the answer.** Give it the change and the context, not a conclusion to confirm.
- **Pin the commit.** A review covers one exact commit. Anything pushed later is unreviewed.
- **Drive the real path.** Start the real entry point. Many of the worst misses were guards that never ran, hidden by tests using stubs.
- **Stop on time.** One review and one check of the fixes. Go a third round only for a reproduced defect. If two rounds find the same kind of bug, stop patching and rethink the design.
- **Say what was not checked.** Separate what you ran, what you only read, and what you skipped.
- **"No blockers found" is not approval.** It means this reviewer could not break it.

## What counts as risky

Money, access control, secrets, data loss, migrations, concurrency, public interfaces, or anything hard to undo.

## Keep records small

Put the review in the pull request: the commit, who reviewed, what they found, and what you did about it. Do not commit transcripts. They swamp the change, and they can leak secrets and private code.
