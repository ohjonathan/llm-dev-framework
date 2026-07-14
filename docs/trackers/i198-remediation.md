---
id: i198-remediation-tracker
type: tracker
status: complete
deliverable_id: i198-remediation
depends_on:
  - i198-readj-tracker
  - issue-198-agy-health-classification-spec
---

# i198-remediation — Lifecycle Tracker

## Frozen authority

- Controlling authority: maintainer ruling 2026-07-13 plus shared-control commit
  `b738687b43855204f73f0fbfb7e75a47394a8c6f`; kickoff control commit `095fa50e`.
- Routed base / changed-path base: `5bdace4daf36ddb510cca20c65209dafc80f41fd`
  (exact `origin/main`).
- Kickoff-only route commit on this branch: `89b98067b0302a14b65c6d29737a5dbd19083e38`.
- Dedicated worktree: `/Users/jonathanoh/Developer/workspaces/wt-i198-remediation`
  on branch `codex/i198-remediation`. No other slice, design lane, or board may
  overlap it under the strict-sequential ruling.
- Author / implementation-orchestrator family: **Claude**. Claude is excluded
  from every counted B.1 / D.2 / D.5 seat.
- Counted non-author families, when a certifying board is later authorized:
  Codex/GPT through the OpenAI Codex CLI (`openai`), Gemini through AGY
  (`google`), and attested GLM through OpenCode/NeuralWatt (`neuralwatt`).
- Issue-198 and i198-readj evidence is immutable diagnostic input, not evidence
  for this slice. No provider-limited fallback is authorized; the literal
  `provider_limited_fallback_complete` is forbidden for this slice.
- #198 remains open unless a later strict certification or an explicit
  maintainer disposition says otherwise.
- Later on 2026-07-13 the maintainer explicitly selected option 2, the held
  strict-provider path. Fresh read-only readiness checks then passed for Codex,
  AGY, and attested GLM. This authorizes one fresh coordinated three-family B.1
  wave after the corrected target and packet are committed; it does not
  authorize merge, issue closure, fallback, tag, or release.
- The maintainer separately authorized the previously defined receipt-source
  parity correction from `6a96fdee19dd6d47d62bfc315e40d99a03669af1`, limited
  to the two closed-enum values `agy_transcript_final` and
  `opencode_written_file_promoted`, deterministic positive/negative fixtures,
  and sequential `verify-all.sh` registration. No other runtime/schema
  expansion or historical receipt edit is authorized.
- Final maintainer disposition (2026-07-13): mark this slice
  `maintainer_deferred`, keep draft PR #223 and #198 open, perform no further
  evidence-only repair, retry, or fallback in this cycle, and advance the
  strict-sequential gate to Move 3 `grandfather`. Any future remediation must
  cover both the completed-response classifier input and the distinct
  multiplexed `agy_transcript_final` recovery channel.

## Substrate hold history and strict-path resumption

The original 2026-07-13 substrate ruling authorized Phase C while Codex was
quota-exhausted and held B.1. That historical hold was honored: no partial
wave or failed quota receipt was created. The maintainer then selected the
strict path, and fresh first-hand probes proved all three counted provider
lanes ready. The authorized coordinated B.1 wave was transmitted once. Two
seats completed, GLM failed before producing a review artifact or receipt, and
Codex returned `Request changes`; B.1 is therefore non-certifying and D.2 is
closed unless the maintainer supplies new authority.

## Phase ledger

| Phase | Owner | Status | Artifact | Evidence | Timestamp |
|---|---|---|---|---|---|
| 0 | claude:implementation-orchestrator | complete | `manifests/i198-remediation.yaml`; this tracker | Dedicated worktree on `codex/i198-remediation`; HEAD `89b98067` with `origin/main@5bdace4d` as ancestor; Ontos `usable_with_warnings`; kickoff lint recorded in Phase C validation | 2026-07-13 |
| A | claude:spec-author | complete | `docs/specs/i198-remediation-spec.md` | Design/acceptance contract: completed-response provenance boundary and forward review-target integrity guard; target/blob freeze at `5bdace4d` | 2026-07-13 |
| B.1 | codex:peer; gemini:alignment; glm:adversarial | halted_noncertifying | `review-board/i198-remediation/B.1-codex-peer.md`; `review-board/i198-remediation/B.1-gemini-alignment.md`; `review-board/i198-remediation/B.1-dispatch-result.yaml`; `review-board/i198-remediation/lifecycle-receipts.yaml` | One coordinated batch against frozen target `4fdca00411f35fea1c1a2f801fefdf8b9e05076c`: Codex completed direct-run and returned `Request changes`; Gemini/AGY completed static inspection and returned `Approve`; GLM failed with `rate-limit-429` before producing an artifact, receipt, or S6a sidecar. Exactly two receipts were appended. `verify-family-dispatch --require-complete` exited 1 on the failed GLM result. No retry or substitution was performed; this is not a passed gate. | 2026-07-13 |
| B.3 | claude:meta-consolidator | failed_mechanical_f34 | `review-board/i198-remediation/B.3-claude-meta-consolidator.md`; `review-board/i198-remediation/B.3-dispatch-result.yaml` | The external Claude task completed and returned bare `Request changes`, independently reproducing the multiplexed transcript-final blocker while preserving the absent GLM seat. However, exact `verify-family-dispatch --require-complete` exited 1 on F34 because the same-family artifact omitted `self_review: true` and the manifest lacked a matching B.3 `self_review_caveats[]` entry. The artifact/result remain immutable diagnostic evidence, no canonical `docs/reviews/` promotion was made, and no retry was performed. | 2026-07-13 |
| C | claude:implementation-author | complete | `scripts/_lib/agy-health.sh`; `scripts/dispatch-family-review.sh`; `scripts/verify-family-dispatch.sh`; `examples/v1_10_0-agy-substrate-fixture.py`; `examples/i198-remediation-target-commit-fixture.py`; `scripts/verify-all.sh` | Implemented under the maintainer substrate exception without claiming a passed B.1 gate. Validation exits recorded below and in `docs/logs/2026-07-13_i198-remediation.md`. | 2026-07-13 |
| D.2 | codex:peer; gemini:alignment; glm:adversarial | withheld_b1_noncertifying | — | B.1 is mechanically incomplete and contains a `Request changes` verdict; no D.2 dispatch is authorized. | 2026-07-13 |
| D.3 | claude:meta-consolidator | not open | — | — | — |
| D.4 | claude:fix-author | not open | — | — | — |
| D.5 | codex:verifier; gemini:verifier; glm:verifier | withheld | — | — | — |
| post-board falsification | advisory | withheld | — | Runs only after three real counted seats in B.1/D.2/D.5 | — |
| D.6 | claude:final-approval | withheld | — | Mechanical gate; no strict-P3 claim exists | — |
| E | claude:lifecycle-operator | complete_deferred | `docs/logs/2026-07-13_i198-remediation-strict-board-halted.md` | Maintainer accepted the review-blocked disposition, rejected paperwork-only B.3 repair, expanded future scope to both auth-content channels, kept PR #223/#198 open, and advanced sequential control to `grandfather` | 2026-07-13 |

## Phase C — implemented behavior

1. **Input-provenance fix (the shipped false positive).** At the routed base,
   `scripts/_lib/agy-health.sh:168-169` admitted a completed dispatch's stdout
   as startup authentication diagnostics. For AGY review dispatches stdout *is*
   the transported review, so a valid review discussing `auth unavailable` /
   `auth-unavailable` self-classified as
   `agy_dispatch_fatal_class: auth-unavailable`. The fix changes **input
   provenance, not vocabulary**: `agy_classify_streams` now takes an explicit
   fourth `stdout_provenance` argument, and only the exact literal
   `completed-response` makes stdout ineligible as auth-diagnostic input. The
   wrapper derives that value from facts it owns — CLI exit code 0 plus the
   existing F35 completed-response/verdict-shape boundary
   (`is_substantive_raw_output`) — never from a model-authored completeness
   claim and never from an ambient environment variable. Any other or absent
   value keeps the pre-existing fail-closed behavior, so the ordinary preflight
   classifier and `scripts/cli-probe.sh` are unchanged.
2. **Forward review-target integrity guard.** `scripts/verify-family-dispatch.sh`
   now validates a present intent-level `review_target_commit`: exact full
   40-hex form, resolved as a commit in the detected adopter repository via
   `git rev-parse --verify --quiet <sha>^{commit}` with an equality check.
   A bare `git rev-parse` exits 0 and echoes an unknown 40-hex value back
   unchanged, which is precisely how the i198-readj Round-1 lookalike would
   pass unnoticed; the guard refuses it. Omission remains valid for legacy
   intents that never declared the field.

## Phase C — validation exits (first-hand, dedicated worktree)

First-hand exits; see `docs/logs/2026-07-13_i198-remediation.md`.

| Command | Exit |
|---|---|
| `bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md` | 0 |
| `bash -n scripts/_lib/agy-health.sh` | 0 |
| `bash -n scripts/dispatch-family-review.sh` | 0 |
| `bash -n scripts/verify-family-dispatch.sh` | 0 |
| `python3 -m py_compile examples/v1_10_0-agy-substrate-fixture.py` | 0 |
| `python3 examples/v1_10_0-agy-substrate-fixture.py` | 0 |
| `python3 examples/i198-remediation-target-commit-fixture.py` | 0 |
| `python3 examples/lifecycle-receipt-artifact-source-fixture.py` | 0 |
| `git diff --check 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD` | 0 |
| `bash scripts/verify-changed-path-scope.sh --manifest manifests/i198-remediation.yaml --base 5bdace4daf36ddb510cca20c65209dafc80f41fd` | 0 (17 changed paths in scope before the B.1 packet) |
| `bash scripts/verify-schema.sh --manifest manifests/i198-remediation.yaml` | 0 |
| `bash scripts/verify-p3.sh --manifest manifests/i198-remediation.yaml` | 0 |
| `scripts/llm-dev review-seats --check manifests/i198-remediation.yaml` | 0 |
| `bash scripts/verify-all.sh` | 0 (outside-sandbox rerun; only the normal live NeuralWatt/OpenCode opt-in skip) |

Both new fixtures were falsified against the unfixed production code: reverting
`agy-health.sh` + `dispatch-family-review.sh` makes the completed-review pin fail
(the false positive reproduces) while the genuine startup-auth case still passes;
reverting the verifier makes the target-commit fixture fail on the accepted
lookalike. Neither is a no-op control.

**Fixture correction (Meta adjudication, same session).** The first
`auth_startup_stdout_only` stub wrote an unrecovered auth line into the
wrapper-owned AGY log, so log classification alone could have produced
`auth-unavailable` and the case did not isolate AC-3. The log is now clean of
auth vocabulary, stderr stays empty, and the case asserts those provenance facts
and re-runs the production classifier over the same captures: `auth-unavailable`
with stdout eligible, no class at all with stdout eligibility withdrawn.
Confirmed by mutating the shipped classifier — the corrected case then fails.
Fixture-only; no product behavior changed.

## Status

`i198-remediation: maintainer_deferred; review-blocked B.1 and diagnostic B.3 preserved unchanged; multiplexed transcript-final blocker added to future remediation scope; no further retry/fallback this cycle; D.2/D.5/falsification/D.6 withheld; strict P3 not certified; draft PR #223 and #198 remain open; advance to grandfather`
