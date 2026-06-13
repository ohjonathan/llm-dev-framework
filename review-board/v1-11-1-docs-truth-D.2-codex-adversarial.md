---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-docs-truth"
status: "completed"
---

# D.2 Adversarial Review — v1-11-1-docs-truth

## Findings

### ADV-1 — should-fix — README.md:27

The release-status block names a framework-slice status string that the lifecycle verifier does not emit: `framework_lifecycle_complete; strict P3 not certified`.

Concrete evidence: `rg -n 'framework_lifecycle_complete' scripts manifest/lifecycle-receipt-inventory.schema.yaml manifest/deliverable-manifest.schema.yaml framework.md playbook.md README.md CHANGELOG.md` finds the string only in the changed README lines, not in the verifier or schemas. The actual lifecycle statuses are documented/emitted by `scripts/verify-lifecycle.sh`: `strict_p3_review_complete`, `provider_limited_fallback_complete`, and `operator_judged_fallback_complete` (`scripts/verify-lifecycle.sh:46`, `scripts/verify-lifecycle.sh:3938`, `scripts/verify-lifecycle.sh:3940`, `scripts/verify-lifecycle.sh:3954`). The same playbook section for framework-slice self-receipting says the clean fallback path exits `provider_limited_fallback_complete` (`playbook.md:1879`).

### ADV-2 — should-fix — README.md:103

The README says the deliverable manifest schema contains “additive optional fields through v1.11.1,” but v1.11.1 also adds version-gated required artifact fields for `pre_a` manifests.

Concrete evidence: `manifest/deliverable-manifest.schema.yaml:2389` describes “v1.11.1 — pre-A artifact cross-field gating,” and the schema requires `artifacts.proposal_verdict`, `artifacts.triage_report`, or `artifacts.validation_run_report` for v1.11.1+ manifests with the matching `pre_a.entry` (`manifest/deliverable-manifest.schema.yaml:2399`, `manifest/deliverable-manifest.schema.yaml:2414`, `manifest/deliverable-manifest.schema.yaml:2429`). Direct run evidence: `bash examples/pre-a-schema-gating-fixture.sh` reports `1.11.1 + pre_a proposal without its artifact is rejected`, while the same shape stamped `1.11.0` still validates.

### ADV-3 — should-fix — playbook.md:1069

The new receipt-bound dispatch paragraph overstates wrapper enforcement for template provenance. It says `--template-version` is a “semver from the template's frontmatter” and that “Each of these is enforced with a fail-fast diagnostic,” but the wrapper only checks that `--template-id` and `--template-version` are non-empty.

Concrete evidence: argument validation only tests presence for `--template-id` and `--template-version` (`scripts/dispatch-family-review.sh:337`, `scripts/dispatch-family-review.sh:339`, `scripts/dispatch-family-review.sh:341`); the receipt schema also uses only `minLength: 1` for `template_version` (`manifest/lifecycle-receipt-inventory.schema.yaml:244`). Direct run evidence: invoking `dispatch-family-review.sh` with `--template-id not-a-template --template-version not-semver` proceeded past receipt-flag validation and failed later on the test binary allowlist, not with a template-id/version diagnostic. The duplicate-round `--round` guard is also not fail-fast: it runs during receipt append after completed dispatch (`scripts/dispatch-family-review.sh:3724`, `scripts/dispatch-family-review.sh:4040`).

### ADV-4 — nit — tokens.md:44

The tokens grammar paragraph says “~35 such bare references exist across shipped templates,” but the checked repository has materially more.

Concrete evidence: counting bare `<NAME>` references in `templates/*.md` whose base token is declared as `<TOKEN[]>` or `<TOKEN:LIST>` in `tokens.md` produced 58 references across 20 templates. `bash scripts/verify-tokens.sh` still passes because the verifier really does normalize `[]`, `:LIST`, and `?` suffixes on both used and defined tokens (`scripts/verify-tokens.sh:67`, `scripts/verify-tokens.sh:76`); only the count is stale.

## Verdict

Request changes
