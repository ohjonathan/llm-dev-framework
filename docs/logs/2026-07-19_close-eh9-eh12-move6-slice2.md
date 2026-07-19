---
id: log_20260719_close-eh9-eh12-move6-slice2
type: log
status: complete
event_type: chore
source: claude
branch: claude/eh9-eh12-closeout
created: '2026-07-19'
---

# close-eh9-eh12-move6-slice2

## Goal

Docs / control-history closeout for **Move 6 slice 2 of 7, `eh9-eh12`** (EH-9, issue #138 —
plain first-party dispatch→receipt round-trip fixture; + EH-12 — table-driven `verify-all`
Python-fixture runner), whose implementation merged via **PR #241**. Reconcile the active
trackers and logs to the post-merge state and record this closeout. Change **no**
implementation, evidence, schema, template, fixture, receipt, board, trust, route-attestation,
or certification state, and consume **no** lifecycle review round. Do not begin the next slice.

## Key decisions

- **Recorded the landing truthfully as a maintainer override.** PR #241 landed via an
  **explicit maintainer squash-merge override** — squash
  `664998a63ebe4d976eb389b0be2337cb41fba537`, merged 2026-07-19T18:50:51Z; `origin/main` HEAD is
  that squash commit. Issue **#138 CLOSED as completed** 2026-07-19T18:50:52Z (via `Closes #138`).
  EH-9 and EH-12 are **complete at the implementation-deliverable level**.
- **Certification remained HELD; the failed lifecycle verifier is preserved, not repaired.** The
  provider-limited lifecycle verifier still exits 1 with the **same 11 issues** (3×
  `dispatch-verifier-output`/`p14-model-pin-mixed-bundle`, 3× `dispatch-verify-failed`, 3×
  `fallback-receipt-missing`, 2× `route-redaction` [benign — base SHA / filenames / identifiers,
  no secret]). **No strict-P3 or D.5 completion is claimed.** Positive Codex/GLM and Claude
  advisory reviews remained advisory/non-certifying. **No** historical evidence, receipt, board
  result, trust state, or certification was upgraded or altered.
- **Fresh worktree from `origin/main`.** Cut `../wt-eh9-eh12-closeout` on branch
  `claude/eh9-eh12-closeout` from `origin/main@664998a6`; the stale implementation worktree
  `../wt-eh9-eh12` was **not** reused, forced, reset, or rewritten.
- **`docs/v2/trackers/implementation.md` left unchanged.** Audited: EH-9/EH-12 are governed by
  `docs/trackers/engineering-health.md`; there is no `V2-I*` row corresponding to them (the
  `V2-I123` row is `i123-tele`'s separate scope and correctly stays `open`). No row was invented.
- **Scoped open-issue count recomputed from live GitHub state: 17 → 16.** #138 removed from the
  active-open enumeration (now closed) and moved to the closed annotations; each of the remaining
  16 (#66, #87, #123–#126, #129, #149, #150, #153, #198, #205–#208, #214) re-checked OPEN live.

## Alternatives considered

- **Editing historical evidence / receipts / board records to reach a green verifier.** Rejected —
  forbidden and dishonest. Discharging the Gemini seats would require a real Gemini dispatch (a
  forbidden Round 4 past the r3 ceiling) or receipt flag-flipping (forbidden). The verifier's exit
  1 / 11-issue state is preserved verbatim.
- **Deleting or rewriting the pre-merge handoff narrative in the implementation log.** Rejected —
  the execution record (including the failed-verifier terminal outcome) is preserved; the pre-merge
  Handoff and Guardrails-held statements are marked **superseded** by an appended authoritative
  post-merge closeout section.
- **Reusing the existing `../wt-eh9-eh12` implementation worktree.** Rejected per kickoff; a fresh
  worktree from `origin/main` avoids inheriting mutable branch state.
- **Inventing an EH-9/EH-12 row in `implementation.md` for symmetry with the i94 closeout.**
  Rejected — no such row belongs there; the i94 closeout edited that file only because a `V2-I94`
  row exists.

## Impacts

Changed paths (docs / control-history only):

- `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — top current-state paragraph; scope line
  (17→16, #138 moved to closed annotations, EH-12 removed from the non-issue backlog); `#138` and
  `EH-12` backlog-register rows → merged; Move 6 section intro (two of seven slices complete); and
  the `eh9-eh12` remaining-slice-table row annotated MERGED.
- `docs/trackers/engineering-health.md` — EH-9 and EH-12 rows → complete/merged via PR #241;
  honest-status paragraph reconciled (held-certification distinction preserved).
- `docs/trackers/eh9-eh12.md` — `status: complete`; Handoff/Merge rows → merged via maintainer
  override; Lifecycle-review "would be" → past tense; Guardrails reconciled. Content-addressed
  review fingerprints, base ref, and Round-4-ceiling guardrail preserved.
- `docs/logs/2026-07-18_eh9-eh12.md` — `status: complete`; historical narrative + failed-verifier
  terminal-outcome record preserved; superseding markers added to the pre-merge Handoff and
  Guardrails-held sections + an authoritative post-merge closeout section appended.
- `docs/logs/2026-07-19_close-eh9-eh12-move6-slice2.md` — this log.
- `docs/specs/eh9-eh12-spec.md` — **status-only** correction of the EH-9 issue-state parenthetical
  (`#138, OPEN` → `#138, CLOSED/COMPLETED via PR #241`), explicitly authorized by the maintainer as
  part of this closeout; the technical acceptance contract is unchanged (not a spec/evidence/receipt/
  certification/board mutation).

`docs/v2/trackers/implementation.md` — audited, **unchanged** (no EH-9/EH-12/#138 row exists).

**Move 6 remains OPEN; two of seven slices are complete.** This closeout does **not** authorize or
begin the next sequential slice **`i123-tele`** (issue #123 OPEN, unstarted); all later Move-6
slices remain unstarted. No reviewer was dispatched and no review round was consumed. Delivered as
a **docs-only draft PR**, halting at the maintainer merge-authority boundary.

## Testing

Run in the fresh worktree at `origin/main@664998a6`:

- `git diff --check` → **clean**.
- Changed-path proof (`git diff --name-only origin/main` + `git status`) → only the six
  docs/control-history files above (5 modified + 1 new log), including the maintainer-authorized
  status-only parenthetical in `docs/specs/eh9-eh12-spec.md`. Nothing under `scripts/`, `examples/`,
  `manifests/`, `schemas/`, `templates/`, `review-board/`, `docs/reviews/`, receipts, or
  route-attestation data; no technical-spec/acceptance-contract, evidence, or certification content changed.
- Repo-wide sweep → **no active stale statement remains anywhere**: no doc describes PR #241 as
  draft/open, #138 as open, EH-12 as awaiting merge, or `eh9-eh12` as in progress. The only residual
  matches are preserved-historical text under SUPERSEDED markers in the implementation log (intended).
- `python3 examples/eh9-first-party-round-trip-fixture.py` → **exit 0** (`eh9-first-party-round-trip-fixture: PASS`; negative controls + production guard intact).
- `bash examples/eh12-runner-order-fixture.sh` → **exit 0** (`eh12-runner-order-fixture: PASS`).
- `bash scripts/verify-schema.sh --manifest manifests/eh9-eh12.yaml` → **exit 0** (OK).
- `bash scripts/verify-p3.sh --manifest manifests/eh9-eh12.yaml` → **exit 0** (all manifests satisfy strict P3).
- `bash scripts/verify-lifecycle.sh manifests/eh9-eh12.yaml --mode provider-limited-fallback` →
  **exit 1, 11 issues, `status=provider_limited_fallback_incomplete`** — unchanged breakdown: 3
  `dispatch-verifier-output` (`p14-model-pin-mixed-bundle`), 3 `dispatch-verify-failed`, 3
  `fallback-receipt-missing`, 2 `route-redaction` (benign). Expected, not a regression; no evidence
  repaired.
- `bash scripts/verify-all.sh` → **exit 0, `verify-all: PASSED`** (both eh9/eh12 fixtures PASS
  within the suite); honest environment skips: `verify-shellcheck.sh` (ShellCheck not installed) and
  `model-routing-neuralwatt-opencode-live-probe.py` (opt-in live probe).
- Ontos health: `ontos activate` → `usable_with_warnings`; **validation_errors unchanged (10 at
  baseline → 10 post-edits)**. `ontos link-check` exit 1 is a **pre-existing** baseline condition
  (invalid-enum / parse / duplicate-id findings in historical `docs/reviews`, `docs/retros`,
  `docs/v2` files, including PR #241's own review artifacts) — **none of the five changed files
  appears in any finding**; the two changed trackers appear only in the pre-existing orphan
  inventory. `ontos doctor` requires `.ontos.toml` (present only in the main checkout) and does not
  run from a worktree — not a closeout defect.
