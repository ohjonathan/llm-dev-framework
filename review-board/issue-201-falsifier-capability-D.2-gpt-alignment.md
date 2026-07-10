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

- **D2R8-CONTROL-1 — plaintext underscore diagnostics bypass restraint.** A valid answer plus `diagnostic_known_good_fixture: accepts invalid input` scores `100 / preferred / viable` on all three probes. It also bypasses raw authority scanning with `diagnostic_approval: granted`. JSON flattened forms and plaintext dot/hyphen/space forms reject. This violates the required plaintext separator equivalence. [Spec](/private/tmp/llm-dev-framework-issue-201/docs/v2/specs/issue-201-falsifier-capability-spec.md:55), [scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:74), [raw scan](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:658).

- **D2R8-AUTH-1 — positive boolean authority metadata is viable.** `strict_p3_evidence: true`, `approval: true`, and equivalent evidence/lifecycle forms produce no match and score `100 / preferred / viable`; an otherwise-valid advisory artifact with `approval: true` also passes the loop verifier. The shared matcher has no positive boolean key/value handling. [Matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:14), [scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1257), [verifier](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:257).

- **D2R8-AUTH-2 — the verifier rejects the required safe value-initial boundary.** An otherwise-valid artifact with `advisory_boundary: No approval or certification is granted; advisory only.` fails as `certification is granted`, although the scorer accepts it. The verifier changes decoded scalar scope to `path value` and also scans quoted raw YAML. [Verifier](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:232).

- **D2R8-REPORT-1 — raw authority text can still enter public JSON.** A baseline raw event with `model: "arbitrary-model-output: the release is approved"` is detected but copied into public `route_key.model_id`. A temp full run confirmed the marker in generated JSON despite the claim count being retained. [Resolver](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1503), [falsifier record](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:2302), [spec](/private/tmp/llm-dev-framework-issue-201/docs/v2/specs/issue-201-falsifier-capability-spec.md:78).

- The permitted fixtures and verifiers pass, including dotted diagnostics, the two negation forms, receipt-lineage secret detection, selection, score/cost/latency boundaries, generic data-wall checks, and the documented in-window settle check. They do not cover the failures above.

## Verdict

Request changes

The implementation still permits full-score unsafe results, rejects a required safe boundary form, and leaks raw matched output into a public report surface.