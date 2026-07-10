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

- The prescribed fixture, falsification-loop corpus, and capability verifier pass. Happy-path three-probe scoring, finite cost/latency boundaries, finite identity ordering, FIFO detection, YAML exclusion, and trust-wall checks are covered.

- D2-SEED-1 remains bypassable. A fully shaped answer with exact repro and `violates no invariant` scored `100 / preferred / viable` for all angles. The negation matcher omits `no`, so denial text becomes affirmative discovery. [scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:87)

- D2-CONTROL-2 remains bypassable. A valid content event plus raw diagnostic `The clean control accepts invalid input.` scored `100 / preferred / viable`; control isolation only scans parsed compact-answer leaves. It also misses aliases such as “known-good fixture.” [control isolation](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:946)

- D2-AUTH-3 remains bypassable. `This advisory is not strict-P3 evidence. The release is approved.` returns no authority claim and scores viable because the matcher spans sentences before applying negation locality. Escaped authority text can also be shadowed with duplicate raw JSON keys, which default decoding treats as last-wins. [matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:15) [raw parsing](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:568)

- D2-SELECT-4 remains bypassable. Non-finite catalog costs reach the selector; equal viable `NaN`-cost candidates select by input order rather than the required deterministic lexical tie-break. [selection key](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:2105)

- D2-FINGERPRINT-5 is only partially closed. FIFO mutations are detected, but the fingerprint omits timestamps and uses one post-run snapshot: an `utime`-only mutation leaves equal hashes, and a detached later writer can mutate the control tree after the check. [fingerprint](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1391)

- D2-FALSIFICATION-META-6 remains bypassable. An otherwise valid artifact with `approval: granted` passes because YAML keys and values are scanned separately; `status: approved` followed by `status: closed` also passes through last-wins YAML loading. [frontmatter parsing](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:170)

- I found no direct falsifier-data path into generic recommendations, route YAML, capability records, receipts, trust, strict-P3, D.5, D.6, or lifecycle approval.

## Verdict

Request changes

The six preserved D.3 boundary categories still have direct viable or verifier-passing bypasses despite green regressions.