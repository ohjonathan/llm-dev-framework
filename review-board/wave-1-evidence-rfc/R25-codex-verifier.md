---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# Authorized Terminal Re-Review — row 25 — wave-1-evidence-rfc (#214)

## Original A12 blocker

My original A12 blocker is **superseded**. The retraction is complete and internally
consistent. §4.6 now withdraws all three challenged properties: pre-publication
existence, a rewrite-plus-force-push forging cost, and publisher-unforgeability. It
replaces them with the property the mechanism actually checks: at verification time,
a declared product ref reaches a commit whose tree carries the served blob at the
receipt-recorded path. The fast-forward attack is stated explicitly, the 1059-row
boundary is carried into §§4.4.1, 8.1, 12.2, 13.2, N12, H8 and H9, and surviving
historical strong wording is marked retracted rather than presented as current truth.

The cutoff reasoning is sound under this RFC's consistency-only threat model. A ref tip
or cutoff stored in the descriptor, manifest, another same-authority ref, a commit date,
or a local reflog supplies no independently controlled ordering fact. A witness could be
provided by an external transparency/timestamp service or a signed, independently
timestamped attestation over ref state, but that is the authenticity mechanism assigned
to #66 and explicitly outside #214. I found no overlooked in-repo witness that establishes
"before publication" against an actor able both to publish and fast-forward the declared
product refs.

## 1. Post-D.5 RFC corrections

The phantom `A4-legacy` correction is coherent. Tier 1 defines A3-legacy and the
strictly weaker A3-sidecar separately; A4 remains absent; the sidecar size is only a
pre-filter; present coverage is explicitly 0 of 1743; and the sidecar is forbidden from
counting as A11. I found no other named tier-1 condition that is both unconditional and
unsatisfiable.

`E_CONDITION_UNEVALUATED` is now typed and its context split is clear: recorded non-pass
at default tier 1, failure in `relocated-only`, and exclusion from byte-verified coverage
in §12.2. The reduced-coverage disposition may accept migration eligibility, but it must
state the unevaluated count and cannot relabel those citations byte-verified. That does
not launder a tier-1 non-pass into verified coverage.

The relocated-only artifact now has a path, schema and H1 owner, and default mode is
textually excluded. However, the deletion gate is still bypassable:

- **P1 — §12.1 steps 4–5 and §12.1.1 do not mechanically establish complete successful
  relocated coverage.** The stated admissibility test checks only
  `rows_checked == rows_total`, `slots_checked == slots_total`, matching `ref_tip`, and
  zero error totals. It does not require `rows_total`/`slots_total` to equal counts
  independently derived from `receipt_source`; one unique outcome for every receipt
  `(run_id, slot)`; the outcomes cardinality to equal `slots_checked`; every outcome to
  have `accepted: true`; every required condition to occur exactly once; or the aggregate
  totals to reconcile to the outcomes. Concrete failure: an artifact can declare
  `rows_total: 0`, `rows_checked: 0`, `slots_total: 0`, `slots_checked: 0`, an empty
  `outcomes` array and all-zero error totals while naming the current `ref_tip`. Every
  normative equality in §12.1.1 passes, yet no receipt row was checked and step 5 admits
  the removal commit. Even with honest nonzero declared totals, `accepted: false` outcomes
  with empty errors are not prohibited by the listed admissibility conditions. Naming the
  artifact converted prose into a file, but did not bind that file to the asserted
  property.

## 2. Earlier-pass claims at this head

The tier-1 boundary is accurate and placed at the acceptance predicate: 684 of 1743
citations have receipt hashes and receive A3-legacy; 1059 have only the recorded path and
regular-file check today. The same-path rewrite limitation is stated immediately in the
row-class table and again in the surrounding acceptance discussion.

The backfill sidecar is non-mutating by design: it references a receipt by path plus
blob/commit oid, writes only under `manifests/evidence-backfill/`, and makes unchanged
receipt blob oid an implementation acceptance test. Its strength is honestly limited to
"unchanged since C." The procedure therefore does not itself violate I5.

`relocated-only` disables tier 1 outright and assigns tier-1-only resolution
`E_RELOCATED_UNRESOLVED`; no fallback or tie-break route through tier 1 survives in the
specified mode.

Rows 26–27 establish that the six committed per-seat documents hash to the values in
`per-seat-normalization.yaml` and that their records deeply equal the canonical merged
records by `(dispatch_id, capture_id)`. They prove preservation and agreement between
those committed documents. They do **not**, by themselves, prove that the wrapper emitted
the complete original row: the hash inventory and preserved files were committed
together and there is no independent wrapper-owned hash or attestation binding the
pre-copy bytes. The gate prose should not round document agreement up to wrapper-origin
or wrapper-completeness evidence.

## 3. Gate integrity

The row-31 delimiter repair works at this head: line-start anchoring reaches rows 32–33,
row numbering is contiguous through 33, the nine manifest prerequisites reconcile with
rows 1–9, and `route-readiness.yaml` records 33 total / 31 passing. Row 33 genuinely
checks all fourteen named ancestors. The targeted D.6 verifier exits 1 on rows 9 and 25
only.

There is nevertheless another new gate blocker:

- **P1 — final-approval rows 30 and 32 can pass documents lacking their asserted
  properties.** Both commands normalize whole documents and test only that selected
  sentence fragments occur in both revisions. They never extract and compare the four
  invariant sections byte-for-byte. They also allow closure signatures to occur only in
  revision-history prose rather than in the operative predicate, taxonomy and gate.
  Concrete failure: append a weakening sentence to I5, §10.2, the §12.3 row or N5 while
  retaining each searched fragment; rows 30 and 32 still pass. Likewise, move
  `A3-sidecar`, `E_CONDITION_UNEVALUATED`, and the relocated-only path/schema into §0.6
  only and delete their operative definitions; row 32 still passes.

  The current RFC also makes row 30/§0.6's literal claim false: `git diff 9bd52d8 HEAD`
  shows additions to all four cited surfaces—§3 I5 gains the exhaustive two-artifact
  clauses, §10.2 gains the sidecar annotation, the §12.3 guarantee row gains the backfill
  annotation, and N5 gains the sidecar clause. Their invariant meaning may be preserved,
  but the statements are not byte-identical. A substring-presence test cannot prove
  either byte identity or semantic non-weakening.

Row 31 executes its narrower reconciliation claim, and row 33 executes its ancestry
claim. Rows 30 and 32 do not execute the stronger claims printed in their prerequisite
cells.

## 4. Scope and honesty

The integration-base scope predicate leaves only the five allowed lane paths. The
excluded-path sets before and after the re-pin are identical; only `4e3330cc` changed to
`35c2320`, and the old wave-base range indeed includes merged sibling-lane work. The
re-pin is therefore appropriately scoped and not weaker.

The lane remains design-only: no evidence relocation, resolver, ref tooling, product
code, receipt mutation, runtime migration, or lane-specific `verify-all` fixture is
shipped. N1–N12 and H1–H9 keep implementation and authority bounded. Provider-limited
verification exits 0; strict-P3 exits 1 with `manifest_valid`; re-adjudication exits 0;
and no strict-P3, issue-closure, or runtime-migration claim is made.

Because the removal artifact can admit deletion without complete successful outcomes,
and because two newly relied-on gate rows do not test the properties they claim (one
claiming byte identity that is factually absent), this terminal re-review introduces new
P1 blockers. Row 25 therefore remains failed despite supersession of the original A12
blocker.

## Verdict
Request changes
