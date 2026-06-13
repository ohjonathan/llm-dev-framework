---
phase: "D.4"
role: "fix-author"
family: "claude"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.4 Fix Summary — v1-11-1-verifier-correctness

Fix round for the D.3 canonical verdict
(`review-board/v1-11-1-verifier-correctness-D.3-verdict.md`,
Request changes, blockers D3-1 + D3-2). All six findings addressed in
this round; nothing queued.

| D.3 ID | Source | Fix | Where | Regression pin |
|---|---|---|---|---|
| D3-1 (blocker) | ADV-1 | `_engineering_role_present()` now requires a NON-EMPTY family key alongside the engineering role, so `{"": peer}` no longer satisfies the hollow-phase guard. | `scripts/verify-lifecycle.sh` (v171 branch) | `examples/lifecycle-hollow-phase-fixture.sh` case 5 (empty-family role → exit 1 + hollow diagnostic) |
| D3-2 (blocker) | ADV-2 | Equivalence comparison normalizes stems (strip + lowercase) before the table lookup; `GPT-4` now resolves to class `openai`. The literal comparison stays case-sensitive on purpose — it fails at ≥ 1.2.0 and normalizing it would be an ungated tightening; normalization lives only on the version-gated equivalence path. | `scripts/verify-p3.sh` substitute block | `examples/p3-substitute-equivalence-fixture.sh` case 4 (`GPT-4` @1.11.1 → exit 1) |
| D3-3 (should-fix) | PEER-1 / ALIGN-1 | A7 fixture parameterized across all three pre-A entries; each of proposal/triage/validation pins reject-at-1.11.1-missing / accept-at-1.11.0-missing / accept-at-1.11.1-present (9 assertions). | `examples/pre-a-schema-gating-fixture.sh` | the fixture itself |
| D3-4 (should-fix) | PEER-2 | The A2 FAIL message no longer recommends `cross_provider_adversarial_passes[]`; it now says to declare a different-vendor substitute and notes the waiver applies to direct adversarial assignments only. | `scripts/verify-p3.sh` | message asserted via fixture case 1 grep |
| D3-5 (should-fix) | ADV-3 | `gte:/lte:/eq:` thresholds are validated as integers; a malformed threshold (`gte:`) fails closed with a `malformed numeric expectation` diagnostic instead of coercing to 0. | `scripts/verify-gate-commands.sh` | `examples/gate-commands-strict-fixture.sh` case 4 |
| D3-6 (nit) | PEER-3 | All four v1.11.1 fixtures exit 2 on dependency-skip so the `verify-all.sh` ledger records skips instead of passes. | the four fixture files | suite ledger behavior |

## Verification after fixes

- All four fixtures pass standalone: 22 assertions total (4 + 4 + 5 + 9).
- `bash scripts/verify-all.sh` exits 0 end-to-end.
- shellcheck clean on every touched script and fixture.

## Round 2 (ADV-R2-1)

The round-2 adversarial re-review
(`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r2.md`)
confirmed D3-1 and the D3-2 substitute path closed, and escalated one
new blocker:

| ID | Fix | Where | Regression pin |
|---|---|---|---|
| ADV-R2-1 (blocker) | The DIRECT v1.2+ adversarial-family invariant and the `cross_provider_adversarial_passes` provider check now use `_same_provider_versioned()`: the historical case-sensitive comparison first, then (at manifest_version ≥ 1.11.1 only) the normalized strip+lowercase comparison. `GPT-4: adversarial` against a codex author fails at 1.11.1; the identical manifest at 1.10.3 keeps its historical pass bit-for-bit. | `scripts/verify-p3.sh` (v1.2.0+ block) | `examples/p3-substitute-equivalence-fixture.sh` case 5 (both directions) |

Deliberate asymmetry, recorded: the direct path gets no sub-1.11.1 WARN
(unlike the substitute path) — direct case-variant families are
authoring typos at rest in historical manifests, and warning on them
would be retroactive noise; the substitute WARN exists because
substitutes are forward-looking declarations.

Unicode-lookalike stems (e.g. fullwidth `ＧＰＴ`) remain identity-class
unknown vendors per the round-2 ruling (unknown-vendor behavior, not a
demonstrated bypass); queued as a v1.12.0 `_lib` consolidation note.

## Round 3 (ADV-R3-1)

The round-3 closure check
(`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r3.md`)
confirmed ADV-R2-1 closed (including author-side case variants,
waiver-provider case variants, and escape-hatch interaction) and
escalated one new blocker:

| ID | Fix | Where | Regression pin |
|---|---|---|---|
| ADV-R3-1 (blocker) | `_norm_provider_stem()` / `_norm_stem()` now remove ALL whitespace before stem extraction — `"gpt -4"` used to normalize to stem `"gpt "` (trailing space), miss the equivalence table, and bypass the ≥ 1.11.1 gate. No legitimate family name contains whitespace; collapsing it cannot misclassify a real vendor. Compat probe: a 1.10.3 manifest with the same whitespace variant passes identically before and after the fix (the normalized path stays gated). | `scripts/verify-p3.sh` | `examples/p3-substitute-equivalence-fixture.sh` case 6 (adversarial-side and author-side whitespace variants) |

## Verdict

Concur

All D.3 findings plus escalations ADV-R2-1 and ADV-R3-1 fixed; round-4
adversarial closure check requested before D.6.
