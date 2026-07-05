# v2 Wave-4 C4 (SC-4) shadow-equivalence fixture corpus

This directory is the C4 fixture corpus for the SC-4 shadow-equivalence board
(Board E). It binds to the FROZEN protocol spec
`docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md` (S5).

Each fixture is a small, hand-inspectable pair `{store-seed, reconstruction-input}`:

- **store-seed** — replayed through the gated `run_state_store` public writer to
  build a committed store. The SHADOW side of the comparison is the REAL
  `shadow_projection(run_id)` over that store (never hand-retyped).
- **reconstruction-input** — the INDEPENDENT artifact view of the same run,
  authored directly in the projection vocabulary (emits `emitted_at`, never
  `occurred_at`).

`==` means **field-equal over a canonical (JCS/RFC-8785) projection** of the
selected field subset `{run_id, sequence, event_type, emitted_at}` plus optional
`{dispatch_id, attempt_id, route_resolution_id}` — S5 §4.1.

## Rows (S5 §4.2)

| Fixture class | Recovery class | Disposition |
|---|---|---|
| `clean-terminal` | clean-terminal | pass |
| `recoverable-open` | recoverable-open | pass (partial) |
| `recoverable-open-mid-cancel` | recoverable-open | pass (partial) |
| `recoverable-interrupted-attempt` | recoverable-interrupted-attempt | pass (partial) |
| `terminal-unrecoverable` | terminal-unrecoverable | **blocker** (never recorded-delta) |
| `retry-chain-spine` | clean-terminal | pass (spine carried) |
| `fallback-chain-spine` | clean-terminal | pass (spine carried) |
| `partial-store` | recoverable-open | pass (report names it partial) |
| `known-divergent-pair` | clean-terminal | **blocker** (live negative control) |

The `known-divergent-pair` is the mandatory live negative control (S5 §4.5): its
reconstruction-input differs from the store in EXACTLY ONE selected field
(`route_resolution_id`), so the comparator must block and NAME that field.

## Files

- `corpus.py` — the fixture builders + the gated `seed_store` replay.
- `../v2-wave4-c4-shadow-equivalence-fixtures.py` — the runnable test suite
  (asserts all S5 §6 checks; exits non-zero on any failure).
- `../../scripts/verify-c4-shadow-equivalence.sh` — the credential-free verify
  entry that runs the suite.

## Wall (S5 §4.4)

The harness is read-only over both sources. Its output is a plain comparison
report — NOT receipt-inventory format, carrying NO `evidence_trust_tier`, and it
never claims C5 approval. Reconstruction stays scheduling-authoritative until C4
passes AND a separate C5 approval exists.
