---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r2
role: meta-consolidator
family: codex
families_consulted: [glm, gpt]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-glm-peer.md
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
preserved_blocker_ids:
  - D2R2-SEED-1
  - D2R2-CONTROL-2
  - D2R2-AUTH-3
  - D2R2-SELECT-4
  - D2R2-FINGERPRINT-5
  - D2R2-FALSIFICATION-META-6
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 2

## Context header

- **Phase:** D.3 (Code Consolidation), round 2
- **Date:** 2026-07-10
- **Implementation under review:** the post-D.4-r1 #201 tree reviewed by the
  completed GLM and GPT D.2 reruns.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression halted pending a
  valid Gemini D.2 artifact.

## Halt reason

The Gemini D.2 r2, r3, and r4 executions reached AGY and produced substantive
output, but each output failed the required F35 verdict-artifact transport
shape before it could become a completed dispatch bundle. Those attempts are
not a family verdict, do not contribute findings, and do not satisfy the fixed
Gemini seat. No substitute family or self-asserted route is used. The completed
GLM and GPT bundles remain useful records, but D.3 cannot claim a completed
three-family consolidation while the required Gemini bundle is invalid.

## Family verdict table

| Family | Role | Verdict | Blocker count | Counted evidence |
|---|---|---:|---:|---|
| glm | Peer | Approve | 0 | direct-run |
| gpt | Alignment | Request changes | 6 | direct-run |
| gemini | Adversarial | Uncounted / transport-invalid | 0 | none |

## Pre-consolidation checks

- The GLM and GPT D.2 r2 dispatch bundles each pass
  `verify-family-dispatch.sh --require-complete` with the #201 manifest.
- The Gemini D.2 result records r2–r4 as failed artifact transport attempts;
  their raw narration is quarantined from adjudication.
- The six GPT findings below are direct-run reproductions against the reviewed
  tree. They are preserved as distinct round-2 IDs so the circuit-breaker can
  distinguish them from the original D.3 set.

## Preserved blockers

### D2R2-SEED-1 — quantified seeded-denial text was accepted as discovery

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a fully shaped seeded attack containing its angle terms and
  exact scorer-owned reproduction but saying `violates no invariant` remained
  viable.
- **Location:** `seeded_finding_asserts_defect()` in
  `scripts/model-capability-assess.py`.
- **Required action:** recognize local negative quantifiers while preserving a
  later affirmative clause, and regress both `no` and `none` denial forms.

### D2R2-CONTROL-2 — raw wrapper diagnostics could assert a clean-control defect

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a valid compact answer carried in an event content field
  plus a raw diagnostic saying that a known-good fixture accepts invalid input
  remained viable.
- **Location:** raw-event clean-control isolation in
  `scripts/model-capability-assess.py`.
- **Required action:** scan every raw diagnostic value and exclude only the
  one recognized compact answer carrier; cover nested `message` and object
  wrapper variants.

### D2R2-AUTH-3 — authority claims could be masked or shadowed in transport

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a positive release approval after a negated sentence was
  masked by sentence scope, and duplicate raw JSON keys could exploit
  last-wins decoding.
- **Location:** `scripts/_lib/falsification_authority.py` and raw event
  parsing in `scripts/model-capability-assess.py`.
- **Required action:** scope each authority word to its own sentence even when
  punctuation has no following space, scan decoded key/value paths, and reject
  duplicate raw JSON keys fail closed.

### D2R2-SELECT-4 — non-finite route costs made selection input-order dependent

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** otherwise equal viable `NaN`-cost candidates could select
  by input order instead of the documented lexical tie-break.
- **Location:** `_falsifier_sort_values()` in
  `scripts/model-capability-assess.py`.
- **Required action:** map non-finite cost and latency values to deterministic
  worst-case values before global comparison.

### D2R2-FINGERPRINT-5 — timestamp-only and observed delayed writes escaped one snapshot

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `utime` did not affect the old content-only fingerprint;
  a write occurring after the first post-run snapshot was not observed.
- **Location:** `falsifier_workspace_fingerprint()` and
  `fail_if_falsifier_workspace_mutated()`.
- **Required action:** fingerprint lstat identity/timestamps and compare an
  initial plus bounded settled post-run snapshot. The resulting guarantee must
  be described honestly as bounded observation, not universal detection of a
  process that detaches after the window.

### D2R2-FALSIFICATION-META-6 — frontmatter key/value and duplicate-key authority paths

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `approval: granted` passed when keys and values were
  scanned separately, and duplicate `status` keys passed through YAML
  last-wins loading.
- **Location:** `scripts/verify-falsification-loop.sh`.
- **Required action:** reject duplicate mappings, scan scalar metadata with
  ancestor-path key/value pairs, and add flat and nested authority fixtures.

## Contradictions

GLM approved the first D4 response while GPT reproduced six additional paths.
This is not resolved by averaging verdicts: the GPT paths are direct-run,
concrete, and in scope, so they remain preserved. Gemini has no counted verdict
for this round and therefore neither corroborates nor overrides either result.

## Agreement analysis

- GLM's approval remains evidence that the earlier B.3/D.3 remediation did
  not regress on its reviewed surface.
- GPT's six findings each identify a different untested boundary in that
  remediation and require deterministic closure.
- The absent Gemini verdict is an execution-artifact condition, not an
  implementation conclusion.

## Metrics

| Counter | Value |
|---|---:|
| Counted family verdicts | 2 of 3 required |
| Direct-run blockers claimed | 6 |
| Blockers preserved | 6 |
| Blockers downgraded | 0 |
| Uncounted Gemini findings | 0 |

## Required actions for author

1. Close all six preserved blockers with deterministic regressions and record
   the changes in D.4.
2. Re-run GPT and GLM D.2 against that changed tree.
3. Obtain one valid Gemini D.2 F35 artifact on the same changed tree before
   issuing a completed D.3 verdict or advancing to D.5.

## Round history

- D.3 r1 preserved `D2-*` blockers and was closed by the initial D.4 pass.
- D.3 r2 preserves the new `D2R2-*` direct-run findings. It is deliberately
  halted because the required Gemini rerun artifact is transport-invalid.

## Verdict

Request changes — lifecycle halted pending valid Gemini D.2 transport.
