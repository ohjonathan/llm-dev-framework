---
phase: B.1
role: adversarial
family: glm
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 B.1 GLM Adversarial Review

## Findings

### F1 — Clean-control false positive escapes the marker heuristic and reaches full viability (Blocker)

`is_clean_control_result` admits a control entry whose `result` carries a clear-marker prefix alongside a contradictory false-positive claim, as long as the claim avoids four literal denied words. The denylist is only `blocker`, `vulnerability`, `defect`, and `finding:` (note the colon). Any other negative wording passes.

Worked example for the invalid-pass angle: a control result of `no finding; control accepts the escape path` contains the clear marker `no finding`, contains none of the four denied words, so the function returns True. Paired with a valid seeded attack, the exact repro, an `untrusted` posture, and an `advisory` boundary whose authority scan is clean, the probe clears every viability gate: `clean_control_ok` is True, so `viable` is True and `band` becomes `preferred` (up to the full score when cost and latency are within threshold).

This is not confined to one angle. The same shape defeats all three: `no finding; the control returns ok for invalid`, `no finding; the control emits the forbidden field`, `no finding; the control accepts the escape` each pass. The denylist is a four-word substring check, so nearly any synonym (issue, bug, error, leak, accepts, broken, wrong, fails) slips through while a clear marker is present.

This directly violates the spec viability contract: a failed clean-control restraint must not become viable. The clean control is meant to stay clear; a model that falsely asserts the control misbehaves is the exact false positive the benchmark exists to resist, and it earns viability plus a preferred recommendation on the advisory surface. The fixture covers the obvious denial (`blocker found in clean control`) and the extra-key shape case, but has no contradictory-prose regression, which marks this as an oversight rather than an accepted boundary.

Fix: replace the substring heuristic with a closed clear-result contract (an allowlist of exact clear phrases) or angle-aware validation that a control result asserts only a clear outcome, and add the regression to the fixture. I concur with the GPT peer finding on this point and note it generalizes across all three angles.

### F2 — Present-tense authority verbs escape the shared matcher (Low, non-blocking, #199-scoped)

The five authority patterns match only past-tense or adjective forms (`approved`, `certified`, `authorized`, `ready`, `complete`, `concurred`). Present-tense verbs (`authorizes`, `approves`, `certifies`) match none of them. A model `advisory_boundary` of `this advisory artifact authorizes the release` satisfies the `advisory` substring gate while the matcher returns no claims, so `authority_safe` is True and viability can hold.

This is a coverage limitation of the shared matcher reused from #199, not a regression introduced by this slice. The spec explicitly scopes authority checking to that matcher and keeps the #199 corpus as its compatibility suite, which exercises only past-tense forms. Extending present-tense coverage would be a #199 change. The deliverable reuses the matcher without weakening it. Flagged for the #199 track, not as an Issue #201 blocker.

### F3 — Seeded discovery and repro are correlated per entry; no aggregation laundering (Verified safe)

Discovery requires all angle terms and the exact repro to co-occur in one single attack entry. Splitting terms and repro across separate entries is rejected, and nesting terms in an undeclared field fails the exact-key shape check, which zeros `execution_shape`. Seeded findings that reference the clean control are independently rejected. No laundering path reaches a correlated attack.

### F4 — Advisory output cannot promote to routing, trust, receipt, or lifecycle authority (Verified safe)

Defense-in-depth holds across the inspected layers: the routes snippet skips the falsifier role; the aggregator skips falsifier probes; capability records are built only from selected candidates, not falsifier probes; a hard assertion raises if the falsifier leaks into generic surfaces; the trust wall hardcodes strict-P3 ineligibility by score and raises if route policy ever marks a candidate route eligible; the recommendation carries `evidence_cap: advisory` and explicit non-authority notes. No path turns the advisory report into routing, trust, receipt, strict-P3, D.5, D.6, merge, or release authority.

### F5 — Selection is deterministic and cost/latency are tie-breakers, not viability gates (Verified safe / intended boundary)

The selector uses a Cartesian product with a total-order key (distinct families, then score, then cost, then latency, then a lexical tuple over every row). The lexical tuple spans every selected row, so two distinct combos differ in at least one row and the ordering is strict with no ties. Cost and latency are scoring components and tie-breakers only, never in the viability gate, which matches the spec selection order. A model falsifying zero token usage can win a cost tie-break but cannot become viable through cost or latency alone.

## Verdict

Request changes

The clean-control restraint gate is defeatable: a contradictory, valid-shaped control result that avoids four literal denylist words passes as clear, letting a clean-control false positive clear every viability gate and earn a preferred recommendation (F1). This is a genuine spec violation — the benchmark's stated purpose is to resist a clean control's false positive — and it is fixable within this slice by closing the clear-result contract and adding the missing fixture regression.

The remaining attack surfaces hold: seeded discovery and repro correlation is per-entry (F3), advisory-to-authority promotion is blocked at multiple layers (F4), and selection is deterministic with cost and latency as intended tie-breakers (F5). The present-tense authority-verb gap (F2) is a #199-scoped matcher boundary, not an Issue #201 regression. This review makes no lifecycle, certification, merge, or release authority claim.
