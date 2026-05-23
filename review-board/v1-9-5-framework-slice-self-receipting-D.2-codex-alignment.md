---
id: v1-9-5-framework-slice-self-receipting-D.2-codex-alignment
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.2
role: alignment
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.5
self_review_caveat: codex-prompt + operator-executed (v1.9.4 retro carryover; codex exec blocked by host classifier on both bypass and non-bypass invocations). Raw codex prompt preserved at .scratch-v1-9-5/d2-alignment-prompt.md. Orchestrator (claude) ran every command the prompt specified and authored this verdict from the evidence.
---

# D.2 codex alignment review — v1.9.5 framework-slice self-receipting

## Author-execution caveat

Operator-executed under the same constraints as the D.2 peer
verdict. Prompt at
[`.scratch-v1-9-5/d2-alignment-prompt.md`](../.scratch-v1-9-5/d2-alignment-prompt.md).

## Summary

Approve. v1.9.5 holds the line on every alignment invariant the
orchestrator prompt and the v1.9.x guardrails name. Strict-P3 is
not weakened; G-scope-1 is preserved; no new evidence mode is
introduced; no new top-level manifest fields are added; receipts ⊥
orchestrator_artifacts separation is mechanically enforced; v3 ⊇
v2 ⊇ v1 backward compat is verified.

## Invariant audit

| Invariant | v1.9.5 status | Evidence |
|-----------|---------------|----------|
| Strict-P3 stays strict (receipts side unchanged) | HOLDS | `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` → `status=strict_p3_review_complete` |
| G-scope-1: `verify-family-dispatch.sh` untouched | HOLDS | `grep -c 'provider-limited-fallback\|operator-judged-fallback\|orchestrator_artifacts' scripts/verify-family-dispatch.sh` → `0`; v1.9.5 manifest's `forbidden_paths` includes the file |
| No new evidence mode | HOLDS | Spec § 5.5 / § 5.6 reuse `provider_limited_fallback`; `--allow-warn` semantics unchanged |
| No new top-level manifest fields | HOLDS | `manifest/deliverable-manifest.schema.yaml` diff is enum-only widening (`"1.9.5"` appended) |
| Receipts ⊥ orchestrator_artifacts | HOLDS | Verifier code path: orchestrator_artifacts validation appends to `problems` AFTER receipts validation; tuple-missing is its own diagnostic class; orchestrator artifacts never affect `expected_set` or `discharged_diag` |
| v3 ⊇ v2 ⊇ v1 backward compat | HOLDS | `check-jsonschema` on issue-5 + v1.8 valid-fallback + v1.8 operator-judged → `ok` on all three; `bash scripts/verify-all.sh` → PASSED |
| Defensive `counts_toward_strict_p3: false` constant | HOLDS | Verifier hard-fails on `true` regardless of mode (probed against `manifest-v195-strict-p3-rejects-counts-toward-true.yaml` in both modes) |
| Same-family re-adjudication rule | HOLDS (with peer F1-PEER nit) | When orchestrator_artifact `author_family` equals a D.2/D.5 receipt `family`, `re_adjudication_ref` is required and must resolve in `manifest.re_adjudication_queue[]` |

## Phase A answer audit (six questions from orchestrator prompt)

The spec at
[`docs/specs/v1.9.5-framework-slice-self-receipting-spec.md`](../docs/specs/v1.9.5-framework-slice-self-receipting-spec.md)
§ 2 answers all six questions non-evasively:

| Q# | Question | Spec answer | Implementation match |
|---|----------|-------------|----------------------|
| 1 | Receipt tuple set | receipts[] unchanged (B.1/B.2/D.2/D.5); new orchestrator_artifacts[] | Match — schema diff confirms |
| 2 | Reuse vs new evidence mode | Reuse `provider_limited_fallback` | Match — no new `--mode` flag |
| 3 | Orchestrator artifact representation | Hash-bound attestations; never receipts; never strict-P3 | Match — verifier enforces |
| 4 | Schema change scope | v3 additive on inventory; enum bump on manifest | Match — schema diff confirms |
| 5 | Template scope | 07/08/15 sections + 05 companion | Match — template diffs confirm |
| 6 | Minimum fixture | 8 fixtures covering AC #1-#5 + defensive | Match — `ls examples/v1_9_5-self-receipting-fixtures/manifest-v195-*.yaml | wc -l` → 8 |

## Doctrine refresh consistency

| File | v1.9.5 vocabulary used | Consistent? |
|------|------------------------|-------------|
| `CHANGELOG.md` v1.9.5 section | "schema v3 additive", "orchestrator_artifacts[]", "provider_limited_fallback_complete", "G-scope-1 carried forward" | Yes |
| `ROADMAP.md` v1.9.5 entry | same vocabulary | Yes |
| `framework.md` v1.9.5 paragraph | same vocabulary | Yes |
| `playbook.md` operator guidance | same vocabulary; adds "self-receipting path" / "receipts-only path" terms | Yes (new terms are clarifying, not contradicting) |
| `README.md` status note | same vocabulary | Yes |
| `docs/specs/v1.8-provider-limited-fallback-spec.md` v1.9.5 amendment | same vocabulary; parallel structure to v1.9.3/v1.9.4 amendments | Yes |

## Findings

### Blocking (Critical)

None.

### Should-fix (Major)

None.

### Minor

| ID | Description | Location | Suggested action |
|----|-------------|----------|------------------|
| F1-ALIGN | The v1.9.5 manifest's `re_adjudication_queue: []` is empty with a comment that the queue will be populated at D.5/D.6 once the dogfood artifact paths exist. The orchestrator prompt's "Required Start State" doesn't mandate the queue be populated at Phase 0. Land as-is. | [manifest/v1.9.5-framework-slice-self-receipting.yaml](../manifest/v1.9.5-framework-slice-self-receipting.yaml) | None; the deferral is honest. v1.9.5 retro records it. |
| F2-ALIGN | Per the v1.9.4 retro item #6 carry-forward, template 07/08 could codify a "supersedes / defers-to" section. v1.9.5 does NOT land this (intentional scope narrowing). | [templates/07-final-approval-gate.md](../templates/07-final-approval-gate.md), [templates/08-retrospective.md](../templates/08-retrospective.md) | Defer to v1.9.6 (already noted in v1.9.5 spec § 11). |

## Verdict

**Approve**.

## Notes

- All Phase A answers in the spec align with the implementation. The
  spec is not a wishlist that the implementation diverged from.
- The CHANGELOG/ROADMAP/framework.md/README/v1.8 spec amendment all
  use the same v1.9.5 vocabulary; no terminology drift.
- The playbook addition introduces "self-receipting path" vs
  "receipts-only path" as operator-facing labels for the two honest
  D.6 paths. These labels are absent from `framework.md`'s formal
  vocabulary; that's fine (playbook is operator-facing, framework is
  doctrine), but a future framework.md pass could fold them in.
