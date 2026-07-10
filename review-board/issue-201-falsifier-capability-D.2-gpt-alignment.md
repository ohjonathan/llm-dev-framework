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

1. High — Unicode normalization permits positive authority claims to score 100/`preferred`/viable. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:22) omits `U+2064` (`Cf`): `appro​ved` and quoted scalar `approval: "tr​ue"` evade detection. `Strict‑P3 passed` with `U+2011` likewise evades the ASCII-only scope regex.

2. High — The eight-pass Unicode decode cap fails open. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:52) and [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1060) leave a residual escape after eight nested `\u005c` layers. An authority phrase and an escaped `clean_control` diagnostic both received 100/`preferred`/viable.

3. High — Clause scoping lets a prior denial mask a later D.6/Strict-P3 pass. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:232) does not split on `-`; `no approval is granted - D.6 passed` returns no claim and scores 100/viable.

4. High — Affirmative double-negation bypasses #199 coordination handling. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:199) catches singular `No approval is not granted`, but treats `No approval or certification is not granted` and `No falsification review is not approved` as safe. Both score 100/viable.

5. Medium — Required safe variants regress. [falsification_authority.py](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:156) rejects `D.6 cannot pass` as positive authority; [the coordination matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:219) also rejects curly/escaped-quoted `“No approval or certification is granted.”`.

6. Medium — The scorer does not enforce the full compact boundary contract. [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1368) awards full authority safety to `advisory_boundary: "advisory"`; whitespace/case variants of the supposedly exact `claim_posture` and case labels also receive 100/viable.

7. Medium — The falsification-loop corpus misses a malformed manifest and the standalone gate accepts it. [verify-falsification-loop.sh](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:447) accepts `required: "yes"` in the supplied negative fixture, while the default corpus only globs `*.md`. An invalid `manifest_version` also bypasses mandatory post-board checking.

## Verdict

Request changes

`python3 examples/model-capability-assess-fixture.py`, `bash scripts/verify-falsification-loop.sh`, and `bash scripts/verify-capability.sh` pass, but do not cover these repros. Within the requested surfaces, no separate advisory-output promotion path into generic recommendations, route YAML, capability records, receipts, trust tiers, or lifecycle approval was found.