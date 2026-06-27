---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave1-rp4
status: completed
---

# B.1 Design Review (peer) — v2-wave1-rp4

Route-profile secret-hygiene `scan_route_profile()` in `scripts/_lib/route_redaction.py`, assessed at the **design** level against the frozen Wave-0 contract and Wave-1 scope.

| Area | Assessment | Evidence |
| --- | --- | --- |
| Frozen contract integrity | Sound — schema + `route_trust.py` byte-unchanged | `git diff origin/main HEAD` empty for both `manifest/route-profile.schema.yaml` and `scripts/_lib/route_trust.py` |
| Realizes contract intent | Yes — raw-text scan covers what the structured walk cannot (YAML comments / unparseable lines); env-ref semantics align with the schema's `credential_refs.env.name` pattern (`^[A-Z][A-Z0-9_]*$`) | `route_redaction.py:1477` docstring; `route_redaction.py:162` `PROFILE_ENV_REF_RE` |
| Flag-vs-allow boundary | Coherent — secret-key literals + secret-bearing URLs fail closed; env-refs / redaction markers / credential-free public `https` / long repo paths / bare SHAs allowed | Pass 1 `route_redaction.py:1537`; Pass 2 delegates to merged #108 `scan_text_for_secrets` |
| Key-format variant coverage | Closed by class-fix, not enumeration — regex key-token domain and the normalizer share one source of truth (`PROFILE_KEY_NORMALIZE_SEPARATORS` / `PROFILE_KEY_TOKEN_CHARS`), so bare/quoted/hyphenated/dotted all fold identically; scan-all-per-line closes line-shadowing | `route_redaction.py:173-214`, `:1379-1407` |
| Missing enforcement | None at the design level — contract demands profile-hygiene only | fixtures `fail-quoted-secret-key`, `fail-hyphenated-secret-key`, `fail-line-shadowed-secret` all rejected |
| Wave scope correct | Yes — profile-hygiene ONLY; no cache/run-state surface; `mode` only accepts `strict` and an unknown value falls through to strict, never a silent downgrade | `route_redaction.py:1503-1514`; `verify-route-profile-hygiene.sh:11-13` (declares PROFILE-ONLY, never imports/mutates `route_trust.py`) |
| Residual | Documented should-fix only — `#api_key:` no-space comment and zero-width (`: secretval`) variants pass; narrow (high-entropy/shaped secrets in those positions are still caught by Pass 2) | probe: `scan_route_profile("#api_key: abcd1234efgh5678")` -> `[]`; concurs with prior D.2 glm-peer + D.2 codex findings |

## Design rationale (peer lens)

- **Additive layering is clean.** `scan_route_profile` is a new entry point whose Pass 2 is the sole-writer #108 `scan_text_for_secrets`; the #108 wall is verified intact (`model-routing-redaction-fixture.py` passes). No general scanner is weakened.
- **Fail-closed by default.** Block/folded indicators on a secret key (`api_key: |`, `api_key: >-`) are flagged (the indicator is not a credential ref); an empty `api_key:` is clean; an unknown `mode` never downgrades. Ambiguous shapes lean toward flag, not allow.
- **Lock-step prevents a regression class.** Deriving both the regex key capture and the normalizer from the same separator/character-class constants means a future alias form either matches both or neither — it cannot re-open a capture/normalize disagreement, which was the root cause of the r2 hyphenated bypass.
- **Scope boundary is explicit on both sides.** Both the scanner docstring and the verifier shell declare PROFILE-ONLY and defer capability-cache / run-state hygiene (RP-2 + C1) to Wave 2; nothing Wave-2 was added.

## Verification performed

- `python3 examples/route-profile-hygiene-fixture.py` -> OK (13 fixtures: 9 `fail-*` rejected, 4 `pass-*` accepted; 30 unit cases).
- `python3 examples/model-routing-redaction-fixture.py` -> OK (#108 regression wall intact).
- Independent probe of the residual: `#api_key: abcd1234efgh5678` -> `[]` (not flagged, as documented), `# api_key: …` (spaced) -> flagged, `: secretval` (zero-width) -> `[]`, `api_key: {env:NEURALWATT_API_KEY}` / `base_url: https://api.anthropic.com` -> clean.
- Confirmed frozen surfaces unchanged vs `origin/main`: `manifest/route-profile.schema.yaml` (no diff), `scripts/_lib/route_trust.py` (no diff).

## Scope boundary

Clean. The slice touches only `route_redaction.py` (additive), the new `verify-route-profile-hygiene.sh` verifier, and fixtures. No cache/run-state hygiene path, no trust-tier behavior, no `route_trust.py` mutation. Wave-2 surface (RP-2 + C1) is correctly absent.

## Verdict

Approve

The design soundly realizes the frozen Wave-0 contract for the Wave-1 profile-hygiene half: the contract's intent (profile credentials referenced, never inlined; secrets in comments/unparsed lines still caught) is implemented, the flag-vs-allow boundary is coherent, the key-format class is closed by construction, and the scope is correctly Wave-1-only with both frozen surfaces byte-unchanged. The only residual is the already-documented `#api_key:` no-space / zero-width should-fix — non-blocking and narrow (shaped/high-entropy secrets in those positions are still caught by Pass 2). This concurs with the sibling B.1 codex-adversarial and gemini-alignment verdicts.
