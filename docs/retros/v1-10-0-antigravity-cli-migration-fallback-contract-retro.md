---
id: v1-10-0-antigravity-cli-migration-fallback-contract-retro
deliverable_id: v1-10-0-antigravity-cli-migration-fallback-contract
phase: E
role: retro
author_family: claude
status: completed
captured_at: 2026-05-25T03:30:00Z
target_release: v1.10.0
---

# v1.10.0 AGY CLI Migration — Fallback Contract Retro (Slice 5)

## 1. Goal

Close Finding F-FALLBACK from PR #46 (Slice 4 readiness audit) and
land the v1.10.0 default flip from Gemini CLI to AGY for ordinary
Google-family dispatch. Do so under a narrow AGY → Gemini intent
fallback contract — no broad cross-provider redesign, no removal of
Gemini CLI, no introduction of `family: agy`, no relaxation of the
existing `intent_model_restrictions` snapshot contract.

## 2. Outcome

`v1-10-0-antigravity-cli-migration-fallback-contract:
provider_limited_fallback_complete; strict P3 not certified;
maintainer release actions deferred`.

F-FALLBACK is closed. The default flip landed. F14 is re-executed
against the post-flip code path under the contract (`slice_5_post_flip_capture_status: re-executed`).
Maintainer release actions are deferred per the handoff policy. Strict-P3
is not certified because a single Claude session has only two distinct
non-author review families (codex and gemini); D.2 / D.3 / D.5 ship as
honest stubs labeled `provider_limited_fallback: true`.

## 3. What went well

- **Pre-vetted remediation choice paid off.** The Slice 4 retro §5
  enumerated three remediation options for F-FALLBACK; the
  orchestrator prompt picked option 1 (new intent field) upfront, so
  the implementation arc was a straight-through build rather than a
  design debate.
- **Helper-based wrapper refactor stayed narrow.** `switch_to_gemini_fallback`
  centralizes the policy check + binary re-resolution + state reset
  + result-field population. Each AGY-failure halt site became a
  one-liner `if ! switch_to_gemini_fallback ...; then <existing halt>;
  fi` — minimal blast radius, easy to audit.
- **Verifier conditional accept preserved bit-stability.** Wrapping
  the exact-check at `scripts/verify-family-dispatch.sh:2091-2092` in
  a conditional that fires only on (intent policy present + result
  fallback applied) means no-policy intents continue through the
  pre-Slice-5 codepath unchanged. F22 + F20 both exercise the
  bit-stable backward-compatibility path.
- **Restriction-laundering guard fell out of the design.** Because
  the `intent_model_restrictions` snapshot is keyed on intent's
  `expected_cli` (the preferred CLI), it remains AGY-keyed even when
  the wrapper falls back to Gemini. The existing snapshot recompute
  catches forged receipts that try to drop or rewrite the snapshot
  under fallback. F25 codifies this without requiring any new code.
- **Fixture runner extension was straightforward.** Adding a Gemini
  stub + `make_intent_with_fallback_policy` + three new cases gave
  end-to-end coverage of F19, F21, and the invalid-policy guard
  without restructuring the existing AGY stub or the runner harness.

## 4. What broke / what I'd do differently next time

### Finding F-BASH32-HEREDOC (Slice 5 implementation discovery)

Bash 3.2 (the macOS system bash) mis-parses backticks inside quoted
heredoc bodies (`<<'PY'`) that live inside command substitution
(`$(...)`). The first cross-check edit included a Python comment
with `` `cli` `` and `wrapper's` in the same heredoc body. Bash
3.2 saw the backtick, looked for a closing backtick, found the
apostrophe later, and reported `unexpected EOF while looking for
matching `''` at a line FAR downstream of the actual heredoc.
Shellcheck did not flag the issue; only `bash -n` caught it.

**Disposition.** Removed the backticks from the comment; documented
in this retro under "what broke." Future bash heredoc edits should
avoid backticks + apostrophes in the SAME body when the heredoc is
inside `$()`. The framework's bash is constrained to 3.2 (macOS
default); upgrading the runtime is out of scope.

### Cardinality assertion regex calibration

The first manifest cardinality assertion for "no active `family:
agy` declarations" matched fixture YAML comments that quoted the
negative ("REJECTED: family: agy"). The regex `^[[:space:]]*family:[[:space:]]*agy` is fine for
strict YAML keys but conflicts with prose. Added a `grep -vE
'REJECTED|negative|forged|MUST NOT|do NOT|cannot|invalid|illegal'`
exclusion to keep the assertion meaningful without false positives.

### Default-flip needed intent-driven semantics

The first default-flip implementation set `gemini_via_agy_substrate=1`
unconditionally on `--family gemini` without `--expected-cli`. This
matched a literal reading of the orchestrator prompt §3 but broke
every existing wrapper-maintenance fixture (and adopter intent) that
declared `intent.expected_cli: gemini` — the stem guard at
`scripts/dispatch-family-review.sh:~1187` rejected because the
resolved binary was `gemini` but the wrapper had derived `agy`.
Refactored to intent-driven: the wrapper now reads
`intent.expected_cli` early (alongside the fallback policy pre-read)
and only sets the substrate when the intent declares `agy`. F18's
intent already declares `expected_cli: agy`, so the runner cases
still pass; existing fixtures with `expected_cli: gemini` continue
to dispatch through Gemini CLI without modification. CHANGELOG,
ROADMAP, README, spec §6, and Template 02 were reconciled to
describe the intent-driven semantics ("the new adopter NORM," not
"a silent change in wrapper behavior for legacy intents").

### Kill-switch fallback needed `cli_binary_override` reset

The first kill-switch handler edit reset `gemini_via_agy_substrate=0`
and set the five fallback fields, but did NOT clear
`cli_binary_override`. Under `--cli-binary $agy_bin --test-mode`
(used by the fixture runner), the downstream binary resolution
still picked the AGY stub, then the stem guard rejected because
`gemini_via_agy_substrate=0` AND stem is 'agy'. Added
`cli_binary_override=""` to the kill-switch handler. F21 runner
case now passes.

## 5. What I would do differently next time

- **Run `bash -n` against the new heredoc on every edit.** The bash
  3.2 syntax error appears at the WRONG line and looks like the
  case statement is broken — the actual cause is upstream. Running
  `bash -n` after every heredoc edit (and grep'ing for `\`` +
  apostrophe pairs in quoted heredoc bodies) catches this
  immediately.
- **Use shellcheck AND `bash -n`.** Shellcheck didn't catch
  F-BASH32-HEREDOC; `bash -n` did. Both are cheap; run both.
- **Document the helper interaction surfaces in the spec.** The
  spec §6 dispatch behavior decision tree lists the contract
  semantics but does not enumerate the wrapper-state mutations
  the helper performs (`gemini_via_agy_substrate=0`,
  `expected_cli="gemini"`, `cli_binary_override=""`, etc.). A
  future maintainer reading the spec without the wrapper code
  open might miss the `cli_binary_override` reset. Slice 5 retro
  §4 captures it; consider adding an "Implementation notes"
  appendix to the spec in a follow-up.

## 6. Deferred items

| Item | Owner | Notes |
|------|-------|-------|
| D.2 codex peer / alignment / adversarial dispatches | maintainer | Honest stubs landed; closure needs multi-CLI dispatch |
| D.3 canonical consolidation | maintainer | Depends on D.2 stubs resolving |
| D.5 gemini verifier dispatch | maintainer | Honest stub landed; verifier scope (Slice 5 invariants) enumerated |
| git commit / tag / push / PR / merge / release | maintainer | Per handoff Release Policy |
| Issue #47 (post-merge reconciliation feature request) | maintainer | Explicit out-of-scope for this slice; remains open |
| AGY 1.1.x auth re-probing (F-AUTH) | maintainer | When AGY 1.1.x ships a real `auth` subcommand |
| Optional: extend unauth-pattern grep for AGY 1.0.x `bubbletea` TTY-error string | maintainer | Smallest change; inherited from Slice 4 retro recommendation |
| Optional: spec §6 "Implementation notes" appendix | future slice | Documents wrapper-state mutations in `switch_to_gemini_fallback` for forward maintenance |
| Optional: Shared AGY-health helper (`scripts/_lib/agy_health.sh`) | future slice | Inherited recommendation from Slice 4 retro; not adopted in Slice 5 because the helper would centralize identical logic between `cli-probe.sh` and `dispatch-family-review.sh`, but only the dispatch wrapper actively classifies reason codes under Slice 5. Re-evaluate in v1.11.0 |

## 7. v1.11.0+ recommendations

- **Generalize the fallback contract carefully.** Slice 5 is bounded
  to AGY → Gemini under `family: gemini`. A future slice that
  introduces a second substrate (e.g., `family: claude` via some
  alternate execution CLI) MUST run its own architecture + spec arc
  rather than widening the v1.10.0 contract by stretching
  `allowed_clis` enum. The orchestrator prompt §"Operating Rules"
  explicitly forbids "broad provider-fallback redesign outside
  AGY/Gemini" — that rule should carry forward.
- **Schema versioning trade-off.** Slice 5 added one declarative
  field (`execution_cli_fallback_supported`) without bumping
  `manifest_version` from `1.10.0` to `1.10.1`. The next additive
  schema change in this workstream may warrant a version bump if
  adopters need to gate on it; defer to that future slice's design
  decision.
- **F-AUTH closure when AGY 1.1.x ships.** Re-derive the `agy auth
  status` heuristic against the new subcommand surface; the wrapper's
  unauth-pattern grep + cli-probe.sh's auth detail block both need
  updating in lockstep.
- **Cross-family fallback policies.** The current implementation
  assumes a single fallback CLI (`gemini`). If a future contract
  needs to enumerate multiple, the policy parser + verifier guard
  should accept a list of pairs (CLI, allowed reason codes) rather
  than a flat `allowed_clis` + flat `allowed_reason_codes` —
  flexibility that intentionally was NOT designed in for v1.10.0.
