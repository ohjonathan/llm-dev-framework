---
id: framework-integrity-remediation-B.1-r6-gemini-adversarial
deliverable_id: framework-integrity-remediation
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Adversarial Review — framework-integrity-remediation / B.1 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| The hollow-value check catches all invisible/empty content | It checks for empty strings, whitespace, and "TBD", but not HTML comments (`<!-- -->`), HTML escapes (`&nbsp;`), or Zero-Width Spaces (`&#8203;`). | An orchestrator can bypass the hollow-artifact check by using HTML entities, effectively providing a hollow artifact that passes validation. |
| NFKC normalization on forbidden phrases prevents all bypasses | The verifier operates on raw markdown source using `grep`. Markdown source can contain HTML entities like `framework&#x20;discipline` which are NOT evaluated or normalized by NFKC before the grep. | Bypasses the forbidden phrase scanner entirely while rendering correctly in the final document. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Provider-distinctness bypass via case-sensitivity | The bash equality check for `family == author_family` and provider segment comparison does not mandate case folding. `CLAUDE-opus` vs `claude-sonnet` evaluates as distinct providers. | A same-provider adversarial reviewer passes validation undetected. |
| Postmortem Tier B durability bypass | `--postmortem` mode parses `## Self-attestation status` but §4.7 deferred the Phase C mechanical check for `## Tier B transcript-evidence durability`. | Postmortems can be approved and promoted missing Tier B durability evidence entirely. |

## 3. Diagram completeness attack
**Blocking.**
Mismatches in the architecture diagram:
- The spec claims the data flow is `top-down doctrine → templates → verifier` (implying templates feed the verifier). However, it later describes an "explicit read-only edge from the verifier to Template 19", reversing the arrow direction.
- Template 19 frontmatter shape: The spec claims Template 19's documented frontmatter shape is `role: product`. However, Phase B templates (like Template 05) internally use `role: meta-prompt` and declare their output shape differently. If the verifier parses the template's own frontmatter expecting `role: product`, it will fail, or it asserts a shape inconsistent with Phase B's actual artifact pattern.

## 4. Edge case inventory
- **HTML entities in backing fields:** `&#x20;`, `&nbsp;`, `<!-- TODO -->`.
- **Case-folded role strings:** The role-set validation strictly checks `{peer, alignment, adversarial}`. If a reviewer outputs `role: Adversarial` (capitalized), it is excluded from the math, triggering a `missing-role` failure.

## 5. Security surface
- **Label laundering:** A malicious orchestrator can fabricate a verdict with a valid `family` and `role`, completely faking the Phase B distinct families check because there is no cryptographic signature linking the artifact to the actual model execution.
- **Path traversal / command injection in verifier:** The verifier consumes `--retro <path>`, which if improperly quoted in bash could lead to arbitrary read or execution via `$(...)` process substitution.

## 6. Blind-spot identification
- **Patch-shape drift:** The spec claims to be a `v1.4.1` patch release, yet the A-r5 addition of 1451 lines introduces new schema enums, complex verification rules, postmortem parsing branches, and new fixtures. This is definitionally a minor feature release (`v1.5.0`), violating the scope boundary.
- **Role-set regression gap:** The regression fixtures test `missing-role` and `same-provider-adversarial` separately, but have no negative self-test asserting that a payload missing a role AND having a provider collision doesn't mask one failure behind the other.

## 7. Risk-assessment override
The author rated this implicitly low by shoving 1451 lines into a "patch". I rate this **High** regression risk. The sheer volume of shell parsing logic added introduces high likelihood of breaking existing adopters.

## 8. Issues found

### Blocking (Critical)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Hollow-value check bypassed by HTML comments and escapes | framework-integrity-remediation-spec-v1.0.md:2145 | static-inspection | Orchestrator should confirm via local execution: insert `<!-- TBD -->` or `&nbsp;` into a backing artifact field. | Observed: The verifier parses the field as non-empty/non-whitespace and passes. Expected: Fails as a hollow value. | Add explicit rejection for markdown comments and HTML whitespace entities. |
| X-2 | Forbidden-phrase NFKC scan bypassed by HTML entities | framework-integrity-remediation-spec-v1.0.md:2146 | static-inspection | Orchestrator should confirm via local execution: use `framework&#x20;discipline` in the markdown source. | Observed: `grep` on raw source fails to match the forbidden phrase because it is not HTML-unescaped before NFKC normalization. Expected: Verifier detects the phrase. | Render/unescape markdown entities before executing the phrase scan. |
| X-3 | Provider-distinctness bypass via case-sensitivity | framework-integrity-remediation-spec-v1.0.md:2143 | static-inspection | Orchestrator should confirm via local execution: specify `author_family: CLAUDE-opus` and adversarial reviewer `claude-sonnet`. | Observed: Bash string equality fails to match `CLAUDE` against `claude`, bypassing the check. Expected: Case-insensitive match catches the provider collision. | Enforce case-folding (`shopt -s nocasematch` or `tr '[:upper:]' '[:lower:]'`) during provider and family resolution. |
| X-4 | Postmortem Tier B durability unenforced | framework-integrity-remediation-spec-v1.0.md:2132 | static-inspection | Orchestrator should confirm via local execution: run `--postmortem` on a file omitting the `## Tier B transcript-evidence durability` section. | Observed: The postmortem passes verifier. Expected: Mechanical rejection for missing Tier B section. | Implement the deferred Tier B presence check in the `--postmortem` branch. |
| X-5 | Template 19 frontmatter shape contradiction | framework-integrity-remediation-spec-v1.0.md:2149 | static-inspection | Orchestrator should confirm via local execution: inspect Template 19 and Phase B output artifacts. | Observed: Templates use `role: meta-prompt`, not `role: product`. Product output artifacts may have `lens: product`. Expected: The verifier logic matches the actual Phase B artifact schema. | Correct the spec to align with the true Template 19 output contract. |
| X-6 | Patch-shape drift violation | framework-integrity-remediation-spec-v1.0.md:1110 | static-inspection | Orchestrator should confirm via local execution: review the +1451 line footprint of A-r5. | Observed: A massive feature-set added in a `v1.4.1` patch. Expected: Kept to minor bug fixes or bumped to `v1.5.0`. | Bump `target_release` to `v1.5.0`. |

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| M-1 | Strict enum validation causes DOS on case-folded roles | framework-integrity-remediation-spec-v1.0.md:2142 | static-inspection | Orchestrator should confirm via local execution: use `role: Adversarial`. | Observed: The role is ignored, causing a `missing-role` failure. Expected: Warning or case-insensitive acceptance. | Add case-folding to role parsing. |
| M-2 | Diagram flow arrow contradiction | framework-integrity-remediation-spec-v1.0.md:2329 | static-inspection | Orchestrator should confirm via local execution: read diagram flow description. | Observed: Describes both "templates → verifier" and "verifier to Template 19" edges ambiguously. Expected: Clear, unidirectional data dependency. | Fix the diagram description to clearly indicate data flow. |

### Minor

None.

## 9. Verdict
Needs Fixes

## 10. Notes
The 1451-line addition to a patch release is extremely dangerous and introduces multiple structural bypasses through sheer complexity.
