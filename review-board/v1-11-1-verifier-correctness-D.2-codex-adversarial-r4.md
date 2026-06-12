---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.2 Adversarial Closure Check Round 4 - v1-11-1-verifier-correctness

## ADV-R3-1 Closure

ADV-R3-1 is closed for the round-3 reproductions.

Reviewed latest `scripts/verify-p3.sh` touch: `9da78c7 v1.11.1 R1 D.4 round 3: close ADV-R3-1 whitespace-stem-padding bypass`. The fix removes all whitespace before normalized stem extraction in `_norm_provider_stem()` at `scripts/verify-p3.sh:253` and `_norm_stem()` at `scripts/verify-p3.sh:648`.

Re-run evidence:

| Case | Attack input | Schema | `verify-p3.sh` | Observed behavior |
|---|---|---:|---:|---|
| ADV-R3-1 adversarial-side, `manifest_version: "1.11.1"` | `codex-cli: spec-author` with `"gpt -4": adversarial` | 0 | 1 | Fails with the v1.2 adversarial-family/provider-equivalence diagnostic. |
| ADV-R3-1 author-side, `manifest_version: "1.11.1"` | `"codex -cli": spec-author` with `gpt-4: adversarial` | 0 | 1 | Fails with the v1.2 adversarial-family/provider-equivalence diagnostic. |
| Additive compat, `manifest_version: "1.10.3"` | `codex-cli: spec-author` with `"gpt -4": adversarial` | 0 | 0 | Passes with `verify-p3: OK`, preserving the gated historical behavior. |

Additional schema-valid whitespace probes at `manifest_version: "1.11.1"` found no fresh bypass:

| Probe | Attack input | Schema | `verify-p3.sh` | Observed behavior |
|---|---|---:|---:|---|
| Interior provider whitespace | `g p t-4: adversarial` against `codex-cli` author | 0 | 1 | Collapsed normalization catches OpenAI equivalence. |
| Tabs around provider hyphen | `"gpt\t-\t4": adversarial` against `codex-cli` author | 0 | 1 | Collapsed normalization catches OpenAI equivalence. |
| Author interior whitespace | `"co dex-cli": spec-author` with `gpt-4: adversarial` | 0 | 1 | Collapsed normalization catches OpenAI equivalence. |
| Substitute path | `reviewer_family_substitutes[].substitute: "g p t-4"` against `codex-cli` author | 0 | 1 | `_norm_stem()` catches OpenAI equivalence. |
| Escape-hatch provider path | `cross_provider_adversarial_passes[].provider: "g p t"` with `family: "g p t-4"` against `codex-cli` author | 0 | 1 | `_same_provider_versioned()` rejects same-provider waiver provider. |

Verification suite evidence:

| Command | Result |
|---|---|
| `bash examples/p3-substitute-equivalence-fixture.sh` | Exit 0; 8 assertions pass; `p3-substitute-equivalence-fixture: PASS`. |
| `bash scripts/verify-all.sh` | Exit 0; `verify-all: PASSED`. |

## New Findings

No new demonstrated findings.

## Verdict

Approve

ADV-R3-1 is closed. The exact round-3 adversarial-side and author-side whitespace reproductions now fail at 1.11.1, the requested 1.10.3 compatibility case still passes, additional schema-valid whitespace probes did not produce a known-vendor bypass, and both requested verification commands pass.
