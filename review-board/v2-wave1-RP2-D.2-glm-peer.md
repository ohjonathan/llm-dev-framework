---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-rp2
status: completed
---

# Board D (RP-2) Peer Review — V2-RP-2 W0-L3 Capability Conformance Adapter

Peer (design quality / completeness) review of the v2 Wave 1 RP-2 / T7′ W0-L3
capability-record conformance adapter at HEAD (`a1fad3e6`). Author family =
anthropic (excluded). Reviewed against the FROZEN
`manifest/capability-record.schema.yaml` and
`docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (§1 compositional
model + min-lattice, §2 identity lookup, §3 hard wall).

## Verdict
Approve

## Scope and Method

I read and ran, in this worktree:
- `scripts/model-capability-assess.py` — the harness + the T7′ W0-L3 adapter
  (`candidate_to_w0l3_record`, `build_w0l3_records`, `reach_min`,
  `harness_sandbox_layer`).
- `scripts/verify-capability.sh` — incl. the harness→W0-L3 conformance legs (5)
  and (5b).
- `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py` and
  `examples/v2-wave1-rp2-identity-lookup-fixture.py` — executed directly.
- `scripts/_lib/route_trust.py` (`derive_route_trust_tier`,
  `STRICT_P3_ELIGIBLE_TRUST_TIERS`).
- The frozen schema and the spec (§1.2 lattice, §1.3 missing-data, §2, §3).

The PEER lens is design quality / completeness / implementability without
follow-up, not hostile attacks (codex's adversarial leg owns that). I
cross-checked the codex r1 blocker against the current HEAD to confirm whether
the one outstanding follow-up is closed.

## Runs Performed

- `bash scripts/verify-capability.sh` → `VERIFY_EXIT=0`. Every leg PASSED:
  schema metaschema; no `evidence_trust_tier` + `additionalProperties:false`
  everywhere; W0 SC-2/SC-9 wall fixtures; live-harness W0-L3 conformance
  (3 records conform; off-lattice `composed_filesystem_access` REJECTED;
  smuggled `evidence_trust_tier` REJECTED); unknown-family regression (the
  `mistral` row is excluded from `capability_records[]` AND retained in the
  advisory `availability[]` view); RP-2 SC-2/SC-9 live fixtures.
- `python3 examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py`
  → PASS. A maximal self-asserted-router record validates, carries no
  `evidence_trust_tier`/receipt FK, and the engine yields
  `self-asserted-router` (not strict-P3 eligible) regardless of maximal score.
- `python3 examples/v2-wave1-rp2-identity-lookup-fixture.py` → PASS. Forged
  first-party-looking `model_id` strings (`anthropic/claude-opus-5`,
  `zai-org/GLM-5.1`, `GLM-5.1-first-party`) do not change emitted
  `route_key` identity; `model_id` is carried opaque; the `anthropic` token
  does not leak into any non-`model_id` identity field.
- `model-capability-assess.py --mode fixture --emit-capability-records` → 3
  LIVE records (`glm/glm-5.2`, `qwen/qwen3.5-397b-fast`, `glm/old-local-only`),
  each `check-jsonschema`-valid, none carrying `evidence_trust_tier`.
- `git diff 67902bb6 HEAD -- manifest/capability-record.schema.yaml` → empty
  (frozen schema byte-unchanged since the W0 D.4 freeze; neither RP-2 commit
  `da2ddf90` nor the D.4 guard `a1fad3e6` touched it).

## Design Assessment (PEER)

### The one outstanding follow-up (codex r1 blocker) is resolved at HEAD
Codex's r1 found the harness copied `candidate.family` straight into
`route_key.family` (via `candidate_to_route_key`), and `family_from_metadata`
returns the raw lowercased OpenCode family unchanged for non-GLM/Qwen/Kimi
inputs — so an accepted catalog row with family `mistral` would emit a
non-conformant W0-L3 record, and the stock verifier missed it because its
conformance leg used only `--mode fixture` (whose built-in catalog holds only
schema-accepted families). That was a genuine completeness gap.

It is closed by the D.4 guard (`a1fad3e6`), in three fail-closed layers:
- `W0L3_FAMILY_ENUM` (`scripts/model-capability-assess.py:41`) mirrors the
  frozen schema enum; `build_w0l3_records` SKIPS out-of-enum candidates from
  `capability_records[]` with a logged stderr note while keeping them in the
  advisory `availability[]`/`recommendations[]` views
  (`:1224`–`:1240`).
- `candidate_to_w0l3_record` raises `ValueError` on a direct call with an
  out-of-enum family (`:1136`–`:1142`) — defense-in-depth, refusing to mint a
  non-conformant record rather than silently coercing identity (which §2/SC-9
  forbids).
- `verify-capability.sh` leg (5b) (`:229`–`:329`) drives the hostile `mistral`
  catalog through `--api-catalog-json`/`--opencode-catalog` (not `--mode
  fixture`) and asserts (a) no out-of-enum record is emitted, (b) each emitted
  record validates, (c) the unknown-family row is excluded from records yet
  retained in `availability[]`. I reproduced this path and confirm it PASSes.

### flat→W0-L3 mapping is coherent
`recommendations[]`/`probes` are kept verbatim as a derived VIEW alongside the
canonical `capability_records[]`; both are derived over the same probe/candidate
data, and `route_key` is built by the shared `candidate_to_route_key`
(`:1038`–`:1045`) in both paths, so identity is consistent between the flat and
W0-L3 shapes. `route_key` is looked-up from the reconciled `ModelCandidate`
registry fields (family/serving_provider/execution_cli/wire_protocol), and
`model_id` is carried opaque (`minLength:1`) — SC-9 holds. The harness comment
at `:1640`–`:1649` states the records are the canonical conformant form and the
flat view is derived; this matches the dispatch framing.

### effective_route_capabilities is composed via the §1.2 min-lattice
`reach_min` (`:1085`–`:1097`) computes `min(source, cap)` under the frozen
ascending lattices `FILESYSTEM_REACH_LATTICE` / `NETWORK_REACH_LATTICE`
(`:1077`–`:1078`), returns `None` (do-not-compose) when the SOURCE layer is
omitted (§1.3), and uses the source alone when the policy cap is omitted
(`None` → no ceiling, §1.2). With `policy_caps` omitted (the harness sets no
operator clamp), `composed_filesystem_access = scoped-write` and
`composed_network_access = provider-egress` — exactly the sandbox source. The
result is always a non-contradictory `effective = min(source, cap)` field, so
the §1.2 validation trigger (a composed field exceeding an input is INVALID)
can never fire on harness output.

### Missing-data semantics are honest (§1.3)
The adapter emits `model_capabilities`, `protocol_capabilities`,
`sandbox_capabilities`, and the derived view; `adapter_capabilities`,
`runner_capabilities`, and `policy_caps` are OMITTED as genuinely unprobed.
Consequently `can_run_suite` is omitted (do-not-compose), never an implicit
`false` (`:1195`–`:1202`). `sandbox_capabilities` is a static
`harness_sandbox_layer()` declaration (`:1100`–`:1113`) of what the harness
sandbox PERMITS — correctly described as a sandbox property, not a model
property and not a trust signal. This is the correct conservative partial
record.

## Charter Invariants (confirmed)

- **SC-2 — capability never promotes trust.** No `evidence_trust_tier` field
  anywhere; `additionalProperties:false` at all 10 object nodes enforces it
  structurally. Runtime guards refuse to emit a report/records payload
  containing the string (`:1682`, `:1705`–`:1708`), and the trust wall would
  `SystemExit` if a Neuralwatt route ever derived strict-P3 eligible
  (`:1627`–`:1630`). The maximal-self-asserted-router fixture proves a maximal
  score cannot move `self-asserted-router` toward strict-P3.
- **SC-9 — identity looked-up, never parsed.** `family_from_metadata`
  (`:470`–`:485`) reads the OpenCode catalog `family` field / API `provider`
  field — never the `model_id` string. The identity-lookup fixture proves forged
  `anthropic/claude-opus-5` ids do not perturb the looked-up identity.
- **Harness LIVE output conforms to W0-L3.** All 3 emitted records validate
  against the frozen schema; the verifier also REJECTs an off-lattice mutation
  and a smuggled `evidence_trust_tier`.
- **NO cache write path (Wave 2 boundary).** Write surfaces are raw probe
  transcripts, the redacted report JSON/MD, the routes snippet, and the optional
  standalone records JSON. No fingerprint store, no invalidation engine, no
  cross-field consistency CHECK — all correctly deferred (spec §0/§6). The
  `expiry` is the documented coarse TTL backstop over a route_key the adapter
  does not own.
- **Frozen schema byte-unchanged.** `git diff 67902bb6 HEAD` on the schema is
  empty; the RP-2 commits added a producer only.

## Non-Blocking Observations

1. **`W0L3_FAMILY_ENUM` is duplicated in three places** — the schema
   (`manifest/capability-record.schema.yaml:71`–`78`), the harness
   (`scripts/model-capability-assess.py:41`), and the verifier
   (`scripts/verify-capability.sh:257`). This is a deliberate, documented
   trade-off: the schema is the contract and is never re-opened/imported, so the
   producer keeps a canonical mirror as a fail-closed guard. A drift would
   surface as a false EXCLUSION (a valid family silently skipped from
   `capability_records[]`), not a conformance violation, and the schema is
   FROZEN, so the risk is low. Not a blocker; noted for maintainability.
2. The verifier's off-lattice rejection leg (5)(b) mutates only
   `composed_filesystem_access` (`verify-capability.sh:191`–`198`); it does not
   separately exercise an off-lattice `composed_network_access`. Representative,
   not exhaustive — acceptable given the shared `reach_min` path and the enum
   symmetry.

## Conclusion

The adapter is well-designed, complete, and implementable without follow-up at
HEAD. The single follow-up raised by the codex adversarial leg (the
unknown-family non-conformance path) is resolved by the D.4 fail-closed guard,
verified by reproduction. The compositional model, the §1.2 min-lattice
composition, the §1.3 missing-data semantics, the §2 registry-lookup identity,
and the §3 hard wall are all honored; the flat `recommendations[]` view is
coherent with the canonical W0-L3 records; the conformance check in
`verify-capability.sh` is clear and correct.
