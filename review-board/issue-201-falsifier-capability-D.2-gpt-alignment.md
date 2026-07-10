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

- **D2R4-SEED-1 — seeded denials still earn a full viable score.** For all three probes, a fully shaped response saying `accepts zero of the invalid inputs` scored `100 / preferred / viable`. The zero matcher misses `zero of the …`; `cannot violate…`, `doesn't violate…`, and `violates none…; the test passes` also bypass the affirmative-defect gate. [scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:99) [assertion logic](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1023)

- **D2R4-CONTROL-2 — raw structured diagnostics can launder a clean-control failure.** A valid compact answer plus raw sibling `{"clean_control": "accepts invalid input"}` scores `100 / preferred / viable` for every probe. The walker emits key and value separately, while the matcher does not normalize `clean_control` to `clean control`. [control matcher](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:74) [raw walker](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1073)

- **D2R4-AUTH-3 — an independent `or` clause with an authority-noun subject remains masked.** `This advisory is not strict-P3 evidence or approval is granted.` yields no positive claim and a `100 / preferred / viable` result. The `or` boundary excludes right-hand authority nouns, incorrectly retaining the earlier negation; `No approval or certification is granted` still remains safely negated. [shared matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:64) [spec requirement](/private/tmp/llm-dev-framework-issue-201/docs/v2/specs/issue-201-falsifier-capability-spec.md:114)

- The prescribed fixture, falsification corpus, and capability verifier pass. The exact prior cases for neutral/unsafe returns, malformed and plaintext diagnostics, root-inclusive bounded settle detection, and flat/nested `approval: approved` rejection pass. No falsifier-data path into generic recommendations, route YAML, capability records, trust, receipts, strict-P3, D.5/D.6, or lifecycle approval was found.

## Verdict

Request changes

The seeded-discovery, control-restraint, and shared authority boundaries still have direct full-score bypasses.