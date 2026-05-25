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

`provider_limited_fallback_complete_flip_blocked; strict P3 not
certified; default flip BLOCKED (F-FALLBACK); maintainer release
actions deferred`

**The flip is NOT performed.** The PR #46 review identified Finding
**F-FALLBACK** — the documented `healthy AGY → legacy Gemini CLI`
fallback chain cannot be honestly expressed for a single
`expected_cli: agy` intent under the current exact `intent.expected_cli`
↔ derived `expected_cli` cross-check at
[`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh)
~line 1153. Closing it requires either a new intent field/value or
softened verifier semantics on the agy↔gemini axis — both forbidden
Slice 4 surfaces. Per orchestrator-prompt §8 stop-condition "the
implementation needs `verify-family-dispatch.sh` schema changes", the
right call is to block the flip.

What landed on `main` after the revert:

- The **gating live verdict-shape probe** (P6 in the direct-probes
  ledger) DID succeed (`agy --sandbox --print --print-timeout 60s`
  produced verdict-shaped stdout against local `agy 1.0.2` in ~6
  seconds, exit 0, stdout sha256 `ff0008dc…`). F-FALLBACK is unrelated
  to AGY's runtime behavior; the live probe evidence remains useful
  as the AGY substrate readiness baseline for the follow-up slice
  that closes F-FALLBACK.
- [`scripts/cli-probe.sh`](../../scripts/cli-probe.sh) and
  [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh)
  are functionally identical to Slice 1/2/3 (the auto-resolution
  block was removed; post-flip wording was reverted). Each carries a
  small "Slice 4 status: BLOCKED" marker pointing at the direct-probes
  ledger so future operators don't reinvent the wheel.
- The F14 post-flip capture file was deleted (no post-flip code path
  exists after the revert); the F14 fixture frontmatter records
  `slice_4_post_flip_capture_status: not-applicable-flip-blocked`
  with rationale. Slice 1 top-level provenance preserved verbatim —
  AGY fixture-provenance loop still passes for F14.
- Template 02, tokens.md, ROADMAP, CHANGELOG, README are all
  reframed to "readiness audit + flip BLOCKED" framing.
- Forbidden surfaces empty diff:
  `scripts/verify-family-dispatch.sh`, `scripts/generate-overlays.sh`,
  `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`,
  manifest schema, example manifests, `scripts/verify-all.sh`,
  `framework.md`, `docs/v1.10.0-antigravity-cli-migration-proposal.md`.

Strict-P3 is NOT certified — D.2 / D.3 / D.5 ship as honest blocked
stubs labeled `provider_limited_fallback: true`. Maintainer multi-CLI
dispatch closes the strict-P3 chain. A separate follow-up slice owns
the F-FALLBACK redesign + actual flip + post-flip F14 re-execution.

## 3. What went well

- **The user's gating contract caught the right kind of failure but
  not the right specific failure.** The contract said "block the flip
  if the live verdict-shape probe fails." The probe passed, but the
  reviewer surfaced a different blocker (F-FALLBACK) downstream — a
  schema-shape problem that doesn't show up in runtime probes. Good
  reviewer process compensated for the gap in the gating contract.
- **The forbidden-surface discipline held.** When the F-FALLBACK fix
  options pointed at `scripts/verify-family-dispatch.sh` and the
  manifest schema (both forbidden), the slice took the
  orchestrator-prompt §8 stop-condition path instead of trying to
  smuggle the fix under another framing.
- **The revert was clean.** The auto-resolution block was a single
  self-contained 60-line region in
  [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh);
  the cli-probe.sh wording changes were three local edits; the
  tokens.md and template 02 edits were small. No leftover residue in
  the resolution code path on `main` after the revert (other than
  the BLOCKED marker comments pointing at the direct-probes ledger).
- **Slice 1's `<CLI_AGY?>` / `<CLI_AGY_DISABLE?>` / `<CLI_AGY_TIMEOUT?>`
  tokens were complete.** Slice 4 didn't need to add net-new tokens
  even when attempting the flip. The eventual follow-up slice that
  closes F-FALLBACK can reuse them.
- **The Slice 1 F14 design accommodated the BLOCKED outcome
  gracefully.** Slice 1's top-level provenance fields stayed intact
  through both the initial Slice 4 augmentation AND the revert. The
  AGY fixture-provenance loop in `scripts/verify-all.sh` still
  passes for F14 without any loop edits.

## 4. What didn't go as planned

- **Finding F-FALLBACK — the documented chain is not implementable
  in current schema (MERGE BLOCKER).** This is the headline finding.
  The `healthy AGY → legacy Gemini CLI` chain in architecture §4 /
  readiness-spec §7 cannot be honestly expressed for a single
  `expected_cli: agy` intent under the exact intent/result
  cross-check. Both directions of the chain break at the intent
  boundary: an `agy` intent with broken AGY would get downgraded to
  derived `gemini` and fail the cross-check; a stale `gemini` intent
  on a healthy-AGY host would get auto-promoted to `agy` and fail the
  cross-check. The auto-resolution block I shipped initially "worked"
  for operators who wrote `expected_cli: agy` AND had AGY healthy
  AND didn't want fallback, which is a strict subset of the
  documented contract. The PR #46 reviewer's reproduction
  (no `agy` on PATH, healthy gemini stub, `intent.expected_cli=agy`,
  exit 1 with `dispatch-family-review: intent cross-check failed`)
  is the canonical case. Recorded in the direct-probes ledger as
  F-FALLBACK; resolution-code reverted; slice ships as a readiness
  audit + structural blocker recording.
- **Finding F-AUTH discovered during direct probes.** AGY 1.0.x ships
  no `auth` subcommand; the wrapper's `agy auth status` heuristic
  always reports `OBSERVABLE`. Inherited from Slice 2; surfaced
  during Slice 4 direct probes. Recorded for maintainer follow-up.
- **`agy --print` echoes `--print-timeout` as a trailing stdout line
  (Finding F-TRAILING).** Curious but doesn't affect verdict-shape
  validity. Noted for maintainer awareness.

## 5. What I'd do differently next time

- **Run the reviewer's reproduction BEFORE shipping.** The F-FALLBACK
  reproduction — `agy` not on PATH + healthy gemini stub +
  `intent.expected_cli=agy` — is a 30-second test that exercises the
  exact intent/result cross-check against the auto-resolution path.
  I should have written it as a smoke check in the Slice 4 manifest
  before authoring the auto-resolution block. The reviewer ran
  effectively the same test and surfaced the gap immediately.
- **Treat "the documented chain is implementable under the current
  verifier contract" as an explicit readiness gate**, alongside the
  AGY runtime probes. The Slice 4 readiness spec lists fixture
  passes, direct probes, and kill-switch evidence; it doesn't ask
  "can the wrapper actually implement the chain without crossing a
  forbidden surface?" That gap let the slice initially ship a
  Schema-incompatible implementation.
- **For the F-FALLBACK follow-up slice**, pick the design upfront.
  The three options are:
  1. A new intent value/field (e.g.
     `expected_cli: agy-with-gemini-fallback` enum value, or
     `accept_legacy_fallback: true` boolean). Schema-additive; new
     verifier branch. Probably the cleanest.
  2. Softened verifier semantics on the agy↔gemini axis (allow
     `intent.expected_cli=agy` to match a result-recorded honest
     downgrade to `gemini`). Subtler; risks weakening the
     intent/result contract.
  3. Operator-side dual-intent + M5-style fallback chains. Workflow
     change for adopters; no schema change. Predictable; least new
     code; doesn't deliver "default flip" framing the architecture
     prescribes.
  Pre-decide before opening the next slice's architecture pass.
- **Probe the auth subcommand existence FIRST (F-AUTH).** Same
  recommendation as before — a 30-second `agy --help | grep` would
  have caught it during Slice 2's authoring.
- **Consider a single shared AGY-health helper.** Today both
  `scripts/cli-probe.sh` and `scripts/dispatch-family-review.sh`
  inline the same health-predicate set. A
  `scripts/_lib/agy_health.sh` would centralize this and make the
  F-AUTH fix a one-place edit. Not in Slice 4 scope; flagged for the
  follow-up slice.

## 6. Deferred items / open follow-ups

| Item | Owner | Reason / context |
|------|-------|-----------------|
| **F-FALLBACK redesign (REQUIRED before flip)** | maintainer | new architecture/spec/implementation lifecycle owns the intent-shape redesign, the verifier-semantics change (if any), and then the actual flip + post-flip F14 re-execution. Three design options enumerated in §5 |
| D.2 codex peer / alignment / adversarial dispatch | maintainer | single Claude session — strict-P3 unachievable in-session |
| D.3 canonical consolidation | maintainer | depends on D.2 outputs |
| D.5 gemini cross-family verifier | maintainer | strict-P3 closure (no Slice 4 dogfood is available since the flip didn't land) |
| AGY 1.0.x credential observability (Finding F-AUTH) | maintainer | extend unauth-pattern grep OR re-probe against AGY 1.1.x OR downgrade schema-spec §5 contract |
| Live timeout / 429 AGY captures | maintainer (controlled environment) | upgrade F5 / F10 from fixture_backed to live where ethically reproducible |
| Shared AGY-health helper (`scripts/_lib/agy_health.sh`) | F-FALLBACK follow-up slice | centralize health predicates currently inlined in cli-probe.sh + dispatch-family-review.sh; useful when the follow-up adds the real auto-resolution |
| Wrapper-side intent-cross-check hint for the agy↔gemini failure axis | F-FALLBACK follow-up slice | guided failure message when stale intents trip the (future) auto-resolution path |
| Issue #26 (review-family chain-depth reporting) | maintainer | NOT in the v1.10.0 cap amendment; separate workstream |
| Issue #27 (live-doc stale-phrase sweep) | maintainer | NOT in the v1.10.0 cap amendment; separate workstream |

## 7. Concrete v1.10.1 / v1.11.0 recommendations

- **v1.11.0 candidate — F-FALLBACK redesign + default flip.** This is
  the load-bearing follow-up. Open a new slice (likely under a fresh
  cap-amendment if it requires manifest schema changes, or under the
  existing v1.10.0 cap if option 3 from §5 is chosen) with its own
  architecture pass, spec, implementation, and lifecycle. The
  follow-up owns the actual flip + post-flip F14 re-execution +
  post-flip kill-switch attestation. The Slice 4 direct-probes ledger
  + manifest + tracker + D.6 / retro are useful priors for the
  follow-up; they do NOT pre-authorize the design choice.
- **v1.10.1 candidate — Slice 4 auth-observability hardening (if
  AGY 1.0.x stays in support).** Choose one of the three F-AUTH
  remediations. Smallest change: extend the unauth-pattern grep.
  Independent of F-FALLBACK; could land before or with the
  follow-up.
- **v1.11.0 candidate — AGY 1.1.x reprobe.** When AGY 1.1.x ships,
  re-derive the auth subcommand probe, re-derive the model
  observability probe, and re-verify the minimum-version regex still
  matches.
- **v1.10.1 candidate — restamp parent workstream tracker.** Once
  this slice's PR merges, update
  [docs/trackers/v1-10-0-antigravity-cli-migration.md](../trackers/v1-10-0-antigravity-cli-migration.md)
  with the Slice 4 merge SHA + an honest "Slice 4 default flip
  BLOCKED; F-FALLBACK redesign required" note. Restamp is
  mechanical-only per `framework.md:1117-1120`.
- **v1.11.0 candidate — strict-P3 closure for the whole AGY
  workstream.** Maintainer runs the deferred D.2 / D.3 / D.5
  dispatches for Slices 1–4 under a multi-CLI environment.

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
