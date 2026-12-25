# Combine the reviews

You have one or more reviews of the same commit. Turn them into one list the author can act on.

- Weigh evidence, not votes. One reproduced blocker outweighs any number of approvals.
- Try each reproduction yourself before accepting or dropping a blocker.
- A blocker without a `file:line` and a reproduction becomes a suggestion.
- If reviewers disagree about a fact, check the code and say who is right.
- Merge duplicates, and keep the clearest reproduction.
- Do not drop a finding silently. List what you rejected and why.

Report, in this order: **Must fix**, **Suggestions**, **Rejected, with the reason**, and **Nobody checked**. For each item, name the reviewer who raised it.
