---
id: v1-9-6-self-receipting-dogfood-readjudication-D.4-fix-summary
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
phase: D.4
role: fix-author
author_family: claude
status: completed
captured_at: 2026-05-23T23:50:00Z
addresses_findings:
  - F1-ALIGN
defers_findings:
  - F1-ADV
  - F2-ADV
  - F3-ADV
---

# D.4 Fix Summary — v1.9.6 Self-Receipting Dogfood Re-Adjudication

## F1-ALIGN (closed)

**Finding.** The v1.9.6 manifest's load-bearing cardinality_assertion
"verifier uses same_provider in the re-adjudication overlap site" was
miswired: it ran
`grep -B 2 -A 3 'phase in ("D.3", "D.6") and overlap' scripts/verify-lifecycle.sh | grep -c 'same_provider'`
and got `0` because the `same_provider(...)` call sits ABOVE the
`phase in ("D.3", "D.6") and overlap` line, outside the 2-line
"before" window. The verifier code is correct; the manifest's self-
attestation was wrong.

**Fix.** Widen the grep context window and tighten the grep target.
The new assertion proves the exact load-bearing pattern (the
`any(same_provider(fam, rf) for rf in d2_d5_families)` expression),
not just the symbol `same_provider`:

```yaml
# Before (broken):
- name: "verifier uses same_provider in the re-adjudication overlap site"
  command: "grep -B 2 -A 3 'phase in (\"D.3\", \"D.6\") and overlap' scripts/verify-lifecycle.sh | grep -c 'same_provider'"
  expect: "gte:1"

# After (fixed):
- name: "verifier uses same_provider in the re-adjudication overlap site (D.4 F1-ALIGN: widened grep window so the assertion captures the call)"
  command: "grep -B 12 -A 3 'phase in (\"D.3\", \"D.6\") and overlap' scripts/verify-lifecycle.sh | grep -c 'any(same_provider(fam, rf) for rf in d2_d5_families)'"
  expect: "gte:1"
```

**Verification.** `grep -B 12 -A 3 'phase in ("D.3", "D.6") and overlap' scripts/verify-lifecycle.sh | grep -c 'any(same_provider(fam, rf) for rf in d2_d5_families)'` now returns `1`, so the assertion passes.

## F1-ADV, F2-ADV, F3-ADV (deferred to v1.9.7)

These three findings are pre-existing framework-level layering
concerns, not regressions introduced by v1.9.6. The orchestrator
prompt's scope-split rule applies: they are not load-bearing on the
v1.9.5 dogfood caveat closure, and addressing them would expand
scope. The v1.9.6 retro records them as v1.9.7 candidates with
concrete remediation paths:

- **F1-ADV: manifest_version semver tolerance.** `_ver_tuple()`
  returns `(0,0,0)` for unparseable strings. Mitigation today: the
  canonical pipeline (`verify-all.sh`) runs `verify-schema.sh` before
  `verify-lifecycle.sh`, and the schema enum rejects malformed
  values. v1.9.7 candidate: harden `_ver_tuple()` to either accept
  hyphen-suffixes (`1.9.6-rc1`) or fail closed.
- **F2-ADV: queue-item integrity layering.** `verify-lifecycle.sh`
  validates that `re_adjudication_ref` resolves; queue-item
  `blocked_family_ref` integrity is in `verify-re-adjudication.sh`.
  Mitigation today: `verify-all.sh` runs both. v1.9.7 candidate:
  consider either folding `verify-re-adjudication.sh` into
  `verify-lifecycle.sh` or adding a hard cross-script gate.
- **F3-ADV: Gemini transcript SHA semantics.** SHAs are tamper-
  evidence anchored by operator discipline + git history, not
  cryptographic anti-forgery provenance. v1.9.7 candidate: ensure
  the transcripts directory is git-tracked from creation (currently
  it is, post-implementation) and consider signing rerun artifacts.

## Validation after fix

`bash scripts/verify-all.sh` continues to pass. The manifest's
cardinality_assertions block now genuinely reflects the code-level
claim. No other surfaces touched in D.4.
