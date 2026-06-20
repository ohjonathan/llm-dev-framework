# PR #80 S2 Redaction Review Brief

## Scope

Review the S2 implementation on branch `codex/model-routing-redaction`.
S2 adds verifier-enforced redaction and endpoint-origin audit checks before
future OpenCode, GLM, router, or API-key-consuming runtime work.

This implementation is deliberately metadata/verifier scoped. It does not add
OpenCode, GLM, provider-router, API-key, or new runtime execution support.

## Files To Inspect

- `scripts/_lib/route_redaction.py`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`
- `examples/model-routing-redaction-fixture.py`
- `examples/model-routing-redaction-fixtures/`
- `examples/model-routing-contract-gates-fixture.py`
- `scripts/verify-all.sh`

## Implementation Contract

S2 centralizes redaction and endpoint-origin policy in
`scripts/_lib/route_redaction.py`. The helper recognizes only exact positive
markers: `<redacted>`, `<redacted:env>`, `<redacted:secret>`, and
`<secret-redacted>`.

Verifier checks must reject unredacted known secret/env key names, bearer-style
authorization values, provider-token prefixes, JWT-shaped strings, long
base64/base64url-like secrets, conservative high-entropy strings, URLs with
credentials, and URLs with secret-bearing query parameters.

Structured env/config snapshots must be checked as structured data when they
are lists, dicts, JSON, or YAML. The implementation must not rely only on flat
string scanning for `command_env_redacted` or `provider_config_redacted`.

Endpoint-origin policy applies to explicit non-first-party/router-compatible
route metadata. Such rows must include either redacted endpoint audit evidence
or an explicit public disclosure:

- Redacted audit: `endpoint_origin_redacted: true`,
  `endpoint_origin_hash: sha256:<64 hex>`, and a coarse lowercase
  `endpoint_origin_label`.
- Public disclosure: `endpoint_origin_public: true`, a safe HTTPS
  `endpoint_origin_public_url`, hash, and coarse lowercase label.

Public URLs must not include userinfo, query strings, fragments, private or
internal hosts, tenant-like labels, or secret-bearing URL shapes. Raw endpoint
or base-url fields outside the explicit public URL field must fail by default.

The optional S2 fields are receipt/result metadata only. They must not change
`family`, `serving_provider`, `execution_cli`, `wire_protocol`,
`evidence_trust_tier`, model restrictions, or strict-P3 cardinality.

Lifecycle verification must validate both receipt metadata and any matched
dispatch-result row so a receipt cannot launder cleaner redaction metadata than
the wrapper dispatch result.

File-surface scanning is scoped to rows/receipts that carry explicit S2
route/redaction metadata, or whose derived route trust requires endpoint-origin
audit. When in scope, prompt/stdin/raw/stderr/artifact files are scanned after
the existing hash/existence checks.

Stable diagnostic substrings expected by fixtures include `secret-redaction`,
`endpoint-origin`, `unredacted`, `high-entropy`, and `secret-bearing-url`.

## Required Challenges

Reviewers should actively try to find:

- False negatives for env-key leaks, bearer values, JWT-shaped values,
  high-entropy strings, base-url credentials, and secret-bearing URLs.
- False positives against safe redacted markers, ordinary public HTTPS URLs,
  benign short IDs, and historical review prompts that discuss secret classes.
- Endpoint audit leakage through raw endpoint/base-url fields, public URL
  query/userinfo/fragment, internal hosts, private addresses, or tenant-like
  labels.
- Forged or malformed marker attempts, including case changes and non-string
  marker objects.
- Structured parsing gaps between JSON, YAML, dict/list values, nested env
  snapshots, and flat text scans.
- Cardinality or trust-tier drift caused by optional redaction fields.
- S3/S4 readiness risks that should remain open rather than smuggled into S2.

## Validation Already Run By Implementation Session

The implementation session ran the following before review-board dispatch:

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-all.sh`

Reviewers should not trust this list as their own direct-run evidence unless
they rerun commands themselves. Static review findings are sufficient for the
Claude and Gemini seats; the GPT verifier may run bounded targeted commands.
