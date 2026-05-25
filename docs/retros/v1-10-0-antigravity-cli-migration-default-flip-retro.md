---
id: v1-10-0-antigravity-cli-migration-default-flip-retro
deliverable_id: v1-10-0-antigravity-cli-migration-default-flip
type: log
phase: E
role: retro
author_family: claude
status: completed
mode_label: framework lifecycle
target_release: v1.10.0
captured_at: 2026-05-25T00:30:00Z
---

# Phase E Retrospective — v1-10-0-antigravity-cli-migration-default-flip (Slice 4)

## 1. Goal

Flip the Google-family default execution CLI from Gemini CLI to AGY
(Antigravity) for healthy hosts as the fourth and final slice of the
`v1-10-0-antigravity-cli-migration` workstream. Preserve every hard
invariant: Gemini CLI remains the legacy fallback (not removed);
provider/family cardinality unchanged (AGY + Gemini CLI = one
google/gemini slot); no `family: agy`; no silent intent/result
mismatch; runtime overlay / plugin install / skill activation / hook
output remain non-evidence.

The flip lands under the user-authorized **guarded** model: only
proceed if a live AGY verdict-shape probe succeeds against local
`agy 1.0.2`; otherwise record a blocker and do not edit the resolution
code.

## 2. Outcome

`provider_limited_fallback_complete; strict P3 not certified;
maintainer release actions deferred`

The flip is **AUTHORIZED and IMPLEMENTED**:

- The gating live verdict-shape probe (P6 in the direct-probes ledger)
  succeeded: `agy --sandbox --print --print-timeout 60s` produced
  verdict-shaped stdout against local `agy 1.0.2` (exit 0, ~6 seconds,
  stdout sha256 `ff0008dc…`).
- [`scripts/cli-probe.sh`](../../scripts/cli-probe.sh) post-flip
  wording lands cleanly; live invocation renders the new
  "AGY is preferred for Google-family dispatch when healthy" reading
  and the kill-switch SET branch still forces Gemini CLI.
- [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh)
  gains a new Slice 4 auto-resolution block that promotes
  `--family gemini` (no explicit `--expected-cli`) to AGY when the
  kill switch is off and AGY is healthy at probe time. Auto-resolution
  does NOT weaken intent/result verification — the existing intent
  cross-check still enforces honesty.
- F14 re-executed live against the post-flip code path; capture sha256
  `346efb486b5e01f47093b86ae94ba5ef728556f5355d2f93ebb491a1c293090e`
  recorded under
  [`slice_4_post_flip_capture:`](../../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)
  while preserving Slice 1 provenance verbatim.
- Forbidden surfaces empty diff:
  `scripts/verify-family-dispatch.sh`, `scripts/generate-overlays.sh`,
  `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`,
  manifest schema, example manifests, `scripts/verify-all.sh`.

Strict-P3 is NOT certified — D.2 / D.3 / D.5 ship as honest blocked
stubs labeled `provider_limited_fallback: true`. Maintainer multi-CLI
dispatch closes the strict-P3 chain.

## 3. What went well

- **The user's gating contract was the right discipline.** Running
  the live verdict-shape probe BEFORE touching the resolution code
  meant the decision to flip was evidence-led rather than
  schedule-led. The probe could have failed and the slice would have
  cleanly rolled to a "block + record" outcome.
- **The wrapper's intent cross-check did the heavy lifting.** Adding
  auto-resolution to the dispatch wrapper was a ~20-line edit because
  the existing intent cross-check (lines 1076–1109) already enforces
  the intent/result honesty invariant. The Slice 4 change just adds
  one path into that contract.
- **Slice 1's `<CLI_AGY?>` / `<CLI_AGY_DISABLE?>` / `<CLI_AGY_TIMEOUT?>`
  tokens were complete.** Slice 4 didn't need to add net-new tokens;
  the existing trio carried the post-flip surface verbatim. The
  tokens.md edits were two narrow wording updates.
- **The F14 fixture's structural design (Slice 1) accommodated the
  Slice 4 live capture cleanly.** Preserving Slice 1 provenance
  verbatim at the top level + adding a nested
  `slice_4_post_flip_capture:` mapping kept the
  `scripts/verify-all.sh` AGY fixture-provenance loop happy (which is
  forbidden to edit) while honestly recording the post-flip evidence.
- **The Slice 3 D.6 / retro shapes transferred directly.** The
  provider-limited fallback artifact pattern is now well-established
  across four slices; the structural authoring was fast.

## 4. What didn't go as planned

- **Finding F-AUTH discovered during direct probes.** The wrapper's
  `agy auth status` heuristic is structurally degenerate on AGY 1.0.2
  because AGY 1.0.x ships no `auth` subcommand. The "auth status" string
  gets parsed as a positional prompt, drops into AGY's interactive
  fallback, fails to open `/dev/tty`, prints `CLI error: bubbletea: …`,
  and exits 0. The wrapper's regex doesn't catch this so the auth
  preflight always reports `OBSERVABLE`. This was inherited from
  Slice 2's preflight design and is not specific to Slice 4, but Slice
  4 surfaced it during direct probing. The flip still proceeded because
  the live verdict-shape probe is the authoritative liveness signal.
- **`agy --print` echoes `--print-timeout` as a trailing stdout line
  (Finding F-TRAILING).** Curious but doesn't affect verdict-shape
  validity. Noted for maintainer awareness.

## 5. What I'd do differently next time

- **Probe the auth subcommand existence FIRST.** A 30-second
  `agy --help | grep -c '^\s*auth'` check would have caught F-AUTH
  during Slice 2's authoring rather than during Slice 4's direct
  probes. Recommend the maintainer either:
  1. extend the wrapper's unauth-pattern grep to also catch the
     `bubbletea` / `CLI error` / `device not configured` TTY-error
     strings so the structural failure is honestly classified, OR
  2. downgrade the schema-spec §5 contract to "best-effort, may be
     `unknown`" for AGY 1.0.x.
- **Document the auto-resolution INTENT-AUTHORING IMPLICATION more
  visibly.** Post-flip orchestrators must write `expected_cli: agy`
  for ordinary Gemini-family dispatches; stale intents declaring
  `expected_cli: gemini` against healthy-AGY hosts will fail the
  intent cross-check honestly. This is the right honest behavior, but
  the failure message could be more guided. Template 02's Slice 4
  subsection covers this in prose; consider adding a wrapper-side
  one-line hint when the cross-check fails specifically on the
  agy↔gemini axis.
- **Consider a single shared AGY-health helper.** Today both
  `scripts/cli-probe.sh` and `scripts/dispatch-family-review.sh`
  inline the same health-predicate set (binary, --print, --print-timeout,
  auth status). A `scripts/_lib/agy_health.sh` would centralize this
  and make the eventual F-AUTH fix a one-place edit. Not in Slice 4
  scope; flagged for maintainer.

## 6. Deferred items / open follow-ups

| Item | Owner | Reason / context |
|------|-------|-----------------|
| D.2 codex peer / alignment / adversarial dispatch | maintainer | single Claude session — strict-P3 unachievable in-session |
| D.3 canonical consolidation | maintainer | depends on D.2 outputs |
| D.5 gemini cross-family verifier | maintainer | strict-P3 closure; optionally dogfood the Slice 4 default flip by omitting `--expected-cli` |
| AGY 1.0.x credential observability (Finding F-AUTH) | maintainer | extend unauth-pattern grep OR re-probe against AGY 1.1.x OR downgrade schema-spec §5 contract |
| Live timeout / 429 AGY captures | maintainer (controlled environment) | upgrade F5 / F10 from fixture_backed to live where ethically reproducible |
| Shared AGY-health helper (`scripts/_lib/agy_health.sh`) | maintainer | centralize health predicates currently inlined in cli-probe.sh + dispatch-family-review.sh |
| Wrapper-side intent-cross-check hint for the agy↔gemini failure axis | maintainer | guided failure message when stale intents trip the auto-resolution path |
| Issue #26 (review-family chain-depth reporting) | maintainer | NOT in the v1.10.0 cap amendment; separate workstream |
| Issue #27 (live-doc stale-phrase sweep) | maintainer | NOT in the v1.10.0 cap amendment; separate workstream |

## 7. Concrete v1.10.1 / v1.11.0 recommendations

- **v1.10.1 candidate — Slice 4 auth-observability hardening (if
  AGY 1.0.x stays in support).** Choose one of the three F-AUTH
  remediations above. Smallest change: extend the unauth-pattern grep.
- **v1.11.0 candidate — AGY 1.1.x reprobe.** When AGY 1.1.x ships,
  re-derive the auth subcommand probe, re-derive the model
  observability probe, and re-verify the minimum-version regex still
  matches. May warrant an AGY-specific minor release of its own.
- **v1.10.1 candidate — restamp parent workstream tracker.** Once
  this slice's PR merges, update
  [docs/trackers/v1-10-0-antigravity-cli-migration.md](../trackers/v1-10-0-antigravity-cli-migration.md)
  with the Slice 4 merge SHA. Restamp is mechanical-only per
  `framework.md:1117-1120`.
- **v1.11.0 candidate — strict-P3 closure for the whole AGY
  workstream.** Maintainer runs the deferred D.2 / D.3 / D.5
  dispatches for Slices 1–4 under a multi-CLI environment and
  upgrades the four D.6 gates from `provider_limited_fallback_complete`
  to `strict_p3_review_complete`.

## Minimum AGY version policy (carried from direct-probes ledger)

| Field | Value |
|-------|-------|
| Observed `agy --version` | `1.0.2` |
| Expected version regex branch | `^[0-9]+[.][0-9]+[.][0-9]+` |
| Minimum probed / supported | `1.0.2` |
| Known unsafe behavior | AGY 1.0.x emits timeout-shaped stdout while exiting 0 (F5 hard-fail load-bearing) |
| Known structural limitation | `agy auth status` not a real subcommand on AGY 1.0.x (Finding F-AUTH) |
| Older versions | Unprobed; unsupported until a maintainer probes them |
| Newer versions | Will pass the regex automatically; re-probe F-AUTH and F-MODEL on AGY 1.1.x |
