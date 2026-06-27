---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave0-l2-readj
status: completed
---

# B.1 Design Review — W0-L2 coverage-manifest contract (`manifest/coverage-manifest.schema.yaml`)

Reviewed the frozen, byte-unchanged schema against spec
`docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md`. No file edits
proposed (frozen contract, expected + correct).

## Findings

| # | Peer-lens criterion | Disposition | Authority (schema ↔ spec) |
|---|---|---|---|
| 1 | `coverage_complete` adds strictness only, never relaxes `strict_p3_core` | Sound | Schema L482–518: plain boolean, no `strict_p3_core` value; `additionalProperties:false` blocks `evidence_trust_tier` everywhere; spec §3 (`D.6 = strict_p3_core AND coverage_complete` strictly stronger) |
| 2 | Fail-closed absent-state: missing closure inputs ⇒ not complete | Sound | Schema L25–45 header matrix; spine-only `required` (L92–100); closure fields optional-in-shape, strict-in-reading; spec §3.2 absent matrix ⇒ every omission denies strict closure |
| 3 | B1 gates `coverage_complete:true` on real proof | Sound | Schema L568–587 `if/then`: requires `diff_quiet_predicate` (`quiet: const true`), `governed_code_pathspec`, `path_coverage`; `not: required:[sha_ack_override]`; bare `true` fails validation; spec §3 item 4, §6 |
| 4 | B2 + disposition enum make override∩`coverage_complete:true` impossible | Sound | Schema L545–553 `if sha_ack_override present → coverage_complete const:false`; enum {`re-review`,`downgrade-from-strict-p3`} L363–366 has no bypass value; spec §6 mapping table (present+`true` ⇒ ❌ rejected) |
| 5 | Tree-binding not commit-binding; four preimages injective | Sound (P1 landed) | Schema L46–60, L141–143, L391–439: NUL-delimited tree listings, length-prefixed scope serialization; `git_object_name` shape + `git cat-file -t==tree` verifier rule; spec §7, §7.1 (injectivity proven by `examples/v2-wave0-l2-digest-injectivity-fixture.py`), §7.2 |
| 6 | FK to L1 `run_id` non-orphan; `additionalProperties:false` | Sound | Schema L101 top-level + L173/L218/L255/L318 nested `additionalProperties:false`; `run_id` FK L113–119 (no-orphan rule); spec §2 (references L1, no duplication, W0-T0 §8) |

### Known already-adjudicated residuals (not new blockers — confirmed present and bounded)

- **digest-injectivity P1** — fix landed (NUL field/record delimiters for tree listings; length-prefix for scope serialization); documented MINOR closed.
- **empty `path_coverage: []`** — schema-valid under B1 (field present, no `minItems`); fail-closed is enforced by the derive-never-trust rule (spec §3): Wave-1 recomputes `coverage_complete` from proof fields + live git state, so empty ⇒ no path proven reviewed ⇒ gap ⇒ denied. Documented MINOR, verifier-layer by design.
- **tree-identity (`git cat-file -t==tree`)**, **unique-by-`path` per-path invariant**, **docs/review-board exclude-prefix coverage** — all explicitly Wave-1 verifier rules by design (spec §7.2, §1.1, §5; schema cross-field/`uniqueItems` notes), not schema gaps.

### Cross-checks performed
- B1/B2 asymmetry is self-consistent: B2 forces `false` on override-present; B1 on the `true` face also `not: required:[sha_ack_override]`, so the two branches reinforce (override+`true` rejected on both faces).
- `disposition` enum exhaustively closes the bypass path (no third value).
- Four canonical preimages each have a single fixed recipe (§7.1) and injectivity is fixture-proven.
- No `evidence_trust_tier` surface anywhere; spine-to-body additive-only boundary intact.

## Verdict
Approve

The design soundly realizes the W0-L2 spec intent across all six peer-lens
criteria. The two draft-07 `if/then` conditionals (B1 proof-required, B2
override-forces-false) plus the closed `disposition` enum make the
"override preserves strict closure" and "complete-by-bare-assertion" shapes
structurally invalid at the schema layer, and the derive-never-trust rule
carries the remaining fail-closed responsibility to the Wave-1 verifier where
the contract intentionally defers it. Only the known, already-adjudicated
residuals remain (P1 digest-injectivity fix landed; empty-array and the three
verifier-layer rules are documented MINORs / Wave-1-by-design). No genuine new
design soundness hole found; no contract re-open required.
