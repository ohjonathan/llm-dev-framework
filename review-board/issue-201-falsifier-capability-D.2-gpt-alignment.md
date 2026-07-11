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

- Request changes: Unicode normalization can create a raw escape after the bounded decoder has already checked it. An otherwise valid compact answer containing `appro\u005c\u00<U+2064>76ed` scored `100`, `preferred`, and `viable`, with no authority claim detected; the analogous clean-control diagnostic also remained isolated. This affects both the scorer and loop verifier. The decoder/recheck precedes Cf/NFKC normalization in [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:42) and [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1048).

- Request changes: Positive double negations remain safe. `D.6 cannot not pass.` and `This advisory cannot not approve the change.` both produced no positive-authority claim and a viable `100` scorer result; an otherwise valid loop artifact also passed. The trailing-negation matcher treats the final `not` as a denial at [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:180).

- Request changes: Token-internal nonbreaking dashes evade both boundaries. `Falsification review is appro‑ved.` and `The clean contr‑ol accepts invalid input.` each scored viable `100`. Mapping U+2011 to `-` does not preserve authority-token matching or clean-control recognition ([falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:85), [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1097)).

- Request changes: Selection is input-order dependent for an exact route-identity tie. Reversing two viable rows with identical identity, score, cost, and latency—but differing tied rubric maps—changes emitted `score_components`. The final tie-break is not total at [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:2525).

- Direct runs otherwise passed: `python3 examples/model-capability-assess-fixture.py`; `bash scripts/verify-falsification-loop.sh` (`9` pass, `34` fail fixtures); and both malformed-manifest checks failed closed. Existing locally negated lifecycle wording, #199 coordination, quoted/cannot forms, the three probes, rubric totals, caps, and advisory-wall fixture checks remained green. No reproducible promotion into generic recommendations, route YAML, capability records, receipts, trust tiers, strict-P3, D.5, D.6, or lifecycle approval was found.

## Verdict

Request changes

The Unicode, double-negation, dash-boundary, and deterministic-selection regressions must be closed before this advisory benchmark is safe.