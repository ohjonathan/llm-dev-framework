---
id: log_20260717_reconcile-pr-229-move-5-control-history
type: log
status: complete
event_type: chore
source: claude-code
branch: docs/reconcile-pr229-move5-control-history
created: '2026-07-17'
---

# reconcile-pr-229-move-5-control-history

## Goal

Reconcile the control-history docs with the live GitHub record after two
maintainer events: (1) PR #229 (`i150-token`, #150/#207) was squash-merged as
`12b89388b64d3e4e691e3c8aaf394b64b8f2f1df` under an explicit maintainer merge
override, and (2) Move 5 (design/governance freeze) was closed by maintainer
disposition. The stale statements — the sequencing roadmap's #150/#207 rows
(`blocked`, "implementation unmerged … certification held") and Move-5 rows
(`pending`), plus `ROADMAP.md § Next` ("currently blocked at `i150-token`") —
became false and are corrected here. Documentation/control-history only: no
Move-6 work is authorized or begun.

## Key Decisions

- Keep five states strictly distinct and never conflate them: governed fixture
  success (PASSED), advisory falsification clearance (CLEARED, certifies
  nothing), strict-P3 certification (HELD / NOT certified), maintainer merge
  override (the only merge authority), and Move 5 closed by maintainer
  disposition (a sequencing close-out, not item completion).
- Record #150/#207 as `merged` with the issues still OPEN, mirroring the
  existing #205/PR #219 register precedent; preserve the "full verifier board"
  terminal condition to show it was NOT met.
- Record every Move-5 item (#208, PR #74, #126, #66, #214) as
  `maintainer_deferred` and OPEN — none implemented, merged, certified, or
  closed. Do not use `closed`/`superseded` (none are closed on GitHub).
- Mirror the already-merged, maintainer-authored language in
  `docs/trackers/i150-token.md` and the 2026-07-17 logs rather than invent any
  board result, target SHA, receipt, or authorization.
- Preserve history: leave the 2026-07-14 Move-3 ledger bullets, the D.5-r4 halt
  reviews, kickoffs, and `review-board/` prompts untouched; add new dated
  current-status entries instead of rewriting the old ones.
- Do not touch `docs/trackers/i150-token.md` (already truthful) or
  `docs/v2/trackers/implementation.md` (its scope rows are not falsified).

## Alternatives Considered

- Rewriting the historical D.5-round-4 halt narrative in place — rejected;
  history is preserved, only current-status summaries are updated.
- Marking Move-5 items `closed`/`superseded` or "complete" to make the roadmap
  look finished — rejected as false; GitHub shows all five open.
- Closing PR #74 / issues #66, #126, #208, #214 to match the closed move —
  rejected; "Move 5 closed" is a disposition, not item completion, and closing
  them would misrepresent live state.
- Expanding scope into `implementation.md`, Move-4/Move-6 rows, or runtime
  files — rejected; none contain claims falsified by #229's merge or Move 5's
  closure. Kept the change minimal.

## Impacts

Two tracked docs change (`docs/trackers/post-v2.0.1-sequencing-roadmap.md`,
`ROADMAP.md`) plus this log. No runtime behavior, schema, verifier, fixture,
scanner, lifecycle machinery, or release metadata changes. The certification
truth is unchanged and unupgraded: B.1 r4 incomplete (2/3), D.2 0/3 countable,
D.5 verifier board not dispatched, round 4 the ceiling; strict P3 remains held,
not certified. #150, #207, #66, #126, #208, #214 and draft PR #74 remain OPEN;
A/C/D scope is deferred to #230/#231/#232. This reconciliation does not
authorize or begin Move 6 (`i94-route` or any other Move-6 deliverable).

## Testing

- `git diff --name-only` — only `ROADMAP.md`,
  `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, and this log; the untracked
  Ontos-managed `AGENTS.md` / `Ontos_Context_Map.md` are preserved and NOT
  staged.
- `git diff --check` — CLEAN (no whitespace errors or conflict markers).
- `ontos activate` — `usable_with_warnings` ("continue; use direct reads");
  matches the Move-0 posture.
- `ontos link-check` — 18 findings, identical on this branch and on pristine
  `origin/main` (verified by stashing the edits): delta 0. All 18 are
  pre-existing frontmatter-enum / duplicate-id / YAML parse issues in untouched
  `docs/reviews/*` and `docs/v2/i66-signed-provenance-rfc.md`. The internal
  links added by this change (to `i150-token.md`, both 2026-07-17 logs, and
  v2 Addendum 3) resolve.
- `bash scripts/verify-frontmatter.sh` — OK (frontmatter ⇔ body for all
  templates).
- `ontos verify` — N/A for the two trackers (plain markdown, no frontmatter,
  pre-existing); the two trackers are not frontmatter-managed docs.
- `bash scripts/verify-all.sh` — **PASSED** (exit 0; `verify-all: PASSED`) in
  8m49s, with only `verify-shellcheck.sh` (optional `shellcheck` absent) and
  the opt-in live NeuralWatt probe skipped. The full repository conformance
  suite — including the `verify-live-docs` truth sweep over this repo's docs —
  passes on the branch.
