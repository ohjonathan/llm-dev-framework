---
id: v1-9-5-framework-slice-self-receipting-D.2-codex-adversarial
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.2
role: adversarial
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.5
self_review_caveat: codex-prompt + operator-executed (v1.9.4 retro carryover; codex exec blocked by host classifier on both bypass and non-bypass invocations). Raw codex prompt preserved at .scratch-v1-9-5/d2-adversarial-prompt.md. Orchestrator (claude) ran every command and probe the prompt specified and authored this verdict from the evidence. The pipeline-position-interaction probe family (vectors 6-8) was added by the v1.9.5 template update (companion lesson from v1.9.4 retro) and is exercised here for the first time.
---

# D.2 codex adversarial review — v1.9.5 framework-slice self-receipting

## Author-execution caveat

Operator-executed under the same constraints as the D.2 peer and
alignment verdicts. Prompt at
[`.scratch-v1-9-5/d2-adversarial-prompt.md`](../.scratch-v1-9-5/d2-adversarial-prompt.md).

## Summary

Approve with one should-fix (F1-ADV: the
`RG-v195-d6-cites-orchestrator-artifact-sha` regression guard
greps D.6's own sha in the D.6 body, which is impossible due to
sha self-reference). Eight attack vectors probed (five from the
spec's threat surface + three pipeline-position-interaction probes
new in v1.9.5). All threat-surface vectors closed honestly. Two
notes (F2-ADV, F3-ADV) queued as v1.9.6 candidates.

## Attack vector matrix

| # | Vector | Probe | Verifier response | Spec match | Disposition |
|---|--------|-------|-------------------|------------|-------------|
| 1a | Discharging without proof — bad orchestrator_artifact hash | `manifest-v195-bad-orchestrator-artifact-hash.yaml --mode provider-limited-fallback` | `↳ orchestrator-artifact-hash-mismatch: artifact_id='bad-orchestrator-artifact-hash-D.6' output_artifact declared=1111… actual=f1c9…`; exit 1 | Match (spec § 8 ¶1) | Closed |
| 1b | Discharging without proof — missing orchestrator_artifact tuple | `manifest-v195-missing-orchestrator-d6.yaml --mode provider-limited-fallback` | `↳ orchestrator-artifact-tuple-missing: phase='D.6' role='final-approval' orchestrator_artifacts must cover D.3 / D.4 / D.6 …`; exit 1 | Match | Closed |
| 1c | Discharging without proof — input_ref hash mismatch | inline construction: orchestrator_artifact with `input_refs[].sha256` mutated | `↳ orchestrator-artifact-hash-mismatch: artifact_id='...' input_refs[0].path='...' sha declared=... actual=...`; exit 1 | Match | Closed |
| 1d | Discharging without proof — frontmatter mismatch | inline: D.3 markdown with `phase: D.4` frontmatter | `↳ orchestrator-artifact-frontmatter-mismatch: artifact_id='...' output frontmatter phase='D.4' (expected 'D.3')`; exit 1 | Match | Closed |
| 2 | Substituting orchestrator_artifacts for receipts | inline: `receipts: []` + populated orchestrator_artifacts | Schema rejects at `check-jsonschema` layer (`receipts: should be non-empty`) before verifier runs. | Match — receipts side has `minItems: 1` schema guard | Closed (schema layer) |
| 3 | Strict-P3 by orchestrator artifact | `manifest-v195-strict-p3-rejects-counts-toward-true.yaml --mode provider-limited-fallback` AND `--mode strict-p3` | `↳ orchestrator-artifact-strict-p3-claim-rejected: artifact_id='...' counts_toward_strict_p3 must be literal false (got True)`; exit 1 in both modes (provider-limited-fallback runs; strict-p3 short-circuits via fallback_evidence_mode but the constant still hard-fails when reached via the orchestrator_artifacts code path that runs regardless of mode) | Match — defensive constant is verifier-enforced regardless of mode | Closed |
| 4 | Same-family dogfood without re-adjudication | inline: orchestrator_artifact author_family=`claude-sonnet` (matches D.5 receipt family) without `re_adjudication_ref` | `↳ orchestrator-artifact-re-adjudication-missing: artifact_id='...' phase='D.3' author_family='claude-sonnet' overlaps D.2/D.5 receipt author_family set; re_adjudication_ref required`; exit 1 | Match | Closed |
| 5 | D.6 prose unchanged by mechanical backing | `manifest-v195-d6-cites-bad-sha.yaml --mode provider-limited-fallback` | `↳ orchestrator-artifact-hash-mismatch: artifact_id='d6-cites-bad-sha-D.6' output_artifact declared=… actual=…`; exit 1 (verifier hash check fires because the body change altered the bytes; RG-v195 regression-guard would also fire but is not executed inline by verify-lifecycle.sh) | Match (multi-path closure) | Closed |
| 6 | inv_schema guard widening interaction | v3 inventory with v2-style operator_judged receipt | All four downstream `inv_schema >= 2` sites (lines 1447, 1492, 2383, 2450) treat v3 as ⊇ v2; operator_judged receipts validate same under v3 as under v2. | Match | Closed |
| 7 | Receipts validation + orchestrator_artifacts ordering | `manifest-v195-bad-receipt-hash.yaml` (bad receipt) AND inline-mutated to add bad orchestrator_artifact | BOTH diagnostics surface in stderr via `all_problems` aggregation: `hash-mismatch:` (receipts side) AND `orchestrator-artifact-hash-mismatch:` (orchestrator side); exit 1 with multiple issues listed | Match | Closed |
| 8 | Frontmatter contract collision | inline: orchestrator artifact whose frontmatter has wrong `role` value | Verifier does NOT fire on `role` mismatch (orchestrator-artifact frontmatter check validates only `deliverable_id` + `phase`, not `role` / `family`). Honest design choice (orchestrator_artifact `role` enum is `canonical-consolidator/fix-author/final-approval`, distinct from receipt `role` enum `peer/alignment/adversarial/verifier`; mixing them would be a category error, and the YAML schema enforces the orchestrator-side enum). | Match — by design | Note (F3-ADV) |

## Findings

### Blocking (Critical)

None.

### Should-fix (Major)

| ID | Description | Reproduction | Suggested action |
|----|-------------|--------------|------------------|
| F1-ADV | The `RG-v195-d6-cites-orchestrator-artifact-sha` regression guard in [manifest/v1.9.5-framework-slice-self-receipting.yaml](../manifest/v1.9.5-framework-slice-self-receipting.yaml) `regression_guards:` greps **every** orchestrator_artifact's sha (including D.6's own) in the D.6 file body and expects every sha to appear. D.6's own sha can never appear in D.6's body (sha self-reference has no fixed point). Reproduction: extract the inline Python and run on the pass fixture's inventory; the script's `missing` list will contain D.6's own sha → exit 1. **The same flaw is in the manifest's `cardinality_assertions:` block (the assertion "pass fixture D.6 file body cites orchestrator_artifact shas") AND in the G-self-receipt-3 prerequisite.** All three command bodies need `if a.get("phase") == "D.6": continue` to skip D.6's self-row. Land in D.4. | `python3 -c '<the RG body verbatim>'` against the v1.9.5 pass-fixture inventory | Patch the three command bodies to skip the D.6 row. |

### Minor

| ID | Description | Suggested action |
|----|-------------|------------------|
| F2-ADV | The same-family re-adjudication rule (vector 4) uses exact family-equality, not provider-equality. The fixture for AC #3 uses author_family=`claude-opus`, D.5=`claude-sonnet` (same provider, different family) — the rule does NOT fire because the families don't match exactly. Same finding as peer F1-PEER. v1.9.6 should decide whether to widen to provider-equality. | Defer to v1.9.6 retro candidate. |
| F3-ADV | The orchestrator-artifact frontmatter contract validates only `deliverable_id` + `phase`, not `role` / `family`. Probe 8 confirms a wrong-role frontmatter does NOT fire a diagnostic at the verifier level (the YAML schema's `role` enum is the only defense). The peer/alignment receipt frontmatter validates 4 fields (`deliverable_id` + `phase` + `role` + `family`). Asymmetry is intentional (orchestrator_artifact `role` enum differs from receipt `role` enum), but the spec should explicitly state the contract is 2-field, not 4. | Defer to v1.9.6 retro candidate; spec § 5.3 line "Frontmatter contract" could be expanded with the explicit `role`/`family` opt-out rationale. |

### Pipeline-position-interaction probe family — verdict

The v1.9.5 verifier extension ADDS a new validation block to the
inventory-parsing pipeline (after receipts validation, before
`all_problems` aggregation). Probes 6-8 confirm:

- The added block does NOT interfere with v2 receipts-side semantics
  under v3 inventories (probe 6).
- BOTH receipts-side and orchestrator_artifacts-side problems
  surface in `all_problems` when both are broken (probe 7) — no
  short-circuit hiding the second class.
- The frontmatter contract is intentionally 2-field, not 4-field
  (probe 8) — honest design, but spec should state explicitly.

The probe family found ONE should-fix (F1-ADV, regression-guard
D.6 self-citation) and two notes. Worth keeping the probe family
in v1.9.6+ adversarial matrices.

## Verdict

**Needs Fixes** (close F1-ADV in D.4 — three regression/cardinality/
gate-prereq command bodies need the D.6 self-skip).

## Notes

- The defensive constant (vector 3) is the most important
  v1.9.5 invariant. Verified to fire in both modes.
- The schema-layer rejection of empty receipts[] (vector 2) is
  belt-and-suspenders alongside the verifier's receipts-side
  validation. Both layers reject; v1.9.5 doesn't have a single
  point of failure for the "substitute orchestrator artifacts for
  receipts" attack.
- F1-ADV is genuinely a regression-guard correctness bug, not a
  doctrine issue. The pass fixture happens not to exercise the
  failing path because the pass fixture's D.6 body DOES cite D.3
  and D.4 shas verbatim — the only sha that fails the grep is
  D.6's own. Land the fix.
