---
phase: B.1
role: peer
family: glm
deliverable_id: eh-2-route-attestation-pins
status: completed
---

# EH-2 Peer Review - B.1 Design

## Findings

**Profile parsing fails closed.** `_load_profiles()` sys.exits on every degenerate input (missing file, non-list profiles, non-mapping profile, blank profile_id). `validate_attestation_record` short-circuits `False` on non-dict record, missing `route_attestation_profile_id`, and unknown profile, before touching the promotion path. Fixture pins all three degenerate inputs.

**Positive GLM profile path is meaningful.** `build_valid` constructs a fully-resolved record against the real active GLM profile in a temp adopter root with a hash-bound live-probe sidecar, and asserts `ok is True and problems == []`. The positive case is non-vacuous: every negative below mutates a real field on this record.

**Full-tuple matching is strict.** The `exact_fields` tuple (family, serving_provider, execution_cli, wire_protocol, evidence_trust_tier, endpoint_origin_label, opencode_provider_id, opencode_model_ref, opencode_base_url_env, opencode_api_key_env) is matched per-field against the profile; `allowed_model_ids` is set-membership-checked; `router_substrate` exclusion and `opencode_model_ref` `provider/model` shape + model-segment equality are enforced. Fixture pins family mismatch, disallowed model, slash laundering, and malformed model_ref.

**Stored tier cannot promote without valid same-capture evidence.** `ok` is `not problems`; the live_probe block requires producer==profile producer, status==passed, sidecar hash-bound to the declared sha, and per-binding equality (producer/status/profile_id/family/model_id/artifact_source/captured_at/prompt_sha256/artifact_sha256) cross-checked against BOTH the record's live_probe entry AND the sidecar's contents. Same-capture pins cover: model binding mismatch, captured_at≠ended_at, missing live_probe, status≠passed, sidecar sha mismatch, attacker-content sidecar.

**Redaction markers and sidecar binding are pinned.** `REDACTION_MARKERS` fixture-pinned as the closed four-marker set. Required command-env and provider-config redaction markers are equality-checked (not mere presence) against `required_command_env_redacted` / `required_provider_config_redacted`. Sidecar is bound by sha256, adopter-root-relative enforced, path-traversal and absolute paths both rejected.

No module-level findings: pins codify current source semantics; the `sys.exit()`-in-library hazard is correctly documented as EH-8 deferral, not fixed here (within scope discipline).

## Verdict

Approve
