---
phase: D.2
role: adversarial
family: claude
deliverable_id: model-routing-redaction
status: completed
substituted_for_dispatch_id: model-routing-redaction-D.2-gemini-adversarial
evidence_labels_used:
  - static-inspection
---
# Model Routing Redaction D.2 Claude Substitute Adversarial

## Verdict

Approve

## Findings

This is a substitution review limited to the single failed Gemini-family
dispatch; it is not a provider waiver or a strict-P3 lifecycle certification.
Static inspection of `scripts/_lib/route_redaction.py`, its two call sites in
`scripts/verify-family-dispatch.sh` (≈2650, 3129, 3476) and
`scripts/verify-lifecycle.sh` (≈1819, 1957, 2002, 2033, 2202, 2211), the review
brief, and `examples/model-routing-redaction-fixture.py`. The S2 contract is met
and is wired fail-closed; the items below are caveats, not contract breaks.

- F1 (structured JSON vs YAML/text asymmetry). `validate_structured_redaction`
  re-parses embedded JSON via `_embedded_json_value` (so key-name detection
  reaches nested JSON), but key-name detection (`ENV_ASSIGN_RE`) runs ONLY in
  `scan_text_for_secrets`, never in the structured path. A `command_env_redacted`
  /`provider_config_redacted` value that is a *string* holding a YAML/`env`-style
  dump (`KNOWN_SECRET_NAME: <low-entropy value>`) is scanned by value shape only;
  a low-entropy value under a known secret name escapes at the structured layer.
  Dict/list snapshots (the common wrapper shape) are unaffected. Narrow but
  real; matches the brief's "JSON vs YAML parsing gap" challenge.

- F2 (endpoint field-name allowlist + public-host gap). Raw-endpoint detection
  keys off `ENDPOINT_FIELD_NAMES` plus `_base_url`/`_endpoint_url` suffixes. A
  raw base URL placed in a non-allowlisted field name (e.g. `api_base`,
  `server_url`, `host`) is not treated as an endpoint field. The audit-asserted
  walk (`_url_looks_like_raw_endpoint_leak`) catches such fields only when an
  audit is already asserted AND only for private/internal/reserved hosts — a
  *public* tenant-identifying host in an arbitrary field, or any such field on a
  non-audit-asserting row, is not flagged. The brief's "raw endpoint outside the
  public URL field must fail by default" holds for the allowlist, not for novel
  field names.

- F3 (conservative value-shape thresholds — accepted false negatives). Pure-hex
  tokens return clean unless exactly 64 chars in a suspicious-digest field
  (`_high_entropy_problem`); high-entropy detection requires ≥32 chars and
  Shannon ≥4.2 (≥4.0 at ≥40). Consequences: non-64-length hex secrets, sub-32
  random secrets, deliberately low-alphabet secrets, and `Authorization: Basic`
  base64 below the entropy floor are not caught by value shape. Known prefixes
  and known secret key names still catch the common cases; fixtures confirm the
  FP-avoidance intent (uuids, md5, commit/SRI/data-URI). Documented tradeoff.

- F4 (no contract-breaking defects on the prioritized attack surfaces). Forged
  markers (case change, non-string marker objects, marker mixed with live
  secret, claim-in-wrong-field) are rejected — `is_redaction_marker` is exact and
  type-checked; `validate_endpoint_origin` requires hash+coarse-label and bans
  redacted+public, query/fragment/userinfo, private/internal/reserved hosts, AWS
  regions, and tenant-token labels. Receipt laundering is closed:
  `compare_s2_metadata` enforces field-by-field parity and both records are
  validated independently. Non-string scalars, bytes, malformed URLs, and the
  depth cap fail closed. S2 fields never feed family/provider/tier derivation, so
  no cardinality or strict-P3 promotion. No runtime/API-key/router/OpenCode/GLM
  execution is introduced (`ZAI_API_KEY` appears only as a detected name).

## Attack Notes

- Marker forgery: `<REDACTED>`/`< redacted >`/`{"<redacted>":true}` all fail the
  exact `frozenset`+`isinstance(str)` test, so a forged marker on a secret key is
  reported `unredacted`, not accepted. Pass.
- Embedded live secret beside a marker (`"<redacted> Bearer …"`) is not an exact
  marker, so shape scanning still fires. Pass.
- File-surface laundering: file scans run after hash/existence checks and only
  when `record_requires_file_scan` is true; a receipt cannot present cleaner S2
  metadata than its matched dispatch result. Pass.
- Best residual adversary path is F1 (string-encoded env dump under a known
  secret name with a low-entropy value) and the by-design scope gap below.

## Residual Risks

- R1 (by-design file-scan scope — primary residual). `record_requires_file_scan`
  skips prompt/stdin/raw/stderr/artifact scanning for rows that carry no S2
  metadata and route first-party-native (fixture `clean-non-s2-file-scan-skipped`
  expects rc 0 with a bearer value in the artifact). The easiest adversary move
  is "carry no S2 metadata, route first-party." This matches the brief's stated
  scope but is the channel S3/S4 must close before API-key-consuming runtimes
  ship; it should stay an open S3/S4 item, not be read as covered by S2.
- R2 (coarse-label leakage). `endpoint_origin_label`/public-URL host can still
  encode a tenant name that is not in the forbidden-token list (e.g.
  `acme-prod`, `acme.example.com`); coarse labels are inherently
  operator-trusted and cannot be fully validated statically.
- R3 (F1/F2/F3 above are residuals): string-encoded structured secrets, raw
  endpoints in unrecognized field names + public tenant hosts, and the
  conservative value-shape false-negative classes (hex/short/low-entropy/Basic).
- R4 (substitution scope). This single-dispatch cross-family substitution does
  not discharge the Gemini-seat evidence obligation for any other dispatch and
  is not a strict-P3 lifecycle certification.
- R5 (no execution evidence). Static-inspection only; per the brief I did not
  rerun `verify-all.sh` or the fixtures, so dynamic regressions in the verifier
  wiring are unverified from this seat.
