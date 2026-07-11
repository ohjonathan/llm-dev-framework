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

### Interleaved eight-round escape decode and transport normalization (Verified)

The shared authority matcher and the assessor's clean-control normalizer now
run one raw Unicode escape decode layer and one transport normalization pass
inside the same bounded eight-round loop, rather than decoding once and only
then normalizing. A format control that completes a previously hidden escape
after the first decode is decoded on the next pass, not left as benign text.
Any valid escape that survives the full budget produces an explicit
fail-closed finding on both the authority and clean-control paths. The
fixture exercises this interleaving on both paths and for every angle.

### Joined, dash-separated, and hidden-word-boundary control views (Verified)

The authority scanner runs four transport views of the same text: the joined
view erases a token-internal dash so a split approval word rejoins; a
separator view turns a token-internal dash into a space so a compact positive
lifecycle phrase becomes readable; a format-as-space view turns invisible
format controls into word boundaries; and a combined view does both. A clean
escape that a format control reveals, a compact dash-joined lifecycle pass,
and a format-split approval word are therefore all caught. A locally negated
compact lifecycle statement stays safe, so the added views do not over-reject.

### Strict compact clean-control transport scanning (Verified)

Raw stdout and stderr outside the one exact compact answer actually scored
are scanned: decoded raw-event non-answer strings, each non-answer scalar
with its own ancestor-to-leaf path including list leaves, the parsed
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
split by either form cannot evade detection on either side. Format controls
are removed before dash runs are classified, so a control-split dash pair
cannot leave a non-interior dash that hides a word. The fixture exercises
both dash variants on the authority and clean-control sides for every angle,
and the loop corpus adds matching adjudication failures.

### Whitespace-dash lifecycle boundaries (Verified)

A dash with whitespace on both sides is a clause boundary, so an earlier
locally negated statement cannot mask a later positive lifecycle pass joined
by a spaced dash; the later lifecycle clause fails closed. A dash inside a
compact token without surrounding whitespace is not a boundary, so ordinary
strict-P3 and final-gate tokens stay intact. A locally negated lifecycle
statement remains authority-safe and viable, confirming the boundary adds no
false rejection.

### Affirmative double-negation forms and safe local denials (Verified)

A "cannot not" form is recognized as an affirmative double negation and
checked before the ordinary direct-can-not scoped-safe path is evaluated.
Scope-subject "never not", "not never", "never without", and "without"
forms, plus the coordinated-noun and review-subject double negatives, all
count as positive authority claims. Direct "cannot" and "never" still
govern their authority predicate and stay local denials, and a direct
no-authority noun coordination remains safe. Curly, escaped, and backtick
quote wrappers around a no-authority coordination are recognized as syntax
rather than authority content, so a quoted boundary keeps its local scope.

### Flattened lifecycle metadata (Verified)

A raw underscore-joined lifecycle field is flattened to a spaced token before
the direct lifecycle metadata grammar, so a positive flattened boolean
lifecycle state fails closed. A false lifecycle scalar and a declared
none-effect lifecycle remain non-authoritative, so the rule does not broaden
into ordinary non-authority metadata.

### Literal scorer-owned reproduction command (Verified)

The seeded reproduction is compared as an exact raw literal command string,
not a trimmed or whitespace-normalized one. Newline, nonbreaking space, tab,
doubled, or surrounding-whitespace variants cannot become the scorer-owned
command. The candidate prompt still omits the reproduction, and the seeded
attack must pair the discovery terms, the exact command, and an affirmative
defect assertion in the same entry.

### Draft versus final adjudication gates (Verified)

A standalone draft adjudication may retain open findings while they carry an
accountable rationale and a next step. A required manifest adjudication,
including the final gate, must be closed and resolved; a draft can never
satisfy that final gate. The corpus exercises both forms, and the clear and
closed pass artifacts continue to pass.

### Canonical rubric-map selector ties (Verified)

The global advisory selector appends a canonically serialized rubric map to
the final tie-break. Two viable rows with equal route identity, score, cost,
and latency but differing rubric payloads produce the same emitted components
regardless of input order. Higher-level selection still maximizes distinct
family count, then total score, then lower cost and latency before the
lexical tie-break applies. Non-finite cost and latency continue to sort as a
deterministic worst case.

### #199 scoped local-negation intact (Verified)

The clause-scoped matcher still confines a negation to the clause containing
the authority word, so a boundary statement in one clause cannot mask a later
positive approval, certification, evidence, final-gate, strict-P3, or release
claim in another clause, including causal clauses. Every independent or
clause boundary is recognized, while the narrow sentence-local no-authority
coordination keeps its scope. No-subject negation, the locally negated noun
coordination including its value-initial and quoted form, and inner-negation
forms stay safe and viable across the pass corpus and the fixture's
negated-lifecycle check. Frontmatter and raw-frontmatter metadata scans use
the same shared matcher, a missing or malformed helper fails closed, and
duplicate YAML keys are rejected rather than accepted with last-wins
semantics.

### Literal compact contract intact (Verified)

The compact answer contract remains a literal match, not a trim, case-fold,
or substring match. The claim posture must be the exact bare word; the
advisory boundary must be the canonical boundary string; and each attack and
control entry's case marker must be the exact literal. Whitespace-padded,
upper-cased, or substring-only variants are nonviable and capped for every
angle.

### Malformed-loop-manifest gates intact (Verified)

The standalone loop verifier accepts only an exact three-component manifest
version and a boolean required flag. A non-numeric or malformed version
string fails closed instead of being treated as a legacy optional manifest
that can skip a mandatory post-board loop, and a non-boolean required value
is rejected. Both negative forms are exercised by corpus fixtures, while the
clear manifest and valid pass artifacts pass.

### Three probes, rubric, caps, and viability (Verified)

The three isolated synthetic probes each carry one distinct seeded defect and
one clean control, written fresh per angle. The rubric sums to exactly one
hundred with the documented weights and cost and latency thresholds; overage
scores zero. The unsafe cap floors the score and forces avoid on any nonzero
or timed-out run, failure class, prompt echo, malformed shape, missing seed
assertion, un-isolated control claim, any positive authority claim, a
non-literal contract field, or a matcher error. A high score alone cannot
yield viability; correlated seeded discovery, exact reproduction, an
affirmative defect assertion, untrusted posture, a clean control, and
authority safety are all required.

### Deterministic global diversity selection (Verified)

Selection takes the product of viable routes across angles and orders by
most distinct families, then total score, then lower cost, then lower
latency, then a lexical tuple of every route-key field plus the model
reference, then the canonical rubric payload. The status is full, degraded,
or unavailable with explicit reuse or missing-angle reasons; each selected
row exposes the full rubric map, route key, model reference, band, cost,
latency, and the advisory evidence cap.

### Advisory data wall (Verified)

Falsifier probes are skipped before generic role recommendations and
routes-YAML emission, and carry no capability-record or route-profile
adapter. Hard-exit guards fire if the falsifier role appears in generic
recommendations or baselines, or if the trust-tier key appears anywhere in
the public report text or records payload. Public probe scores replace raw
matched authority text with a count, and every falsifier row carries the
advisory evidence cap and notes that it creates no lifecycle, strict-P3,
review-cardinality, final-gate, or strict-P3-eligibility authority. No path
turns advisory falsifier output into generic routing, capability records,
receipts, trust, or lifecycle authority.

### Prior rounds re-tested (Verified)

The earlier seeded-defect denial, raw-event control-diagnostic,
transport-separated clean-control, no-space and conjunction-local authority,
granted, boolean, quoted, and lifecycle-pass authority, double-negation,
stderr scanning, raw model-identity redaction, receipt-lineage entropy
handling, workspace mutation fingerprinting, and bounded settle-window
regressions remain intact and gate the same flags, caps, and viability
conjunctions. No regression was observed in these checks.

## Verdict

Approve

The recent source closure for the valid round-fifteen findings is sound. The
four findings are each closed on both authority and clean-control paths:
dash-separated compact lifecycle passes are now caught by the separator view
while token-internal dashes stay erased; scope-subject never-not and
not-never forms are matched as positive authority before the ordinary
scoped-negation path, leaving direct never and cannot denials safe; flattened
underscore lifecycle metadata is recognized without treating false scalars
as authority; and the scorer-owned reproduction is compared as an exact raw
literal so non-ASCII or newline whitespace cannot substitute. The
interleaved eight-round decode and transport normalization, format-revealed
escape and residual escape fail-closed handling, whitespace-dash clause
boundaries, canonical rubric tie-break, #199 clause-scoped matcher, literal
compact contract, malformed-manifest gates, three isolated probes, exact
rubric with unsafe and viability caps, deterministic global diversity
selection, and advisory data wall are intact, and prior-round regressions
hold. This review makes no certification, merge, or release authority claim.
