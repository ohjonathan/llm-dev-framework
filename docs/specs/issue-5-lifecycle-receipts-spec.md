---
id: issue-5-lifecycle-receipts-spec
deliverable_id: issue-5-lifecycle-receipts
phase: A
role: spec-author
family: claude-opus
status: completed
---

# Issue #5 — Strict-P3 lifecycle receipt hardening

## Context

GitHub issue [ohjonathan/llm-dev-framework#5](https://github.com/ohjonathan/llm-dev-framework/issues/5)
reports that "strict D.6 complete" can today be self-attested by a
single orchestrator family. `verify-d6-gate.sh` checks only that every
row of the D.6 Gate table is `PASSED` with an allowed evidence class —
it has no idea whether real Claude / Codex / Gemini review verdicts
and verifier artifacts actually exist for B.1 / B.2 / D.2 / D.5, and
it does not bind any of those artifacts to the hashes of the prompts,
transcripts, and outputs that produced them. An adopter can therefore
ship a green D.6 with a self-authored review table and still claim
"llm-dev complete."

## Problem

`verify-adopter.sh` is sometimes mistaken for proof that a deliverable
ran the full lifecycle. It is not — it validates manifest conformance
only. The D.6 gate then mechanically validates a gate table that the
orchestrator authored. There is no place in the framework where a
verifier asserts "yes, there were real reviews from three distinct
non-author families, the artifacts on disk match the hashes from the
transcripts that produced them, and the dispatch wrapper attested
each one." Without that, strict-P3 closure is a marketing claim.

## Solution

Add a strict-P3 lifecycle receipt layer that ties D.6 closure to
hash-bound execution receipts:

1. **`scripts/verify-lifecycle.sh <manifest> --mode strict-p3`** —
   loads a per-deliverable receipt inventory, walks the expected
   `(phase, role, family)` tuples derived from
   `model_assignments` over `{B.1, B.2, D.2, D.5}`, and validates each
   receipt's hash binding, frontmatter, author-family exclusion,
   adversarial-provider distinction, dispatch-bundle attestation
   (reuses `verify-family-dispatch.sh --require-complete`), and
   strict/fallback consistency. Emits one of `manifest_valid` /
   `implementation_verified` / `review_pending` /
   `provider_limited_fallback_complete` / `strict_p3_review_complete`.
   Exits 0 in strict mode only on `strict_p3_review_complete`.

2. **`scripts/verify-d6-gate.sh --strict-p3 --manifest <path>`** —
   in strict mode, requires the D.6 gate table to carry a row whose
   Prerequisite is exactly `Strict-P3 lifecycle receipts verified`
   with Evidence class `command-exit-0`, and delegates to
   `verify-lifecycle.sh` to prove the row is honest. The
   Reproduction column is NEVER eval'd — security boundary.

3. **`scripts/dispatch-family-review.sh --append-receipt
   <inventory-path> --phase <id> --template-id <id>
   --template-version <ver>`** — when set, the wrapper appends one
   execution receipt to the named inventory after the
   `dispatch-result.yaml` write, reusing the hashes / timestamps it
   already computes. Strict-P3 deliberately has NO "unknown" loophole
   here; orchestrators MUST attest template provenance explicitly.

4. **Adopter wrapper** — `scripts/llm-dev verify-lifecycle <manifest>`
   delegates to `verify-lifecycle.sh --mode strict-p3` so adopters
   don't have to remember the framework's internal paths.

5. **Manifest schema** — additive optional top-level scalar
   `lifecycle_receipt_inventory_path`. Existing v1.0.0–v1.5.0
   manifests validate unchanged; v1.6.0 stamps opt into the new
   surface.

6. **Inventory schema** — new
   `manifest/lifecycle-receipt-inventory.schema.yaml` defines the
   canonical YAML shape: one receipt per `(phase, role, family,
   round)` carrying `run_id`, `deliverable_id`, `phase`, `role`,
   `family`, `provider`, `template_id`, `template_version`,
   `prompt_sha256`, `input_artifact_sha256`,
   `output_artifact_path`, `output_artifact_sha256`,
   `transcript_or_log_path`, `started_at`, `ended_at`, `exit_code`,
   `strict_p3_candidate`, `provider_limited_fallback`,
   `dispatch_intent_path`, `dispatch_result_path`.

7. **Forbiddance** — Template 07, README, `framework.md`, and
   `playbook.md` are updated to forbid D.6 / merge / issue-closure /
   "llm-dev complete" claims unless `verify-lifecycle.sh --mode
   strict-p3` exits 0 with `strict_p3_review_complete`, OR the
   manifest invokes `provider-limited-review-exception` by name with
   user authorization + preserved strict-P3 gap + warning-only
   caveat rendered verbatim. `verify-adopter.sh` is explicitly
   re-cast as manifest-conformance-only with prominent caveat text.

## Non-goals

- Signed receipts. Local receipts are consistency-bound (sha256 ties
  execution to bytes) but unsigned; HMAC and GitHub attestation are
  the CI hardening path and remain future work. The framework MUST
  NOT market local-only receipts as tamper-proof.
- Retroactive enforcement on existing deliverables. Strict-P3 is
  opt-in at the CLI surface (`--mode strict-p3`); pre-v1.6.0
  deliverables remain valid under the existing P3 + D.6 invariants.
- Replacing `verify-family-dispatch.sh`. The new verifier consumes
  the existing dispatch-intent / dispatch-result YAML pairs rather
  than building a parallel dispatcher.
- Replacing `verify-lifecycle-claim.sh`. That script validates
  retro / archive-log P18 claims; the new strict-P3 verifier
  validates the receipt inventory. They are complementary surfaces.

## Author-family exclusion + adversarial-provider distinction

Both invariants from P3 apply receipt-by-receipt:

- The `family` field of every receipt must NOT equal the deliverable's
  author family (`model_assignments[phase=A]`).
- For receipts with `role: adversarial`, `provider(family)` must NOT
  equal `provider(author_family)` unless this `(phase, family)` is
  listed in the manifest's `cross_provider_adversarial_passes` and a
  verdict-presence gate cites the artifact.

These are mechanically enforced by `verify-lifecycle.sh`, so a
tampered manifest assigning the author family to a review role
produces an `author-family-in-review` diagnostic at strict-P3 time.

## Round handling

Strict-P3 requires a receipt for the LATEST round per `(phase, role,
family)`. Earlier-round absence is non-fatal (warn-list only). This
avoids stranding deliverables with long review-round histories (e.g.,
framework-integrity-remediation r1..r9) on day one and keeps the
fix itself closeable.

## Acceptance criteria

1. `bash scripts/verify-all.sh` passes (including the new
   `verify-lifecycle.sh (fixtures)` + `verify-d6-gate.sh
   --strict-p3 (fixtures)` blocks).
2. `bash scripts/verify-adopter.sh manifest/example-manifest.yaml`
   passes and prints the manifest-only caveat in its success line.
3. A self-authored / Codex-only D.6 table cannot pass strict
   lifecycle verification (covered by
   `manifest-self-authored.yaml` fixture).
4. Missing Claude or Gemini dispatch leaves status at
   `review_pending` (covered by `manifest-missing-family.yaml`) or
   `provider_limited_fallback_complete` (covered by
   `manifest-fallback-warning-only.yaml`) — never
   `strict_p3_review_complete`.
5. The implementation lands as a single coherent commit; the
   deliverable's own D.6 closes only after real multi-family review
   receipts populate `review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml`.

## Honest disposition note

Issue #5 cannot honestly close itself in the same PR that introduces
the receipt machinery: the receipts inventory tooling did not exist
before this PR, so historical receipts cannot be generated retro.
The PR therefore lands the implementation + fixtures + docs; closure
of issue #5 is gated on a follow-up dispatch session that runs real
B.1 / D.2 / D.5 reviews via `dispatch-family-review.sh
--append-receipt` against this branch and lands a complete strict-P3
inventory.
