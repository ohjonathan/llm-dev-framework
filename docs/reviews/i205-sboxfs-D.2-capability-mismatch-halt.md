---
id: i205-d2-capability-halt
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 capability-mismatch halt

## Machine state

- Lifecycle state: `HALTED`
- Blocker class: `capability-mismatch`
- Phase: `D.2`
- Latest mechanical gate: `exit 1 (2 completed, 1 pending)`
- Latest substantive gate: `1 of 3 countable`
- Authorization status: `provider_limited_authorization_required`
- Strict completion status: **not emitted**; `strict_p3_review_complete` is not true
- Provider-limited completion status: **not emitted**; no fallback is authorized

No Round-11 packet, launcher, provider call, result row, receipt, artifact, or
sidecar was created. No D.3, D.4, D.5, post-board falsification, D.6, or
Phase-E certification was started.

## Evidence preserved

Round 10 is immutable and non-certifying. The exact mechanical verifier exits
1 with two completed seats and one pending seat. First-hand substantive
adjudication counts only the Codex seat; the Gemini and GLM seats are not
countable. The authoritative record is
`docs/reviews/i205-sboxfs-D.2-r10-incomplete-gate-adjudication.md`, prepared
from the final audited packet commit `c2d113a5` and preserved by evidence
commit `d941c411` plus truthfulness corrections `f3203776` and `89cc1617`.

The controlling completion kickoff requires **every** D.2 seat to execute the
shell-syntax check, manifest-schema check, and deterministic OpenCode fixture
exactly once, and requires the fixture to reach a normal terminal exit. The
fixture takes more than two minutes in this worktree.

Round 9's immutable remedy required the Round-10 Gemini seat to execute the
fixture in one foreground shell invocation to terminal exit. The Round-10
Gemini/AGY execution transcript identified by the immutable R10 AGY log was
inspected first-hand at SHA-256
`c7e6f0633b8bcd15d210ca7528c7b1fb5d6cde20d1bf2bc159b7555150730427`.
The transcript exposes only 5,000/10,000 ms wait-before-async tool calls and
shows AGY backgrounding the more-than-two-minute fixture. The first invocation
exited 1 because the host reported `ENOSPC`; the seat then freed disk space and
invoked the fixture a second time, violating the exactly-once requirement. It
also emitted multiple tool-free wait responses before its final response.
Exact helper replay returns `terminal-response-ambiguous`. The immutable failed
Gemini artifact independently preserves the prohibited wait narration before
its frontmatter.

This is a capability mismatch for the currently authorized packet and observed
route, not a product-code finding. It proves that Round 10 cannot certify and
does not justify creating an unchanged Round-11 packet; it does **not** claim
universal AGY impossibility. A quick target-bound review could fit the observed
AGY command behavior, but omitting or weakening the required fixture for a seat
would change the kickoff and needs maintainer authority.

The GLM Round-10 fixture failure does not establish a PATH remedy. The fixture
passes an explicit `--cli-binary` stub through its frozen cases, so a host PATH
prefix is not proven causal or sufficient. No speculative PATH-only Round 11
is authorized.

## Circuit-breaker accounting

Circuit-breaker accounting is not used to justify this halt. Round 8 explicitly
did not consume the budget; Round 9 records prompt/output-contract failures
rather than provider/substrate halts. No numeric halt count is adjudicated here.
The mismatch between the unchanged per-seat kickoff requirement and the
observed Round-10 execution behavior is sufficient to return the authorization
gate without creating an unchanged Round-11 packet.

## Required maintainer ruling

Recovery requires one of these explicit rulings:

1. amend the kickoff and authorize one final strict board whose Codex seat runs
   the full fixture while Gemini/AGY and GLM run bounded, target-bound direct
   checks; or
2. authorize a tooling/substrate change that lets every seat satisfy the
   existing exactly-once, normal-terminal-exit fixture contract; or
3. authorize the provider-limited lifecycle path, whose only honest terminal
   status would be
   `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.

Until such a ruling arrives, #205 remains open, no completion PR is proposed,
and the strict sequential-execution ruling prevents the next slice from
starting.
