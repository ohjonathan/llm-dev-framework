---
id: 2026-07-23-i125-eh15c-implementation
type: log
event_type: feature
status: complete
source: claude
created: 2026-07-23
branch: claude/i125-eh15c
deliverable_id: i125-eh15c
---

# i125-eh15c implementation log — raw-SQLite guard + defense-in-isolation convention (V2-I125 / #125, EH-15-C)

**Date:** 2026-07-23 · **Branch:** `claude/i125-eh15c` · **Worktree:** `../wt-i125-eh15c`
· **Base:** `origin/main` `6ab43b8109ac6efaa46635deafb8898336ffe8aa` (PR #252 merge).

## Sequencing

Move 6 slice **7 of 7** (the final slice). Entry gate confirmed against live
`origin/main`: PR #250 (`ee0aab1`) and PR #251 (`eb6948a`) are ancestors; PR #252
(`6ab43b8`) is the current tip. #87 CLOSED/COMPLETED; #125 OPEN; roadmap reads
"Six of seven Move 6 slices are complete" with `i125-eh15c` the sole remaining
slice. Ontos activation reported `usable_with_warnings` (baseline: 21 load issues,
10 validation errors, 636 warnings — pre-existing, not branch-introduced).

## Scope (2026-07-18 maintainer ruling)

Discharge the remaining #125 scope: (1) a mechanical raw-`sqlite3.connect` guard and
(2) the general defense-in-isolation convention + executable fixtures. Docs-only is
insufficient; the SC-4 vacuity fixture discharged one application, not the general
issue. Paired with EH-15-C: promote only crisp, low-false-positive anti-patterns.

## What shipped

1. **`scripts/_lib/raw_sqlite_scan.py`** — an AST-based, code-aware scanner. Parses
   every tracked `*.py` and the Python embedded in `*.sh` here-docs / `python3 -c`
   to a Python AST, so docstrings, string literals, comments, and Markdown prose
   never match. Detects five connect/alias forms (module, import-alias, from-import,
   from-import-as, simple local alias). Cross-checks detections against an external
   allowlist and fails closed on malformed policy and on allowlist rot. Documents
   its exact coverage and its non-goal (no full dataflow analysis, no semantic
   guessing). Two detection layers (`.py` files; shell-embedded Python) are
   independently stubbable for the defense-in-isolation test.
2. **`manifest/raw-sqlite-connect-allowlist.tsv`** — the smallest defensible
   boundary, derived from a current-`main` audit: 3 `production_authorized`
   (run_state_store RW; run_state_posture `mode=ro`; verify-family-dispatch
   `immutable=1` heredoc), 4 `negative_fixture`, 1 `archived_excluded` (the
   review-board repro). All exact paths; no directory exemption; no production entry
   under `review-board/`. The read-only `mode=ro` / `immutable=1` sites are preserved
   byte-for-byte.
3. **`scripts/verify-defense-in-isolation.sh`** — the promoted global lint (0/1/2):
   runs the guard over the repo, then the must-fire fixture. Registered once in
   `scripts/verify-all.sh` `checks=()`.
4. **`examples/defense-in-isolation/{README.md,fixture.py}`** — the runnable
   must-fire / non-vacuity / defense-in-isolation fixture (drives the real scanner
   in-process). Added one `defense-in-isolation` guard class to the EH-15-B corpus
   (`examples/eh15b-must-fire-corpus/{corpus.py,fixture.py}`), extending — not
   duplicating — the shared corpus.
5. **Docs** — manifest, spec (settles the EH-15-C promotion bar / review-harness §8
   Q5), tracker, this log, and focused reconciliations of the implementation,
   sequencing, and engineering-health trackers.

## Parts-bin decision

`wip/preserve-v2i95-v2i125-move6@414d85d` was inspected as reference only and its
grep-based verifier + allowlist were **discarded**. `grep-code-only.sh`/
`strip_comments.py` scan `*.py` only (missing the production heredoc connect) and
deliberately force-count docstrings/strings as code — the wrong primitive for a
prose-tolerant guard — which had forced a vacuous allowlist entry
(`v2-wave2-rp2-eh4-run-state-gate-edges-fixture.py`, no real connect). The AST
approach removes that entry and adds shell-heredoc coverage.

## EH-15-C promotion decisions

- **PROMOTED** — the raw-`sqlite3.connect` guard (meets all 10 promotion-bar
  criteria; mandatory guard-role discharge).
- **NOT PROMOTED** — the swallowed-capability-probe (`getattr(x,"a",None)` / bare
  `except (AttributeError, TypeError): pass` guarding security-handler install):
  fails "no semantic guessing" and "zero/low benign hits" (ubiquitous benign
  idioms). Left to the defense-in-isolation convention + per-deliverable fixtures.

## Verification

Recorded in the tracker's verification row. All local gates green; `verify-shellcheck.sh`
env-dependent (honest skip if shellcheck absent). No run-state / SQLite / receipt /
trust / route / evidence / certification / schema-version / tag / release semantics
changed (frozen-surface `git diff --quiet` clean vs the base).

## External board (authorized) — advisory, provider-limited, HELD

The maintainer authorized external transmission. The advisory board ran the full
lifecycle **B.1 → D.2 → D.5 (3 of 3 rounds; ceiling reached, no Round 4)**, each
against a fresh immutable target (B.1 `b8a1426` → D.2 `443a7fe` → D.5 `a665e01`).
Verbatim provider responses are under `review-board/i125-eh15c/advisory/.raw/`; the
per-seat, per-round feasibility + outcome record is `route-readiness.yaml`.

- **codex/OpenAI** (route-ready all 3 rounds, advisory): `Request changes` (B.1, 4
  P2s) → `Request changes` (D.2, 1 P2: annotated-alias) → **`Approve`** (D.5, none).
- **glm/NeuralWatt** (route-ready; opencode+NeuralWatt connected, NOT auth-blocked):
  B.1 permission-limited in the no-`--auto` seat → no countable verdict (surfaced the
  `Connection`-ctor + alias vectors) → **`Approve`** (D.2, none) → **`Approve`** (D.5, none).
- **gemini/AGY**: version-gated INFEASIBLE all 3 rounds (AGY 1.0.8 < certifying 1.1.1;
  gate never bypassed).

All findings (B.1 F1–F4 + Connection; D.2 annotated-alias) were fixed on fresh
targets and D.5-verified. Only TWO route-ready non-author certifying families ever
completed, so strict-P3's ≥3-family quorum was **never reached** →
**certification HELD**, none claimed (no `strict_p3_review_complete`). Prereq for a
future strict-P3 board: **AGY ≥ 1.1.1** (the sole missing quorum member).

## Halt

The slice **HALTS at D.5**. A draft PR ([#253](https://github.com/ohjonathan/llm-dev-framework/pull/253))
is open with `Closes #125` (final reviewed target `a665e01`); it is **not** marked
ready and **not** merged — merge is the maintainer's decision. #125 stays **OPEN**;
Move 6 remains **6 of 7** complete until a separate post-merge docs-only closeout
reconciles #125 / EH-15-C / the 7-of-7 status. No receipt / evidence / trust / route /
certification / schema-version / tag / release semantics changed.
