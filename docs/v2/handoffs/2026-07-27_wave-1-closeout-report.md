---
id: wave-1-closeout-report
deliverable_id: issue-closure-wave-1
type: handoff
status: active
date: 2026-07-27
base_sha: 1304b6a89a2cd24a7554a2b42de8e0a3e7058989
supersedes: wave-1-merge-boundary-continuation, wave-1-execution-state
depends_on:
  - wave-1-merge-boundary-continuation
  - wave-1-execution-state
  - wave-1-integration-plan
  - wave-1-base-pin
  - wave-0-issue-closure-execution-ledger
---

# Wave 1 — Closeout Report (2026-07-27)

> **Scope of this document.** Control-plane and history reconciliation only. It records what merged,
> what did not, which issues moved, and on whose authority. It **certifies nothing**, closes nothing,
> and confers no implementation or release authority. Every posture statement below is the same
> posture the merged tree already carries — this report makes it findable, it does not change it.

## 1. Terminal state

| Fact | Value |
|---|---|
| `origin/main` at closeout | `1304b6a89a2cd24a7554a2b42de8e0a3e7058989` |
| Wave base | `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a` (Wave-0 PR #257) |
| Certification | **HELD — not claimed.** `verify-lifecycle --mode strict-p3` exits **1**, `status=manifest_valid` |
| D.6 (Lane D) | **FAILED.** `verify-d6-gate.sh` exits **1**, `failed_rows: ["9","25"]`, across 35 rows |
| Row 25 disposition | **`maintainer_waiver`** — waived, **not** cured, **not** reviewer closure |
| External review of the final corrections | **none** — `externally_reviewed: false` |
| CI | none configured on this repository; all verification is local and recorded |

## 2. Merged PR → commit mapping

| PR | Lane / subject | Reviewed head merged | Merge commit | Method | Issues closed | Merged at (UTC) |
|---|---|---|---|---|---|---|
| #257 | Wave-0 issue-closure | `0176a9d` | `4e3330c` | squash | `#218` | 2026-07-24T15:41:09Z |
| #262 | `killpg` EPERM reaper fix + survivor sentinel | `3412cf5` | `35c2320` | squash | none | 2026-07-27T02:53:33Z |
| #258 | Lane A — route reliability | `5bb1306` | `a34be9e` | squash | `#217`, `#198` | 2026-07-26T23:55:51Z |
| #259 | Lane B — dispatch controls | `a2036d4` | `a507cbb` | squash | **`#228`** | 2026-07-27T06:04:25Z |
| #260 | Lane D — evidence-location RFC (design-only) | `62b4cf7` | `1304b6a` | squash, hand-edited message | **none** (`Refs #214`) | 2026-07-27T06:06:38Z |

All five merge commits are ancestors of `main`, verified with `git merge-base --is-ancestor`. The three
lane branches — `codex/wave-1-route-reliability`, `codex/wave-1-dispatch-controls`,
`codex/wave-1-evidence-rfc` — were **deliberately not deleted**: every reviewed head (`5bb1306`,
`a2036d4`, `62b4cf7`) is pinned by SHA in board evidence, and squash merges do not preserve them as
ancestors of `main`.

**Lane C (#126) did not merge and has no PR.** It exists only as the local branch
`codex/wave-1-production-path-gate` at `152f7af`, never pushed. `git merge-base --is-ancestor` confirms
it is **not** an ancestor of `main`.

## 3. Issue state — verified against GitHub at closeout

| Issue | State | Why |
|---|---|---|
| `#228` | **CLOSED** | Closed by #259 / `a507cbb`. Intended and correct. |
| `#217`, `#198` | CLOSED | Closed by #258 / `a34be9e` the previous day. |
| `#218` | CLOSED | Closed by #257 / `4e3330c` (Wave 0). |
| `#126` | **OPEN** | Lane C unmerged, no PR. The production-path adversarial gate is not in `main`. |
| `#214` | **OPEN** | #260 merged design-only with `Refs #214` and no closing keyword; `closingIssuesReferences` = `[]`. Design-complete closure is a maintainer act at the declared integration barrier, and the final corrections are externally unreviewed. |
| `#246` | **OPEN** | #259 delivered the concurrency-by-construction work **partially**; the parent-owned-wave residual is unimplemented. |

This closeout closes no issue. It carries `Refs #126`, `Refs #214`, `Refs #246` and no closing keyword
for any of them.

## 4. Row 25 — `maintainer_waiver`, and what that is not

The full authority record, bound to the artifact rather than to memory, is in
[`docs/logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md`](../../logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md)
§ "Amendment — what actually happened to row 25". In summary:

| Field | Value |
|---|---|
| Authority record | `https://github.com/ohjonathan/llm-dev-framework/pull/260#issuecomment-5087819340` (id `5087819340`) |
| Author | `ohjonathan` (maintainer) |
| Recorded at | `2026-07-27T06:03:20Z` |
| Reviewed / waived head | `62b4cf74647a794026eb09ad4040efb0b6c61784` |
| Resulting merge | `1304b6a` |

**Two authorized advisory seats ran and both returned `Request changes`** — `R25-codex-verifier` against
`02c3540` (A12 superseded, two new P1s), then `R25B-codex-verifier` against `3cb660a` (both P1s still
open, with executed counterexamples). Both P1s were corrected at `62b4cf7`. **No seat reviewed those
corrections.** The second grant authorized one seat, it was consumed, `further_round_authorized: false`,
and no third grant exists.

So row 25 was **waived by maintainer authority as a merge precondition**. Precisely:

- it is **not** reviewer closure — no reviewer closed the blocker;
- it is **not** gate closure — `verify-d6-gate.sh` still exits 1 and the tree still records row 25 as
  FAILED, which is true;
- it is **not** either of the two `routes_to_closure` recorded in `route-readiness.yaml` (a fresh
  external review; or an explicit maintainer override of the gate semantics). It is a third thing: a
  merge-authority act;
- it is recorded **outside** the D.6 artifact because `templates/07-final-approval-gate.md` sanctions
  **no waiver representation for a FAILED row** — its only non-passing shapes are `status: gated` and
  `status: withheld`, which require omitting every `PASSED` row and do not describe this gate.

**Row 9 is independent of row 25 and also still FAILED** — stale rather than unmet. Its declared
prerequisite, an exit-0 `verify-all` at the exact final head, was proven and published **out-of-band**
at exactly `62b4cf7` (exit 0, 218 checks, one env-gated skip, live probes unset, no commit created,
transcript sha256 `183ec221…`). It could not be discharged in-band because recording a run requires a
commit and that commit becomes the new terminal head.

### What no reader may infer from the design merge

Not strict-P3 certification. Not external approval of RFC revision 4 or of the §0.8 corrections. Not
authority to relocate or migrate evidence. Not authority to implement #214. Not a release action. Not
closure of `#126`, `#214` or `#246`.

## 5. Blocking re-adjudication for #214 implementation

Recorded mechanically as `manifests/wave-1-evidence-rfc.yaml` →
`re_adjudication_queue[ra-i214-implementation-blocked-on-external-readjudication]`, `priority: blocking`,
`status: pending`.

**#214 implementation may not begin until a freshly pinned external review of the final corrections is on
the record.** The two artefacts that have never been read by any external seat are:

1. **The thirteen-conjunct RFC §12.1.1 removal-gate predicate** — grown from ten conjuncts to thirteen by
   **AD11** (the gate enumerates the corpus for `deliverable_id` from the removal commit's parent tree and
   requires set equality with `receipt_source[]` plus a blob-oid match), **AD12** (one
   `{condition, result, proof}` record per A1–A12 with `accepted` / `errors[]` recomputed rather than
   trusted), and **AD13** (each result carries a proof the gate re-derives).
2. **The fence-aware structural Markdown parsing** that replaced the substring greps behind
   final-approval rows 32 and 34 — comment-stripped, fence-aware section-tree parsing instead of
   fragment presence.

That review must examine at least:

1. **all thirteen conjuncts** of RFC §12.1.1, individually, not as a set;
2. whether **any conjunct is semantically weaker** than the property it claims to enforce;
3. the **fence-aware structural parsing** that replaced the row-32/34 grep checks;
4. **malformed, duplicated, reordered, fenced, indented and prose-lookalike inputs**;
5. **non-vacuity controls** proving the parser still accepts the intended valid structure — a parser that
   refuses everything is not a fix;
6. **consistency** between the RFC, the D.6 gate table, the manifest `gate_prerequisites`, and the
   implementation handoff.

**The distinction, stated precisely.** Semantic strength is **not mechanically provable from prose
alone** — an insertion can weaken an invariant without deleting a byte, which is exactly the failure the
second seat demonstrated with executed counterexamples. The review is therefore **judgment-bearing**.
That does **not** make it impossible; it means the maintainer waiver **did not substitute for it**. Local
mechanical non-vacuity was demonstrated (AD13 harness: 6 flips of 6, 8 of 8 cases, both legitimate
artifacts still admitted, MUT-E through MUT-J all refused) and is **evidence, not review**.

The two pre-existing blocking items are unchanged and still pending: `ra-gemini-agy-version-gate` and
`ra-a12-rev4-unreviewed`.

## 6. What this closeout deliberately did not touch

- **`review-board/wave-1-evidence-rfc/final-approval.md` and `route-readiness.yaml` are unedited.** They
  are the reviewed board artifacts pinned to `62b4cf7`. Mutating them post-merge so the gate reads as
  waived would be the disposition-as-closure defect row 25 exists to prevent, and the D.6 template
  sanctions no waiver row. Row 25 stays FAILED; `verify-d6-gate.sh` output at this head is
  **byte-identical** to its output at `1304b6a`.
- **`G-scope-1` was not widened.** `manifests/wave-1-evidence-rfc.yaml` →
  `gate_prerequisites[G-scope-1]` measures lane D's delta from `35c2320` with a fixed exclusion set. It
  is a **target-pinned historical assertion about PR #260's delta at reviewed head `62b4cf7`**, and it
  does **not** hold at the closeout head, because this closeout's control-plane paths lie outside lane D
  by construction. The exclusion set was deliberately **not** extended to cover them: hiding the
  difference would be exactly the gate-weakening the row exists to catch. Disclosed here and in a comment
  at the row.
- **No Ontos scaffolding is committed** — `AGENTS.md`, `Ontos_Context_Map.md`, `.ontos/` and
  `.ontos.lock` have never been tracked in this repository and are excluded. Whether to start tracking
  them is a separate decision.
- **No product code, script, verifier, schema, template, receipt or evidence file is touched.**

## 7. Remaining Wave-1 debt (open, and named)

| Item | State |
|---|---|
| `#214` implementation | **BLOCKED** on the fresh external re-adjudication in §5. |
| `#214` design-complete closure | Maintainer act at the declared integration barrier (RFC §12.5). Not taken. |
| `#126` / Lane C | Unmerged local branch `codex/wave-1-production-path-gate` @ `152f7af`; never pushed, no PR. |
| `#246` | Parent-owned-wave residual unimplemented after #259. |
| strict-P3 certification | Structurally infeasible while gemini/AGY is 1.0.8 (< the 1.1.1 certifying gate) under the standing 2026-07-17 no-upgrade ruling. `ra-gemini-agy-version-gate` remains pending and blocking. |
| D.6 row 9 (Lane D) | FAILED in-tree; its prerequisite was discharged out-of-band at `62b4cf7`. No in-band commit can close it. |
