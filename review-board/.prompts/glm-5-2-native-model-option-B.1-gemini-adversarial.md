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

- Global `ANTHROPIC_BASE_URL` bleed that silently turns ordinary Claude-family
  evidence into Z.ai/GLM evidence.
- Confusion between Claude Code as execution substrate and GLM as provider
  family.
- `family: glm` versus `provider_equivalence_class: zai` drift.
- Over-broad `glm via claude` exception leaking into ordinary executable checks.
- Secret persistence in receipts, raw captures, stderr tails, or sidecars.
- Hidden reasoning content appearing in visible Claude Code stdout.
- Model identity ambiguity between `glm-5.2`, `glm-5.2[1m]`, Claude model
  display names, and `expected_model: auto`.
- Over-broad tool-substrate precedent for future providers.
- `reasoning_effort` semantics under Claude Code mediation.
- Quota, rate-limit, timeout, and partial-response failure modes.
- Strict-P3 cardinality laundering through `family: zai`, Anthropic-compatible
  endpoint naming, or OpenAI-compatible SDK naming.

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
