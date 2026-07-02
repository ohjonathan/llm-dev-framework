---
id: log_20260701_eng-health-now-fixtures
type: log
status: active
event_type: implementation
source: claude
branch: eng-health/now-fixtures
created: 2026-07-01
---

# Engineering-health NOW fixtures (EH-1/2/5/6/7) + EH-9 spike

## Goal

Author the safe-now fixture pins of the engineering-health register — the
certification-critical coverage gaps (EH-1 route_trust positive derivation,
EH-2 route_attestation direct pins) plus EH-5 strip_comments pins, the EH-6
cross-file enum drift-pin, and the EH-7 shared helpers with their fixture —
and register all five in verify-all.sh. Run the EH-9 feasibility spike.

## Key Decisions

- **Pins codify current behavior read from source.** Every fixture passed
  green against the unmodified modules on first full run after authoring
  (EH-1 38/38, EH-2 32/32 incl. a fully-valid positive attestation record
  against the real GLM profile in a temp adopter root, EH-5 30/30,
  EH-6 4/4, EH-7 21/21).
- **EH-6 target corrected:** the claimed intra-file duplication of
  `ALLOWED_FALLBACK_REASON_CODES` was false (one definition, two
  references). The REAL drift pair is cross-file: the wrapper's
  `allowed_codes_enum` heredoc (`dispatch-family-review.sh` ~line 625) vs
  the verifier's frozenset (`verify-family-dispatch.sh` line 323). The
  fixture extracts both literal sets at test time and fails on divergence,
  and cross-checks every member against the canonical v1.10.0 fallback
  contract spec §3.
- **EH-9 spike verdict: ZERO-EDIT-FEASIBLE and mostly moot** — the wrapper
  has a designed `--cli-binary`+`--test-mode` path and the receipt-append
  producer path is already exercised end-to-end by
  `model-routing-strict-p3-attestation-fixture.py` and
  `f36-wrapper-integration-fixture.py`. EH-9 scoped down to one small
  plain-first-party round-trip fixture (fixture-review tier). Recorded in
  the tracker as the audit's third corrected overclaim.
- **common.sh is sourced-only** (no shebang; `# shellcheck shell=bash`),
  passes `shellcheck --severity=warning`; `here`/`bundle` are caller-facing
  by design (SC2034 suppressed inline).

## Alternatives Considered

- Registering the fixtures via a new `verify-unit-tests.sh` wrapper:
  rejected — direct verify-all.sh registration is the established pattern;
  the table-driven ergonomic improvement is EH-12 (wave boundary 2→3).
- Pinning strip_comments' unterminated-`/*` line-local behavior: skipped —
  the observable contract at module level is the in_block region handling,
  which is pinned; the line-local ambiguity path is wrapper-tested.
