---
phase: D.2
role: alignment
family: claude
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---

# D.2 Claude Alignment Review — S6a Strict-P3 Route Attestation (PR #101)

## Verdict

Approve

## Scope and method

Static inspection only. No CLI dispatch, no live Neuralwatt probe (the
orchestrator shell lacks `NEURALWATT_BASE_URL` / `NEURALWATT_API_KEY`). This
review assesses alignment of the S6a implementation against the model-routing
proposal, the S6a spec, the strict-P3 family-cardinality rules, the route-trust
tier contract, the S3/S4 OpenCode advisory precedents, the S5 Claude Code
Router lower-trust precedent, lifecycle receipt semantics, redaction policy, and
the declared HMAC/GitHub-attestation future-hardening boundary.

Cardinality posture honored: this artifact is a Claude alignment seat only. It
does not assert GPT participation and does not treat the operator-provided
GLM/Neuralwatt/OpenCode live route evidence as a GLM review-board seat.

Files inspected: `review-board/model-routing-strict-p3-attestation-review-brief.md`,
`...-dispatch-intent.yaml`, `docs/model-routing-and-tooling-abstraction-proposal.md`,
`docs/specs/model-routing-strict-p3-attestation-spec.md`,
`docs/trackers/model-routing-and-tooling-abstraction.md`,
`manifest/route-attestation-profiles.yaml`, `scripts/_lib/route_attestation.py`,
`scripts/_lib/route_trust.py`, `scripts/_lib/route_redaction.py`,
`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
`scripts/verify-lifecycle.sh`, `manifest/lifecycle-receipt-inventory.schema.yaml`,
`templates/02-phase-dispatch-handoff.md`.

## Alignment findings against the required challenges

**1. Only the exact named tuple reaches `attested-third-party` strict-P3
eligibility.** The wrapper sets `opencode_attested_route=1` only when
`family=glm`, `evidence_trust_tier=attested-third-party`, and
`route_attestation_profile_id=neuralwatt-opencode-glm-5-2-v1`
(`dispatch-family-review.sh:763-769,806-813`), and the embedded route-intent
validator further pins `model=glm-5.2`, non-advisory mode, and the GLM family
(`:879-889`). `route_attestation.py:validate_attestation_record` enforces exact
profile match on family, serving_provider, execution_cli, wire_protocol,
evidence_trust_tier, endpoint_origin_label, and the OpenCode provider/model/env
fields (`:192-211`), plus the allowed-model-id set (`:215-220`). Generic
OpenAI-compatible OpenCode routes, Neuralwatt-as-family, and slash-laundered
refs cannot reach this branch. Aligns with proposal §"attested-third-party"
(`proposal.md:288-294`) and spec §Named Profile / §Non-Goals.

**2. A stored `attested-third-party` cannot inflate trust when sidecar/profile
validation fails.** `route_trust.validate_route_trust_tier` never trusts the
stored tier for promotion; on attestation failure it clamps
`effective_tier="self-asserted-router"` and emits
`ATTESTED_THIRD_PARTY_S1_PROBLEM` plus the structural problems
(`route_trust.py:196-230`). Both verifiers then fail closed on the effective
tier: `verify-family-dispatch.sh:2946-2954` and `verify-lifecycle.sh:1815-1824,
2204-2213` reject any explicit/route row whose effective tier is not in
`STRICT_P3_ELIGIBLE_TRUST_TIERS`. Fail-closed behavior matches the spec
("verifiers must reject or clamp any stored attested-third-party claim").

**3. Inline self-copied evidence cannot satisfy strict attestation without an
external hashed sidecar.** `_load_evidence_sidecar` requires an
adopter-root-relative, traversal-checked, symlink-checked path
(`route_attestation.py:124-149`), recomputes the sidecar SHA-256 and compares it
to `evidence_artifact_sha256` (`:155-162`), then parses the sidecar and
cross-binds producer/status/profile/family/model/artifact_source/captured_at and
prompt/artifact hashes against the row (`:268-296`). An inline `live_probe`
object with no real on-disk sidecar fails at path resolution/hash. This matches
the brief's contract and is correctly characterized as hash-consistency binding,
not cryptographic proof (see finding 9).

**4. Stale / missing / wrong-producer / wrong-profile / wrong-hash / mismatched
sidecars fail closed.** Missing sidecar (`:147`), hash mismatch (`:161-162`),
wrong producer (`:264`), `status != passed` (`:266-267`), and per-field capture
binding including `captured_at` bound to the row's `ended_at` (`:269-296`) all
append problems. Staleness is closed by binding `captured_at` to the row's
`ended_at` and requiring `ended_at` to exist (`:295-296`), so a probe from a
different capture cannot be reused. Hash fields use prefix-tolerant comparison
(`_same_hash`), which is a normalization convenience, not a bypass.

**5. The normal dispatch wrapper produces strict-P3-verifiable evidence without
manual post-processing.** On a completed, exit-0 attested dispatch the wrapper
itself writes the `.route-attestation/<capture>.live-probe.yaml` sidecar
atomically (with escape/symlink guards), hashes it, and emits the
`route_attestation_evidence.live_probe` block
(`dispatch-family-review.sh:3969-4064`); the dispatch-result row
(`:4585-4621`) and the appended strict receipt (`:5036-5069`) both carry it.
This is the intended improvement over operator YAML surgery and aligns with the
spec's "must not repair result YAML after dispatch" boundary — the production
path needs no hand-editing.

**6. OpenCode raw stderr is not persisted; only sanitized bytes are bound.** For
any OpenCode route the wrapper writes a redacted stderr file, deletes the raw
capture and attempt tails, and repoints `stderr_path`/`stderr_hash` at the
sanitized artifact (`:4278-4285`); the result and receipt bind that redacted
path. `route_redaction.sanitize_text_for_route_stream` redacts env-assignments,
URLs, known token shapes, and high-entropy tokens, then re-proves the output via
`scan_text_for_secrets`, falling back to a status-marker-only summary if the
proof fails (`route_redaction.py:746-805`). The redaction verifiers remain
strict and continue to reject forged/static records whose `stderr_path` holds
raw secrets or generic high-entropy leaks (`verify-lifecycle.sh:2016-2042`).

**7. The stderr fix preserves diagnostic signal.** Failure-class detection
(`rate-limit-429`, `auth-401-403`, `not-found-404`, `server-5xx`, `timeout`,
`missing-auth`, `malformed-output`) is computed from the raw stdout/stderr
*before* deletion (`:4240-4276`), and `_safe_route_stream_summary` preserves
429/401-403/404/5xx/timeout markers even when the body is fully redacted
(`route_redaction.py:723-743`). 429/auth/not-found/timeout evidence survives
while the persisted bytes stay clean.

**8. Anti-laundering holds for family and lineage.** The `--family` allowlist
explicitly rejects `opencode`, `neuralwatt`, and `claude-code-router` as review
families with targeted diagnostics (`dispatch-family-review.sh:492-510`).
`route_attestation.py` rejects slash-laundered `model_id` (`:222-223`) and
requires `opencode_model_ref` to be `provider/model` with its model segment
equal to `model_id` (`:224-228`). Generic OpenAI-compatible and Claude Code
Router routes remain `self-asserted-router` and never reach the attested branch
(`verify-family-dispatch.sh:2143-2145,2183-2194`), preserving the S3/S4 advisory
and S5 CCR lower-trust precedents.

**9. Lifecycle verification preserves family-only cardinality and rejects
malformed S6a fields even on non-strict receipts.** Strict-P3 diversity is
derived from family lineage; serving_provider/execution_cli/opencode_provider_id/
wire_protocol/endpoint labels add no review-family cardinality (route_trust
derives trust from family stem + equivalence class; the profile lists
`provider_cardinality_multiplication` under `explicit_exclusions`). For
non-strict receipts the lifecycle verifier suppresses only the generic
`ATTESTED_THIRD_PARTY_S1_PROBLEM` line and still surfaces every structural
`route-attestation:` error — unknown profile, missing sidecar, stale capture,
hash mismatch (`verify-lifecycle.sh:1809-1814, 2197-2203`). This matches the
brief's requirement.

**10. The hardening boundary is stated honestly.** The spec
(`spec.md:73-75`), proposal (`proposal.md:291-294`), and template
(`templates/02-phase-dispatch-handoff.md:1283-1286, :699`) all describe the
sidecar as local hash-consistency evidence under the framework's self-asserted
receipt model, explicitly *not* tamper-proof until HMAC or GitHub-attestation
envelopes exist. The implementation does not overclaim, and the dispatch-intent
manifest correctly certifies `strict_p3_certified: false` with
`merge_authority: recommendation_with_operator_live_evidence`.

## Non-blocking observations (for the consolidator)

- **Verifier asymmetry on advisory rows.** `verify-family-dispatch.sh:2938-2945`
  marks `route-attestation:` structural problems as `advisory_ok=True`, relying
  on the effective-tier eligibility check (`:2946-2954`) as the hard gate. This
  is sound for attested routes (which are non-advisory, so the eligibility check
  fires fatally) and for self-asserted advisory routes (which carry inert
  attestation fields that cannot promote). The lifecycle verifier is stricter,
  keeping those structural errors hard on non-strict receipts. Net behavior
  fails closed; the asymmetry is worth a one-line note in the spec/comments so a
  future reader does not mistake the dispatch-result verifier's advisory framing
  for a relaxation of the gate.

- **Hash-consistency, not provenance.** As the docs acknowledge, a sidecar whose
  on-disk bytes match the recorded hash will validate; the gate proves
  internal consistency of a same-capture record set, not that the bytes were
  produced by an uncompromised dispatcher. This is the correct, disclosed S6a
  scope, and the right place for the future HMAC/GitHub-attestation work.

## Conclusion

The S6a implementation is faithful to the proposal, the spec, the route-trust
contract, the S3/S4/S5 precedents, the redaction policy, lifecycle receipt
semantics, and the family-only strict-P3 cardinality rule. The only
`attested-third-party` promotion path is the narrow, verifier-matched,
sidecar-hash-bound GLM/Neuralwatt/OpenCode profile; every adversarial promotion
vector in the brief fails closed. The hardening boundary is disclosed honestly.
I approve on alignment grounds, subject to the board's separate treatment of the
operator-provided live route evidence as route evidence (not a GLM review seat)
and the un-rerun live Neuralwatt probe.
