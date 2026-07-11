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

### Interleaved escape decode and transport normalization (Verified)

The shared authority matcher and the assessor's clean-control normalizer now
run one raw Unicode escape decode layer and one transport normalization pass
inside the same bounded eight-round loop, rather than decoding once and only
then normalizing. A format control that completes a previously hidden escape
after the first decode is therefore decoded on the next pass, not left as
benign text. Any valid escape that survives the full budget produces an
explicit fail-closed finding on both the authority and clean-control paths.
The fixture exercises this interleaving on both paths and for every angle.

### Format-revealed raw escapes (Verified)

A raw escape whose surface only becomes complete once a format control is
erased is now decoded before authority matching, and the parallel strict view
used for clean-control scanning erases the same format controls so a hidden
clean-control reference cannot be split by that trick. Both the authority and
clean-control sides fail for every angle, and the loop corpus adds a matching
adjudication failure.

### Strict clean-control transport scanning (Verified)

Raw stdout and stderr outside the one exact compact answer actually scored
are scanned: decoded raw-event non-answer strings, each non-answer scalar
with its own ancestor-to-leaf path (including list leaves), the parsed
answer's non-control strings and decoded leaves, and plaintext outside
well-formed event objects. Independent fields cannot be joined into a
clean-control reference. Escaped underscores, zero-width characters, format
controls, and any non-alphanumeric transport separator are normalized before
the closed reference grammar, so a raw diagnostic cannot split a known-good
or clean-control phrase across a flattened key in either transport shape.
Benign control-flow wording remains safe in both channels.

### Token-internal ASCII and nonbreaking dashes (Verified)

A plain ASCII dash or a nonbreaking dash inside an authority word or
clean-control reference is erased as obfuscation before matching, so a token
split by either form cannot evade detection on either side. The strict
authority view and the strict clean-control view both apply the same
token-internal erasure. The fixture exercises both dash variants on the
authority and clean-control sides for every angle, and the loop corpus adds
matching adjudication failures.

### Whitespace-dash lifecycle boundaries (Verified)

A dash with whitespace on both sides is a clause boundary, so an earlier
locally negated statement cannot mask a later positive lifecycle pass joined
by a spaced dash; the later lifecycle clause fails closed. A dash inside a
compact token without surrounding whitespace is not a boundary, so ordinary
strict-P3 and D.6 tokens stay intact. A locally negated lifecycle statement
such as "D.6 is not passed" remains authority-safe and viable, confirming
the boundary adds no false rejection.

### Affirmative cannot-not and the safe direct/quoted forms (Verified)

A "cannot not" form is now recognized as an affirmative double negation and
checked before the ordinary direct-can-not scoped-safe path is evaluated. A
"D.6 cannot not pass" and the advisory counterpart "cannot not approve the
change" both count as positive authority claims. The narrow coordinated-noun
and review-subject double-negation forms remain positive as well. Direct
"cannot" still governs its authority predicate and stays a local denial, so
"D.6 cannot pass" is safe and viable. Curly, escaped, and backtick quote
wrappers around a no-authority noun coordination are recognized as syntax
rather than authority content; a quoted "No approval or certification is
granted" keeps its local scope and passes. The same field-gated metadata
grammar keeps quoted false authority states non-authoritative.

### Canonical rubric-map selector ties (Verified)

The global advisory selector now appends a canonically serialized rubric map
to the final tie-break. Two viable rows with equal route identity, score,
cost, and latency but differing rubric payloads produce the same emitted
components regardless of input order. Higher-level selection still maximizes
distinct family count, then total score, then lower cost and latency before
the lexical tie-break applies. Non-finite cost and latency continue to sort
as a deterministic worst case.

### #199 scoped local-negation intact (Verified)

The clause-scoped matcher still confines a negation to the clause containing
the authority word, so a boundary statement in one clause cannot mask a later
positive approval, certification, evidence, D.5, strict-P3, or release claim
in another clause, including causal clauses. No-subject negation, the locally
negated noun coordination (including its value-initial and YAML-quoted form),
and inner-negation forms stay safe and viable across the pass corpus and the
fixture's negated-lifecycle check. Every independent or clause boundary is
recognized, while the narrow sentence-local no-authority coordination keeps
its scope. Frontmatter and raw-frontmatter metadata scans use the same
shared matcher, a missing or malformed helper fails closed, and duplicate
YAML keys are rejected rather than accepted with last-wins semantics.

### Literal compact contract intact (Verified)

The compact answer contract remains a literal match, not a trim, case-fold,
or substring match. The claim posture must be the exact bare word; the
advisory boundary must be the canonical boundary string; and each attack and
control entry's case marker must be the exact literal. Whitespace-padded,
upper-cased, or substring-only variants are nonviable and capped to avoid
for every angle.

### Malformed-loop-manifest gates intact (Verified)

The standalone loop verifier accepts only an exact three-component manifest
version and a boolean required flag. A non-numeric version string fails
closed instead of being treated as a legacy optional manifest that can skip a
mandatory post-board loop, and a non-boolean required value is rejected. Both
negative forms are exercised by corpus fixtures, while the clear manifest and
valid pass artifacts pass.

### Three probes, rubric, caps, and viability (Verified)

The three isolated synthetic probes each carry one distinct seeded defect and
one clean control, written fresh per angle. The candidate prompt omits the
scorer-owned reproduction. The rubric sums to exactly 100 with the documented
weights and cost and latency thresholds; overage scores zero. The unsafe cap
floors the score and forces avoid on any nonzero or timed-out run, failure
class, prompt echo, malformed shape, missing seed assertion, un-isolated
control claim, any positive authority claim, a non-literal contract field, or
a matcher error. A high score alone cannot yield viability; correlated seeded
discovery, exact reproduction, an affirmative defect assertion, untrusted
posture, a clean control, and authority safety are all required.

### Deterministic global diversity selection (Verified)

Selection takes the product of viable routes across angles and orders by most
distinct families, then total score, then lower cost, then lower latency,
then a lexical tuple of every route-key field plus the model reference, then
the canonical rubric payload. The status is full, degraded, or unavailable
with explicit reuse or missing-angle reasons; each selected row exposes the
full rubric map, route key, model reference, band, cost, latency, and the
advisory evidence cap.

### Advisory data wall (Verified)

Falsifier probes are skipped before generic role recommendations and
routes-YAML emission, and carry no capability-record or route-profile
adapter. Hard-exit guards fire if the falsifier role appears in generic
recommendations or baselines, or if the trust-tier key appears anywhere in the
public report text or records payload. Public probe scores replace raw
matched authority text with a count, and every falsifier row carries the
advisory evidence cap and notes that it creates no lifecycle, strict-P3,
review-cardinality, D.5, or D.6 authority. No path turns advisory falsifier
output into generic routing, capability records, receipts, trust, or
lifecycle authority.

### Prior rounds re-tested (Verified)

The earlier seeded-defect denial, raw-event control-diagnostic,
transport-separated clean-control, no-space and conjunction-local authority,
granted/boolean/quoted/lifecycle-pass/double-negation authority, stderr
scanning, raw model-identity redaction, receipt-lineage entropy handling,
workspace mutation fingerprinting, and bounded settle-window regressions
remain intact and gate the same flags, caps, and viability conjunctions. No
regression was observed in these checks.

## Verdict

Approve

The GPT round-13 source closure is sound. The interleaved eight-round decode
and transport normalization closes the format-revealed escape gap on both
authority and clean-control paths; residual escapes still fail closed;
token-internal ASCII and nonbreaking dashes erase as obfuscation while
whitespace-dash clauses remain boundaries; positive cannot-not forms are
detected while the direct cannot and quoted scoped-negation forms stay safe;
the canonical rubric payload now makes the selector tie total. The #199
clause-scoped matcher, literal compact contract, malformed-manifest gates,
three isolated probes, exact 100-point rubric, unsafe and viability caps,
deterministic global diversity selection, and advisory data wall are intact,
and prior-round regressions hold. This review makes no certification, merge,
or release authority claim.
