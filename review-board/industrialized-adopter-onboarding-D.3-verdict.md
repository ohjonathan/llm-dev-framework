---
id: industrialized-adopter-onboarding-D.3-verdict
deliverable_id: industrialized-adopter-onboarding
phase: D.3
round: r1
role: meta-consolidator
family: codex
families_consulted: [gemini, claude-sonnet, codex]
verdicts_consulted:
  - review-board/industrialized-adopter-onboarding-D.2-gemini-peer.md
  - review-board/industrialized-adopter-onboarding-D.2-claude-sonnet-alignment.md
  - review-board/industrialized-adopter-onboarding-D.2-codex-adversarial.md
preserved_blocker_ids: [CODE-1, CODE-2]
evidence_labels_used: [static-inspection]
consolidation_mode: provider_limited_fallback
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. All three D.2 family verdicts and this canonical verdict were authored inside the claude-opus orchestrator session as fallback artifacts under the user's explicit fallback policy. No external CLI dispatch occurred; strict-P3 three-distinct-non-author-family floor and v1.2+ adversarial-family-provider invariant are NOT certified for this round."
status: completed
---

# Canonical Verdict — industrialized-adopter-onboarding / D.3 / r1 (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT CANONICAL P3 EVIDENCE.** All three
> D.2 family verdicts and this consolidation were authored inside the
> claude-opus orchestrator session under the user's explicit fallback
> policy. No external CLI dispatch occurred. The retrospective declares
> a `provider-limited-review-exception` (warning-only). This artifact
> preserves the framework's consolidation shape so D.4/D.5/D.6 chain
> on its structure without claiming strict-P3 certification.

## Context header

- Phase: D.3 (meta-consolidation of D.2).
- Round: r1.
- Date: 2026-05-11.
- Implementation under review: current working tree of `industrialized-adopter-onboarding` v1.5.0 surface.
- B.3 canonical predecessor: [review-board/industrialized-adopter-onboarding-B.3-verdict.md](review-board/industrialized-adopter-onboarding-B.3-verdict.md) (Approve at spec).
- Reviewer panel (fallback):

| Family | Posture | Lens | Provider |
|--------|---------|------|----------|
| gemini | non-author (fallback) | Peer | google |
| claude-sonnet | non-author (fallback) | Alignment | claude |
| codex | non-author (fallback) | Adversarial | openai |

- User-facing flag: false.
- Overall status: **Needs Fixes (route to D.4).**

## Family verdict table

| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| gemini | Peer | Needs Fixes | 2 (CODE-1, CODE-2) |
| claude-sonnet | Alignment | Approve (defers to Peer) | 0 |
| codex | Adversarial | Needs Fixes (corroborates) | 2 (CODE-1, CODE-2) |

## Pre-consolidation checks

- **Input inventory.** All three D.2 family artifacts present, all with `provider_limited_fallback: true`, distinct lenses, verdicts.
- **Dispatch verification.** SKIPPED — fallback per session policy; recorded in retro `p3_exception`.
- **Quarantine check.** None of the D.2 artifacts are quarantined.
- **Product lens.** N/A — not user-facing.
- **Evidence cap.** All D.2 artifacts at `static-inspection`. Direct-run evidence will be supplied by the D.5 verifier trio after D.4 closes the blockers.
- **Watch-item re-attestation.** All three D.2 artifacts re-attest CLEAN; gate `G-cardinality-2` separately verifies the spec phrasing.

## Preserved blockers (merge-blocking)

### CODE-1

- **Description.** Installer ref-resolution must fall back to the remote default branch when the configured repo has no semver tags. Without the fallback, the v1.5.0 pre-release one-prompt install path printed in [README.md](README.md) is broken — the README tells agents to install from the live framework remote, but the live remote has no `v1.5.0` tag yet.
- **Authority violated.** Spec [docs/specs/industrialized-adopter-onboarding-spec.md:104-108](docs/specs/industrialized-adopter-onboarding-spec.md) (§4.1 step 1); risk row R-4 [docs/specs/industrialized-adopter-onboarding-spec.md:282-291](docs/specs/industrialized-adopter-onboarding-spec.md); manifest `watch_item` (line 280).
- **Location.** [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) `resolve_latest_remote_tag`.
- **Raised by.** D.2 Peer (gemini, fallback); corroborated by D.2 Adversarial (codex, fallback). Originally flagged at B.1 Adversarial as ADV-1.
- **Suggested action.** Implement the fallback in `resolve_latest_remote_tag` using `git ls-remote --symref ... HEAD` plus `main`/`master` secondary fallbacks. Add fixture assertion exercising the no-semver-tags remote.

### CODE-2

- **Description.** Installer must support `--from <dir>` where the source directory lacks `.git`. Spec §4.1 step 5 prescribes a plain-copy fallback via `tar | tar`. The fixture's primary install mode (sandbox bundle copied without `.git`) literally requires it; without the fallback the fixture cannot exercise the canonical install path against a sandbox.
- **Authority violated.** Spec [docs/specs/industrialized-adopter-onboarding-spec.md:119-122](docs/specs/industrialized-adopter-onboarding-spec.md) (§4.1 step 5).
- **Location.** [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) `source_is_git=0` branch.
- **Raised by.** D.2 Adversarial (codex, fallback); corroborated by D.2 Peer (gemini, fallback). Originally flagged at B.1 Adversarial as ADV-2.
- **Suggested action.** Detect `source_is_git=0`, perform `tar | tar` copy of `--from` contents into `.llm-dev/framework`, exclude any pre-existing `.git`. Add a dedicated fixture assertion group exercising it.

## Downgraded blockers (now should-fix)

None.

## Should-fix findings (deferred or open for v1.5.x)

| ID | Raised by | Finding | Disposition |
|----|-----------|---------|-------------|
| P-3 | D.2 Peer (gemini) | `cmd_update` could surface a more actionable error when `framework_repo_url` is absent. | deferred — v1.5.x. |
| P-4 | D.2 Peer (gemini) | `doctor` doesn't verify python version (spec already declares python3 as dep). | deferred — v1.5.x. |
| A-2 | D.2 Alignment (claude-sonnet) | framework.md could document the `manifest_dir` config-key fallback to literal `manifests`. | deferred — v1.5.x doc tightening. |
| ADV-D2-1 | D.2 Adversarial (codex) | Document that empty config values are treated as absent. | deferred. |
| ADV-D2-2 | D.2 Adversarial (codex) | Adopters editing inside markers lose edits on refresh; block already warns about this. | accepted — documented behavior. |
| ADV-D2-3 | D.2 Adversarial (codex) | `update --to` writes config before verify; rollback requires re-running. | accepted — explicit operator command. |

## Minor findings

| ID | Raised by | Finding |
|----|-----------|---------|
| P-m3 | D.2 Peer (gemini) | Installer guidance heredoc uses `\\` line continuation; non-bash shells may interpret differently. |
| ADV-D2-m1 | D.2 Adversarial (codex) | `protocol.file.allow=always` redundant on default-remote path; cosmetic. |
| ADV-D2-m2 | D.2 Adversarial (codex) | Fixture `set -uo pipefail` (no `-e`) — intentional but worth a comment. |

## Contradictions

None. Peer raises CODE-1 + CODE-2; Adversarial corroborates with the same IDs; Alignment defers to Peer (no doctrinal contradiction). All three families agree the implementation alignment is sound at the cross-surface level; the blockers are about ensuring the documented fallback paths are mechanically exercised.

## Agreement analysis

| Topic | gemini (Peer) | claude-sonnet (Alignment) | codex (Adversarial) | Consensus |
|-------|---------------|----------------------------|---------------------|-----------|
| CODE-1 (no-tag remote fallback) | Blocker | (defers to Peer) | Blocker | Preserve as blocker |
| CODE-2 (plain-copy fallback) | Blocker | (defers to Peer) | Blocker | Preserve as blocker |
| Cross-surface consistency | OK | OK | OK | OK |
| Doctrine compliance | OK | OK | OK | OK |
| Watch-item invariant | CLEAN | CLEAN | CLEAN | CLEAN |
| Backward compatibility | OK | OK | OK | OK |

## Round history

r1 (this round) — three fallback family verdicts at D.2; two preserved blockers; **Needs Fixes**, route to D.4. No prior round.

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed across D.2 families | 2 distinct (CODE-1, CODE-2) |
| Blockers preserved (D.3) | 2 (CODE-1, CODE-2) |
| Blockers downgraded to should-fix | 0 |
| Should-fix findings (total) | 6 |
| Minor findings (total) | 3 |
| Evidence caps in effect | static-inspection (all three families, provider_limited_fallback) |

## Required actions for author (D.4 fix-author, claude-opus)

1. Close CODE-1: implement the no-semver-tags → remote default branch fallback in [scripts/install-adopter.sh](scripts/install-adopter.sh) `resolve_latest_remote_tag`, and add a fixture assertion group exercising it (group 13 in [examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh)).
2. Close CODE-2: implement the `--from <dir-without-.git>` plain-copy branch in [scripts/install-adopter.sh](scripts/install-adopter.sh), and add a fixture assertion group exercising it (group 14 in [examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh)).
3. Re-attest the watch item in the D.4 fix-summary as CLEAN.
4. Run the full verification suite and capture exit codes.
5. Do not address should-fix or minor items unless strictly required to close CODE-1 or CODE-2 (scope-lock).

## Smoke-check re-baseline implications

None. The fixture coverage delta (groups 13 + 14) is additive to the existing assertion suite; no manifest `smoke_checks` regex pattern shifts.

## Decision summary

**Needs Fixes.** Route to D.4 for closure of CODE-1 and CODE-2.
