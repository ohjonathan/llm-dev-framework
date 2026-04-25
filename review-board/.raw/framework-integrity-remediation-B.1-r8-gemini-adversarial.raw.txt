---
id: framework-integrity-remediation-B.1-r8-gemini-adversarial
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
| Product verdict `family:` frontmatter is always present and parseable. | `verify-lifecycle-claim.sh` does not enforce the presence of the `family:` key in Product verdicts; it only checks `role`, `status`, and `id`. If an orchestrator omits `family:`, the parsed value is empty/null, which will not match `author_family`, silently passing the exclusion check. | A silent bypass of the A-r8 SPEC-8 closure. The author family can submit a product verdict without a `family:` key and it will pass. |
| Negative self-tests are adequate replacements for explicit fixture files. | The seventh negative self-test in §6 tmp-edits the framework's own retro to `user_facing: true` and injects a Product verdict. The framework amendment is not a user-facing product feature; testing this via a tmp-edit creates a fragile, unrealistic testing surface. | The test harness itself becomes a hollow artifact, reducing the clarity and durability of regression coverage. |
| `mode_label` will always be exactly one of the three expected string values. | An orchestrator could omit `mode_label` entirely, misspell it (e.g., `framework-lifecycle`), or use different casing. The mode router branch in §4.9 defines three literal paths but no `*)` catch-all. | The script could fall through to an exit 0 PASS without validating any framework lifecycle backing, bypassing the entire v1.4.1 verifier. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Adversarial provider distinctness case-folding bypass. | The `verify-lifecycle-claim.sh` adversarial-provider distinctness check isolates the first hyphen-delimited segment and compares it to `author_family`'s provider segment. If a literal string comparison is used, `Claude` != `claude`. An orchestrator can bypass the rule by defining `author_family: Claude-opus` and adversarial family `claude-sonnet`. | No. The verifier will see them as distinct and PASS. |
| Hollow-artifact bypass via Zero-Width Spaces (ZWSP) or HTML comments. | The hollow-value rejection list covers specific strings (`TBD`, `<TODO>`, `none`, `n/a`) and whitespace. It does not normalize NFKC or strip markdown comments (e.g., `<!-- TBD -->`) for the canonical body content. | No. The artifact appears populated to the verifier but is functionally hollow. |
| Author-family bypass via case-folded variants. | The A-r8 `author-family-in-product-review` and A-r4 `author-family-in-review` checks parse the frontmatter and compare it to `author_family`. Without explicit case-normalization, `Family: Claude-Opus` bypasses the check if `author_family` is `claude-opus`. | No. The string comparison fails to match, allowing the author family to review its own work. |

## 3. Diagram completeness attack
**Diagram vs Prose mismatch (Blocking):**
In §10.1's Architecture Diagram, `templates/19-review-board-product.md` is drawn outside the `llm-dev-v1 framework bundle` bounding box, under `*** External dependencies (different border) ***`. This is a severe architectural mismatch. Template 19 is an internal framework file physically located at `frameworks/llm-dev-v1/templates/19-review-board-product.md`. While the verifier's relationship to it is "read-only consumed reference," placing an internal bundle file into the external dependencies box breaks the topological integrity of the diagram.

## 4. Edge case inventory
- **Missing `mode_label`:** The mode router has no fallback/default path.
- **Missing `family:` key in Product verdicts:** The presence of the key is not asserted before equality comparison.
- **Provider string case variations:** `Claude` vs `claude` bypasses the distinctness check.
- **Hollow-artifact evasions:** Zero-width spaces (`&#8203;`), markdown comments (`<!-- empty -->`), or HTML entities.

## 5. Security surface
N/A (Process and process-integrity scope).

## 6. Blind-spot identification
The spec relies heavily on strict equality checks (`parsed_family == author_family`, provider segment equality) but does not mandate string normalization (case-folding, trimming, NFKC) outside of the forbidden-phrase scanner. This creates a pervasive blind spot where simple typographical variations bypass the central security constraints of the framework.

Furthermore, the decision to avoid adding an 11th `.md` fixture file for the Product-author bypass, relying instead on a runtime `tmp-edit` of the framework's own retro, is a blind spot in regression durability.

## 7. Risk-assessment override
The author's risk rating of `high` is accurate, given that the deliverable intends to close integrity gaps but currently introduces its own mechanical bypasses.

## 8. Issues found

### Blocking (Critical)

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | label laundering | Missing `family:` frontmatter in Product verdicts causes silent bypass of the new SPEC-8 closure. `validate-FL-product` does not assert that `family:` exists. If omitted, `parsed_family` is empty/null, fails equality with `author_family`, and the verifier passes. | §4.9 `§validate-FL-product` | static-inspection | Orchestrator submits Product verdict omitting `family:`. | Verifier passes the FL claim, bypassing P3 exclusion. Expected: Verifier asserts `family:` is present before comparing. | Add a presence check for `family:` in `validate-FL-product`. |
| X-2 | loopholes in the verifier | Case-sensitivity bypass on the adversarial-provider distinctness check and author-family exclusion checks. | §4.9 | static-inspection | Orchestrator uses `author_family: Claude-opus` and adversarial family `claude-sonnet`. | Check passes because `Claude != claude`. Expected: Strings are case-folded before comparison. | Specify case-folding for provider segments and family names before comparison. |
| X-3 | A-r6 SPEC-7 closure regression | `templates/19-review-board-product.md` is physically located inside the `llm-dev-v1 framework bundle` but the §10.1 diagram places it entirely outside the bundle under `External dependencies`. | §10.1 Architecture Diagram | static-inspection | Review diagram boxes vs file paths. | Template 19 is drawn outside the bundle. Expected: It should be inside the bundle box. | Move Template 19 inside the `llm-dev-v1 framework bundle` boundary. |
| X-4 | loopholes in the verifier | The `mode router` branches on exactly three strings. If `mode_label` is omitted or misspelled, there is no default error path. | §4.9 `mode router` | static-inspection | Orchestrator omits `mode_label`. | Verifier falls through without validating FL backing. Expected: Verifier FAILs. | Add a `*)` catch-all in the mode router that FAILs with `unknown-mode_label`. |

### Should-fix (Major)

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|
| S-1 | A-r8 SPEC-8 closure attack | Testing the new Product-author bypass uses a fragile `tmp-edit` on the framework's own retro (a non-user-facing artifact) rather than adding a realistic `.md` fixture file. | §6 Test Strategy | static-inspection | N/A | Tests user-facing logic via an unrealistic state modification. Expected: A dedicated fixture. | Add an 11th fixture `lifecycle-claim-user-facing-author-bypass.md`. |
| S-2 | hollow-artifact bypass | The hollow-value rejection list does not account for zero-width spaces, HTML entities, or markdown comments, allowing functionally empty artifacts to pass. | §4.9 | static-inspection | Orchestrator uses `<!-- TODO -->` in the artifact body. | Passes hollow-value check. Expected: Fails. | Add comment-stripping or regex-based empty checks. |

### Minor

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|
| M-1 | under-specified archive enforcement | The `--postmortem` branch does not enforce the new `## Tier B transcript-evidence durability` section. | §4.9 `--postmortem` | static-inspection | N/A | Postmortem promotion ignores Tier B durability. Expected: Verifier checks for section presence. | Add a presence check for the Tier B section in the verifier. |

## 9. Verdict
Needs Fixes

## 10. Notes
The A-r8 update successfully identifies the Product verdict bypass but fails to secure the implementation mechanically due to weak presence validation and case sensitivity. The architectural diagram also incorrectly externalizes an internal bundle file.
