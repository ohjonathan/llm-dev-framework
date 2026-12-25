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
- OpenCode and GLM support. About 30% of those runs recorded in this repository did not complete.
- All committed review transcripts, plans, trackers and retrospectives.

**Why**
- No project had started a v2 review board since August 2026.
- The evidence outgrew the method: 128 MB of the 143 MB in this repository was review records.
- Boards that approved unanimously still missed serious bugs, several times. An independent reviewer trying to break the change, with a reproduction, caught them.

**Correction to v2.** The v2 roadmap and the July 2026 closure reports call several v2.0.0 slices "strict-P3 certified". Do not rely on that. In at least 26 review files from those slices and the patches that followed, 90% or more of the text was copied from the reviewer's own prompt, which already ended in "Approve".

**Upgrading**
- There is no upgrade path from v2, on purpose. Old manifests and receipts need a v2 tag; `v2.0.4` is the last one.
- This release is tagged `3.0`, without a `v`, so that `scripts/llm-dev update --to latest` in older projects stays on `v2.0.4`.
- Known v2 bug that will not be fixed: from v2.0.1 on, the dispatcher can mistake the framework submodule for your project. Pass `--adopter-root`.

## 2.0.4 and earlier

See [`CHANGELOG.md` at `v2.0.4`](https://github.com/ohjonathan/llm-dev-framework/blob/v2.0.4/CHANGELOG.md).
