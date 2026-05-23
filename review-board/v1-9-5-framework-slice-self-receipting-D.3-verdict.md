---
id: v1-9-5-framework-slice-self-receipting-D.3-verdict
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.3
role: canonical-consolidator
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.5
---

# D.3 canonical verdict — v1.9.5 framework-slice self-receipting

## Input verdicts

| Phase | Role | Family | Path |
|-------|------|--------|------|
| D.2 | peer | codex (operator-executed) | [review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-peer.md](v1-9-5-framework-slice-self-receipting-D.2-codex-peer.md) |
| D.2 | alignment | codex (operator-executed) | [review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-alignment.md](v1-9-5-framework-slice-self-receipting-D.2-codex-alignment.md) |
| D.2 | adversarial | codex (operator-executed) | [review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-adversarial.md](v1-9-5-framework-slice-self-receipting-D.2-codex-adversarial.md) |

## Verdict tabulation

| Lens | Verdict | Blockers | Should-fix | Minor |
|------|---------|----------|------------|-------|
| Peer | Approve | 0 | 0 | 3 (F1-PEER, F2-PEER, F3-PEER) |
| Alignment | Approve | 0 | 0 | 2 (F1-ALIGN, F2-ALIGN) |
| Adversarial | Needs Fixes | 0 | 1 (F1-ADV) | 2 (F2-ADV, F3-ADV) |

**Canonical verdict: Needs Fixes (one should-fix to close in D.4).**

## Consolidated findings

### Must close in D.4 (single should-fix from adversarial)

**F1-ADV / F2-PEER (same root):** Three command bodies in
[`manifest/v1.9.5-framework-slice-self-receipting.yaml`](../manifest/v1.9.5-framework-slice-self-receipting.yaml)
grep every orchestrator_artifact's `output_artifact_sha256`
(including D.6's own) inside the D.6 file body. D.6's own sha can
never appear in D.6's body (sha self-reference has no fixed point).
The pass-fixture's D.6 body correctly cites D.3 + D.4 shas; the
"missing" entry is always D.6's own. Currently latent (no script
in `scripts/` invokes `regression_guards:` directly, so verify-all
still PASSES), but the cardinality_assertion + regression_guard +
gate_prerequisite all promise a mechanical check that is broken.

Three call sites to patch:
1. `cardinality_assertions:` — "pass fixture D.6 file body cites orchestrator_artifact shas"
2. `regression_guards:` — `RG-v195-d6-cites-orchestrator-artifact-sha`
3. `gate_prerequisites:` — `G-self-receipt-3`

Fix in all three: add `if a.get("phase") == "D.6": continue` (or
equivalent list comprehension filter) so D.6's self-row is excluded
from the grep. Verification post-fix: run each command body
manually; all three exit 0.

Reproduction (current bug):

```bash
python3 -c "
import yaml, sys
inv = yaml.safe_load(open('examples/v1_9_5-self-receipting-fixtures/receipts-v195-self-receipted-pass.yaml'))
oas = inv.get('orchestrator_artifacts', [])
d6 = [a for a in oas if a.get('phase') == 'D.6'][0]
body = open(d6['output_artifact_path']).read()
shas = [a['output_artifact_sha256'].replace('sha256:','') for a in oas]
missing = [s for s in shas if s not in body]
sys.exit(0 if not missing else 1)
"
echo \$?    # prints 1 (bug)
```

### Deferred to v1.9.5 retro / v1.9.6 candidates (minor findings)

| ID | Lens | Description | Disposition |
|----|------|-------------|-------------|
| F1-PEER / F2-ADV | peer + adv | Same-family re-adjudication rule uses family-equality, not provider-equality. The fixture's claude-opus author + claude-sonnet D.5 does NOT trigger the rule. May be too narrow. | v1.9.6 retro — decide whether to widen to `same_provider()`. |
| F3-PEER | peer | `--allow-warn` + v3 + legacy v1.5.1 `p3_exception` compat fixture deferred. No regression mechanically proven for v1.9.5 schema bump on the strict-P3 `--allow-warn` path. | Already deferred to v1.9.6 in plan. Note in retro. |
| F1-ALIGN | alignment | `re_adjudication_queue: []` empty at Phase 0; populated at D.5/D.6 if dogfooding. Honest deferral. | None — land as-is. |
| F2-ALIGN | alignment | Codify "supersedes / defers-to" section in templates 07/08 (v1.9.4 retro item #6 carry-forward). | Defer to v1.9.6 (already noted in spec § 11). |
| F3-ADV | adversarial | Orchestrator-artifact frontmatter contract validates `deliverable_id` + `phase` only (not `role`/`family`). Spec should make the 2-field contract explicit (currently spec § 5.3 reads as if all 4 fields are validated). | Spec doc-only tweak; defer to v1.9.6 or land at D.4 if trivial. |

## D.4 action list

1. Patch the three command bodies in `manifest/v1.9.5-framework-slice-self-receipting.yaml` to skip the D.6 self-row in the grep (F1-ADV / F2-PEER).
2. Validate each patched command body manually returns exit 0.
3. Re-run `bash scripts/verify-all.sh` to confirm no regression.
4. Re-run `bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml` to confirm the manifest still validates after the edit.
5. (Optional) Update spec § 5.3 to explicitly state the
   orchestrator-artifact frontmatter contract is `deliverable_id` +
   `phase` only (F3-ADV doc clarification) — judgment call; if
   trivial, land; otherwise defer.

## Notes

- All three D.2 lenses were operator-executed under the v1.9.4 host-
  classifier carryover. Each verdict carries the explicit caveat in
  frontmatter and references the raw codex prompt at
  `.scratch-v1-9-5/d2-*-prompt.md`. The pattern is honest under
  `recommendation_only` merge authority; cross-family rerun is
  queued via re-adjudication to v1.9.6.
- No blockers surfaced. The verifier extension and the eight-fixture
  suite are technically sound. The single should-fix is a latent
  regression-guard correctness issue that does not currently break
  verify-all but would mislead any future consumer of
  `regression_guards:`.
