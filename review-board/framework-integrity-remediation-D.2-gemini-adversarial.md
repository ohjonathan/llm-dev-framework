---
id: framework-integrity-remediation-D.2-gemini-adversarial
deliverable_id: framework-integrity-remediation
phase: D.2
role: adversarial
family: gemini
evidence_labels_used: ["static-inspection"]
status: completed
---

# Adversarial Review — framework-integrity-remediation / D.2 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| `strip().lower()` is sufficient to normalize values for hollow-check | It fails to remove zero-width spaces or invisible Unicode characters. | Malicious operators can inject a zero-width space into `tbd` or empty fields, bypassing the hollow-value rejection completely. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Hollow bypass via Unicode evasion | A user provides a value like `"t\u200bbd"` or a string of just `\u200b`. The `is_hollow()` function doesn't use `normalize()`, so it returns `False`. | Only if a human reviewer checks the raw bytes of the retro file. The verifier script would pass it. |

## 3. Diagram completeness attack
N/A (No architecture diagrams were modified in this deliverable).

## 4. Edge case inventory
- **Empty / Malformed inputs:** Handled correctly by `is_hollow()` for basic whitespace, but fails on zero-width spaces.
- **Same-provider adversarial check:** Handled correctly. `claude-opus` vs `claude-sonnet` correctly share `claude`.
- **Engineering role-set variants:** Checked and verified. Duplicate roles, missing roles, and unknown roles are correctly flagged.

## 5. Security surface
The core security surface for this deliverable is process integrity. The omission of `normalize()` in `is_hollow()` allows a bypass of the artifact-presence integrity check.

## 6. Blind-spot identification
The script's `normalize()` helper function is correctly defined and used in `scan_forbidden()`, but its omission from `is_hollow()` creates a gap where hollow values can be bypassed using the exact same Unicode injection techniques the forbidden-phrase scanner was designed to prevent.

## 7. Risk-assessment override
The author rated this HIGH risk. I agree with this rating. The remediation repairs a framework-integrity failure, making bypass vulnerabilities critical.

## 8. Issues found

### Blocking (Critical)

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|----------|-------------|----------|----------|--------------|----------------------|------------------|
| ADV-01 | Hollow bypass | `is_hollow()` does not apply NFKC normalization or strip invisible codepoints, allowing a Unicode evasion of the hollow-value check. | `scripts/verify-lifecycle-claim.sh:132-135` | static-inspection | Trace `is_hollow()` logic. A value of `"t\u200bbd"` evaluates to `"t\u200bbd" in HOLLOW_VALUES`, returning `False`. | The hollow check accepts Unicode-obfuscated empty/TBD values; expected it to reject them per the (case-insensitive + whitespace-tolerant + NFKC) spec contract. | Call `normalize(value)` inside `is_hollow()` before checking against `HOLLOW_VALUES`. |

*(Note: All other pre-declared attack categories (a, c, d, e, f, g, h, i, j, k, l, m, n, o) were analyzed and found to be properly mitigated by the Phase C implementation. No bypasses surfaced in those categories.)*

### Should-fix (Major)
None.

### Minor
None.

## 9. Verdict
Needs Fixes

## 10. Notes
The script successfully enforces the majority of the strict P18 contract, including the complex engineering role-set and adversarial-provider invariants. The single blocking finding (ADV-01) is a straightforward omission of the `normalize()` helper in the `is_hollow()` function.
