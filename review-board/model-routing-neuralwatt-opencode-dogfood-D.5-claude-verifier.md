---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---

# S4a Neuralwatt OpenCode Dogfood D.5 Claude Verifier

## Verdict

Approve

Recommendation-only evidence. The S4a Neuralwatt + OpenCode advisory dogfood
route enforces every contract dimension in the brief, fails closed on each
forgery class, and correctly declines strict-P3 promotion
(`strict_p3_certified: false`, `merge_authority: recommendation_only`). I
independently re-ran the validation suite and statically inspected the cited
enforcement points rather than relying on the D.2 attestations.

## Consolidation of the D.2 board

- **D.2 claude-peer — Approve.** Thorough, file-and-line specific, and its
  cited enforcement points match the code I inspected. Reviewer-run suite
  results are reproduced below.
- **D.2 gemini-adversarial — Approve.** Structurally sound threat model
  (family-claim forgery, slash-launder lineage evasion, credential
  exfiltration, trust-tier escalation), but it self-discloses that it performed
  **no static inspection of the codebase** under its seat's execution limits
  and could not run `verify-all.sh`. Its verdict is therefore an attack-surface
  endorsement, not independent verification. I treat its three residual risks
  (regex robustness, env-missing skip, active credential scrubbers) as the
  verification gaps this D.5 pass is responsible for closing — all three are
  closed below.

Net: one independently-verified Approve (peer), one un-inspected Approve
(adversarial). I supply the missing independent code verification.

## Independent verification (static-inspection)

### Validation suite (reviewer-run)

- `git diff --check` → clean.
- `bash -n` on `dispatch-family-review.sh`, `verify-family-dispatch.sh`,
  `cli-probe.sh` → syntax OK.
- `python3 examples/model-routing-opencode-fixture.py` →
  `PASS model-routing-opencode-fixture` (full case matrix).
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` →
  `SKIP ... missing NEURALWATT_BASE_URL, NEURALWATT_API_KEY`, exit 0.
- `python3 examples/model-routing-redaction-fixture.py` → `OK`.
- `python3 examples/model-routing-contract-gates-fixture.py` → `PASS`.

### Contract dimensions — confirmed against source

- **Qwen lineage — enforced.** `same_family_model` uses the regex
  `^qwen(?:[0-9]+)?(?:[-_.:]|$)` byte-identically in the dispatcher
  (`dispatch-family-review.sh:828`, `:1696`) and the verifier
  (`verify-family-dispatch.sh:701`), applied per `/`-split segment so non-Qwen
  ids fail closed. Default model `Qwen/Qwen3-Coder-480B-A35B-Instruct` and
  routed ref `neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct` are admitted;
  fixtures pass.

- **Neuralwatt metadata boundary — enforced.** `family=qwen` OpenCode routes
  require `serving_provider=neuralwatt`, `opencode_provider_id=neuralwatt`,
  `opencode_base_url_env=NEURALWATT_BASE_URL`,
  `opencode_api_key_env=NEURALWATT_API_KEY` in the dispatcher
  (`dispatch-family-review.sh:849-856`) and mirrored on intent
  (`verify-family-dispatch.sh:2070-2071`) and result rows (`:2927-2929`).

- **OpenCode / Neuralwatt are not families — enforced.** The dispatcher arg
  allowlist is `codex|gemini|claude|gpt|glm|qwen`
  (`dispatch-family-review.sh:477`); `--family opencode` (`:479`) and
  `--family neuralwatt` (`:483`) are rejected with explicit "never a review
  family" diagnostics. The verifier carries the same invariant
  (`verify-family-dispatch.sh:311`). OpenCode resolves only as
  `execution_cli=opencode` under the real `{glm, qwen}` roots — no family- or
  cardinality-source promotion.

- **Redaction — enforced.** `NEURALWATT_API_KEY` and `NEURALWATT_BASE_URL` are
  in `SECRET_NAME_EXACT` (`route_redaction.py:34-35`). The verifier requires
  redacted endpoint metadata — `endpoint_origin_hash` (sha256) and coarse
  `endpoint_origin_label` (`verify-family-dispatch.sh:2833-2834`). The D.2
  receipts themselves show the surface holding: `<prompt-body-redacted>` argv,
  empty-string stderr hash
  (`e3b0c442...b7852b855`) on both dispatches, `evidence_cap_violations: 0`.

- **Failure classes — enforced.** The closed enum `{missing-auth, auth-401-403,
  not-found-404, rate-limit-429, server-5xx, timeout, malformed-output}` is
  identical in the verifier, the live probe
  (`neuralwatt-opencode-live-probe.py:27-35`), and fixture wrappers. A `failed`
  row demands a valid class; a `completed` row must not carry one — the live
  probe encodes both checks (`:172-183`).

- **Live-probe skip — confirmed by direct run.** Missing `NEURALWATT_*` yields
  a clean `SKIP`/exit 0 (`:52-64`). Re: the adversarial residual risk — once env
  is present but the `opencode` binary is absent the probe returns
  `FAIL`/exit 1 (`:66-68`) rather than `SKIP`. This is a deliberate
  "env-present signals intent to probe" choice, not a contract violation
  (the contract requires clean skip on *missing env*, which holds). It matches
  the peer's non-blocking observation; I concur it warrants a one-line tracker
  note for adopters but requires no change in this slice.

- **Recommendation-only governance — confirmed.** Dispatch intent and the
  manifest hold `strict_p3_claim: false`,
  `strict_p3_capable_evidence: false`, `strict_p3_certified: false`,
  `merge_authority: recommendation_only`,
  `mode: executable_allowlist_followup_review`. Trust derivation in
  `route_trust.py:derive_route_trust_tier` independently pins `family=qwen`
  (equivalence class not anthropic/google/openai, wire `openai-compatible` not
  native) to `self-asserted-router` regardless of stored value; a stored
  `first-party-native` that overstates the derived tier is flagged
  (`route_trust.py:142-146`), and the OpenCode branch hard-rejects
  `first-party-native` (`verify-family-dispatch.sh:2844-2845`). No promotion
  path above `self-asserted-router` exists.

## Closing the adversarial residual gaps

- **Regex robustness (slash-launder):** confirmed closed — per-segment Qwen
  match plus `opencode_model_ref` prefix/segment validation; fixtures exercise
  both launder directions.
- **Env-missing skip logic:** confirmed by direct run (clean `SKIP`, exit 0).
- **Active credential scrubbers in `route_redaction.py`:** confirmed —
  Neuralwatt names in `SECRET_NAME_EXACT`; redaction fixture passes; receipts
  show redacted argv and empty stderr.

## Verifier conclusion

The implementation enforces Qwen lineage, Neuralwatt serving-provider/metadata
boundaries, OpenCode tooling-only framing, env/secret/endpoint redaction, the
closed OpenCode failure-class enum, clean live-probe skip on missing env, and
recommendation-only governance with `strict_p3_certified: false`. The D.2 board
consolidates to Approve as recommendation-only evidence; the slice correctly
does not certify strict-P3.
