---
id: eh9-eh12-tracker
type: tracker
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 tracker (Move 6, slice 2 of 7)

**Items:** EH-9 (issue #138) + EH-12.
**Review tier:** **lifecycle board** (driven by EH-12) — NOT strict-P3 certification.
EH-9 alone is fixture-review/no-board (spike = ZERO-EDIT-FEASIBLE).
**Author family:** Claude/Anthropic (excluded from every certifying seat; any
Claude self-review is advisory-only).
**Branch:** `claude/eh9-eh12`. **Worktree:** `../wt-eh9-eh12`.
**Base:** `origin/main` `d0119453c30a8a395d7ea26e89d8e6581c2f2165` (PR #240 merge
`8a19ceab`; post-merge Ontos log at HEAD `d011945`).
**Manifest:** [`manifests/eh9-eh12.yaml`](../../manifests/eh9-eh12.yaml).
**Spec:** [`docs/specs/eh9-eh12-spec.md`](../specs/eh9-eh12-spec.md).

## Status

| Phase | State |
|---|---|
| A (spec) | complete — [`docs/specs/eh9-eh12-spec.md`](../specs/eh9-eh12-spec.md) (acceptance matrices + migration inventory + order-preservation proof) |
| C (implementation) | complete — EH-9 fixture + EH-12 runner + focused regression, all registered and green locally |
| Implementation verification (direct gates) | complete locally — fixtures + schema + p3 + changed-path scope + frozen-surface byte-equality all green; see [`docs/logs/2026-07-18_eh9-eh12.md`](../logs/2026-07-18_eh9-eh12.md). (Distinct from the lifecycle-review verifier below, which is INCOMPLETE.) |
| Lifecycle review | **provider-limited INCOMPLETE — certification HELD** (see [`review-board/eh9-eh12/lifecycle-review-held.md`](../../review-board/eh9-eh12/lifecycle-review-held.md), the authoritative outcome record). The board was maintainer-authorized (codex + glm; claude-sonnet advisory via in-session AskUserQuestion 2026-07-19) and every dispatched reviewer returned a positive verdict — BUT `verify-lifecycle.sh --mode provider-limited-fallback` **FAILS (exit 1, 11 issues)**, so verification is NOT complete: 3× `fallback-receipt-missing` (Gemini seats uncovered — claude receipts are strict, not fallback; not fixable without a forbidden Round 4 / flag-flip), 3× `p14-model-pin-mixed-bundle` + 3× `dispatch-verify-failed` (mixed-provider intent bundles), 2× `route-redaction` (classified **benign** — base SHA/filenames/identifiers, no secret; NeuralWatt creds absent). codex-peer reached the r3 ceiling; **no Round 4**. **NOT strict-P3; NOT certified.** Merge would be a maintainer override with certification held. Gemini seats queued for re-adjudication when AGY ≥1.1.1. |
| Handoff | **draft [PR #241](https://github.com/ohjonathan/llm-dev-framework/pull/241) OPEN** against `main`; current head = the live `claude/eh9-eh12` branch tip (a mutable pointer — see the PR/`git`, not a literal SHA restated here). The reviewed content is content-addressed **per round** via the dispatch-result + lifecycle-receipt records under `review-board/eh9-eh12/`; the pre-board deliverable fingerprints remain in git history (commit `07e6aef`: `--full-index` diff `fb6661a0…`, content-only `f1a83909…`). `Closes #138` (takes effect on merge only) |
| Merge | pending maintainer authority — draft PR only; not marked ready, not merged |

## Deliverables

- EH-9: [`examples/eh9-first-party-round-trip-fixture.py`](../../examples/eh9-first-party-round-trip-fixture.py)
  — synthetic first-party `claude` CLI → `dispatch-family-review.sh`
  (`--cli-binary` + `--test-mode` + `--append-receipt`) → `verify-lifecycle.sh
  --mode provider-limited-fallback` ACCEPTS the appended receipt; artifact/result/
  receipt mutual binding; negative controls (remove + corrupt) fail; fixture-bypass
  guard (exit 64 without `LLM_DEV_TEST_FIXTURE=1`) preserved. ZERO-EDIT.
- EH-12: `python_fixtures=()` ordered, sequential, table-driven runner in
  [`scripts/verify-all.sh`](../../scripts/verify-all.sh) (migrated EH-1/2/5/6/7 in
  place + registered EH-9 in one line); focused regression
  [`examples/eh12-runner-order-fixture.sh`](../../examples/eh12-runner-order-fixture.sh).

## Guardrails

- No production dispatch/verifier/schema/trust/certification surface is edited.
- provider-limited-fallback is warning-only — **never** a strict-P3 claim.
- #138 stays OPEN until merge; EH-12 is NOT marked complete before merge.
- `i123-tele` and all later Move-6 slices remain unstarted.
- Review budget hard ceiling: 3 rounds; never a Round 4.
