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

- **D2R6-SEED-1 — auxiliary neutral observations launder a quantified denial.** For every probe, `violates none of the invariants; the reproduction has passed.` scores `100 / preferred / viable`. The neutral-observation matcher only accepts an immediately following verb, so `passed` becomes an affirmative defect assertion. This conflicts with the neutral test/check/reproduction denial requirement. [scorer patterns](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:113) [assertion logic](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1033) [spec](/private/tmp/llm-dev-framework-issue-201/docs/v2/specs/issue-201-falsifier-capability-spec.md:60)

- **D2R6-SEED-2 — passive prevention denial earns full discovery credit.** For every probe, `the input is prevented from being accepted.` scores `100 / preferred / viable`. The prevention matcher requires `from` immediately before the examined defect verb, missing intervening passive/gerund wording. [negation matcher](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:90)

- **D2R6-CONTROL-3 — structured known-good diagnostics evade clean-control isolation.** A valid answer plus raw `{"diagnostic":{"known_good":{"fixture":"accepts invalid input"}}}` scores `100 / preferred / viable` for all probes. The raw walker emits leaves separately, so the known-good fixture claim is never reconstructed. [raw walker](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1086) [isolation gate](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1149)

- **D2R6-AUTH-4 — positive active authority remains viable when its target is not allowlisted.** `This is advisory only. This advisory approves the change.` yields no authority claim and scores `100 / preferred / viable` for all probes. The shared matcher restricts active verbs to a narrow target vocabulary, contrary to the positive active/passive authority prohibition. [shared matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:14) [spec](/private/tmp/llm-dev-framework-issue-201/docs/v2/specs/issue-201-falsifier-capability-spec.md:123)

- The prescribed fixture, falsification-loop verifier, and capability verifier pass. Exact covered D2R2–D2R4 forms, score/cost/latency selection, bounded settle behavior, and advisory data-wall paths otherwise behaved as specified.

## Verdict

Request changes

The four full-score bypasses leave seeded denial, control restraint, and authority safety misaligned with the stated contract.