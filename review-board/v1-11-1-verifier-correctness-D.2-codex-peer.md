---
phase: "D.2"
role: "peer"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# Peer Review — v1-11-1-verifier-correctness

## Blocker Findings

No blocker findings.

## Should-Fix Findings

- **PEER-1** — **should-fix** — `examples/pre-a-schema-gating-fixture.sh:29` — The A7 fixture only derives and asserts the `pre_a.entry: proposal` case, while the slice adds three schema gates: `proposal`, `triage`, and `validation`. That leaves the `triage_report` and `validation_run_report` branches behaviorally unpinned; a typo in either if/then block could survive this fixture plus the current grep-based manifest assertion. Recommendation: parameterize the fixture across all three pre-A entries, remove the matching artifact for each, and assert the same matrix: `1.11.1` missing rejects, `1.11.0` missing accepts, and `1.11.1` present accepts.

- **PEER-2** — **should-fix** — `scripts/verify-p3.sh:624` — The new substitute-equivalence failure message says the operator can “add a `cross_provider_adversarial_passes[]` entry covering this swap,” but the substitute check does not consult `escape_phases` or otherwise honor that escape hatch. As written, that recommendation is not actionable for this failure path. Recommendation: either wire substitute failures through the same validated escape-hatch semantics, or remove that clause and tell the operator to choose a cross-provider substitute.

## Nit Findings

- **PEER-3** — **nit** — `examples/p3-substitute-equivalence-fixture.sh:22` — The new shell fixtures print `SKIP` but exit 0 when dependencies are missing, while the surrounding `verify-all.sh` loop has an explicit exit-2 skip ledger. This matches some nearby fixture precedent, but it weakens the run summary because skipped coverage is reported as success. Recommendation: either return 2 on dependency skips for the four v1.11.1 fixtures, or simplify the `verify-all.sh` loop/comment so the intended soft-skip convention is explicit.

## Verdict

Request changes

The implementation reads coherently overall, and direct execution passed: all four new fixtures passed standalone, and `bash scripts/verify-all.sh` completed successfully. The strict-mode guard placement and full-read pipeline rewrites are understandable. I would still fix the two should-fix items before accepting the slice: A7’s fixture should pin all three schema branches, and A2’s diagnostic should not recommend a remediation path the code does not actually accept.
