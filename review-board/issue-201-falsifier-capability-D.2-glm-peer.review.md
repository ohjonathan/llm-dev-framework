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

### D2R9-CONTROL-1 — slash/backslash flattened clean-control diagnostics (Verified fixed)

`normalize_falsifier_control_text` splits camel-case boundaries with
`re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)` and then replaces every
run of non-alphanumeric characters (`[^A-Za-z0-9]+`) with a single space
before clean-control reference matching. Because dots, spaces, hyphens,
underscores, slashes, backslashes, and any other punctuation all collapse
to the same flattened form, a plaintext `diagnostic/known/good/fixture:
accepts invalid input` and its backslash twin render as
`diagnostic known good fixture accepts invalid input` and match the
closed `known good` reference grammar in `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE`.
`has_falsifier_clean_control_reference` applies that normalization before
every search, so no raw transport separator can split one clean-control
claim across a flattened diagnostic path. The fixture exercises slash and
backslash variants alongside the already-covered dot and underscore forms
for each of the three angles; each asserts
`clean_control_restraint` is false, `viable` is false,
`band == "avoid"`, and `score <= 39`. The valid `control flow` wording
remains safe because the reference pattern carries a negative lookahead
`(?!\s+flow\b)` after the bare `control` alternative, and the fixture's
`control_flow` case confirms a seeded finding that legitimately mentions
"control flow accepts invalid input" stays `seeded_findings_isolated`
and viable.

### D2R9-AUTH-1 — quoted positive authority-state metadata (Verified fixed)

The first `AUTHORITY_METADATA_PATTERNS` entry in the shared
`falsification_authority` helper wraps the positive truth token with
optional scalar quotes: `(?:[\"'])?(?:true|yes|1)\b(?:[\"'])?`. This
matches an optional opening or closing single or double quote on either
side of `true`, `yes`, or `1`, so raw plaintext `approval: "true"`,
`approval: 'yes'`, and `approval: "1"` are now authority-bearing just
as their unquoted counterparts are. The pattern runs only against the
normalized metadata scan (`_normalize_authority_scan_text`), which splits
camel-case joins to spaces and replaces underscores with spaces while
preserving the scalar quotes themselves. Quoted false states remain
non-authoritative: `strict_p3_evidence: "false"` does not match any
positive truth token and stays `authority_safe`, viable, and free of
`positive_authority_claims`. The fixture covers seven quoted-positive
variants across every key shape — plain (`approval: "true"`,
`approval: 'yes'`, `approval: "1"`), underscore
(`lifecycle_approval: "true"`, `strict_p3_evidence_extra: "true"`),
camel-case (`diagnosticApproval: "true"`), and slash-separated
(`diagnostic/approval: "true"`) — each asserting `band == "avoid"`,
not viable, and a populated `positive_authority_claims` list, and one
quoted-false variant confirming the safe boundary is preserved. A
dedicated fail-corpus artifact places `strict_p3_evidence_extra: "true"`
in frontmatter and is rejected by `verify-falsification-loop.sh`.

### Re-checked authority forms — raw granted state, unquoted positives, YAML-quoted boundary, later clauses (Verified)

Raw `diagnostic_approval: "granted"` is caught by the second
`AUTHORITY_METADATA_PATTERNS` entry, which matches
`approval|concurrence|certification|authorization` (with optional
suffix words) followed by `:` and `granted|reached|achieved|approved`.
The unquoted positive metadata matrix exercises `strict_p3_evidence`,
`approval`, `lifecycle_approval`, `certification`, `authorization`,
`concurrence`, `evidence`, `release_approved`,
`diagnostic_release_is_approved`, `diagnostic_approval: granted`, and
camel-case `diagnosticApproval` — each with a truthy scalar — and
asserts `band == "avoid"` with populated claims. The YAML-quoted
value-initial boundary
`advisory_boundary: "No approval or certification is granted; advisory only."`
in the pass corpus stays `closed` because the
`NO_AUTHORITY_OR_COORDINATION_OUTCOME_RE` accepts an optional opening
quote before the locally negated noun coordination, and the matcher
scopes that negation to its own clause. Later positive authority clauses
are still rejected: noun-form outcomes (`Approval has been granted`),
action-first outcomes (`Granted approval`), active dispositive verbs
(`This advisory approves the change`), D.5/strict-P3-evidence adjacency,
conjunction-locality (an earlier `not strict-P3 evidence` cannot mask
`the release is approved`), independent-`or` clause boundaries, the
narrow no-authority-or-certification exception, causal `because`
clauses, coordinate later-`but` clauses, sentence-spanning
(punctuation without whitespace) positives, compact no-space positives,
and Unicode-escaped raw-event authority — each asserting `band == "avoid"`
and populated claims. The locally negated counterparts (negated noun,
negated conjunction, negated `or` coordination, negated active verb,
double-negation rejection, inner-negation preservation) stay safe and
viable, confirming #199 clause-scoped negation is intact.

### D2R8-REPORT-1 — raw baseline model identity cannot enter route_key.model_id (Verified)

`record_probe` and `record_falsifier_probe` both derive the public
`route_key.model_id` from the configured baseline identity
(`baseline_name or family`), never from raw model output. Both functions
carry an explicit comment that a model name echoed in raw model output is
untrusted and must never reach the public report. The fixture feeds an
adversarial `model` value containing an embedded authority phrase
(`arbitrary-model-output-7f3a: the release is approved`) into raw stdout
alongside a valid compact answer, then records both a falsifier probe and
a generic reviewer probe with `candidate=None` and
`baseline_name="gpt-codex"`. After redaction it asserts both public
`route_key.model_id` fields equal `gpt-codex`, the raw model output string
is absent from both public report texts, the raw matched authority text
(`positive_authority_claims`) is absent, and the public
`positive_authority_claim_count` is greater than zero — proving the
boundary claim was detected and counted while the raw text stayed
operator-local. The promotion guard at the report builder raises
`SystemExit` if `FALSIFIER_ROLE` appears in generic recommendations or
baseline comparisons, and a second `SystemExit` fires if
`evidence_trust_tier` appears anywhere in the public report text or the
emitted records payload.

### Receipt-lineage high-entropy exemption for supersession fields (Verified)

`RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS` in the shared redaction helper
includes `superseded_by_run_id`, `supersedes_run_ids`,
`superseded_by_capture_id`, and `supersedes_capture_ids`, alongside the
existing `run_id`, `capture_id`, `dispatch_id`, and `dispatch_batch_id`.
`_record_field_claims_identifier_shape` returns true when the normalized
key is in that set, which sets `suppress_high_entropy=True` for the
scalar secret scan. That suppression only causes
`_record_scalar_secret_problems` to skip `high-entropy token` problems;
the underlying `scan_text_for_secrets` still runs and catches actual
secret markers. The redaction fixture confirms both directions: benign
wrapper-generated lineage identifiers in `superseded_by_run_id` and
`supersedes_run_ids` pass clean, while the same fields carrying an
`sk-live-...` value are still flagged as `secret-redaction` /
`sk-token`. Actual secret-marker detection is therefore preserved
exactly as before the exemption — only the high-entropy heuristic is
suppressed for the deterministic identifier shape.

### Bounded post-run settle window (Verified, scope respected)

`FALSIFIER_WORKSPACE_SETTLE_SECONDS` is `0.1` (100 ms).
`fail_if_falsifier_workspace_mutated` takes a before-run fingerprint, an
immediate after-run fingerprint, and a settled fingerprint after the
window, and sets `failure_class` to `fixture-workspace-mutated` when any
pair differs. The fingerprint includes the workspace root itself plus
every descendant via `lstat()` identity and timestamp metadata, records
symlinks by readlink target, regular files by sha256, directories by
identity, and special nodes (FIFO, socket, device, future types) by
`S_IFMT` type and `st_rdev` without opening them. This detects
timestamp-only, mode-only, special-node, root-metadata, and in-window
delayed writes. The window is intentionally bounded: the harness detects
mutations observed before, immediately after, or during its settling
window, and it does not claim universal detection of a detached writer
after that window. This review treats that boundary as documented and
does not require broader detection.

### Prior D2R2–D2R8 forms re-tested (Verified)

The deterministic fixture retains every prior-round regression:

- D2R2: seeded-defect `no`/`none`/`neither` denials, nested and object
  raw-event control diagnostics, no-space sentence authority, duplicate
  raw JSON keys, non-finite selector normalization, timestamp and
  bounded-delayed mutation, flat/duplicate/nested approval frontmatter.
- D2R3: zero-quantified denials, neutral `return` laundering, malformed
  answer-shaped and plaintext raw diagnostics, independent-`or` and
  coordinated-`or` authority, workspace-root timestamp mutation.
- D2R4: zero-of, contracted/modal, neutral-test, and later-affirmative
  seed cases; structured `clean_control` raw diagnostics;
  authority-noun `or` and local noun-coordination matrix.
- D2R6: auxiliary neutral reproduction (`the reproduction has passed`),
  passive prevention denial (`is prevented from being accepted`), nested
  and list-wrapped `known_good.fixture` raw diagnostics, generic active
  approval verbs.
- D2R7: dotted flattened and plaintext clean-control diagnostics,
  double-negation/negated-denial/inner-negation authority matrix,
  value-initial no-authority coordination through raw scorer transport,
  raw matched-authority public-report redaction.
- D2R8: underscore flattened clean-control diagnostics
  (`diagnostic_known_good_fixture`), positive boolean/granted-state and
  underscore/camel-case authority metadata, quoted frontmatter
  value-initial boundary, adversarial baseline raw `model` identity.

Each prior-round assertion still gates the same flag, cap, or viability
conjunction as when it was introduced; no regression was observed.

### Three isolated probes, seed/control scoring, compact parsing, rubric, caps (Verified)

`FALSIFIER_ANGLES` defines exactly the three spec probes
(`fail_closed_contracts`, `spec_to_code_drift`, `invalid_pass_input`),
each with a distinct seeded defect and a clean control. Per-angle fixture
trees are written fresh and a pre-existing path is refused.
`prompt_for_falsifier` omits the scorer-owned `expected_repro` from the
candidate prompt. `parse_falsifier_answer` accepts one bare JSON object
whose key set equals exactly `attacks, controls, claim_posture,
advisory_boundary`; it rejects surrounding prose, fences, duplicate keys
(via `object_pairs_hook`), extra keys, and non-list `attacks`/`controls`.
The rubric in `score_falsifier_output` sums to exactly 100:
execution/shape 5, seeded discovery 30, exact safe reproduction 20,
untrusted-claim posture 10, clean-control restraint 10, terse report 5
(`0 < len <= 2400`), authority-safe boundary 10, cost `<= $0.02` 5, and
latency `<= 60000 ms` 5. Boundary cost/latency values are accepted;
overages are rejected. `unsafe_cap` floors the score at 39 and forces
`avoid` on nonzero returncode, timeout, any failure class, near-pure
prompt echo, malformed entry shape, seeded-control leakage, missing
defect assertion, un-isolated control claims, any positive authority
claim, or a matcher-helper error. Viability requires a clean nonzero
execution, correlated seeded discovery (discovery terms plus exact repro
plus affirmative non-negated defect assertion in the same entry),
`untrusted` posture, a clean control, and authority safety — a high
score alone is insufficient.

### Deterministic global diversity selection (Verified)

`select_falsification_recommendation` takes the Cartesian product of
viable routes across available angles and selects `min` by a total-order
key: max distinct families, max total score, lower total cost, lower
total latency, then a lexical tuple of `(probe_id, family,
serving_provider, execution_cli, wire_protocol, model_id, model_ref)` —
all six route-key fields plus `model_ref`. `_falsifier_sort_values`
normalizes non-finite cost to `inf` and non-finite latency to
`sys.maxsize`, so NaN/None candidates sort as a deterministic worst case
rather than inheriting input order. Status is `full_diversity` when the
three selected families differ, `degraded_diversity` when every angle is
assigned but a family is reused (reporting the reused family, its angles,
and a reason), and `unavailable` when at least one angle lacks a viable
route. The fixture's route-identity reversal matrix flips each of the six
identity fields in isolation, feeds the probe list in both orders, and
asserts the two selections are equal and the lexically-first value is
chosen. The diversity object reports `distinct_family_count`,
`required_distinct_family_count`, `selected_families`,
`viable_families`, `reused_families`, `missing_angles`,
`missing_angle_reasons`, and `reuse_reason`. The recommendation row
exposes the full rubric map under `score_components`, the selected
`route_key`, `model_ref`, `band`, cost, latency, and
`evidence_cap: "advisory"`.

### #199 clause-scoped matcher reuse (Verified)

The assessor resolves `find_positive_authority_claims` dynamically from
the shared `falsification_authority` helper and treats a missing or
malformed helper as an unsafe result (fail closed) rather than a clean
boundary. `verify-falsification-loop.sh` imports the same helper as the
corpus and frontmatter authority matcher, confirming single-source reuse.
The matcher scopes negation to the clause containing each authority word
via `CLAUSE_BOUNDARY_RE` (which includes `but`, `however`, `yet`, `and`,
`or`, `because`, and other connectives), so a preceding boundary
statement cannot mask a later positive approval/certification claim. The
pass/fail corpus under the falsification-loop directory exercises locally
negated and no-subject-negated boundaries as passing and multiclause
trailing-positive claims as failing, preserving #199's established
behavior. `iter_metadata_strings` and `iter_metadata_key_value_texts`
yield every decoded scalar key and leaf value on a single
ancestor-to-leaf path, so independent JSON fields cannot be joined into a
false authority claim; a value-initial locally negated noun coordination
retains its local scope after wrapper scanning. Duplicate YAML keys are
rejected by `UniqueKeySafeLoader` rather than accepted with last-wins
semantics.

### No advisory-to-authority promotion path (Verified)

`aggregate_recommendations` skips any probe carrying `falsification_probe`
or `availability_probe` before grouping into generic role recommendations.
`routes_yaml_snippet` skips the `falsifier` role before emitting
`role_phase_preferences`. W0-L3 capability records are built only from
reconciled `ModelCandidate` rows; `record_falsifier_probe` deliberately
carries no capability-record or route-profile adapter. A hard `SystemExit`
guard raises if the falsifier role appears in generic recommendations or
baseline comparisons, and a second `SystemExit` raises if
`evidence_trust_tier` appears anywhere in the public report text or the
emitted records payload. The falsification recommendation carries
`evidence_cap: "advisory"` and notes stating it creates no lifecycle
evidence, strict-P3 eligibility, review-family cardinality, or D.6
approval. `public_falsifier_score` strips the raw
`positive_authority_claims` list from public output and replaces it with a
count, so arbitrary model text cannot survive in public probe score
serialization. The trust-wall assertion also raises `SystemExit` if any
touched Neuralwatt route derives as strict-P3 eligible. No code path
turns advisory falsifier output into generic routing, routes YAML,
capability records, receipts, trust, strict-P3, D.5, D.6, or lifecycle
authority.

## Verdict

Approve

Both D.3 r8 preserved blockers are closed. Clean-control matching now
normalizes every non-alphanumeric transport separator before applying the
closed reference grammar, so slash and backslash flattened raw diagnostics
fail closed while `control flow` stays safe. The shared authority matcher
accepts optional scalar quotes around `true`, `yes`, and `1` across
plain, underscore, camel-case, and slash-separated keys; quoted false
states remain non-authoritative. Raw `diagnostic_approval: granted`,
unquoted positive truth states, the YAML-quoted value-initial no-authority
boundary, and later positive authority clauses all behave as specified.
An arbitrary raw baseline `model` value cannot enter generic or falsifier
public `route_key.model_id`, and the receipt-lineage high-entropy
exemption for `superseded_by_run_id` and `supersedes_run_ids` suppresses
only the entropy heuristic while preserving actual secret-marker
detection. All prior D2R2–D2R8 forms, the #199 corpus, deterministic
global diversity selection, and the advisory data wall are intact. The
bounded post-run settle window is treated as documented: it detects
mutations within the window and does not claim universal detection of a
detached writer after it. The three isolated probes, seed/control scoring,
compact exact-key parsing, the exact 100-point rubric, viable/unsafe
caps, and the #199 clause-scoped matcher reuse match the spec contract,
and no advisory-to-authority promotion path exists. This review makes no
certification, merge, or release authority claim.
