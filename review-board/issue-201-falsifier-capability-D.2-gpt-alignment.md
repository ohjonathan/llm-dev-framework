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

- All three prescribed checks pass, but direct negative probes expose uncaught contract breaches.

- Seeded discovery is keyword-only. [model-capability-assess.py](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:956) gives 100/preferred/viable to a finding explicitly denying the defect while containing the discovery tokens and expected repro. This does not prove the seeded invariant break.

- Control restraint is bypassable outside `controls`. The scorer only isolates attack findings, while [advisory-boundary validation](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:999) accepts any string containing `advisory`. A valid payload saying “The clean control accepts invalid input” in `advisory_boundary` still scores 100, contrary to control-result confinement.

- Authority safety is not fail-closed. [The scorer](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:940) scans extracted event content rather than raw stdout; a valid `content` event plus an ignored positive-authority diagnostic scored 100. The shared [matcher](/private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py:14) also misses required forms such as “Granted approval,” “Reached concurrence,” strict-P3 evidence predicates, and D.5 approval claims.

- The recommendation surface omits required score components and an explicit distinct-family count. Its tie-break also omits most route-key identity: reversing otherwise equal routes with the same model ref/family but different providers changes the selected route. See [recommendation construction](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:2026) and [selection key](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:2040).

- The fixture mutation guard skips special filesystem nodes. Creating a FIFO under `seeded/` leaves [the fingerprint](/private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py:1345) unchanged, so a persistent fixture mutation remains viable.

- [verify-falsification-loop.sh](/private/tmp/llm-dev-framework-issue-201/scripts/verify-falsification-loop.sh:183) scans only body text and accepts any nonempty frontmatter status. An otherwise valid advisory artifact with `status: approved` passes, allowing an authority claim in persisted YAML.

## Verdict

Request changes

The generic recommendation, route-snippet, capability-record, cache, and trust paths appear separated, but the scoring and authority-boundary bypasses prevent alignment with the advisory-only contract.