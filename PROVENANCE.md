# Provenance

This bundle contains two categories of files:

1. **Normative** — the framework's shipping contract. Adopters copy these
   into their repos and depend on their stability across versions.
2. **Non-normative provenance** — historical artifacts kept in-tree for
   transparency. Adopters do **not** need to carry them; they can be
   deleted from a downstream copy without affecting the framework's
   behavior.

## Normative files

Everything in the bundle EXCEPT the paths listed in the next section:

- `framework.md`, `playbook.md`, `README.md`, `ROADMAP.md`, `CHANGELOG.md`,
  `tokens.md`, `PROVENANCE.md`, `.gitignore`
- `templates/*.md`
- `manifest/*.yaml`, `manifest/generator-spec.md`
- `examples/*.md`
- `scripts/*.sh`

Breaking changes to any normative file bump the bundle major version.

## Non-normative provenance files

These capture how v1.0.0 was built and reviewed. They are useful for
understanding framework decisions but are not part of the contract.

| Path                              | What it is                                                                 |
|-----------------------------------|----------------------------------------------------------------------------|
| `docs/v1-build-plan.md`          | The internal build plan approved before v1.0.0 drafting began.              |
| `review-board/v1.0.0-spec-verdict.md` | Canonical review verdict that triggered the v1.0.0 revision cycle.       |
| `review-board/v1.0.0-review-*.md` | Family verdicts (Claude, Codex, Gemini teams) that fed the canonical verdict. |
| `review-board/_baselines/*.md`   | Baseline comparisons for the review itself.                                 |
| `review-board/v1.0.0-spec-verdict-response.md` | The fix-summary response addressing every blocker (added in the v1.0.0 revision). |
| `review-board/v1.0.0-rereview-dispatch.md` | The focused re-review dispatch run after the revision.                |

**What a downstream adopter does with these.**

- **Keep them if** the adopter wants an audit trail of framework
  decisions, e.g., for a security review or a regulated environment.
- **Delete them if** the adopter wants the minimum bundle. No template
  references them; removing the `docs/` and `review-board/` directories
  does not change any template's behavior.

**What the framework maintainer does with these.**

- Keeps them as part of the repo history.
- Adds new entries (per-minor-version review verdicts, retrospectives)
  as the framework evolves. These land under `review-board/` with a
  version prefix so they are mechanically distinguishable from
  downstream review artifacts produced by deliverables using the
  framework.

## License (placeholder)

No license block is shipped with v1.0.0. Adopters relying on "drop into
any repo" portability should add their own license before publishing
downstream. A license choice for the bundle itself is deferred to v1.1
(see `ROADMAP.md`).
