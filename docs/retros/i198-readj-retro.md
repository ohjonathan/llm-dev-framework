---
id: i198-readj-retro
type: retrospective
status: completed
deliverable_id: i198-readj
phase: E
role: retrospective
family: codex
---

# i198-readj Retrospective

## Goal

Replace PR #200's historical provider/tool-limited judgment only if a fresh,
dual-bound Claude + Gemini/AGY + attested-GLM lifecycle could truthfully certify
the exact current issue-198 behavior.

## Outcome

`i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required`

B.1 did not certify and Phase C never opened. D.2, D.5, post-board
falsification, and D.6 were not run. No product, historical evidence, shared
verifier, schema, release, or global tracker file was changed.

## What the round established

- The fourteen route-target blob IDs and historical PR lineage were accurate.
- Focused existing fixtures were green, and the three reviews found the eight
  documented behaviors apparently intact.
- The initial lifecycle packet cited a nonexistent full target SHA even though
  its short prefix resolved to the intended charter commit.
- Gemini/AGY returned a complete static review but exit 1/no receipt.
- Attested GLM returned a valid direct-run approval and S6a sidecar, but strict
  R30-B verification rejected its expected-path `worker_file` source.
- Most importantly, the Gemini capture exposed an issue-198 input-provenance
  and specification-completeness gap: completed model review prose containing
  `auth unavailable` was admitted as diagnostic input and caused the wrapper
  to record an auth fatal class despite ordered auth recovery, empty stderr,
  and a completed response stream.

## Key Decisions

1. Preserve Round 1 byte-for-byte before consolidation.
2. Never elevate a complete artifact over a failed result or a declarative
   receipt over a rejecting verifier.
3. Reproduce every claimed blocker directly. The target citation and delta
   table findings were confirmed; the classifier provenance check then exposed
   the stronger product blocker.
4. Clarify that literal listener > sandbox > auth precedence and remediation
   for matched auth text remain correct. The blocker is the unspecified
   boundary that admits transported review content as diagnostic input, which
   leaves the issue-198 documentation/fixture contract incomplete.
5. Stop under the specific shipped-surface disposition. Do not spend another
   review round on evidence mechanics once the in-scope shipped gap is
   reproduced.

## Alternatives Considered

- Correcting the target and rerunning all three B.1 seats was initially valid
  under the ordinary new-artifact correction path. It became invalid once the
  product blocker was reproduced.
- Treating the AGY log's early unauthenticated lines as genuine terminal auth
  failure was rejected: ordered keyring + silent-auth recovery follows them,
  the stream completes, and the shipped log classifier returns no class.
- Calling the model prose match a literal invariants 4/5 failure was rejected:
  after stdout is admitted, it is auth-shaped and the documented precedence
  and remediation rules behave correctly. Ignoring the finding altogether was
  also rejected because issue-198 documentation and fixtures do not define the
  provenance boundary for that mixed-purpose stdout, and the wrapper turns a
  recovered, completed review into a failed result.
- Product repair, fallback, substitution, two-of-three cardinality, closure,
  merge, and release were all outside authority.

## Impacts

- #198 should remain open.
- A future remediation scope should add deterministic positive/negative cases
  where output artifacts discuss auth classifier terms while AGY diagnostics
  recover or are unrelated.
- The issue-198 contract needs a provenance boundary between transported model
  content and actual substrate diagnostics, with implementation and fixtures
  aligned to that boundary; the exact design belongs to a newly authorized
  remediation slice.
- A later evidence retry must use an exact resolved full SHA and must instruct
  GLM to return its F35 artifact through an R30-B-compatible wrapper capture,
  not by writing the expected path directly.

## Testing

- `check-meta-orchestrator-handoff.sh`: passed.
- `verify-schema.sh --manifest manifests/i198-readj.yaml`: passed.
- `verify-changed-path-scope.sh` against exact base: passed.
- Claude B.1 strict bundle: passed; verdict `Request changes`.
- Gemini B.1 strict bundle: failed correctly on `result.status=failed`.
- GLM B.1 strict bundle: failed correctly on R30-B `worker_file`; its F35
  artifact and route attestation were otherwise valid.
- `agy_classify_streams`: `auth-unavailable`; recovered log alone: no class;
  raw review stdout: auth-pattern match; ordered log recovery: success.
- Product and historical-record immutability checks against the exact
  changed-path base passed, as did both diff checks.
- Shell/Python syntax and all six focused deterministic fixtures passed.
- `bash scripts/verify-all.sh` emitted `verify-all: PASSED`; only the normal
  opt-in NeuralWatt/OpenCode live probe was skipped.

## Proposed Meta-Orchestrator Reconciliation

Mark `i198-readj` `re_adjudication_blocked`, preserve draft PR/evidence, keep
#198 open, and require an explicit remediation scope amendment before any
product fix or fresh re-adjudication. Do not claim strict P3 or D.6.
