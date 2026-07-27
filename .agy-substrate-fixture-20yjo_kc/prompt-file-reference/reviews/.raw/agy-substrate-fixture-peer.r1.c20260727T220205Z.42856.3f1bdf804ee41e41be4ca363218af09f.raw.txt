---
phase: B.1
role: peer
family: gemini
deliverable_id: v1-10-1-agy-prompt-file-reference-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY prompt-file reference fixture verdict

## Verdict

Approve

The stub confirms the dispatch wrapper passes only a canonical @prompt-file
reference, detaches stdin, and keeps the prompt body out of argv. The fixture
body is static text; it exists only to exercise receipt provenance.

The canonical prompt sidecar is copied by the wrapper before dispatch. Its
repo-relative path and pre-dispatch SHA-256 are recorded in the result so a
portable verifier can bind the `@` reference to the exact prompt bytes without
storing an absolute host path or prompt body in command provenance. The stub
does not infer an authority claim from that evidence: it merely returns a
well-shaped deterministic verdict for the dispatch wrapper to capture.

The companion negative case mutates the referenced sidecar after reading its
fixture marker. The wrapper compares the post-dispatch hash with the captured
pre-dispatch hash, marks that dispatch failed, and withholds any strict-P3
lifecycle receipt. This length is intentional: the verifier's Gemini raw
stdout predicate requires a substantive verdict body as well as frontmatter,
heading, and a verdict section.
