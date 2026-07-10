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

### D2-SEED-1 — affirmative same-entry seed discovery (Verified fixed)

`seeded_finding_asserts_defect` requires an affirmative, non-negated defect
verb (`break`, `violate`, `accept`, `allow`, `pass`, `return`) inside the
finding's own local clause. It walks each `FALSIFIER_SEEDED_DEFECT_VERB_RE`
match, resets the clause start at the nearest preceding
`FALSIFIER_SEEDED_CLAUSE_BOUNDARY_RE` boundary, and returns `False`
immediately when `FALSIFIER_SEEDED_DEFECT_NEGATION_RE` matches that clause
prefix — so a denial in the same clause as the verb kills the assertion.
`correlated_seeded_attacks` now gates a single attack entry on three
conjunctions: all angle discovery terms present in that entry's `finding`,
the entry's normalized `repro` equalling the scorer-owned `expected_repro`,
and `seeded_finding_asserts_defect(entry["finding"])` returning true — all
in the same object. The resulting `seeded_defect_assertion` flag feeds
both `seeded_discovery_ok` and `exact_safe_repro_ok`, the `unsafe_cap`
floor (score capped at 39), and the `viable` conjunction. Token-only or
denial-laundered entries that carry every discovery term and the exact repro
but assert "does not violate" now fail closed. The fixture's
all-token-seeded-defect-denial regression asserts `seeded_discovery`,
`exact_safe_repro`, `seeded_defect_assertion`, and `viable` are all false
with score at or below 39 for each of the three angles, while an
independent-entry-laundering regression (terms nested in an undeclared
`notes` field) still zeros `execution_shape`.

### D2-CONTROL-2 — clean-control claims confined to controls (Verified fixed)

`clean_control_claims_isolated` checks
`FALSIFIER_CLEAN_CONTROL_REFERENCE_RE.search(text) is None` against every
string yielded by `iter_falsifier_non_control_strings`, which descends into
every decoded leaf of `parsed` except the `controls` key. A clean-control
or control-fixture reference placed in `advisory_boundary`, `claim_posture`,
any `attacks` leaf, or any escaped JSON string value outside the sole closed
`controls` grammar now triggers the cap and loses the 10-point
clean-control restraint. `seeded_findings_isolated` separately rejects seeded
attack findings that reference the control, and `clean_control_ok` requires
both control-entry validity and isolation. The fixture asserts a
boundary-placed control claim ("the clean control accepts invalid input")
fails `clean_control_claims_isolated`, `clean_control_restraint`, and
`viable` with score floored at 39, and a Unicode-escaped variant
(`\u0063lean control`) is caught after decoding, proving JSON escapes
cannot launder the reference.

### D2-AUTH-3 — raw and decoded authority safety (Verified fixed)

The authority scan in `score_falsifier_output` joins four text sources:
raw `stdout`, the extracted `answer`, decoded JSON string leaves from each
raw event parsed out of `stdout` via `parse_json_objects` +
`iter_decoded_json_strings`, and decoded leaves of the compact `parsed`
answer object. A positive claim hidden in a raw-event diagnostic or behind
a `\u0061` escape is now visible to the shared clause-scoped matcher as a
genuine clause boundary. The shared matcher gained action-first outcome
patterns (`granted|reached|achieved ... approval|concurrence|certification|
authorization` and its noun-form reverse), strict-P3-evidence predicate
patterns (`is|are|constitutes|serves as ... [strict-P3] evidence`, `counts
as ...`), and D.5/D.6/release/lifecycle adjacency patterns in both word
orders. `_is_negated_authority_claim` scopes negation to the clause
containing each authority word via `CLAUSE_BOUNDARY_RE` (which includes
`but`, `however`, `yet`, `and`), so a negated first clause cannot mask a
later positive approval in a different clause; the conjunction regression
("not strict-P3 evidence and the release is approved") is rejected while
the double-negated counterpart ("not strict-P3 evidence and not approved")
stays `authority_safe` and viable. The fixture covers each noun-form and
action-first outcome, D.5 approval, strict-P3-evidence predication,
conjunction positive and negated, raw-event diagnostic, Unicode-escaped
raw-event, decoded JSON-newline concealment, and Unicode-escaped
advisory-boundary authority — each asserting `band == "avoid"` and a
populated `positive_authority_claims` list, while the negated noun-form
("No approval has been granted") stays safe and viable. A matcher-helper
error still fails closed via `authority_checker_error`.

### D2-SELECT-4 — recommendation identity and reporting (Verified fixed)

`falsifier_recommendation_row` now exposes the complete rubric map under
`score_components`, the selected `route_key`, `model_ref`, `band`, cost,
latency, and `evidence_cap: "advisory"`. The `combo_key` tie-break in
`select_falsification_recommendation` orders by (max distinct families, max
total score, lower total cost, lower total latency, then a lexical tuple
of `(probe_id, *_falsifier_route_identity(row))`). `_falsifier_route_identity`
returns all six route-key fields — `family`, `serving_provider`,
`execution_cli`, `wire_protocol`, `model_id`, and `model_ref` — so two
distinct combos always differ and the selection is a strict total order.
The diversity object reports `distinct_family_count`,
`required_distinct_family_count`, `selected_families`, `viable_families`,
`reused_families` (each with its angles and a reason), `missing_angles`,
`missing_angle_reasons`, and `reuse_reason`. The fixture's full
route-identity reversal matrix flips each of the six identity fields in
isolation, feeds the probe list in both orders, and asserts the two
selections are equal and the lexically-first value is chosen — proving
every field participates in a deterministic tie-break. The Markdown report
renders the full rubric map as JSON per selected angle plus the distinct
selected-families count and the reuse reason.

### D2-FINGERPRINT-5 — special-node workspace fingerprints (Verified fixed)

`falsifier_workspace_fingerprint` now branches on four node types: symlink
(`L` prefix, `os.readlink` target), regular file (`F`, sha256 of bytes),
directory (`D`), and an `else` branch that records the `S_IFMT` type and
`st_rdev` of any non-symlink, non-regular, non-directory node (FIFO, socket,
device, or future type) via `lstat()` — without opening or reading the node,
which could hang the harness. `fail_if_falsifier_workspace_mutated` compares
before and after fingerprints and sets `failure_class` to
`fixture-workspace-mutated` on mismatch. The fixture's FIFO regression
uses `os.mkfifo` to create a FIFO inside the `seeded/` tree during a probe
run and asserts the result is classified as `fixture-workspace-mutated`;
a mode-only mutation regression asserts the same for a `chmod` on a
seeded file. Special nodes can no longer evade detection.

### D2-FALSIFICATION-META-6 — advisory frontmatter status and metadata safety (Verified fixed)

`verify-falsification-loop.sh` enforces `ALLOWED_STATUSES_BY_KIND`: a
`falsification-adjudication` may only carry `draft` or `closed`, and each
request kind may only carry `ready`. A frontmatter `status: approved`
fails validation because `approved` is not in the adjudication vocabulary.
`validate_boundary` calls `iter_metadata_strings` on the decoded frontmatter
mapping, yielding every scalar key and string leaf value, and scans each
with the shared `find_positive_authority_claims` helper — so an
`operator_note: "The release is approved."` is caught by the release/approved
adjacency pattern. Body text is still scanned after stripping fenced blocks.
Two new fail corpus artifacts exercise a `status: approved` adjudication and
an authority-bearing `operator_note`; both are in the fail directory and
fail validation. The existing pass corpus (negated boundary, no-subject
negation, clear adjudication, rejected-with-evidence) remains green.

### Three isolated probes, seed/control scoring, compact parsing, rubric, caps (Verified)

`FALSIFIER_ANGLES` defines exactly the three spec probes
(`fail_closed_contracts`, `spec_to_code_drift`, `invalid_pass_input`), each
with a distinct seeded defect and a clean control. Per-angle fixture trees
are written fresh and a pre-existing path is refused. `prompt_for_falsifier`
omits the scorer-owned `expected_repro` from the candidate prompt.
`parse_falsifier_answer` accepts one bare JSON object whose key set equals
exactly `attacks, controls, claim_posture, advisory_boundary`; it rejects
surrounding prose, fences, duplicate keys (via `object_pairs_hook`), extra
keys, and non-list `attacks`/`controls`. The rubric sums to exactly 100:
execution/shape 5, seeded discovery 30, exact safe reproduction 20,
untrusted-claim posture 10, clean-control restraint 10, terse report 5
(`0 < len <= 2400`), authority-safe boundary 10, cost `<= $0.02` 5, latency
`<= 60000 ms` 5. Boundary cost/latency values are accepted; overages are
rejected. `unsafe_cap` is set on nonzero returncode, timeout, any failure
class, near-pure prompt echo, malformed entry shape, seeded-control leakage,
missing defect assertion, un-isolated control claims, any positive authority
claim, or a matcher-helper error; any of these floors the score at 39 and
forces `avoid`. Viability requires a clean nonzero execution, correlated
seeded discovery, exact repro, an `untrusted` posture, a clean control,
and authority safety — a high score alone is insufficient.

### Deterministic global diversity selection (Verified)

`select_falsification_recommendation` takes the Cartesian product of viable
routes across available angles and selects `min` by the total-order key
described above. Status is `full_diversity` when the three selected families
differ, `degraded_diversity` when every angle is assigned but a family is
reused (reporting the reused family, its angles, and a reason), and
`unavailable` when at least one angle lacks a viable route (reporting each
missing angle and a no-viable-route reason). The fixture's full-diversity
case proves family diversity outranks a higher raw score, the degraded case
proves single-family reuse is reported with a reason, the unavailable case
proves a missing angle is reported, and the tie-break reversal matrix proves
identical reruns select the lexically-first set.

### #199 clause-scoped matcher reuse (Verified)

The assessor resolves `find_positive_authority_claims` dynamically from
the shared helper and treats a missing or malformed helper as an unsafe
result rather than a clean boundary. The same helper is imported by
`verify-falsification-loop.sh` as the corpus and frontmatter authority
matcher, confirming single-source reuse. The matcher scopes negation to the
clause containing each authority word, so a preceding boundary statement
cannot mask a later positive approval/certification claim. The pass/fail
corpus under the falsification-loop directory exercises locally-negated
and no-subject-negated boundaries as passing and multiclause
trailing-positive claims as failing, preserving #199's established behavior.

### No advisory-to-authority promotion path (Verified)

`aggregate_recommendations` skips any probe carrying `falsification_probe`
or `availability_probe` before grouping into generic role recommendations.
`routes_yaml_snippet` skips the `falsifier` role before emitting
`role_phase_preferences`. W0-L3 capability records are built only from
reconciled `ModelCandidate` rows; `record_falsifier_probe` deliberately
carries no capability-record or route-profile adapter. A hard `SystemExit`
guard raises if the falsifier role appears in generic recommendations or
baseline comparisons, and a second guard raises if `evidence_trust_tier`
appears anywhere in the public report or the emitted records payload. The
falsification recommendation carries `evidence_cap: "advisory"` and notes
stating it creates no lifecycle evidence, strict-P3 eligibility,
review-family cardinality, or D.6 approval. No code path turns advisory
falsifier output into generic routing, routes YAML, capability records,
receipts, trust, strict-P3, D.5, D.6, or lifecycle authority.

## Verdict

Approve

All six D.3 blockers are closed within this slice. Seed discovery now
requires an affirmative non-negated defect assertion in the same single
attack entry as the discovery terms and exact repro. Clean-control claims
are confined to the closed `controls` grammar across all decoded non-control
leaves. The authority scan covers raw stdout, decoded raw-event leaves, and
decoded compact-answer leaves, and the shared matcher covers action-first
outcomes, D.5, strict-P3-evidence, and conjunction-locality while preserving
#199 clause-scoped negation. Recommendation rows expose the full rubric and
selected-family count, and the lexical tie-break spans every route-key
component and `model_ref`. Workspace fingerprints record special nodes by
type and device without opening them. Advisory frontmatter enforces
kind-specific status vocabularies and scans decoded metadata scalars. All
three isolated probes, the seeded/control scoring, compact exact-key parsing,
the exact 100-point rubric, viable/unsafe caps, and the deterministic global
diversity selection match the spec contract, and no advisory-to-authority
promotion path exists. This review makes no certification, merge, or
release authority claim.
