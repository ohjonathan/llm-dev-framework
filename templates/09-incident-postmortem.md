---
id: incident-postmortem
version: 1.0.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
required_tokens:
  - ARTIFACT_OUTPUT_PATHS
  - FAMILY
optional_tokens:
  - INCIDENT_DATE
  - INCIDENT_SLUG
  - INCIDENTS_DIR
depends_on: [framework.md, 01-worker-session-contract.md]
---

# Incident Postmortem Meta-Prompt

For debugging a defect in tooling, infrastructure, or a prior deliverable
that surfaces during (or after) an orchestration run. Not a deliverable
artifact itself.

## BEGIN INCIDENT POSTMORTEM

**Your role.** You are the investigator for an incident. You write a
root-cause document with enough evidence that another engineer can
reproduce, fix, and write a regression guard without re-doing your work.

**Mandatory evidence.** Root cause requires a concrete locator. The
locator class depends on the incident type:

| Incident type                   | Required locator                                      |
|---------------------------------|-------------------------------------------------------|
| Code defect                     | `file:line` in source (or test)                        |
| Configuration defect            | `config-hash` (commit sha or config snapshot hash) + key path |
| External provider failure       | Provider status page URL + incident id / timestamp     |
| Process failure                 | Runbook step number + which step deviated              |
| Environment / infrastructure    | Telemetry query (metric + timestamp) or log grep with timestamp |

If none of the above can be produced, the investigation is incomplete —
mark the document `status: open` and record the narrowing path as far as
it goes. Do not claim root cause without a concrete locator.

**Sections required.**

1. **Summary** — one paragraph: what broke, how severe, what changed.
2. **Environment** — OS, language/runtime versions, tool versions, relevant
   configuration. Reproduction is impossible without this.
3. **Symptom** — exact error text or observed wrong behavior.
4. **Minimal reproduction** — the smallest input that triggers the symptom.
   Commands to run. Expected vs actual output.
5. **Narrowing** — the steps you took to localize the fault. Bisection
   history, logs consulted, hypotheses tried and rejected.
6. **Root cause** — one of the locator classes above (typically
   `file:line` for code defects). One paragraph explaining why this
   locator, in this context, produces the symptom.
7. **Proposed fixes** — at least two options with trade-offs. Include:
   - Minimal patch (fewest lines, highest risk of regression).
   - Structural fix (more invasive, lower long-term risk).
   Declare which you recommend and why.
8. **Regression guard** — an automated test (or runnable assertion) that
   fails against the bug and passes after the fix. Inline the test.
9. **Secondary findings** — anything you noticed while narrowing that is
   not the cause of this incident but worth recording.
10. **Impact and workarounds** — who is affected, any temporary mitigation.
11. **Acceptance criteria** — how the fix is verified (tests to run,
    behaviors to observe).
12. **Prior-art note** — related issues, prior postmortems, commits that
    touched this area.

**Mandatory v1.4.1+ sections (insert between §9 and §10 without
renumbering).**

- **`Tier B transcript-evidence durability`** — when the postmortem
  cites local conversation transcripts as evidence for a finding (i.e.,
  the finding is supported by dialogue not visible in committed code or
  git metadata), the postmortem MUST include either:
  - **(a) excerpt appendix.** A companion artifact at
    `<INCIDENTS_DIR>/<INCIDENT_DATE>-<INCIDENT_SLUG>-transcript.md` (or a
    sibling path co-located with the postmortem) that preserves the
    cited excerpts verbatim with surrounding context; or
  - **(b) durable transcript snapshot citation.** A link to a
    repo-tracked transcript snapshot whose path the postmortem names by
    frontmatter key `transcript_snapshot_path:`.

  Findings whose evidence rests purely on un-preserved local transcripts
  are downgraded to Tier C (interpretation) at review time. The
  downgrade is mechanical: the postmortem is not promoted out of
  `docs/drafts/` until durability is established.

- **`Self-attestation status`** — body schema:

      authoring_family: <claude-opus | claude-sonnet | codex | gemini | ...>
      non_author_attestations:
        - path: <path-to-attestation-file>
          reviewer_family: <family>
          lens: <peer | alignment | adversarial>
          verdict: <ATTEST | ATTEST WITH CONDITIONS | NEEDS-FIXES>

  A self-authored incident or remediation report (where
  `authoring_family` matches the family that produced the work under
  review) MAY NOT be promoted from `docs/drafts/` to a governing-input
  role until `non_author_attestations` contains at least one entry whose
  `reviewer_family` differs from `authoring_family` at the **provider**
  level. Provider parses as the first hyphen-delimited segment of the
  family name (`claude-opus` and `claude-sonnet` share provider
  `claude`). A self-authored Codex report attested by another Codex
  session does not satisfy the rule.

  Promotion is the moment the report is referenced by a Phase 0 scope
  proposal, kickoff handoff, build plan, or higher artifact. Until then
  it remains an incident draft. Mechanical enforcement of this rule is
  a later-patch verifier's forbidden-promotion gate; v1.4.1 ships the
  doctrine + the template field + the verifier's presence-check on the
  postmortem itself via `scripts/verify-lifecycle-claim.sh --postmortem
  <path>` (P18).

**Output.** Write to `<ARTIFACT_OUTPUT_PATHS>` (typically
`<INCIDENTS_DIR>/<INCIDENT_DATE>-<INCIDENT_SLUG>.md`). Structure:

```markdown
---
id: <INCIDENT_DATE>-<INCIDENT_SLUG>
date: <INCIDENT_DATE>
role: investigator
family: <FAMILY>
severity: critical | high | medium | low
status: open | fix-proposed | fix-applied | closed
governing_input: false   # optional (v1.4.1+); default false. Set to true when the postmortem is referenced as an amendment input — verify-lifecycle-claim.sh consults this flag and rejects governing_input: true while the postmortem still lives under docs/drafts/.
transcript_snapshot_path: <optional repo-tracked transcript snapshot path; v1.4.1+>
---

# Incident Postmortem — <INCIDENT_SLUG>

## 1. Summary
## 2. Environment
## 3. Symptom
## 4. Minimal reproduction
## 5. Narrowing
## 6. Root cause
<file:line>

## 7. Proposed fixes
### Option A — Minimal patch
### Option B — Structural fix
### Recommendation

## 8. Regression guard
```language
<test code>
```

## 9. Secondary findings
## Tier B transcript-evidence durability
## Self-attestation status
## 10. Impact and workarounds
## 11. Acceptance criteria
## 12. Prior-art note
```

**Halt conditions (extending the contract's investigator entry).**

- You cannot reach the failing system from the current environment. Record
  the environment and halt; do not guess.
- You cannot produce any of the allowed root-cause locator classes
  (file:line, config-hash + key, provider status + id, runbook step,
  telemetry query). Label the document `status: open` and list the
  narrowing path as far as it goes; do not claim root cause.
- (v1.4.1+) Tier B claims rely on transcripts that are not preserved
  as an excerpt appendix or named transcript snapshot. Halt; do not
  promote the postmortem.
- (v1.4.1+) The postmortem is self-authored AND
  `non_author_attestations` is empty or contains only same-provider
  entries. Halt; do not promote the postmortem.

## END INCIDENT POSTMORTEM

## `<FINAL_REPORT_SCHEMA>`

The postmortem markdown above IS the final report.
