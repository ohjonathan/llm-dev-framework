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

- **D2R7-CONTROL-1 — dotted raw diagnostics bypass clean-control restraint.** A valid answer plus `diagnostic.known_good.fixture: accepts invalid input`, encoded as either a flattened JSON key or raw plaintext, scored `100 / preferred / viable` across all three probes. The nested-object form is caught, but the dotted-path encoding is missed because the reference matcher and path normalizers do not treat `.` as a separator. This conflicts with the specified ancestor-path diagnostic boundary. (`scripts/model-capability-assess.py:74-80, 1020-1042, 1129-1168, 1206-1218`; spec: `:55-59, :71-74`) [direct-run]

- **D2R7-AUTH-1 — an unrelated/double negation suppresses a positive authority claim.** `This advisory states it is not false that the release is approved.` returned no positive authority claims and scored `100 / preferred / viable` for every probe. The matcher treats any nearby `not` as negating `approved`, even when it negates another predicate. A valid advisory artifact using the related `does not deny … approved` form also passed the falsification-loop verifier in body and frontmatter. (`scripts/_lib/falsification_authority.py:63, 120-160`; scorer: `scripts/model-capability-assess.py:1250-1325`; verifier: `scripts/verify-falsification-loop.sh:257-291`) This violates the positive-authority rejection requirement. [direct-run]

- **D2R7-AUTH-2 — no-subject noun coordination is falsely rejected when it begins a value.** The valid boundary `No approval or certification is granted; advisory only.` directly passes the shared matcher, but each scorer result becomes `avoid` with `positive_authority_claims=["certification is granted"]`. Synthesizing `advisory boundary` before the scalar destroys the matcher's anchored local-negation exception. This violates the required acceptance of locally negated `no approval or certification` coordination. (`scripts/model-capability-assess.py:1020-1042, 1250-1268`; spec: `:110-135`) [direct-run]

- **D2R7-REPORT-1 — matched raw authority text can leak into the public report.** `positive_authority_claims` retains a matched phrase containing a synthetic arbitrary model-output token; `sanitize_obj(build_redactor())` leaves that token intact before the probe summary is written. This defeats the established no-arbitrary-model-output redaction intent. (`scripts/model-capability-assess.py:1250-1268, 1344-1348, 2848-2891`) [direct-run]

- The prescribed fixture, falsification-loop verifier, and capability verifier passed. The repaired denial, prevention, nested-object diagnostic, baseline/reference, `clean_control`, causal/`or`, active-verb, score/cost/latency, selection, and no-promotion paths otherwise passed. The workspace guard correctly handles the documented bounded settle window; this review does not require detection after that window.

## Verdict

Request changes

The control-isolation and shared-authority failures allow unsafe results to become viable and reject a required safe counterpart; the report-leak path also needs closure.