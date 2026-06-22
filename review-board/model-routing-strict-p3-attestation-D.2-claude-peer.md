---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---

# D.2 Claude Peer Review — S6a Strict-P3 Route Attestation (PR #101)

Static inspection of the named-profile attestation gate for the exact
GLM/Neuralwatt/OpenCode route. No CLI dispatch, no live Neuralwatt probe, and
no other family was executed — the operator-reported live GLM probe is treated
strictly as operator-provided route evidence, not a review-board seat. This
review claims no GPT and no GLM reviewer participation.

## Verdict

Approve

The implementation satisfies the S6a contract on every focus area I was asked
to challenge. Two non-blocking caveats follow (a stale line in the review brief
and the disclosed trust-model bound); neither warrants withholding approval, but
the consolidator should record both.

## What I verified

**Exact named profile, fail-closed on every off-tuple route.**
`manifest/route-attestation-profiles.yaml` defines exactly one active profile
(`neuralwatt-opencode-glm-5-2-v1`) binding family/serving_provider/execution_cli/
wire_protocol/model + OpenCode provider id, model ref, env names, and allowed
artifact sources. `route_attestation.py:validate_attestation_record` enforces an
exact-string match on all ten tuple fields (`exact_fields`), the allowed model
set, the `provider/model` shape of `opencode_model_ref` with a model-segment
equality check, the redaction markers, the provider-config options, and the
artifact source. The dispatch wrapper (`dispatch-family-review.sh` ~L802–826,
L879–889) and both verifiers (`verify-family-dispatch.sh` L2045–2052, L2977–2992;
`verify-lifecycle.sh` via `validate_route_trust_tier`) independently re-derive
the attested route only for `family glm + expected_cli opencode +
evidence_trust_tier attested-third-party + profile neuralwatt-opencode-glm-5-2-v1
+ model glm-5.2`. The fixture exercises wrong-family, wrong-serving-provider,
wrong-execution-cli, wrong-wire-protocol, wrong-model-id, no-profile,
unknown-profile, and generic-openai-compatible-advisory (the last passes as
*advisory*, never strict). I could not find a path by which any other tuple,
generic OpenCode, CCR, `family: opencode`, `family: neuralwatt`, or `family: zai`
reaches strict-P3 eligibility — each is explicitly rejected (wrapper L492–510;
fixture `family-*-rejected` cases).

**Same-capture sidecar binding is external and hash-recomputed.**
`_load_evidence_sidecar` requires `evidence_artifact_sha256` to match
`sha256:<64-hex>`, resolves the path as adopter-root-relative with traversal/
escape guards (`_resolve_evidence_path`), recomputes the file digest, and
parses the sidecar. The binding loop then checks producer/status/profile_id/
family/model_id/artifact_source/captured_at/prompt_sha256/artifact_sha256
against **both** the inline `live_probe` object **and** the loaded sidecar,
with `captured_at` bound to the record's `ended_at`. Inline self-copied evidence
with no sidecar fails (`evidence_artifact_path` required → `sidecar-missing`/
`inline-self-copy-no-sidecar` cases); stale capture, wrong producer, wrong
profile, missing sidecar, sidecar SHA mismatch, and prompt/artifact hash
mismatches all fail closed (the fixture has a dedicated case for each).

**Failed-attestation trust clamp.** In `route_trust.py:validate_route_trust_tier`,
a stored `attested-third-party` is only retained after
`validate_attestation_record` returns ok; otherwise `effective_tier` is clamped
to `self-asserted-router` and `ATTESTED_THIRD_PARTY_S1_PROBLEM` plus the specific
attestation problems are reported. Both verifiers then fail a non-advisory route
because the clamped tier is not in `STRICT_P3_ELIGIBLE_TRUST_TIERS`
(`verify-family-dispatch.sh` L2946–2954; `verify-lifecycle.sh` L1815–1824,
L2204–2213). Critically, `opencode_attested_route_intent` requires
`not advisory_only` (L2046), so the `advisory_ok=True` softening on
route-attestation messages does **not** apply to attested routes — the detailed
problems remain fatal *and* the tier clamp fires. Forged `first-party-native`
and stored-attested-with-mutated-model cases both fail.

**Wrapper emits result + appended-receipt evidence with no manual surgery.**
On `opencode_attested_route && completed && exit 0` the wrapper writes the
sidecar atomically under `<result-dir>/.route-attestation/` with adopter-root
containment + per-parent symlink checks (L3969–4064), then embeds the identical
`live_probe` object (path + recomputed SHA) into the dispatch-result row
(L4614–4621) and the appended strict-P3 receipt (L5039–5069). The live-probe
example drives this normal path and only *reads back* the wrapper-produced
sidecar — it does not post-edit result YAML — satisfying the "production
dispatches must not rely on manual YAML surgery" requirement.

**OpenCode stderr is safe to persist while preserving failure signal.**
Raw child stderr is read transiently for 429 detection (M5 path) and for
`opencode_dispatch_failure_class` (L4241–4276), then
`sanitize_opencode_stderr_capture` rewrites it through
`route_redaction.sanitize_text_for_route_stream`; the raw + attempt stderr files
are `rm -f`'d and `stderr_path`/`stderr_hash` are repointed at the sanitized
bytes (L4278–4285). The sanitizer redacts env-assignments, secret-bearing URLs,
bearer/sk/gh/glpat/slack/oauth/aws/jwt shapes and high-entropy tokens, then
*proves* the output clean via `scan_text_for_secrets`, falling back to a
status-marker-only summary (which preserves 429/401-403/404/5xx/timeout signals)
and finally to a bare redaction stub. Result and receipt evidence therefore bind
sanitized stderr, and the redaction verifiers stay strict (the `raw-api-key-leak`
fixture case still fails).

**Anti-laundering and family-only cardinality.** Strict-P3 distinctness is
computed from `family`/provider-equivalence class only (`verify-lifecycle.sh`
L1705–1746); `serving_provider`, `execution_cli`, `opencode_provider_id`,
`wire_protocol`, and `endpoint_origin_label` are route metadata and add no
review-family seats — GLM-via-Neuralwatt remains one GLM slot, as the spec
states. `compare_s2_metadata` closes the receipt-vs-dispatch-result S2 snapshot
laundering path, and slash-laundered `opencode_model_ref` /`model_id`
(`a/b/c`) is rejected (`route_attestation.py` L222–228; fixture
`slash-laundered-model-ref`).

**Lifecycle tolerance is correctly scoped.** Non-strict receipts skip only the
generic `ATTESTED_THIRD_PARTY_S1_PROBLEM` softening message (`sc is not True`
guard, L1810 / L2198). Every *structural* `route-attestation:` error — unknown
profile, missing sidecar, stale probe, SHA/hash mismatch — is still appended on
non-strict receipts, exactly as the brief requires. Backward compatibility is
preserved: opencode/attestation keys are emitted only when the route is in
scope, so legacy result/receipt shapes are unchanged.

## Caveats (non-blocking)

**C1 — brief/implementation producer inconsistency (documentation only).**
Brief §"Implementation Contract" L78 states `live_probe.producer` must be
`model-routing-neuralwatt-opencode-live-probe.py`. The realized contract is
`dispatch-family-review.sh` — consistent across the spec (§Evidence Contract
L48–49), the profile (`live_probe_producer`), `route_attestation.py`
(`LIVE_PROBE_PRODUCER_NEURALWATT`), the wrapper payload (L4028), and the
fixture's `wrong-producer` case, which deliberately treats the live-probe
filename as the *invalid* value. The code is internally consistent and matches
the brief's own L87–91 ("the dispatch wrapper must produce…"). The stale line is
in the brief, not the implementation; the consolidator should correct the brief
rather than the code.

**C2 — hash-consistency, not tamper-proof (disclosed).** The sidecar is
produced, hashed, and embedded by the same wrapper that writes the result row
and receipt, so a single actor with write access can author a self-consistent
sidecar+row+receipt triple that passes. There is no independent proof the
endpoint was actually Neuralwatt — only that an operator with `NEURALWATT_*` env
ran the wrapper and the bytes are mutually consistent. This is honestly scoped
in spec L73–79 (hash-consistency-bound; HMAC / GitHub-attestation envelopes are
named future hardening), which directly answers the brief's honesty challenge.
The "live probe" label slightly oversells the guarantee, but the claim ceiling
is correctly disclosed and `strict_p3_certified: false` is set in the dispatch
intent. Acceptable for S6a under the framework's self-asserted receipt model.

## Scope notes

- No GPT and no GLM review seat is claimed; the reported `PASS
  neuralwatt-opencode-live-probe[glm]` lines are operator-provided live route
  evidence only. This Claude peer review did not rerun the Neuralwatt probe
  (env vars absent) and confirms `strict_p3_capable_evidence: true` /
  `strict_p3_certified: false` is the correct posture for a 2-family,
  provider-limited board.
- Evidence cap honored: static inspection only; no dynamic execution performed.
</content>
</invoke>
