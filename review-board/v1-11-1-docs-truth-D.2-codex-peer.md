---
phase: "D.2"
role: "peer"
family: "codex"
deliverable_id: "v1-11-1-docs-truth"
status: "completed"
---
# D.2 Peer Review — v1-11-1-docs-truth

## Findings

- **PEER-1** — severity: should-fix; file:line: `framework.md:245`. Evidence: the spec’s AC4 requires ``grep -c 'same-ID rulings agree' framework.md`` to return `1` (`docs/specs/v1.11.1-docs-truth-spec.md:52`), but the implementation wraps the phrase across `framework.md:245` and `framework.md:246`; running that exact command returns `0`. Keep the phrase contiguous or update the spec/manifest gates consistently.

- **PEER-2** — severity: should-fix; file:line: `manifest/lifecycle-receipt-inventory.schema.yaml:206`. Evidence: the new comment says the manifest `role_label` enum has “15 roles”, but `manifest/deliverable-manifest.schema.yaml:152` enumerates 16 roles, ending with `validation-run-author` at `manifest/deliverable-manifest.schema.yaml:170`. For a docs-truth slice, the receipt-enum clarification should not introduce a false count.

- **PEER-3** — severity: nit; file:line: `README.md:83`. Evidence: the section titled “Upgrade an existing adopter to the current release” only points readers to the v1.10 AGY guide at `README.md:90`, while the actual current-release upgrade guide says it walks existing adopters through v1.11.0 at `docs/adopter-v1-11-0-upgrade-guide.md:13`. The v1.11 guide is linked elsewhere, but placing it in the upgrade section would make the collapsed README’s reader flow clearer.

- **PEER-4** — severity: nit; file:line: `playbook.md:1219`. Evidence: the internal link target `../../frameworks/llm-dev-v1/framework.md#p14--model-selection-exclusion-v13` resolves outside this repo to a missing file; the local target exists as `framework.md:636`. This appears pre-existing, but the review focus asked for internal-link validity across changed files.

## Verdict
Request changes
