---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.2 Adversarial Closure Check Round 3 - v1-11-1-verifier-correctness

## ADV-R2-1 Closure

ADV-R2-1 is closed for the exact Round 2 reproduction.

Reviewed `review-board/v1-11-1-verifier-correctness-D.4-fix-summary.md` Round 2 and the latest `scripts/verify-p3.sh` commit from `git log -2 --oneline -- scripts/verify-p3.sh`: `bbcd41b v1.11.1 R1 D.4 round 2: close ADV-R2-1 direct-assignment equivalence bypass`. `git show bbcd41b -- scripts/verify-p3.sh` adds `_same_provider_versioned()` at `scripts/verify-p3.sh:258`, then routes the escape-hatch provider check through it at `scripts/verify-p3.sh:311` and the direct adversarial assignment check through it at `scripts/verify-p3.sh:365`.

Round 2 reproduction attack input, in a schema-valid manifest based on `manifest/example-manifest.yaml` with unrelated substitutes and the example waiver removed:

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
```

Re-run evidence:

| Case | Schema | `verify-p3.sh` | Observed behavior |
|---|---:|---:|---|
| `GPT-4: adversarial` vs `codex-cli` author at `manifest_version: "1.11.1"` | 0 | 1 | Fails with the v1.2 adversarial-family/provider-equivalence diagnostic, including `codex and gpt ... share provider openai`. |
| Identical manifest with only `manifest_version: "1.10.3"` changed | 0 | 0 | Passes with `verify-p3: OK`, preserving additive compatibility. |

Additional requested probes at `manifest_version: "1.11.1"`:

| Probe | Attack input | Observed behavior |
|---|---|---|
| Whole-key whitespace-padded direct family | `" gpt-4 ": adversarial` vs `codex-cli: spec-author` | Schema 0; exits 1 with the equivalence diagnostic. |
| Mixed-case author family | `CODEX-cli: spec-author` plus `gpt-4: adversarial` | Schema 0; exits 1 with the equivalence diagnostic. |
| Case variant in `cross_provider_adversarial_passes[].provider` | `family: GPT-4`, `provider: GPT` against `codex-cli` author | Schema 0; exits 1 at the waiver provider check with a same-provider/equivalence diagnostic. |
| Escape-hatch interaction | `gpt-4: adversarial` plus valid `cross_provider_adversarial_passes[]` using `family: mistral-large`, `provider: mistral`, and a referenced verdict-presence artifact path | Schema 0; exits 0 with `verify-p3: OK`, so a valid cross-vendor waiver still authorizes advisory same-provider adversarial at 1.11.1. |

Verification suite evidence:

| Command | Result |
|---|---|
| `bash examples/p3-substitute-equivalence-fixture.sh` | Exit 0; `p3-substitute-equivalence-fixture: PASS`. |
| `bash scripts/verify-all.sh` | Exit 0; `verify-all: PASSED`. |

## New Findings

### ADV-R3-1 - blocker - `scripts/verify-p3.sh:253` / `scripts/verify-p3.sh:365`

`_norm_provider_stem()` strips the whole family string before splitting on `-`, but it does not strip the extracted provider stem after the split. A schema-valid direct assignment can therefore place whitespace immediately before the first hyphen and bypass the normalized provider-equivalence check at 1.11.1.

Attack input:

```yaml
manifest_version: "1.11.1"
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      "gpt -4": adversarial
      gemini-cli: alignment
```

Observed behavior:

- `check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml <manifest>` exits 0.
- `bash scripts/verify-p3.sh --manifest <manifest>` exits 0 with `verify-p3: OK`.
- The analogous author-side variant also bypasses: `"codex -cli": spec-author` plus `gpt-4: adversarial` exits 0 at 1.11.1.

This is a fresh schema-valid false pass for the same v1.2+ provider-equivalence invariant: the normalized comparison should treat `gpt ` and `codex ` provider stems as padded `gpt` / `codex`, or the schema should reject family keys with whitespace around the provider delimiter.

## Verdict

Request changes

The exact ADV-R2-1 case is closed and the required fixture/full-suite checks pass. However, ADV-R3-1 demonstrates a new 1.11.1 direct-assignment false pass in the same `_same_provider_versioned()` path, so the closure is not approval-ready.
