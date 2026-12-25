# Changelog

## 3.0

A restart. The review method stays; the machinery around it is gone.

**Added**
- `METHOD.md`, one page, replacing `framework.md` and `playbook.md`.
- Five prompts, replacing 25 templates.
- `bin/xreview`, replacing the dispatcher and verifiers. It reviews one exact commit in a throwaway copy, refuses reviewers from the author's vendor, and treats a missing verdict as a failure.
- One CI job, and it can fail. The old one reported success while the suite was failing.

**Removed**
- Manifests, receipts, lifecycle and strict-P3 certification, spend ledgers, run state, route profiles, the installer and the `scripts/llm-dev` wrapper.
- OpenCode and GLM support. Between 40% and 50% of those runs did not complete.
- All committed review transcripts, plans, trackers and retrospectives.

**Why**
- No project had used the v2 review process since August 2026.
- In the largest project using it, review paperwork outweighed product code by about 18 lines to 1.
- Boards that approved unanimously still missed serious bugs, several times. An independent reviewer trying to break the change, with a reproduction, caught them.

**Correction to earlier entries.** The v2.0.0 changelog and roadmap said several slices reached strict three-vendor certification. Do not rely on that. In 28 review files from that period, at least 90% of the text was copied from the reviewer's own prompt, which already ended in "Approve".

**Upgrading**
- There is no upgrade path from v2, on purpose. Old manifests and receipts need a v2 tag; `v2.0.4` is the last one.
- This release is tagged `3.0`, without a `v`, so that `scripts/llm-dev update --to latest` in older projects stays on `v2.0.4`.
- Known v2 bug that will not be fixed: from v2.0.1 on, the dispatcher can mistake the framework submodule for your project. Pass `--adopter-root`.

## 2.0.4 and earlier

See [`CHANGELOG.md` at `v2.0.4`](https://github.com/ohjonathan/llm-dev-framework/blob/v2.0.4/CHANGELOG.md).
