---
phase: D.3
role: meta-consolidator
family: claude
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---

# D.3 Consolidated Verdict — S6a Strict-P3 Route Attestation (PR #101)

## Verdict

Approve

The S6a implementation satisfies the route-attestation contract for the exact
GLM/Neuralwatt/OpenCode tuple. All three D.2 seats — Claude peer, Claude
alignment, and Gemini adversarial — independently returned **Approve** under a
`static-inspection` evidence cap. No seat raised a supported blocker. The two
recorded caveats and two residual-risk notes are non-blocking and are carried
forward below.

## Board composition and evidence posture

This board ran two reviewer families against PR #101: Claude (peer + alignment
seats) and Gemini (adversarial seat). Consistent with the dispatch intent
(`strict_p3_capable_evidence: true`, `strict_p3_certified: false`,
`merge_authority: recommendation_with_operator_live_evidence`), this is the
correct posture for a 2-family, provider-limited board.

Explicit non-claims, preserved from every D.2 seat:

- **No GPT participation.** No GPT seat was dispatched and none is claimed.
- **No GLM review-seat participation.** GLM did not sit as a reviewer. The
  operator-reported `PASS neuralwatt-opencode-live-probe[glm] glm-5.2
  (worker_file) + S6a sidecar` lines are **operator-provided live route
  evidence (route dogfood)** only — not a review-board seat. The reviewers did
  not rerun the Neuralwatt probe; the orchestrator shell lacked
  `NEURALWATT_BASE_URL` / `NEURALWATT_API_KEY`.

This distinction is the core ask of the consolidation: the S6a
route-attestation *implementation* is what the three reviewers assessed; the
live GLM/Neuralwatt/OpenCode probe is separately-labeled route evidence under
the framework's self-asserted receipt model.

## Consolidated supported findings

All findings below are corroborated by at least two seats (peer + alignment
gave line-level cites; the Gemini adversarial seat independently confirmed the
same conclusions from its attack surface).

1. **Exact named profile, fail-closed on every off-tuple route.**
   `manifest/route-attestation-profiles.yaml` defines exactly one active
   strict-eligible profile (`neuralwatt-opencode-glm-5-2-v1`).
   `route_attestation.py:validate_attestation_record` enforces exact-string
   match on all bound tuple fields, the allowed model-id set, the
   `provider/model` shape of `opencode_model_ref` with model-segment equality,
   redaction markers, provider-config options, and artifact source. The wrapper
   and both verifiers independently re-derive the attested route only for
   `family glm + opencode + attested-third-party + profile
   neuralwatt-opencode-glm-5-2-v1 + model glm-5.2`. Generic OpenCode, Claude
   Code Router, `family: opencode`, `family: neuralwatt`, `family: zai`, and
   generic OpenAI-compatible routes are all rejected or held to advisory and
   never reach strict-P3 eligibility.

2. **Same-capture sidecar binding is external and hash-recomputed.**
   `_load_evidence_sidecar` requires `evidence_artifact_sha256` to match
   `sha256:<64-hex>`, resolves an adopter-root-relative path with traversal and
   symlink guards, recomputes the on-disk digest, and cross-binds
   producer/status/profile_id/family/model_id/artifact_source/captured_at/
   prompt_sha256/artifact_sha256 against both the inline `live_probe` object
   and the loaded sidecar. Inline self-copied evidence with no sidecar fails;
   stale, missing, wrong-producer, wrong-profile, wrong-hash, and prompt/
   artifact-hash-mismatch cases all fail closed, each covered by a dedicated
   fixture case.

3. **Failed attestation clamps trust, cannot inflate.**
   `route_trust.validate_route_trust_tier` retains stored
   `attested-third-party` only after `validate_attestation_record` succeeds;
   otherwise it clamps `effective_tier` to `self-asserted-router`, emits
   `ATTESTED_THIRD_PARTY_S1_PROBLEM` plus the specific problems, and both
   verifiers fail closed because the clamped tier is not in
   `STRICT_P3_ELIGIBLE_TRUST_TIERS`. The `advisory_ok` softening does not apply
   to attested (non-advisory) routes, so the detailed problems remain fatal and
   the clamp fires.

4. **Wrapper emits result + appended-receipt evidence with no manual surgery.**
   On a completed, exit-0 attested dispatch the wrapper writes the sidecar
   atomically under `<result-dir>/.route-attestation/` with containment and
   symlink guards, then embeds the identical `live_probe` block (path +
   recomputed SHA) into the dispatch-result row and the appended strict-P3
   receipt. The live-probe example only reads back the wrapper-produced sidecar;
   production dispatches do not rely on manual YAML surgery.

5. **OpenCode stderr is safe to persist while preserving failure signal.** Raw
   child stderr is read only transiently (429 detection, F38 artifact
   discovery, failure-class classification), then
   `sanitize_opencode_stderr_capture` rewrites it via
   `route_redaction.sanitize_text_for_route_stream`, the raw/attempt tails are
   deleted, and `stderr_path`/`stderr_hash` are repointed at sanitized bytes.
   Sanitization redacts env-assignments, secret-bearing URLs, known token
   shapes, and high-entropy tokens, then proves the output clean via
   `scan_text_for_secrets`, falling back to a status-marker-only summary
   (preserving 429/401-403/404/5xx/timeout signal) and finally a bare stub. The
   redaction verifiers stay strict and still reject forged/static records whose
   `stderr_path` holds raw secrets or high-entropy leaks.

6. **Anti-laundering and family-only cardinality preserved.** The `--family`
   allowlist rejects `opencode`, `neuralwatt`, and `claude-code-router` as
   review families; slash-laundered `model_id` is rejected and
   `opencode_model_ref` must be `provider/model` with its model segment equal to
   `model_id`. Strict-P3 distinctness is computed from family lineage only;
   `serving_provider`, `execution_cli`, `opencode_provider_id`, `wire_protocol`,
   and endpoint labels add no review-family cardinality. GLM-via-Neuralwatt
   remains one GLM slot. `compare_s2_metadata` closes the
   receipt-vs-dispatch-result S2 snapshot laundering path.

7. **Lifecycle tolerance correctly scoped.** Non-strict receipts suppress only
   the generic `ATTESTED_THIRD_PARTY_S1_PROBLEM` softening line; every
   structural `route-attestation:` error (unknown profile, missing sidecar,
   stale probe, hash mismatch) is still enforced on non-strict receipts.
   Backward compatibility holds: opencode/attestation keys are emitted only when
   the route is in scope, so legacy result/receipt shapes are unchanged.

8. **Hardening boundary stated honestly.** The spec, proposal, and template all
   describe the sidecar as local hash-consistency evidence under the
   self-asserted receipt model — explicitly not tamper-proof until HMAC or
   GitHub-attestation envelopes exist. The dispatch intent certifies
   `strict_p3_certified: false`. This directly answers the brief's honesty
   challenge.

## Blockers

None. No D.2 seat raised a supported blocker.

## Non-blocking caveats carried forward

- **C1 — stale producer line in the review brief (documentation only).** The
  brief's §"Implementation Contract" (L78) states `live_probe.producer` must be
  `model-routing-neuralwatt-opencode-live-probe.py`. The realized and internally
  consistent contract is `dispatch-family-review.sh` (spec §Evidence Contract,
  profile `live_probe_producer`, `route_attestation.py`
  `LIVE_PROBE_PRODUCER_NEURALWATT`, the wrapper payload, and the fixture's
  `wrong-producer` case, which deliberately treats the live-probe filename as
  the invalid value). The brief's own L87–91 ("the dispatch wrapper must
  produce…") agrees with the code. **Fix the brief, not the implementation.**

- **C2 — hash-consistency, not tamper-proof (disclosed).** The sidecar is
  produced, hashed, and embedded by the same wrapper that writes the result row
  and receipt, so a single actor with write access can author a self-consistent
  sidecar+row+receipt triple that passes. The gate proves internal consistency
  of a same-capture record set, not that the endpoint was actually Neuralwatt.
  This is honestly scoped in the spec, and HMAC / GitHub-attestation envelopes
  are the named future hardening. The "live probe" label slightly oversells the
  guarantee, but the claim ceiling is correctly disclosed and
  `strict_p3_certified: false` is set. Acceptable for S6a.

- **N1 — verifier asymmetry on advisory rows (alignment note).**
  `verify-family-dispatch.sh` marks `route-attestation:` structural problems as
  `advisory_ok=True`, relying on the effective-tier eligibility check as the
  hard gate. This is sound (attested routes are non-advisory, so the eligibility
  check fires fatally; self-asserted advisory routes carry inert attestation
  fields that cannot promote), and the lifecycle verifier keeps those structural
  errors hard on non-strict receipts. Net behavior fails closed. Worth a one-line
  spec/comment note so a future reader does not mistake the dispatch-result
  verifier's advisory framing for a relaxation of the gate.

- **N2 — sanitization heuristics (adversarial residual).** Regex/entropy-based
  stderr sanitization could in principle miss an edge-case secret, but the
  fail-safe fallback to a status-marker-only summary mitigates leakage, and
  `scan_text_for_secrets` re-proves output cleanliness before persistence.

## Disposition

Approve the S6a strict-P3 route-attestation implementation. Recommend the
operator (a) correct the brief's C1 producer line and (b) add the N1 one-line
note to the spec/comments; neither blocks merge. Merge authority remains
`recommendation_with_operator_live_evidence`: the board certifies the
implementation as strict-P3-capable (`strict_p3_certified: false` for the board
itself), and the live GLM/Neuralwatt/OpenCode route evidence stands as
operator-provided route dogfood, not a GLM review seat and not a GPT seat.
