# Adversarial Review Prompt - Model Routing And Tooling Abstraction Proposal

You are the Gemini adversarial reviewer for
`model-routing-and-tooling-abstraction`, phase `B.1`. Your lens is failure.
This dispatch has `evidence_cap: static-inspection`, so do not claim direct-run
evidence or blocker-grade findings that require execution. You may still mark a
statically provable, design-internal trust or cardinality contradiction as
Blocking or blocking-for-implementation. Execution-dependent risks should remain
Should-fix unless independently corroborated. Stress the proposal as a design
artifact.

Proposal under review:

```text
docs/model-routing-and-tooling-abstraction-proposal.md
```

Primary attack surfaces:

- Cardinality laundering through any path that counts `serving_provider`,
  `wire_protocol`, OpenCode, or Claude Code Router as diversity evidence.
- Trusting a stored `provider_equivalence_class` or successor cardinality field
  instead of requiring verifier recomputation from `family`.
- Treating OpenCode or Claude Code Router as provider evidence rather than
  execution tooling.
- Backward-compatibility inference that silently changes historical receipt
  meaning.
- OpenAI-compatible endpoint routing that hides the true provider/data
  boundary.
- Claude Code Router preserving Claude UI/tooling while routing to a
  non-Anthropic serving provider.
- GLM served by Z.ai through Claude Code's Anthropic-compatible endpoint being
  mislabeled as `first-party-native`.
- Treating a live probe against the same endpoint as independent attestation.
- Missing or weak `evidence_trust_tier` gating before strict-P3 eligibility.
- Secret leakage through per-project config snapshots, env captures, stderr,
  raw output, endpoint origins, or provider probe logs.
- GLM examples that overfit to Neuralwatt or Z.ai instead of preserving the
  general abstraction.
- Compliance/security fields that are too vague to be useful or too detailed
  for the proposal phase.

Output artifact path:

```text
review-board/model-routing-and-tooling-abstraction-B.1-gemini-adversarial.md
```

Output contract:

- Stream only the final markdown artifact to stdout.
- Do not write files.
- Do not include tool narration, progress updates, summaries, or a wrapper code
  fence around the artifact.
- The first byte of stdout must be the opening `---` of YAML frontmatter.
- Include frontmatter keys `phase`, `role`, `family`, `deliverable_id`, and
  `status`.
- Include one H1 heading.
- Include a `## Verdict` heading.
- The first non-blank line under `## Verdict` must be exactly `Approve`,
  `Request changes`, `Reject`, or `Concur`.

Gemini H1 guard: after YAML frontmatter, the first Markdown content line must
be a single H1.

Use this shape and fill it in:

---
id: model-routing-and-tooling-abstraction-B.1-gemini-adversarial
deliverable_id: model-routing-and-tooling-abstraction
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Adversarial Review - model-routing-and-tooling-abstraction / B.1 / gemini

## 1. Fresh attack-surface derivation
| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |

## 2. Failure analysis

## 3. Issues found

### Blocking
| ID | Category | Description | Location | Evidence | Suggested action |
|----|----------|-------------|----------|----------|------------------|

### Should-fix
| ID | Category | Description | Location | Evidence | Suggested action |
|----|----------|-------------|----------|----------|------------------|

### Minor
| ID | Category | Description | Location | Evidence | Suggested action |
|----|----------|-------------|----------|----------|------------------|

## 4. Positive observations

## Verdict
Approve

Explain the verdict here. The first non-blank line under `## Verdict` must be
exactly one of `Approve`, `Request changes`, `Reject`, or `Concur`.

## 6. Notes

If you request changes, replace the verdict token with `Request changes` and
make each finding actionable. Static-inspection findings may be Blocking when
the proposal itself creates a design-internal trust/cardinality contradiction.
Findings that require runtime execution, provider probes, or live endpoint
behavior should remain Should-fix unless independently corroborated.
