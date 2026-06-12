---
phase: "D.5"
role: "verifier"
family: "gemini"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---

# D.5 Verification — v1-11-1-verifier-correctness

## AC-1: P3 substitute equivalence
verified-static
The equivalence-class comparison for substitutes is implemented in `scripts/verify-p3.sh:600-651`, gated by `manifest_version >= 1.11.1`. The implementation uses the `_equivalence_class` helper (defined at `scripts/verify-p3.sh:233`) which maps both `gpt` and `codex` stems to the `openai` equivalence class. `examples/p3-substitute-equivalence-fixture.sh:62-107` confirms that `gpt-4` vs `codex-cli` fails at version 1.11.1 and warns at 1.10.3.

## AC-2: Gate commands strictness
verified-static
`scripts/verify-gate-commands.sh:64` now sets `set -euo pipefail`. Malformed YAML extraction is handled by explicit exit code 2 at `scripts/verify-gate-commands.sh:145` and `175`. Large regex gates are protected from SIGPIPE via `grep -cE` at `scripts/verify-gate-commands.sh:305-316`. `examples/gate-commands-strict-fixture.sh:40-114` asserts these behaviors, including a 264KB regex gate pass and exit-2 on malformed YAML.

## AC-3: Hollow phase detection
verified-static
`scripts/verify-lifecycle.sh:1421-1498` implements the "present but hollow" check for manifests >= 1.7.1, using `_engineering_role_present` to detect phases with no non-author engineering assignments. `examples/lifecycle-hollow-phase-fixture.sh:69-145` verifies that hollow B.1/D.2 fail closed with named diagnostics for version 1.7.1, while version 1.7.0 remains on the legacy path.

## AC-4: Schema gating
verified-static
`manifest/deliverable-manifest.schema.yaml:2419-2462` implements `allOf` blocks that require `proposal_verdict`, `triage_report`, or `validation_run_report` when the corresponding `pre_a.entry` is present, version-gated to exclude versions below 1.11.1. `examples/pre-a-schema-gating-fixture.sh:84-111` confirms rejection for missing fields at 1.11.1 and acceptance at 1.11.0.

## AC-5: End-to-end verification
verified-static
`scripts/verify-all.sh:979-994` includes the v1.11.1 fixture loop. The script executes 23 primary checks defined in the `checks` array (lines 53-75) plus multiple fixture loops, totaling ~113 fixture invocations.

## Regression Risk
The introduction of `set -euo pipefail` in `verify-gate-commands.sh` is mitigated by the use of `|| exit_code=$?` and `grep -cE`, as verified by the large-regex and expected-fail fixtures. All new enforcement logic in `verify-p3.sh`, `verify-lifecycle.sh`, and the manifest schema is version-gated, preserving backward compatibility for existing manifests.

## Verdict
Approve
The implementation satisfies all five acceptance criteria through version-gated enforcement and improved script robustness. Static inspection of the `v1.11.1` fixtures confirms they cover the required failure and pass conditions across manifest versions.
