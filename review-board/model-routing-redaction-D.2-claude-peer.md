---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-redaction
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing Redaction D.2 Claude Peer

## Verdict

Approve

## Findings

Bounded static inspection of `scripts/_lib/route_redaction.py`,
`scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`, the two
schemas, the executable fixture, and the tracker/proposal docs. I exercised the
helper directly against the required challenges; the targeted fixture runs green
and `S1 invariants preserved` still passes.

Challenge results (all hold unless noted):

- **Markers are exact case-sensitive strings.** `is_redaction_marker` is a
  frozenset membership test. `<REDACTED>` on a secret key is correctly flagged
  as unredacted; non-string marker objects fail `isinstance(value, str)`. Forged
  markers do not launder a leak.
- **Structured snapshot leaks (dict/list).** `validate_structured_redaction`
  recursively `_walk`s dicts/lists: secret key names, nested secret keys,
  bearer/sk/gho/JWT/high-entropy values, and secret-bearing URLs are all caught
  in dict/list snapshots. See F1 for the serialized-string sub-case.
- **No noisy false positives.** Valid markers, ordinary public HTTPS URLs, short
  IDs (`req-12345`), sha256 digests, 40-hex git SHA-1 (entropy 3.83 < 4.2),
  UUIDs, file paths, prose, and historical prompts that merely *name* secret
  classes all scan CLEAN. Entropy/length thresholds are conservative.
- **Endpoint-origin audit scoping.** `route_requires_endpoint_audit` returns
  True only for `explicit_or_route is True` AND `effective_tier !=
  first-party-native` — correctly limited to explicit non-first-party/router
  metadata. Redacted-audit and public-disclosure shapes are both enforced;
  public URLs with query/fragment/userinfo, internal/private hosts, tenant- and
  region-like labels (`tenant42`, `us-east-1`) are all rejected.
- **Raw endpoint fields fail by default.** A scheme-bearing `base_url`/
  `endpoint_url` outside the public-URL field is flagged on result rows and in
  config snapshots. See F2 for the scheme-less sub-case.
- **Lifecycle checks both sides.** `verify-lifecycle.sh` runs
  `validate_record_redaction` on receipt metadata (≈L1819) AND on the matched
  dispatch row (≈L2201), plus a receipt-vs-dispatch trust-tier disagreement
  check (≈L2212). A receipt cannot launder cleaner metadata than its wrapper
  result.
- **File-surface scanning is correctly scoped.** `redaction_scan_in_scope =
  record_requires_file_scan(...)` gates prompt/stdin/raw/stderr/artifact scans;
  they run only *after* the existing anchor/existence/hash checks
  (`elif redaction_scan_in_scope` at family-dispatch L3127/L3474 and lifecycle
  L1956/L2000/L2031). Historical first-party rows without S2 metadata are not
  scanned, so existing prompts are not broken.
- **No trust/cardinality drift.** `route_redaction.py` performs no family,
  provider, tier, or model-restriction derivation; trust stays in
  `route_trust.py`. Optional S2 fields only gate scanning and audit
  requirements. S1 contract-gate fixture still passes.
- **CSF-3 / CSF-6 closed, S3–S6 open.** Tracker marks both CSF closed in S2 with
  verifier-backed fixtures; CMN-1 (S5) and S3–S6 remain `open`. No OpenCode,
  GLM, router runtime, endpoint config, API-key, or new provider execution
  appears: the module is stdlib-only (`math`, `re`, `urllib`), no subprocess/
  network; verify-all wiring is fixture-provenance only.

### F1 (medium, non-blocking) — serialized-string snapshots scanned weakly

The schema permits `command_env_redacted` / `provider_config_redacted` to be
`type: string` (lines 321–335). When supplied as a JSON/YAML *string* rather
than a parsed object, `validate_structured_redaction` does not parse it and
applies only `_secret_shape_problem` — it never routes the string through
`scan_text_for_secrets`, so the env-assignment / key-name detector
(`ENV_ASSIGN_RE`, `is_secret_key`) is skipped. Verified:
`command_env_redacted = '{"OPENAI_API_KEY": "abc123"}'` and
`"OPENAI_API_KEY=hunter2value"` both scan CLEAN. Genuinely secret-shaped values
(sk-/bearer/JWT/high-entropy) are still caught; the gap is env-key-name
disclosure and `KEY=benign-value` assignments inside a string snapshot.
Suggested fix: for string-typed fields, attempt a JSON/YAML parse and re-walk,
or at minimum also run `scan_text_for_secrets` on the raw string.

### F2 (minor, non-blocking) — scheme-less raw endpoint field on result rows

`validate_record_redaction`'s top-level endpoint catch loop (L394–409) flags an
endpoint/base-url field only when `URL_RE.search(child)` matches (requires
`http(s)://`). A scheme-less origin such as
`base_url: "tenant.router.internal:8443"` placed directly on a result/receipt
row scans CLEAN, whereas the same value inside `command_env_redacted` /
`provider_config_redacted` is flagged by `validate_structured_redaction`
(`elif child not in (None, "")`). The disclosure still leaks host/tenant.
Suggested fix: mirror the structured-field rule — any non-empty, non-marker
value in an endpoint field on the record should fail, not just URL-shaped ones.

## Residual Risks

- F1/F2 are narrow disclosure paths, not certification blockers: both require a
  benign-shaped or scheme-less value and neither weakens detection of actual
  secret material. Recommend closing in S3 before any real OpenAI-compatible
  provider config rides these fields.
- Receipts are consistency-bound (sha256) but unsigned; HMAC/attestation remains
  future work (acknowledged in `verify-lifecycle.sh` header) and is correctly
  deferred to S6.
- Entropy/length heuristics (≥32 char, entropy ≥4.2; base64 ≥40, ≥4.0) will miss
  short structured secrets (e.g. 20-char AWS AKID); acceptable since the S2
  threat model targets the named provider token classes.
