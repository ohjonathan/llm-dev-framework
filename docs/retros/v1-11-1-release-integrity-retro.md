# Retro — v1-11-1-release-integrity (Phase E)

- **Deliverable:** `manifest/v1.11.1-release-integrity.yaml`
- **Author family:** claude (Fable 5 orchestrating session)
- **Outcome:** shipped on `feat/v1-11-1-release-integrity` (stacked on
  R1); D.6 `framework_lifecycle_complete; strict P3 not certified;
  merge_authority: recommendation_only`. Eleven adversarial rounds to
  convergence.

## What shipped

verify-live-docs rebuilt (CHANGELOG-derived current version, README in
roots and wired into verify-all, a banner guard that survived 11
adversarial rounds), CHANGELOG↔tag parity with a frozen grandfather
list naming nine never-tagged pre-discipline releases, temp-file
hygiene, config_get hardening. 37 fixture assertions across two new
fixtures.

## The headline lesson: regex guards over rich syntax don't converge — contracts do

The banner check went through three regimes:

1. **Rounds 1–5: per-vector patching.** Every fix to the
   substring/strip regexes produced a fresh evasion next round
   (HTML comments, prerelease suffixes, dotted tokens, link titles,
   quoted attributes, escapes). Each fix was correct; the approach
   was structurally losing — CommonMark's syntax inventory is bigger
   than any reviewer round count.
2. **Round 6: structural inversion.** The conflicting-version-token
   rule made the STALE token itself fail the check — the attacker's
   own visible drift defeats them regardless of what hidden syntax
   smuggles. Rounds 7–8 confirmed the class could not reopen.
3. **Rounds 9–10: same lesson for SELECTION.** A hidden line (script
   block) shielded the real title — fixed by making line selection use
   rendered-text semantics, then round 10 caught that the restructure
   broke the raw-line token invariant. Final contract, anchored to one
   line number: selection = first line with rendered text; matcher =
   visible text; token rule = raw text.

The general principle for this framework's verifiers: **when a guard's
contract references rendered/semantic content, either invert the check
so the adversarial case fails on its own evidence, or write a real
parser — never accumulate regex patches.** This is the design brief
for the v1.12.0 shared visible-text module.

## What worked

1. **The queue ruling converged an unbounded loop.** Rounds 7–8 each
   produced one more scope-capped versionless vector. Recording an
   explicit orchestrator ruling (further same-class vectors →
   queued-hardening, verdict turns on closures + new classes) let the
   lens keep probing honestly while making the loop terminate by
   construction — r9 honored it precisely, escalating only the
   genuinely out-of-class selection bug. This pattern (explicit
   severity-capped queue ruling recorded in the fix summary) is worth
   codifying in the playbook's review-round discipline.
2. **The lens caught the orchestrator's own regression** (ADV-R10-1:
   my restructure silently violated the raw-line invariant I had
   recorded three rounds earlier). Cross-family review of fix rounds —
   not just original implementations — earns its dispatch cost.
3. **Fix-the-checker-first evidence chain** (run the fixed checker,
   capture it catching the real defect, then fix the defect) made the
   B1 work self-proving.
4. **Intent-declared substrate override.** Declaring
   `expected_cli: gemini` + `legacy_execution_cli_override_reason` in
   the intent (vs the R1 command-line override) recorded the AGY/F35
   incident at the evidence layer where it belongs.

## What hurt / queued

1. **Eleven rounds is expensive** (~2.5h wall-clock of codex
   dispatches). The structural inversion should have come at round 3,
   not round 6 — the trigger to recognize: two consecutive rounds
   finding the same CLASS of evasion means stop patching and change
   the contract. → Candidate playbook guidance for R3/docs-truth.
2. **Queued to v1.12.0:** versionless footnote-label smuggling (r11);
   the whole visible-text approximation should become a shared,
   unit-tested `_lib` module replacing ~150 lines of embedded python
   in the wrapper.
3. **Tag debt:** v1.10.3 push pending (user action); nine
   grandfathered pre-discipline releases named in
   verify-version-bump.sh.

## Deferred / out of scope

- README restructure + docs truth → `v1-11-1-docs-truth` (R3),
  including the dispatch-recipe receipt-flag documentation gap from
  the R1 retro and the round-count guidance above.
- CHANGELOG v1.11.1 entry → release assembly.
