---
id: framework-integrity-remediation-B.1-gemini-adversarial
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
| The manifest flag consumes the schema file. | The diagram assumes `deliverable-manifest.schema.yaml` is consumed by the verifier. The verifier consumes concrete *manifest instances*. | Diagram and prose spread misinformation about the framework's runtime dependencies. |
| Verification of frontmatter guarantees verification of body. | Risk #2 assumes that parsing a verdict file's frontmatter also enforces its body structure. The verifier only looks at frontmatter. | Hollow verdict files completely bypass the promised mitigation, defeating the framework-integrity check. |
| Postmortem verifier asserts all mechanical downgrades. | §4.7 says Tier B durability downgrade is mechanical, but §4.9 omits it from the postmortem branch. | Postmortems with missing Tier B evidence will be mechanically promoted, undermining evidence durability. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Hollow Verdict Bypass | Orchestrator creates a Phase B verdict file with valid frontmatter but an empty body. | No. The verifier only checks `role:` and `family:` frontmatter, ignoring the body. |
| Tier B Durability Bypass | Incident postmortem is submitted without `## Tier B transcript-evidence durability` section. | No. The verifier's postmortem mode doesn't scan for this section or `transcript_snapshot_path`. |
| Case-Normalization Bypass | Orchestrator uses `Claude-Opus` instead of `claude-opus`. | The provider distinctness check compares `Claude` to `claude`, returning true (distinct) instead of false. |

## 3. Diagram completeness attack
**Blocking mismatches found:**
1. **Schema consumption hallucination:** The §10.1 diagram claims `manifest/deliverable-manifest.schema.yaml` is "consumed by verifier when manifest path supplied". This is technically false; the verifier consumes concrete manifest *instances*, not the schema.
2. **False read assertions:** The §10.1 prose claims `README.md` and the example manifest are "data-format surfaces that the verifier reads". The verifier never reads `README.md` or the example manifest.
3. **Template flow error:** The diagram shows an arrow pointing directly from `templates/08` to `templates/09`. Retrospectives do not flow into postmortems; they are sibling templates.

## 4. Edge case inventory
- **Empty body in Phase B verdicts:** Bypasses Risk #2 mitigation.
- **Missing `## Tier B...` section:** Bypasses the postmortem promotion gate.
- **Capitalized family names:** Bypasses provider distinctness and author-family exclusion checks due to lack of case normalization.

## 5. Security surface
- **Attestation Gate Bypass:** If Tier B durability is not verified mechanically, unverifiable incident claims could drive framework amendments without durable transcript evidence.
- **Hollow Backing Verification:** A "green" verify-all check provides false assurance of structural validity if verdict bodies are ignored.

## 6. Blind-spot identification
The author assumes that parsing YAML frontmatter equates to parsing the entire artifact. While `verify-lifecycle-claim.sh` meticulously checks frontmatter constraints, it leaves the "Hollow-artifact bypass" (Risk #2) completely unmitigated by assuming the bodies of those verdict files are populated. The author also forgot to sync the postmortem verifier branch with the new Tier B rules.

## 7. Risk-assessment override
I agree with the `high` risk rating. The spec correctly identifies the risks, but fails to actually implement several critical mitigations it documents.

## 8. Issues found

### Blocking (Critical)
Each blocker must include a reproduction. A failure hypothesis without reproduction is **not** a blocker — it is a should-fix.

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Risk #2 Mitigation Hallucination (Hollow Verdict Bypass) | §8 Risk #2 vs §4.9 | static-inspection | orchestrator should confirm by running the script locally: Create a verdict file with valid frontmatter but empty body. | Verifier passes the file because §4.9 lacks body scanning logic, contrary to §8 which claims it rejects verdict files lacking the canonical body fields. | Add explicit grep checks in §4.9 for the required canonical body sections in verdict files. |
| X-2 | Missing Tier B Durability Enforcement | §4.7 vs §4.9 | static-inspection | orchestrator should confirm by running the script locally: Run `verify-lifecycle-claim.sh` postmortem branch on a postmortem missing the Tier B section. | The verifier passes it because §4.9 postmortem branch only checks attestation, contrary to §4.7 claiming the downgrade is mechanical. | Update §4.9 postmortem mode to grep for the `## Tier B...` section and assert `transcript_snapshot_path`. |
| X-3 | Diagram Data-Flow Contradictions | §10.1 | static-inspection | orchestrator should confirm by running the script locally: Read §10.1 diagram and prose. | Diagram asserts schema is consumed by verifier; prose says verifier reads `README.md`; diagram shows `templates/08` flowing into `templates/09`. | Remove the consumed-by-verifier label from the schema box. Remove the arrow from 08 to 09. Remove the claim that verifier reads `README.md`. |

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-4 | Missing case normalization for family/provider matching | §4.9 | static-inspection | orchestrator should confirm by running the script locally: Supply `family: Claude-Sonnet` against author `claude-opus`. | `Claude` != `claude`, bypassing the same-provider check. Expected case-insensitive comparison. | Specify case-folding (lowercase) for family/provider strings before comparing. |
| X-5 | "Demonstrates" arrow direction | §10.1 | static-inspection | orchestrator should confirm by running the script locally: Read §10.1 diagram. | Arrow points from Schema to Example labeled "demonstrates", implying schema demonstrates example. | Reverse the arrow so Example points to Schema, or change label to "defines shape for". |

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-6 | Inconsistent `n.a.` vs `n/a` in hollow-values | §4.1 vs §4.9 | static-inspection | orchestrator should confirm by running the script locally: Read hollow values list. | §4.1 lists `n/a`, §4.9 lists `n.a.`. | Align to `n/a`. |

## 9. Verdict
Needs Fixes

## 10. Notes
The specification accurately models the frontmatter validation but fails to implement the body checking and Tier B durability constraints it relies on. The diagram and prose contradictions in §10.1 present false information about the framework's runtime dependencies.
