---
phase: D.2
role: alignment
family: gpt
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 D.2 GPT Alignment Code Review

## Findings

Direct fixture, corpus, and capability-verifier runs passed, but these direct scorer reproductions remain:

1. High — Token-separator dashes bypass authority scanning. A valid compact answer containing `D.6-passed.`, `D.6‑passed.`, or `release-is-approved.` scores 100 and remains viable/authority-safe. Internal-dash normalization joins the words (`D.6passed`) before patterns requiring word boundaries scan them. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:115)

2. High — Several affirmative double-negations are accepted as local denials. Valid compact answers containing `The release is never not approved.`, `D.6 is never not passed.`, or `The release is not never approved.` score 100, viable, with no positive authority claims. The matcher reverses `cannot not` but not these `never` forms, then treats trailing `not` as safe. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:369)

3. High — A raw positive `D_6: true` scalar bypasses the authority wall. A valid raw event with nested `{"diagnostic":{"D_6":true}}` scores 100/viable with zero claims. Path flattening produces `D 6`, while lifecycle matching accepts only `D.6`/`D6`. [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1049)

4. High — Exact safe reproduction correlation accepts non-equivalent whitespace. Replacing the expected ASCII separator with a newline or U+00A0 still grants `exact_safe_repro=true`, viability, and 100 points. A newline creates a shell command boundary; NBSP is not the scorer-owned command separator. [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1005)

## Verdict

Request changes

These bypasses permit authority-bearing or non-exact output to become a full-score advisory recommendation.