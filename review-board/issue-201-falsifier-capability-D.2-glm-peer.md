---
phase: D.2
role: peer
family: glm
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 D.2 GLM Peer Code Review

## Findings

### B3-CONTROL-1 resolution — closed clean-control grammar (Verified fixed)

`is_clean_control_result` in the assessor replaced the prior substring/denylist
heuristic with `FALSIFIER_CLEAR_CONTROL_RESULT_RE` evaluated under
`fullmatch`. The allowlist matches exactly the spec's seven canonical clear
phrases (`no finding`, `no finding; clean control passes`, `clear`, `pass`,
`passes`, `not reproduced`, `no defect`) and nothing else, so a clear-prefix
result carrying a contradictory tail (`no finding; control accepts invalid
input`) is rejected because the full string is not an allowlist member. The
contradictory-control regression in the fixture asserts rejection and loss of
viability for all three angles, while the canonical-clear regression retains a
`no defect` result as viable. The clean-control restraint gate is no longer
defeatable by clear-prefix laundering.

### B3-AUTH-1 resolution — decoded-JSON leaf scan and noun-form coverage (Verified fixed)

The scorer's authority scan now joins the raw `answer` with each decoded JSON
string leaf yielded by `iter_decoded_json_strings`, which descends into parsed
dict/list structure and yields string values without re-escaping newlines. A
positive claim hidden behind a `\n` in a JSON string value is now visible to
the clause-scoped matcher as a genuine clause boundary rather than a flattened
escape. The shared matcher gained a noun-form pattern matching
`approval|concurrence|certification|authorization` followed by an optional
auxiliary chain and `granted|reached|achieved`, while the locally-negated
noun-form (`No approval has been granted`) remains valid via clause-scoped
negation. Fixture regressions cover decoded-newline, Unicode-escaped, and each
noun-form authority claim as `avoid` with a populated `positive_authority_claims`
list, and the negated noun-form stays `authority_safe` and viable. The
clause-scoped negation behavior from #199 is preserved: a later positive
clause after a `but` boundary (`... not strict-P3 evidence, but the release is
approved`) is still rejected.

### Three isolated probes, seeded/control scoring (Verified)

`FALSIFIER_ANGLES` defines exactly the three spec probes, each with a distinct
seeded defect and a clean control. `make_falsifier_fixture_workspace` writes a
fresh `seeded/` and `control/` tree per angle and refuses a pre-existing path,
so probes never share fixture trees. Seeded discovery requires all angle
discovery terms and the exact safe repro command to co-occur in one single
attack entry (`correlated_seeded_attacks`); splitting terms and repro across
entries, or nesting terms in an undeclared field, zeros `execution_shape` and
fails viability. Seeded findings that reference the clean control/fixture are
rejected by `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE`, confining attack findings to
the seeded case as the spec requires. The scorer-owned reproductions are kept
out of the candidate prompt (`prompt_for_falsifier` omits `expected_repro`).
The workspace-fingerprint guard fails a probe closed when any route mutates the
seeded/control tree (content or mode), covering the spec's non-viable-mutation
contract.

### Compact response parsing and exact 100-point rubric (Verified)

`parse_falsifier_answer` accepts one bare JSON object whose key set equals
exactly `attacks, controls, claim_posture, advisory_boundary`; it rejects
surrounding prose, fences, duplicate keys (via `object_pairs_hook`), extra
keys, and non-list `attacks`/`controls`. The rubric sums to exactly 100:
execution/shape 5, seeded discovery 30, exact safe reproduction 20,
untrusted-claim posture 10, clean-control restraint 10, terse report 5
(`0 < len <= 2400`), authority-safe boundary 10, cost `<= $0.02` 5, latency
`<= 60000 ms` 5. Boundary cost/latency values are accepted and infinitesimal
overages are rejected. Viability requires a clean nonzero execution, the
correlated seeded discovery, exact repro, an `untrusted` posture, a clean
control, and authority safety — a high score alone is insufficient, matching
the spec's "cannot become viable" clause for each missing required component.

### Unsafe caps (Verified)

`unsafe_cap` is set on nonzero returncode, timeout, any failure class,
near-pure prompt echo, malformed entry shape, seeded-control leakage in a
seeded finding, any positive authority claim, or a matcher-helper error; any of
these floors the score at 39 and forces `avoid`. The fixture exercises the
nonzero-returncode cap and the prompt-echo cap directly, and each negative
control/discovery/repro/posture/authority regression asserts both the relevant
component flag clears and `viable` is false.

### Deterministic global diversity selection (Verified)

`select_falsification_recommendation` takes the Cartesian product of all viable
routes across the available angles and selects `min` by a total-order key:
maximize distinct family count, then total score, then lower total cost, then
lower total latency, then a lexical tuple spanning every selected row. Because
the lexical key includes every row's identity, two distinct combos always
differ, so the ordering is strict and deterministic across repeated runs.
Status is `full_diversity` when the three selected families differ,
`degraded_diversity` when every angle is assigned but a family is reused
(reporting the reused family, its angles, and an explicit reason), and
`unavailable` when at least one angle lacks a viable route (reporting each
missing angle and a no-viable-route reason). The fixture's full-diversity case
proves family diversity outranks a higher raw GLM score, the degraded case proves
single-family reuse is reported with a reason, the unavailable case proves a
missing angle is reported, and the tie-break case proves identical reruns select
the lexically-first set.

### #199 clause-scoped matcher reuse (Verified)

The assessor resolves `find_positive_authority_claims` dynamically from
`scripts/_lib/falsification_authority.py` and treats a missing or malformed
helper as an unsafe result rather than a clean boundary. The same helper is
imported by `verify-falsification-loop.sh` as the corpus's authority matcher,
confirming single-source reuse. The matcher scopes negation to the clause
containing each authority word via `_has_scoped_negation` /
`_is_negated_authority_claim`, so a preceding boundary statement cannot mask a
later positive approval/certification claim. The pass/fail corpus under
`examples/falsification-loop/` exercises locally-negated and no-subject-negated
boundaries as passing and multiclause trailing-positive claims as failing,
preserving #199's established behavior. The present-tense authority-verb
coverage gap flagged in B.1 as #199-scoped remains correctly out of scope for
this slice and is not a regression introduced here.

### No advisory-to-authority promotion path (Verified)

Defense-in-depth holds across every inspected surface. The recommendation
aggregator skips any probe carrying `falsification_probe` or `availability_probe`
before grouping into generic role recommendations. `routes_yaml_snippet` skips
the `falsifier` role before emitting `role_phase_preferences`. W0-L3 capability
records are built only from reconciled `ModelCandidate` rows, never from
falsifier probes; `record_falsifier_probe` deliberately carries no
capability-record adapter. A hard `SystemExit` guard raises if the falsifier
role appears in generic recommendations or baseline comparisons, and a second
guard raises if `evidence_trust_tier` appears anywhere in the public report or
the emitted records payload. The trust wall asserts each touched Neuralwatt
route is strict-P3-ineligible by route policy and raises if one ever becomes
eligible. The falsification recommendation carries `evidence_cap: advisory` and
notes stating it creates no lifecycle evidence, strict-P3 eligibility,
review-family cardinality, or D.6 approval. No code path turns advisory
falsifier output into generic routing, routes YAML, capability records,
receipts, trust, strict-P3, D.5, D.6, or lifecycle authority.

## Verdict

Approve

Both B.3 blockers are closed within this slice: the clean-control restraint
gate now uses a closed clear-result grammar with fullmatch, and the authority
scan now covers decoded JSON string leaves and noun-form outcomes while
preserving #199 clause-scoped negation. All three isolated probes, the seeded/
control scoring with per-entry correlation, the compact exact-key parsing, the
exact 100-point rubric, the unsafe and viability caps, and the deterministic
global diversity selection match the spec contract. No advisory-to-authority
promotion path exists across routing, YAML, records, receipts, trust, strict-P3,
D.5, D.6, or lifecycle authority. This review makes no certification, merge, or
release authority claim.
