---
id: v1-9-5-framework-slice-self-receipting-D.4-fix-summary
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.4
role: fix-author
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.5
---

# D.4 fix summary — v1.9.5 framework-slice self-receipting

## Findings closed

| ID | Source | Disposition |
|----|--------|-------------|
| F1-ADV / F2-PEER (same root) | D.2 adversarial + peer | **CLOSED** — three command bodies patched to skip D.6 self-row. |

## Patch summary

### Patch 1: `manifest/v1.9.5-framework-slice-self-receipting.yaml` — three command bodies

All three command bodies that grep orchestrator_artifact shas inside
the D.6 file body now exclude D.6's own self-row from the grep, with
an inline comment naming the fix:

```python
# D.4 F1-ADV fix: skip D.6's own self-row from the grep —
# sha self-reference has no fixed point so D.6 cannot cite
# its own sha in its own body.
shas = [a["output_artifact_sha256"].replace("sha256:", "")
        for a in oas if a.get("phase") != "D.6"]
```

Patched call sites:

1. `cardinality_assertions:` — "pass fixture D.6 file body cites orchestrator_artifact shas"
2. `regression_guards:` — `RG-v195-d6-cites-orchestrator-artifact-sha`
3. `gate_prerequisites:` — `G-self-receipt-3`

### Verification — each patched command body now exits 0

| Site | Pre-fix exit | Post-fix exit |
|------|--------------|---------------|
| `cardinality_assertions:` (pass-fixture D.6 body cites shas) | 1 | 0 |
| `regression_guards:` `RG-v195-d6-cites-orchestrator-artifact-sha` | 1 | 0 |
| `gate_prerequisites:` `G-self-receipt-3` | 1 | 0 |

### Verification — no regression

| Gate | Pre-fix | Post-fix |
|------|---------|----------|
| `bash scripts/verify-all.sh` | `verify-all: PASSED` | `verify-all: PASSED` |
| `bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml` | `OK (1 manifests validated)` | `OK (1 manifests validated)` |
| `bash scripts/verify-version-bump.sh` | OK | OK |
| `git diff --check` | (clean) | (clean) |

## Findings deferred (NOT closed in D.4)

Per the D.3 verdict's deferred-findings table, the following remain
deferred to v1.9.6 / v1.9.5 retro:

- **F1-PEER / F2-ADV** — same-family re-adjudication rule uses family-equality, not provider-equality. v1.9.6 retro candidate.
- **F3-PEER** — `--allow-warn` + v3 + legacy `p3_exception` compat fixture deferred (already noted in plan).
- **F1-ALIGN** — empty `re_adjudication_queue: []` at Phase 0 is the honest deferral pattern (queue populated at D.5/D.6 only if slice dogfoods).
- **F2-ALIGN** — codify "supersedes / defers-to" section in templates 07/08 (v1.9.4 retro item #6 carry-forward).
- **F3-ADV** — spec § 5.3 could explicitly state the orchestrator-artifact frontmatter contract is 2-field (`deliverable_id` + `phase`), not 4-field. Doc tweak, deferred.

## Templates / live docs / spec — not touched by D.4

The D.4 patch is purely a manifest-side correction to three command
bodies that were latent (no script in `scripts/` invokes
`regression_guards:` directly, so verify-all was already passing).
Templates 05/07/08/15 are unchanged. The spec at
`docs/specs/v1.9.5-framework-slice-self-receipting-spec.md` is
unchanged. `framework.md`, `playbook.md`, `README.md`, `CHANGELOG.md`,
`ROADMAP.md` are unchanged.

## D.5 reproduce-pre-fix hand-off

The D.5 verifier MUST:

1. Reproduce F1-ADV pre-fix by reverting the three command bodies to
   the pre-D.4 form (drop the `if a.get("phase") != "D.6"` filter)
   and running each command body — all three should exit 1.
2. Confirm post-fix (D.4 HEAD) all three exit 0.
3. Confirm `verify-all.sh` PASSES end-to-end post-fix.
4. Confirm strict-P3 regression (issue-5) still passes.
5. Document the operator-judged caveat (D.5 family is claude, same
   as the orchestrator author family — re-adjudication queue entry
   `ra-v195-claude-self-d5-verifier` recorded in v1.9.5 retro
   "Deferred follow-ups" section).
