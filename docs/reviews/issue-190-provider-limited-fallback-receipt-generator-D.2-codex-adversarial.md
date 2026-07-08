---
id: issue-190-provider-limited-fallback-receipt-generator-D.2-codex-adversarial
phase: D.2
role: adversarial
family: codex
status: completed
---

## Findings

### P1 — Generated fallback can self-satisfy the zero-attempt guard
`scripts/llm-dev:1126` creates a synthetic failed `external-cli` attempt when `--from-failed-dispatch` is omitted, and `scripts/verify-lifecycle.sh:1534` treats any phase row with `dispatch_method in ["agy", "external-api", "external-cli"]` as a legitimate attempt. The generated fixture demonstrates this exact path in `examples/v1_8-fallback-fixtures/generated/.../dispatch-result.yaml:1`. This turns the v1.10.1 zero-attempt guard into a label check and lets the generator manufacture the evidence it is supposed to prove. The spec also codifies this bypass at `docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:103`.

### P1 — `--from-failed-dispatch` does not prove or preserve a failed dispatch
`find_failed_row` only checks dispatch id/family/role/phase (`scripts/llm-dev:987`) and accepts rows with `status: completed` or `exit_code: 0`. Then the generated attempt row overwrites `artifact_path` and `artifact_sha256` with blockage evidence instead of preserving the supplied row (`scripts/llm-dev:1133`). This contradicts the spec’s “copy artifact path/hash” contract at `docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:114` and can launder an unrelated/successful row into fallback provenance.

### P2 — Required scope gate fails as declared
The manifest gate command at `manifests/issue-190-provider-limited-fallback-receipt-generator.yaml:176` omits the required `--base <git-ref>`. `scripts/verify-changed-path-scope.sh:34` requires it, and running the command as written exits 64 with usage. This means `G-scope-1` cannot pass in the current manifest.

### P2 — Provider-scoped blockage lookup drifts from verifier semantics
The generator uses a local `provider_stem(fam) = fam.split("-", 1)[0]` and only accepts provider entries where `provider in {family, stem}` or `affected_families` names the family (`scripts/llm-dev:956`, `scripts/llm-dev:977`). The verifier/spec also accept vendor equivalence class refs such as `openai` for `codex` even without `affected_families` (`docs/specs/v1.8-provider-limited-fallback-spec.md:199`). Schema text says `affected_families[]` is optional for provider blockages (`manifest/deliverable-manifest.schema.yaml:1847`). The new command will reject valid verifier-supported provider-scoped declarations.

### P3 — Failure paths can still write partial artifacts
The command writes the fallback artifact before acquiring the inventory lock and before checking inventory deliverable id, receipt list shape, or duplicate tuple (`scripts/llm-dev:1105`, checks start at `scripts/llm-dev:1211`). Duplicate or inventory-mismatch failures should be side-effect free; today they can leave or overwrite generated artifacts despite reporting failure.

## Test Coverage

The new fixture runner covers positive generation, missing blockage, strict request refusal, tampered manifest evidence, and mutated disclosure hash (`examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh:23`). Missing negative coverage: zero-attempt self-grant, `--from-failed-dispatch` with completed/nonfailed rows, preservation of failed-row artifact hashes, provider-scoped blockage without `affected_families`, duplicate receipt side effects, and the manifest gate command itself.

## Verdict

request-changes