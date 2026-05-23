---
id: log_20260522_generalize-model-restriction-coverage
type: log
status: active
event_type: fix
source: codex
branch: codex/general-model-family-restrictions
created: 2026-05-22
---

# Generalize model restriction coverage

## Summary

Generalized the v1.9.2 model restriction release surface from a
Gemini-first description to an all-family contract. The enforcement
code already applied across families; this follow-up aligns the spec,
release notes, example manifest, and fixture coverage with that
contract.

## Root Cause

The original PR was motivated by denying `gemini-2.5-flash`, so the
spec/log/roadmap language and regression coverage stayed Gemini-centric
even though `dispatch-family-review.sh` and `verify-family-dispatch.sh`
implemented family-generic policy merging.

## Fix Applied

- Renamed the v1.9.2 spec and release log to model-family restrictions.
- Updated CHANGELOG, ROADMAP, and the example manifest to describe
  all-family restriction policy.
- Added Claude wrapper and verifier fixture coverage so a non-Gemini
  denied model fails before provider invocation and during provenance
  verification.
- Kept the existing Gemini examples as the motivating case while making
  clear they are examples of a broader family policy.

## Testing

- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m py_compile examples/gemini-wrapper-maintenance-fixture.py`
- `PYTHONDONTWRITEBYTECODE=1 python3 -B examples/gemini-wrapper-maintenance-fixture.py`
- `bash scripts/verify-schema.sh`
- `bash scripts/check-handoff.sh --manifest manifest/example-manifest.yaml`
- `bash scripts/check-handoff.sh --manifest manifest/example-user-facing-manifest.yaml`
- `bash scripts/verify-version-bump.sh`
- `bash scripts/verify-p3.sh`
- `bash scripts/verify-all.sh`
- `git diff --check`
- `ontos map` regenerated the context map and reported only existing
  pre-PR document diagnostics.

## Goal

Make model restrictions visibly and mechanically apply to all supported
dispatch families, not just Gemini.

## Key Decisions

- Added non-Gemini fixture coverage with Claude because Claude exposes
  stable literal aliases (`sonnet`, `opus`, `haiku`) that exercise the
  same policy path cleanly.
- Kept the manifest example's Gemini deny-list as a concrete motivating
  example, and added a Claude Sonnet allow-list row to demonstrate
  family-generic policy declaration.

## Alternatives Considered

- Renaming the fixture file was deferred because the file also owns a
  large set of Gemini wrapper invariants; adding non-Gemini cases keeps
  the proof focused without disruptive file moves.
- Adding a new schema version was rejected because the behavior already
  exists in v1.9.2; this branch corrects scope/evidence rather than
  adding a new schema surface.

## Impacts

- Operators can treat `model_restrictions` as a family-wide contract
  for Gemini, Claude, Codex, and GPT dispatches.
- Reviewers now have direct fixture evidence that the policy is not
  Gemini-only.
