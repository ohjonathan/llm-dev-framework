# Retro — v1-12-0-lib-consolidation (Phase E)

- **Deliverable:** `manifest/v1.12.0-lib-consolidation.yaml`
- **Outcome:** shipped on `feat/v1-12-0-lib-consolidation` (stacked on
  R3); three adversarial rounds; D.5 Approve.

## What shipped

Three shared `_lib` modules (provider_equivalence, semver,
visible_text) become the single source of truth for logic that was
copied across four scripts; the v1.11.1 R2 queued footnote vector and
the R1 round-2 NFKC question both closed in the extracted code; the
embedded-python ceiling and review-board archival policy are recorded;
`.scratch-v1-9-5/` removed.

## What worked

1. **The single-source claim was falsified by the board — three ways.**
   The slice's own G-cardinality-1 gate (`grep ... | wc -l == 1`) was
   satisfied with `--include='*.sh'` framing in my head but the real
   command found a FOURTH copy in append-supplemental-review.sh. Three
   independent lenses caught it. Acceptance gates I author are not a
   substitute for an adversary running the actual command.
2. **The success-path coverage lesson (ADV-R2-1).** verify-all was
   green while the append tool crashed, because the v1.11.0 feature
   only ever validated pre-built inventories — never ran the tool to a
   successful append. A whole class of "the tool that writes the
   evidence" was untested. Now pinned. **Generalizable audit:** any
   feature whose verifier checks ARTIFACTS should also have a smoke
   that runs the PRODUCER — candidate for a v1.12.1 coverage sweep of
   the other producer scripts (rebind-artifact, repair-redispatch,
   post-merge).

## What hurt / queued

1. **The _lib extraction itself introduced a regression** (the dropped
   import) — consolidation is not free; each consumer's call-site
   inventory must be checked against the imported surface. A
   mechanical aid (grep each removed local name against the new import
   list) would have caught it pre-dispatch.
2. **Queued to v1.12.1+:** producer-script success-path coverage
   sweep; the opportunistic heredoc migration of the three giant
   scripts continues per the recorded ceiling.

## Out of scope

- CHANGELOG v1.12.0 entry → release assembly.
- Wholesale heredoc migration (policy: opportunistic).
