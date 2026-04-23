---
id: 21-downstream-compose-rationale
role: downstream-compose-rationale
version: 1.4.0
required_tokens:
  - DELIVERABLE_ID
---

# Template 21 — Downstream-Compose Rationale (v1.4+, M4 path b)

Template for the downstream deliverable's rationale artifact when
its Phase-A spec composes an upstream-deliverable-owned path
narrowly, rather than requesting an upstream surface change (path
c) or clarifying its own acceptance rule (path a). See
`playbook.md § Phase A — D8-publication-gap resolution` for the
full three-branch decision tree + selection rule.

This template is paired with the manifest's
`scope.composition_targets[]` field (v1.4+; commit 2.3). Each
`composition_targets[]` entry SHOULD be documented in one Template
21 artifact for the downstream's review-board to consult.

**When NOT to use path (b).** If the acceptance rule requires a
surface the upstream has NOT published AND cannot be satisfied by
narrow reading of an existing upstream primitive → path (b) is
wrong. Return to path (a) (spec wording is the gap → D.3.1) or
path (c) (upstream surface genuinely missing → D8.1 mini-escalation).

---

## BEGIN DOWNSTREAM-COMPOSE ARTIFACT

```markdown
---
role: downstream-compose-rationale
deliverable_id: <DELIVERABLE_ID>
phase: A
# The upstream deliverable whose surface this downstream composes.
upstream_deliverable_id: `<upstream-deliverable-id>`
# The specific path(s) this downstream reads narrowly. Each MUST
# appear in the manifest's scope.composition_targets[] with a
# matching shares_with_deliverable_id.
composed_paths:
  - <path>
# The upstream's existing precedent that authorizes the narrow read.
upstream_precedent:
  path: <upstream spec / source path>
  section: <upstream spec section or line>
  quote: "<short verbatim quote of the sanctioned precedent>"
# Short slug for the composition.
slug: <short-kebab-case>
---

# Downstream-Compose Rationale — <DELIVERABLE_ID> / <slug>

## Context

Which upstream surface the downstream deliverable composes + why
narrow composition is the correct resolution (vs. path a
scope-refinement or path c D8.1 mini-escalation).

- **Downstream need:** <what acceptance rule requires the upstream read>
- **Upstream surface consulted:** <path + section + quote from precedent>

## Composition shape

Exact read-through mechanism. Cite the downstream code site + the
upstream module. The read MUST be narrow — no transitive expansion
of dependency.

- **Downstream read site:** <file:line in downstream's allowed_paths>
- **Upstream read target:** <file:line in upstream's allowed_paths>
- **Operation:** <e.g., module import + function call, direct SQL
  query against upstream-documented schema, read-only property
  access, etc.>

## Selection-rule attestation

Confirm path (b) is the correct resolution:

- [ ] The upstream HAS PUBLISHED sufficient primitives — narrow
      composition against them satisfies the acceptance rule.
- [ ] The gap is NOT in the upstream surface (else path c).
- [ ] The gap is NOT in the downstream spec's acceptance-rule
      wording (else path a).
- [ ] No upstream surface change is required.
- [ ] The manifest's `scope.composition_targets[]` includes the
      composed path with rationale + shares_with_deliverable_id.

If any checkbox cannot be checked → path (b) is wrong. Halt and
return to the playbook's three-branch decision tree to select the
right path.

## Boundary discipline

- **Downstream MUST NOT mutate upstream-owned state.** Composition
  is read-through only. Any write path requires path (c) D8.1
  mini-escalation so upstream can authorize it.
- **Downstream MUST NOT extend the composed read beyond the cited
  precedent.** If the acceptance rule grows past what the cited
  precedent authorizes, re-evaluate the decision tree.

## Review-board hand-off

This artifact is a first-class review input. B.1 / D.2 reviewers
cross-check that:
  1. The composed path appears in `scope.composition_targets[]`.
  2. The upstream precedent quoted here exists verbatim at the
     cited location (direct-run evidence).
  3. The read is narrow — no downstream code path performs
     implicit writes against the upstream.
```

## END DOWNSTREAM-COMPOSE ARTIFACT

---

## Halt conditions

- Any selection-rule checkbox unchecked → path (b) wrong. HALT
  and return to the playbook decision tree.
- `upstream_precedent.quote` empty → no precedent cited means
  this is NOT a narrow composition; it is a new coupling. HALT —
  promote to path (c) D8.1 mini-escalation OR revisit acceptance
  rule with path (a).
- `composed_paths[]` includes a path that the manifest does NOT
  declare in `scope.composition_targets[]` → schema violation.
  HALT and update the manifest first.

## Provenance

- Retro §5 M4 three-class D8-publication-gap taxonomy, path (b).
- D11 A-r6 sanctioned direct-SQL precedent (live exemplar):
  D11 needed to read `job_runs.status='running'` for lease reclaim;
  D8 § 7.3 had a sanctioned direct-SQL precedent for this read;
  D11 composed narrowly rather than requesting a new D8 surface.
- Retro §9 guard-rails #11 (do not collapse two-phase commit into
  single transaction) + #16 (advisory-adversarial stays non-gating)
  complement this path by keeping boundary invariants clear.

v1.4 Phase 3 commit 3.3 (M4) introduced this template.
