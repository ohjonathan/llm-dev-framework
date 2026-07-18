---
id: v2-artifact-library
type: reference
status: active
slice: V2-I95
depends_on:
  - v2-artifact-library-proposal
---

# Artifact Library

The Artifact Library is a versioned collection of thin, reusable **artifact
accelerators** — templates that turn already-known context into a repeatable
artifact shape for repetitive model-authored outputs. Accelerators save model
attention, reduce handoff drift, and make maintainer-facing artifacts more
consistent.

The library is **non-gating**. It is *not* part of the strict-P3 certification
core. Certification still comes from lifecycle evidence and verifiers, not from
adapter prose. This index is the canonical usage contract for everything under
`templates/artifacts/`.

Canonical proposal: [`docs/v2/artifact-library-proposal.md`](./artifact-library-proposal.md)
(slice `V2-I95`).

## What an artifact accelerator is

An artifact accelerator is a versioned, `lifecycle_effect: none` template that
reshapes context that already exists into a consistent artifact.

An accelerator **MAY**:

- organize, summarize, and adapt existing evidence;
- link to canonical lifecycle artifacts, tests, issues, commits, and review
  outputs;
- standardize maintainer-facing prose for common workflow surfaces.

An accelerator **MUST NOT**:

- create evidence;
- certify review;
- change verdict semantics;
- add lifecycle phases or gates;
- authorize release actions;
- claim strict-P3 evidence, strict-P3 certification, or merge readiness.

The boundary is load-bearing: **accelerators sit around the framework, not inside
its certification predicate.** Completing an accelerator never upgrades evidence,
certifies a review, closes an issue, or grants merge, tag, or release authority —
those remain lifecycle-owned and maintainer-owned actions. When you fill an
accelerator, cite canonical sources rather than restating them as new evidence,
and state any held, incomplete, skipped, or unavailable evidence truthfully.

## Metadata contract

Every accelerator under `templates/artifacts/` declares this frontmatter:

```yaml
id: <stable token, equal to the filename stem>
version: <semver>
category: <github-adapter | docs-adapter | evidence-adapter | maintainer-handoff>
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs: []
may_reference: []
must_not_claim: []
```

- `lifecycle_effect: none` is **mandatory**. An accelerator with any other
  lifecycle effect is not an accelerator and must be proposed as lifecycle
  doctrine through the existing template process.
- `evidence_effect: none` and `strict_p3_evidence: false` state, in metadata, that
  the accelerator neither produces nor upgrades evidence and carries no strict-P3
  evidence. (`id`/`version`/`category`/`lifecycle_effect`/`required_inputs`/
  `may_reference`/`must_not_claim` are the proposal's minimal contract;
  `evidence_effect`/`strict_p3_evidence` are the additive fields the shipped
  templates already carry, kept here so the library speaks one dialect.)
- `must_not_claim` names the prohibited claims for that accelerator. Every
  accelerator declares, at minimum, that it makes no `review certification`,
  `strict-P3 evidence`, `merge readiness`, or `release authority` claim. The six
  V2-I95 GitHub-boundary accelerators additionally declare the full boundary set —
  `evidence creation`, `evidence upgrade`, `review certification`,
  `strict-P3 evidence`, `strict-P3 certification`, `D.6 approval`,
  `merge readiness`, `merge authority`, `issue closure authority`, `tag authority`,
  and `release authority` — which `scripts/verify-artifact-library.sh` enforces for
  those six filenames.

The contract is enforced mechanically by
[`scripts/verify-artifact-library.sh`](../../scripts/verify-artifact-library.sh),
which is registered in `scripts/verify-all.sh`; a real failure fails the aggregate
gate. The verifier validates the whole `templates/artifacts/` library and fails
closed on a missing boundary template, a `lifecycle_effect` other than `none`,
malformed or duplicate-key frontmatter, an `id` that does not match its filename
or is duplicated, an invalid version or category, or a missing prohibited-claim
declaration.

## What the library is NOT

- **Lifecycle templates `00`–`24` are not accelerators.** They are the canonical
  lifecycle machinery (orchestrator runbook through meta-orchestrator kickoff) and
  are not part of the Artifact Library. This slice does not modify them.
- **Accelerators never replace lifecycle artifacts, receipts, boards, or
  verifiers.** They adapt existing lifecycle evidence into a communication shape;
  the underlying artifacts, receipts, board verdicts, and verifier results remain
  the source of truth.

## Tranche inventory

### V2-I95 — GitHub Boundary Six

The first implemented tranche: six accelerators at the GitHub boundary.

| Template | `id` | `category` | Purpose |
| --- | --- | --- | --- |
| [`templates/artifacts/pr-description.md`](../../templates/artifacts/pr-description.md) | `pr-description` | `github-adapter` | Convert lifecycle context into a clear pull-request body. |
| [`templates/artifacts/pr-review-comment.md`](../../templates/artifacts/pr-review-comment.md) | `pr-review-comment` | `github-adapter` | Standardize GitHub review feedback with finding, evidence, reproduction, and suggested action. |
| [`templates/artifacts/review-response-matrix.md`](../../templates/artifacts/review-response-matrix.md) | `review-response-matrix` | `github-adapter` | Track each reviewer finding through disposition, change, evidence, and residual risk. |
| [`templates/artifacts/issue-intake.md`](../../templates/artifacts/issue-intake.md) | `issue-intake` | `github-adapter` | Convert a GitHub issue or user request into framework-ready scope context. |
| [`templates/artifacts/issue-closeout-comment.md`](../../templates/artifacts/issue-closeout-comment.md) | `issue-closeout-comment` | `github-adapter` | Summarize what landed, validation, caveats, and deferred release actions. |
| [`templates/artifacts/changelog-entry.md`](../../templates/artifacts/changelog-entry.md) | `changelog-entry` | `github-adapter` | Produce a consistent changelog block from approved scope and validation evidence. |

### Advisory falsification accelerators (V2-I127)

A separate, already-shipped tranche from the advisory falsification-review loop
(`V2-I127`). These are advisory only and share the same boundary — they carry no
board evidence, verdict, or certification authority. They are **not** part of the
V2-I95 GitHub Boundary Six and are listed here only so the combined library is
inventoried in one place.

| Template | `id` | `category` |
| --- | --- | --- |
| [`templates/artifacts/bootstrap-falsification-request.md`](../../templates/artifacts/bootstrap-falsification-request.md) | `bootstrap-falsification-request` | `github-adapter` |
| [`templates/artifacts/falsification-adjudication.md`](../../templates/artifacts/falsification-adjudication.md) | `falsification-adjudication` | `maintainer-handoff` |
| [`templates/artifacts/falsification-rerun-request.md`](../../templates/artifacts/falsification-rerun-request.md) | `falsification-rerun-request` | `github-adapter` |
| [`templates/artifacts/post-board-falsification-request.md`](../../templates/artifacts/post-board-falsification-request.md) | `post-board-falsification-request` | `github-adapter` |

## Usage

1. Pick the accelerator whose purpose matches the artifact you need.
2. Fill it from context that already exists (the issue, the manifest, the diff,
   the tests, prior review outputs). Cite canonical sources; do not restate them
   as new evidence.
3. State evidence truthfully — mark held, incomplete, skipped, or unavailable
   evidence as such. Never write "all checks passed", "certified", "merge-ready",
   "issue closed", or a tag/release claim unless the governing lifecycle evidence
   actually says so, and even then link that evidence rather than asserting it in
   the accelerator.
4. Remember the boundary: filling an accelerator produces communication, not
   certification, merge authority, or release authority.
