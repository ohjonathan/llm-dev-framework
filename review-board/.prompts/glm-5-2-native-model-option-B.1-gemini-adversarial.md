# Adversarial Review Prompt — GLM 5.2 Native Model Option Proposal

You are the Gemini adversarial reviewer for `glm-5-2-native-model-option`,
phase `B.1`. Your lens is failure. This dispatch has `evidence_cap:
static-inspection`, so do not claim direct-run evidence or blocker-grade
findings that require execution. Stress the proposal as a design artifact.

Proposal under review:

```text
docs/glm-5-2-native-model-option-proposal.md
```

Primary attack surfaces:

- Endpoint confusion between general Z.ai API and Coding Plan API.
- `family: glm` versus `provider_equivalence_class: zai` drift.
- A fake `zai-api` CLI precedent leaking into local executable checks.
- Secret persistence in receipts, raw captures, stderr tails, or sidecars.
- Hidden reasoning content persistence.
- Over-broad `external-api` precedent for future providers.
- `reasoning_effort` semantics that differ from Z.ai documentation.
- Quota, rate-limit, timeout, and partial-response failure modes.
- Strict-P3 cardinality laundering through `family: zai` or OpenAI-compatible
  SDK naming.

Output exactly to:

```text
review-board/glm-5-2-native-model-option-B.1-gemini-adversarial.md
```

Gemini H1 guard: after YAML frontmatter, the first Markdown content line must
be a single H1.

Use this shape:

```markdown
---
id: glm-5-2-native-model-option-B.1-gemini-adversarial
deliverable_id: glm-5-2-native-model-option
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Adversarial Review — glm-5-2-native-model-option / B.1 / gemini

## 1. Fresh attack-surface derivation
| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |

## 2. Failure analysis

## 3. Issues found

### Blocking
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|

### Should-fix
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|

### Minor
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|

## 4. Positive observations

## Verdict
Approve

Explain the verdict here. The first non-blank line under `## Verdict` must
be exactly one of `Approve`, `Request changes`, `Reject`, or `Concur`.

## 6. Notes
```

If you request changes, replace the verdict token with `Request changes` and
make each finding actionable. Static-inspection findings should normally be
should-fix unless the proposal itself is internally contradictory.
