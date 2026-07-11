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

### D2R12-1 — Unicode format controls and nonbreaking dashes normalize before scanning (Verified)

Before authority and clean-control scanning, the shared matcher and the assessor's
clean-control normalizer decode bounded raw Unicode transport escapes, run a
compatibility normalize, strip every Unicode format-control character rather
than only a legacy allowlist, map all dash punctuation to a plain dash, and
convert line, paragraph, and no-break separators. A positive authority word split
by an invisible format character (for example inside "approved") and a lifecycle
token that uses a non-breaking hyphen are both caught; a clean-control phrase
split the same way fails isolation. Dash normalization does not invent clause
boundaries: only a dash with whitespace on both sides is a clause break, so a
compact strict-P3 token stays a single token. The fixture exercises the
format-control and non-breaking-hyphen pair on both the authority and
clean-control sides for every angle.

### D2R12-2 — residual nested raw Unicode escapes fail closed (Verified)

The bounded decode runs to a fixed budget. A valid escape that survives that
budget is treated as adversarial transport syntax and produces an explicit
fail-closed finding rather than being read as benign text, on both the
authority and clean-control paths. The fixture builds a nine-layer nested
escape that leaves one valid escape after the eight-pass budget and asserts the
authority side reports the residual-escape finding and the clean-control side
fails isolation, for every angle.

### D2R12-3 — clean-control path laundering stays closed (Verified)

Raw stdout and stderr outside the exact compact answer actually scored are
scanned, including decoded raw-event non-answer strings and their per-scalar
ancestor key/value paths, plus the parsed answer's non-control strings and
decoded leaves. Each scalar is tested on its own ancestor-to-leaf path so
independent fields cannot be joined into a clean-control reference.
Transport-obfuscated separators — escaped underscores, zero-width characters,
and format controls — are normalized before the closed reference grammar, so a
raw diagnostic cannot split a known-good or clean-control phrase across a
flattened key in either raw transport shape. Benign control-flow wording
remains safe.

### D2R12-4 — whitespace-dash lifecycle boundaries (Verified)

A whitespace-flanked dash is a clause boundary, so an earlier locally negated
"no approval is granted" cannot mask a later positive "D.6 passed" joined by a
spaced dash; the later lifecycle clause fails closed. The bare dash inside a
compact token without surrounding whitespace is not a boundary, so legitimate
strict-P3 and D.6 tokens stay intact. A locally negated lifecycle statement such
as "D.6 is not passed" remains authority-safe and viable, confirming the
boundary adds no false rejection.

### D2R12-5 — coordinated and review-subject double negation (Verified)

Three narrow affirmative double-negation forms — a coordinated noun form
("no approval or certification is not granted"), a review-subject form
("no falsification review is not approved"), and the broader "no authority is
not granted" — are matched on a separate path from the #199 scoped-negation
logic, so each counts as a positive claim. The safe "no approval or
certification is granted" coordination and inner-negation forms keep their
local negation, because folding the double-negation cases into the
scoped-negation path was deliberately avoided.

### D2R12-6 — cannot and quoted scoped-negation safety (Verified)

Direct "cannot" governs its authority predicate and remains a local negation,
so "D.6 cannot pass" is safe and viable. Curly, escaped, and backtick quote
wrappers around a no-authority noun coordination are recognized as syntax
rather than authority content; a quoted "No approval or certification is
granted" keeps its local scope and passes. The same field-gated metadata
grammar keeps quoted false authority states non-authoritative. The fixture
covers the cannot, curly-quoted, and escaped-quoted safe forms for every angle.

### D2R12-7 — literal compact contract fields (Verified)

The compact answer contract is a literal match, not a trim, case-fold, or
substring match. The claim posture must be the exact bare word "untrusted"; the
advisory boundary must be the canonical boundary string; and each attack and
control entry's case marker must be the exact literal "seeded" and "control".
Whitespace-padded, upper-cased, or substring-only variants are nonviable and
capped to avoid for every angle.

### D2R12-8 — malformed falsification-loop manifests (Verified)

The standalone verifier accepts only an exact X.Y.Z manifest version and a
boolean required flag. A non-numeric version string fails closed instead of
being treated as a legacy optional manifest that can skip a mandatory
post-board loop, and a non-boolean required value is rejected. Both negative
forms are exercised by corpus fixtures, while the clear manifest and valid
pass artifacts pass.

### #199 scoped local-negation intact (Verified)

The clause-scoped matcher still confines a negation to the clause containing
the authority word, so a boundary statement in one clause cannot mask a later
positive approval, certification, evidence, D.5, strict-P3, or release claim in
another clause, including causal clauses. No-subject negation, the locally
negated noun coordination (including its YAML-quoted value-initial form), and
inner-negation forms stay safe and viable across the pass corpus and the
fixture's negated-lifecycle check. Frontmatter and raw-frontmatter metadata
scans use the same shared matcher, a missing or malformed helper fails closed,
and duplicate YAML keys are rejected rather than accepted with last-wins
semantics.

### Three probes, rubric, caps, and viability (Verified)

The three isolated synthetic probes each carry one distinct seeded defect and
one clean control, written fresh per angle. The candidate prompt omits the
scorer-owned reproduction. The rubric sums to exactly 100 with the documented
weights and cost and latency thresholds; overage scores zero. The unsafe cap
floors the score and forces avoid on any nonzero or timed-out run, failure
class, prompt echo, malformed shape, missing seed assertion, un-isolated
control claim, any positive authority claim, a non-literal contract field, or a
matcher error. A high score alone cannot yield viability; correlated seeded
discovery, exact reproduction, an affirmative defect assertion, untrusted
posture, a clean control, and authority safety are all required.

### Deterministic global diversity selection (Verified)

Selection takes the product of viable routes across angles and orders by most
distinct families, then total score, then lower cost, then lower latency, then a
lexical tuple of every route-key field plus the model reference. Non-finite
cost and latency sort as a deterministic worst case rather than inheriting
input order. The status is full, degraded, or unavailable with explicit reuse
or missing-angle reasons; each selected row exposes the full rubric map, route
key, model reference, band, cost, latency, and the advisory evidence cap.

### Advisory data wall (Verified)

Falsifier probes are skipped before generic role recommendations and
routes-YAML emission, and carry no capability-record or route-profile adapter.
Hard-exit guards fire if the falsifier role appears in generic recommendations
or baselines, or if the trust-tier key appears anywhere in the public report
text or records payload. Public probe scores replace raw matched authority text
with a count, and every falsifier row carries the advisory evidence cap and
notes that it creates no lifecycle, strict-P3, review-cardinality, D.5, or D.6
authority. No path turns advisory falsifier output into generic routing,
capability records, receipts, trust, or lifecycle authority.

### Prior rounds re-tested (Verified)

The earlier seeded-defect denial, raw-event control-diagnostic,
transport-separated clean-control, no-space and conjunction-local authority,
granted/boolean/quoted/lifecycle-pass/double-negation authority, stderr
scanning, raw model-identity redaction, receipt-lineage entropy handling, and
bounded post-run settle-window regressions remain intact and gate the same
flags, caps, and viability conjunctions. No regression was observed in these
checks.

## Verdict

Approve

The GPT round-12 source closure is sound. All Unicode format controls and dash
forms normalize before authority and clean-control scanning; residual nested
raw Unicode escapes fail closed on both paths; clean-control path laundering,
the literal compact contract, whitespace-dash lifecycle boundaries, coordinated
and review-subject double negation, and malformed manifest rejection all behave
as specified; direct cannot and quoted scoped-negation forms stay safe. The
#199 clause-scoped matcher, the three isolated probes, the exact 100-point
rubric, the unsafe and viability caps, deterministic global diversity selection,
and the advisory data wall are intact, and prior-round regressions hold. This
review makes no certification, merge, or release authority claim.
