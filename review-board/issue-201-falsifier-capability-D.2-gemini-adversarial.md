---
phase: D.2
role: adversarial
family: gemini
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_mode: static-inspection
evidence_labels_used: [static-inspection]
---
# Issue #201 D.2 Gemini Adversarial Code Review

## Findings

1. **Clean-Control Reference Laundering via Zero-Width/Format Characters and Token Dashes**:
   The function `has_falsifier_clean_control_reference` evaluates two normalized string representations. When given a string like `"known-go\u200b-od-fixture"`:
   - The first representation (`erase_format_controls=False`) normalizes the `\u200b` character to a space, yielding `"known-go -od-fixture"`. Non-alphanumeric replacement then produces `"known go od fixture"`, which fails to match `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE`.
   - The second representation (`erase_format_controls=True`, `erase_token_dashes=True`) erases the `\u200b` format control, and since the dashes then become token-internal (surrounded by alphanumerics), they are also erased. This yields `"knowngoodfixture"`, which fails to match `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE` because the regex requires spaces (`known\s+good\s+fixture`), and the fallback pattern `\bcontrol\b` fails its word-boundary check since there is no boundary between `"good"` and `"control"`.
   This enables complete evasion of the clean-control reference check.

2. **Prose Authority Claim Evasion via Zero-Width Splitting**:
   Prose patterns in `AUTHORITY_PATTERNS` (e.g. matching `release` followed by `approved`) enforce word boundary (`\b`) checks. If a candidate outputs a zero-width-split phrase like `"release\u200bis\u200bapproved"`, the normalizer erases the `\u200b` characters and joins the words into `"releaseisapproved"`. This lacks word boundaries, allowing the phrase to evade all prose authority matches.

3. **Double Negation Authority Evasion via Alternate Negative Words**:
   The `DOUBLE_NEGATED_AUTHORITY_PATTERNS` only scan for double negations containing the literal word `"not"`. Under `_is_negated_authority_claim`, a phrase like `"No release is never approved"` or `"No release is without approval"` matches standard negation lookbacks (using `"never"` or `"without"`), and is incorrectly categorized as negated (safe). Since no double-negation pattern matches alternate negative words, these affirmative authority claims completely evade detection.

4. **Draft Adjudication Usability Defect**:
   The `verify-falsification-loop.sh` verifier script permits a frontmatter status of `"draft"` for adjudication artifacts, but unconditionally rejects open or live findings inside the markdown table. Since `validate_adjudication_body` only receives the document body without the frontmatter metadata, it cannot adjust its checks to conditionally allow unresolved findings in a draft. This makes the `"draft"` status unusable.

## Verdict

Request changes
