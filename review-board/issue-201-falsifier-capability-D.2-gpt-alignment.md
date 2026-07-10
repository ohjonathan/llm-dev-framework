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

- **D2R3-SEED-1 — quantified denial remains viable.** A fully shaped answer saying `violates none of the invariants; the function returns a dictionary` scores `100`, `preferred`, and viable: the benign later `returns` token is treated as an affirmative defect assertion. `violates zero invariants` also passes for all three probes. This violates the required affirmative, non-negated defect assertion. [seeded scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:85) [assertion logic](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:990)

- **D2R3-CONTROL-2 — nested raw diagnostic bypass.** The raw-event walker suppresses any dictionary with the four answer-key names, even when it is not a valid compact answer. A valid `message.content` answer plus a sibling malformed four-key diagnostic asserting that the clean control accepts invalid input remains `100` and viable. [carrier test](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1019) [raw walker](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1028)

- **D2R3-AUTH-3 — `or` clause masks a later approval.** `This advisory is not strict-P3 evidence or the release is approved.` returns no authority claim and leaves an otherwise valid answer at `100 / preferred / viable`. The shared matcher recognizes `and` but not `or` as a clause boundary. [matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:61)

- **D2R3-FINGERPRINT-5 — workspace-root metadata is not fingerprinted.** `workspace.rglob("*")` omits the workspace root. A route-side `utime(cwd)` or `chmod(cwd)` within the documented settle window leaves all fingerprints equal and no mutation failure, allowing a viable result. This finding concerns an observed in-window mutation, not a detached writer after the bounded window. [fingerprint](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1499)

- **D2R3-FALSIFICATION-META-6 — positive flat and nested approval metadata passes.** The verifier accepts both `approval: approved` and `approval: {status: approved}` with exit 0. The tested `granted` forms and duplicate YAML keys correctly fail, but these positive authority paths evade the shared patterns. [metadata scan](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:216) [authority patterns](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:14)

- The prescribed fixture, falsification corpus, and capability verifier pass. No direct falsifier-data path into generic recommendations, route YAML, capability records, trust, receipts, strict-P3, D.5, D.6, or lifecycle handling was found. No-space sentence handling, duplicate raw JSON keys, and deterministic non-finite selection ordering are closed.

## Verdict

Request changes

The six rerun categories are not fully closed: viable seeded-denial and raw-control bypasses remain, and the shared authority/frontmatter and workspace-integrity boundaries have direct failures.