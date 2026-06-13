---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.2 Adversarial Re-Review Round 2 - v1-11-1-verifier-correctness

Reviewed `git show 514507f` and `git show a5e36d6`, then ran direct attack inputs against the fixed tree.

## Closure Table

| D.3 ID | Status | Re-run evidence |
|---|---|---|
| D3-1 | closed | Round-1 empty-family reproduction now exits 1 with `B.1 present but hollow for strict-P3`. Fresh attacks also fail closed: whitespace-only family key `"  "` exits 1 with the same hollow diagnostic; YAML null key `~: peer` exits 1; duplicate B.1 entries with only `spec-author` / `product` roles exit 1. A valid family with whitespace-padded role `claude-sonnet: "  peer  "` does not complete; it reaches `status=review_pending` on missing receipt inventory, showing the role is trimmed into the expected receipt set rather than bypassing the phase. |
| D3-2 | closed for `reviewer_family_substitutes` | Round-1 `GPT-4` substitute at `manifest_version: "1.11.1"` now exits 1 with `shares a provider equivalence class`. Fresh substitutes `Gpt-4`, `cOdEx-x`, and `" GPT-4 "` also exit 1 at 1.11.1. The additive-compat WARN path still exits 0 at 1.10.3 for `GPT-4`, `Gpt-4`, and `cOdEx-x`. Unicode lookalike `ＧＰＴ-4` exits 0 because the equivalence table is ASCII-only and the stem falls through as an identity class; I classify that as unknown-vendor behavior, not a demonstrated blocker. |

## Spot Checks

| Check | Evidence |
|---|---|
| malformed `gte:` threshold | `bash scripts/verify-gate-commands.sh --manifest malformed-expect.yaml` exits 1 with `malformed numeric expectation 'gte:'`. |
| A2 diagnostic | Failing substitute output contains `declare a substitute from a different vendor` and does not contain the old `or add a cross_provider_adversarial_passes[] entry` recommendation. |
| pre-A fixture coverage | `bash examples/pre-a-schema-gating-fixture.sh` exits 0 and prints PASS rows for proposal, triage, and validation across missing-at-1.11.1 / missing-at-1.11.0 / present-at-1.11.1. |
| fixture dependency skips | With `PATH=/usr/bin:/bin`, all four v1.11.1 fixtures exit 2 on dependency skip (`p3`, `lifecycle`, `gate-commands`, `pre-a`). |
| full suite | `bash scripts/verify-all.sh` exits 0 with `verify-all: PASSED`. |

## New Findings

### ADV-R2-1 - blocker - `scripts/verify-p3.sh:215` / `scripts/verify-p3.sh:338`

Direct adversarial assignments still use the old case-sensitive, untrimmed `_provider_of()` path. The D.4 normalization closes `reviewer_family_substitutes`, but the direct v1.2+ adversarial-family invariant can still be bypassed with schema-valid case variants.

Attack input, transplanted into the full `manifest/example-manifest.yaml` shape and accepted by `check-jsonschema`:

```yaml
manifest_version: "1.11.1"
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      GPT-4: adversarial
      gemini-cli: alignment
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      claude-opus: alignment
  - phase: D.5
    assignments:
      claude-sonnet: verifier
      gemini-cli: verifier
      claude-opus: verifier
```

Observed behavior:

- `check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml full-direct-gpt-case.yaml` exits 0.
- `bash scripts/verify-p3.sh --manifest full-direct-gpt-case.yaml` exits 0 with `verify-p3: OK`.
- Control input with lowercase `gpt-4: adversarial` in the same slot exits 1 with the expected provider-equivalence diagnostic.
- Minimal direct-assignment probes also show `Gpt-4` and `" gpt-4 "` exit 0.

This is a concrete strict-P3 false pass at the target version: a Codex/OpenAI author can receive an OpenAI-family adversarial reviewer by changing case or padding whitespace in the direct assignment key.

## Verdict

Request changes

D3-1 and the D3-2 substitute path are closed, and the other D.4 spot checks pass. However, ADV-R2-1 is a schema-valid direct `verify-p3.sh` false pass for the same provider-equivalence invariant, so the fixed code still needs another correction before approval.
