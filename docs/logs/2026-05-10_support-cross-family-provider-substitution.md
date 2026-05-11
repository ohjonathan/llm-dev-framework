---
id: log_20260510_support-cross-family-provider-substitution
type: log
status: active
event_type: fix
source: codex
branch: codex/bootstrap-development
created: 2026-05-10
concepts:
  - dispatch-provenance
  - cross-family-substitution
  - provider-failure-evidence
---

# support cross-family provider substitution

## Summary

Goal: address GitHub issue #1 by making provider-unavailability plus
authorized cross-family substitution mechanically representable without
weakening strict dispatch provenance.

## Root Cause

`verify-family-dispatch.sh --require-complete` only understood
same-family advisory supersession. A real failed Gemini wrapper attempt
could be preserved and superseded by a completed Claude substitute
operationally, but the verifier required the superseding dispatch to
match family/provider/CLI/model fields and therefore kept the honest
cross-family path as a permanent caveat.

## Fix Applied

Added `supersession_mode: cross_family_substitution` handling for
advisory failed dispatches. The verifier now requires explicit
`provider_failure_class` with class-specific evidence,
`substitution_authority` that resolves to a repo decision/log path or
recorded decision id, `substitution_reason` scoped to the failed
dispatch or dated incident, single-dispatch scope, preserved failed
prompt/raw evidence, a completed wrapper-dispatched substitute, same
role, an evidence cap no higher than the failed attempt's cap, different
family/provider, `expected_model: auto`, a matching substitute back-link,
and distinct prompt/raw/artifact paths.

Kept same-family advisory supersession unchanged. Updated framework,
playbook, README, and Templates 02/06/07/08/15 to describe the
halt/authority/substitute path and to prohibit blanket provider
waivers. Also made bundle-root detection robust for both extracted
bundle checkouts and `frameworks/llm-dev-v1` embedded checkouts.

After Claude review-board reports for PR #2, tightened the evidence
layer further: same-family advisory entries now reject cross-family-only
fields, cross-family authority/reason text rejects control characters,
the substitute back-link is mandatory, `provider_cli_error` requires a
strict integer nonzero exit code, `provider_unavailable`,
`non_verdict_stdout`, and `operator_aborted_after_provider_failure` each
have class-specific evidence checks, and adversarial cross-family
substitutions fail closed without `authoring_session_family`.

## Testing

- `python3 examples/gemini-wrapper-maintenance-fixture.py`
- `python3 examples/provider-limited-exception-fixture.py`
- `bash scripts/verify-family-dispatch.sh`
- `bash scripts/verify-tokens.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`

## Key Decisions

- Model cross-family substitution as a stricter advisory supersession
  mode rather than loosening same-family supersession.
- Require explicit operator/decision authority and a structured
  provider failure class before a failed provider attempt can become
  non-gating.
- Count only the completed substitute verdict; keep the failed provider
  entry visible in verifier output.
- Prefer positive scope proof (`substitution_scope: single_dispatch`
  plus reason naming the failed dispatch/date) over a deny-list-only
  blanket-waiver check.

## Alternatives Considered

- Treat provider failure as `provider-limited-review-exception`; rejected
  because a completed substitute bundle can preserve strict provenance.
- Allow cross-family `fallback_models[]`; rejected because fallback
  model literals are same-family only under P14.
- Permit same-provider substitutes; rejected because the path is meant
  to preserve provider-diverse review, not rename model variants.

## Impacts

Strict verification can now pass a bundle containing failed Gemini
provider evidence plus an authorized Claude substitute while still
failing missing authority, missing failed evidence, incomplete
substitutes, path reuse, non-wrapper substitutes, literal substitute
models, unresolved authority, missing substitute back-links, weak
provider-failure evidence, and blanket waiver claims.
