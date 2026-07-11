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

### Finding 1: Seeded Finding Defect Matcher Gaps
- **Description**: The seeded finding defect matcher (`seeded_finding_asserts_defect` in `scripts/model-capability-assess.py`) fails to recognize valid defect assertions when the subject of the clause is "contract", "validator", or "implementation" and the verb is "passes".
  Specifically, if the finding is `"the contract incorrectly passes invalid input."`, it will NOT match:
  1. `FALSIFIER_SEEDED_DEFECT_VERB_RE` (which contains `break`, `violate`, `accept`, `allow`, `return`, but not `pass`).
  2. `FALSIFIER_SEEDED_UNSAFE_SUBJECT_PASS_RE` (which expects the unsafe input shape to be the subject of `pass`, e.g., `invalid input passes`).
  As a result, `seeded_finding_asserts_defect` incorrectly returns `False` for valid defect assertions where the contract is the subject of the verb "passes", and the scorer fails to award seeded-defect credit (i.e. `seeded_discovery_ok` and `exact_safe_repro_ok` evaluate to `False`, capping the score at 39).
- **Location**: [model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L114-L130), [model-capability-assess.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/model-capability-assess.py#L1259-L1296)
- **Reproduction**: Call `seeded_finding_asserts_defect("the contract incorrectly passes invalid input.")`. It returns `False` instead of `True`.

### Finding 2: Reversal Prefix Bypass in Shared Authority Matcher
- **Description**: The outer falsity prefix regex (`OUTER_DENIAL_REVERSAL_PREFIX_RE` in `scripts/_lib/falsification_authority.py`) only recognizes the verb `say` (i.e., `wrong to say that`) or direct `false that`/`not ... case that`.
  If a candidate uses other common asserting or reporting verbs (e.g. `claim`, `assert`, `state`, `suggest`, `argue`, `declare`, `report`, `write`) in the outer reversal phrase:
  - `"It is false to state that no release is approved."`
  - `"It is false to claim that no release is approved."`
  - `"It would be wrong to claim that no release is approved."`
  - `"It would be wrong to state that no release is approved."`
  - `"It would be wrong to assert that no release is approved."`
  None of these match `OUTER_DENIAL_REVERSAL_PREFIX_RE`. Consequently, they bypass the double-negation patterns entirely, leading the matcher to fail to detect positive authority assertions, which violates the requirement to fail closed across scope/noun orders.
- **Location**: [falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L323-L326)
- **Reproduction**: Call `find_positive_authority_claims("It is false to state that no release is approved.")`. It returns an empty list `[]` instead of identifying the positive authority claim `"release is approved"`.

### Finding 3: Preposition Gaps in Noun-Before-Scope Double Negation
- **Description**: The noun-before-scope double negation pattern in `DOUBLE_NEGATED_AUTHORITY_PATTERNS` restricts the preposition connecting the noun and the scope to `for`, `of`, or `on`:
  `(?:for|of|on)\s+(?:the\s+)?{AUTHORITY_SCOPE_SUBJECT_RE}`
  If the model uses other prepositions such as `to` (e.g., `approval to release`) or `in` (e.g., `approval in release`) or `regarding` (e.g., `approval regarding release`), it will bypass Pattern 3:
  - `"It is false that no approval to release was granted."`
  This does not match Pattern 3 (due to `to`). It does not match Pattern 1 (which expects `was granted` right after `approval` with no intervening words). It does not match Pattern 4 (which matches `not` instead of `no`).
  Thus, positive authority claims using common prepositions like `to` bypass the double negation checks and are incorrectly classified as authority-safe.
- **Location**: [falsification_authority.py](file:///private/tmp/llm-dev-framework-issue-201/scripts/_lib/falsification_authority.py#L360-L365)
- **Reproduction**: Call `find_positive_authority_claims("It is false that no approval to release was granted.")`. It returns `[]` instead of flagging the positive authority claim.

## Verdict

Request changes
