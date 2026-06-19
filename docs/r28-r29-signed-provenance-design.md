# R-28 / R-29 — Signed Dispatch Provenance (design residuals)

**Status: DESIGN-ONLY. No code ships with this document.** The §P9
deferral stands: local receipts remain "consistency-bound but unsigned"
(`framework.md:560`; restated `framework.md:1517-1519`). This document
resolves the five open implementation questions GitHub issue
[#66](https://github.com/ohjonathan/llm-dev-framework/issues/66) listed as
unresolved, so that the §P9 CI-hardening work is execution-ready **if and
when** a maintainer authorizes it. It pre-empts no decision; it commits no
crypto dependency, no schema field, and no verifier.

Adopter trackers ohjonathan/johnny-os#34 (R-28) and ohjonathan/johnny-os#35
(R-29) stay routed per the existing deferral recommendation.

**Citations re-pinned** (the issue pinned `main@fe12f9a`; this repo is now
post-v1.12.x):
- §P9 boundary text: `framework.md:560` ("consistency-bound but unsigned;
  HMAC + GitHub attestation is the CI hardening path") and
  `framework.md:1517-1519` ("adopters should not market local-only
  receipts as tamper-proof").
- Receipt fields the verifier already recomputes (consistency, not
  authenticity): `prompt_sha256`, `raw_output_hash`, `stderr_hash`,
  `artifact_sha256` — emitted by `scripts/dispatch-family-review.sh`
  (~`:3087-3090`, result entry ~`:3540-3580`) and recomputed by
  `scripts/verify-family-dispatch.sh`.
- No crypto primitive ships anywhere in `scripts/` / `examples/` /
  `manifest/` (grep for `hmac` / `ed25519` / `openssl …sign` / `nacl`
  returns only the R-27 `--version` regex gate and honest-provenance
  prose).
- No `.github/workflows/` exists (so "enforce mode" has nothing to run on
  — see Residual 4).

## Problem (unchanged from the RFC)

A hand-authored `dispatch-result.yaml` whose hashes are internally
consistent with hand-placed on-disk capture files passes
`verify-family-dispatch.sh --require-complete`. The verifier recomputes
sha256 over the declared paths and enforces path anchoring, supersession,
and model-pin rules — but nothing cryptographically binds the bytes to an
actual provider invocation. **Consistency is shipped; authenticity is
not.** Signing closes that gap, on the CI tier only, without changing the
local-default behavior §P9 describes.

---

## Residual 1 — Canonical-serialization byte spec + test vectors

A signature is only interoperable if every signer and verifier serializes
the signed payload to **identical bytes**. Adopt a constrained profile of
RFC 8785 (JSON Canonicalization Scheme):

1. **Encoding.** UTF-8, no BOM.
2. **Object keys.** Sorted by Unicode code point (not locale); ascending.
   Duplicate keys are forbidden (reject at sign time).
3. **Whitespace.** None. No spaces after `:` or `,`; no trailing newline.
4. **Strings.** Minimal JSON escaping: escape only `"` `\` and U+0000–
   U+001F (as `\uXXXX`, lowercase hex). Do NOT escape `/` or non-ASCII —
   emit non-ASCII as raw UTF-8 bytes. (This is the one deviation from
   naive `json.dumps`, which escapes non-ASCII by default; signers MUST
   pass `ensure_ascii=False`.)
5. **Numbers.** All signed numeric fields are **integers** (`exit_code`,
   `signed_at` as a Unix epoch second, nonce as it is a string — see
   below). Serialize integers with no leading zeros, no `+`, no decimal
   point, no exponent. **No floats appear in the signed payload** — this
   sidesteps RFC 8785 float canonicalization entirely. Reject a float at
   sign time.
6. **Booleans / null.** `true` / `false` / `null` literal lowercase.
   Prefer omitting a field over signing an explicit `null`; verifier
   treats absent and `null` as distinct, so the `signed_fields` list
   (below) fixes exactly which keys participate.
7. **Arrays.** Element order is significant and preserved.

**Signed payload shape.** The payload is a JSON object built from exactly
the keys named in an ordered `signed_fields` list (itself one of the
signed keys, so a forger cannot drop a field):

```
signed_fields = [
  "dispatch_id", "family", "role",
  "execution_provider", "execution_cli", "resolved_executable_realpath",
  "model_used", "prompt_sha256", "raw_output_hash", "artifact_sha256",
  "stderr_hash", "exit_code", "started_at", "ended_at",
  "nonce", "signed_at", "signed_fields"
]
```

Each hash field carries its existing `sha256:<hex>` string form verbatim
(the value already in the receipt). `signed_fields` is serialized as a
JSON array of strings.

### Worked test vector (the implementer's oracle)

Input field values:

```
dispatch_id  = "v1.13.0-gemini-peer"
family       = "gemini"
role         = "peer"
execution_provider = "gemini"
execution_cli      = "agy"
resolved_executable_realpath = "/opt/agy/bin/agy"
model_used   = "gemini-2.5-pro"
prompt_sha256   = "sha256:aaaa"
raw_output_hash = "sha256:bbbb"
artifact_sha256 = "sha256:cccc"
stderr_hash     = "sha256:dddd"
exit_code    = 0
started_at   = "2026-06-19T00:00:00Z"
ended_at     = "2026-06-19T00:00:01Z"
nonce        = "n-0001"
signed_at    = 1781913600
```

Canonical bytes (keys sorted by code point, no whitespace). Note the tail
order: `signed_at`, then `signed_fields`, then `started_at`, then
`stderr_hash` — `started_at`/`stderr_hash` sort AFTER `signed_fields`
because their second character ("t") orders after signed_fields' ("i").
(`signed_at` here is an illustrative epoch; the Residual 2 skew window is
measured against verification-time `now`, not against `started_at`.)

```
{"artifact_sha256":"sha256:cccc","dispatch_id":"v1.13.0-gemini-peer","ended_at":"2026-06-19T00:00:01Z","execution_cli":"agy","execution_provider":"gemini","exit_code":0,"family":"gemini","model_used":"gemini-2.5-pro","nonce":"n-0001","prompt_sha256":"sha256:aaaa","raw_output_hash":"sha256:bbbb","resolved_executable_realpath":"/opt/agy/bin/agy","role":"peer","signed_at":1781913600,"signed_fields":["dispatch_id","family","role","execution_provider","execution_cli","resolved_executable_realpath","model_used","prompt_sha256","raw_output_hash","artifact_sha256","stderr_hash","exit_code","started_at","ended_at","nonce","signed_at","signed_fields"],"started_at":"2026-06-19T00:00:00Z","stderr_hash":"sha256:dddd"}
```

`HMAC-SHA256(key="test-key-0", canonical_bytes)` and the ed25519 signature
over the same bytes become the committed golden vectors in
`examples/r28r29-canonical-vector-fixture.py` when the layer ships. A
reference canonicalizer is ~20 lines of Python stdlib
(`json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False)`
with a pre-pass that rejects floats, duplicate keys, and explicit nulls).

---

## Residual 2 — Nonce persistence / replay-window registry

The nonce defends against a replayed-signature attack (re-submitting a
valid old receipt for a new dispatch). Design:

- **Nonce form.** A signer-unique string; recommended `<key_id>-<counter>`
  or a 128-bit random hex. (Reuse of the v1.10.2 128-bit *capture* nonce
  is explicitly NOT this nonce — that one guarantees capture-id
  uniqueness, not anti-replay.)
- **Registry.** A committed append-only `review-board/.provenance/
  seen-nonces.tsv` (`<nonce>\t<signed_at>\t<dispatch_id>`). The verifier
  rejects (exit 64) a `(key_id, nonce)` pair already present with a
  different `dispatch_id`. The registry lives under the review-board so it
  is part of the same reviewed, hash-anchored artifact set.
- **Skew window.** `signed_at` must be within `[now - W, now + 300s]`;
  default `W = 86400` (24h). Outside the window → exit 64. The window
  bounds how long the registry must retain entries for replay defense; a
  pruning policy (drop entries older than `W`) keeps it bounded.
- **Registry integrity.** The registry is consistency-bound like every
  other receipt artifact (it is not itself signed in the local tier). In
  the CI tier it is regenerated/validated inside the trusted runner, so a
  tampered registry is caught by the same pipeline that validates
  signatures (Residual 4). This is the honest boundary: local-tier replay
  defense is best-effort; CI-tier replay defense is authoritative.

---

## Residual 3 — Crypto-dependency decision

Current footprint: bash + python3 + pyyaml + `shasum`, plus
`check-jsonschema`. **No crypto library.** Decision:

- **Local tier → HMAC-SHA256 (Python stdlib `hmac` + `hashlib`).** Zero
  new dependency. Explicitly weaker (the key lives on the dev box), so
  local receipts STAY "consistency-bound" in §P9 terms — HMAC here is a
  tamper-evidence aid for a single trust domain, not third-party-verifiable
  authenticity. This preserves the §P9 caveat verbatim.
- **CI tier → ed25519.** Third-party-verifiable. Requires a new dependency
  (`cryptography` or PyNaCl) OR shelling to `openssl pkeyutl -sign`.
  **Recommendation:** prefer shelling to `openssl` (already present on CI
  images, no Python dependency added) behind a thin adapter, with
  `cryptography` as a documented fallback. The dependency lands ONLY in
  the CI tier, never in the adopter's local bundle.

Rule: the local default adds no dependency; ed25519 is confined to the CI
pipeline that §P9 already names as the hardening path.

---

## Residual 4 — Enforce-mode requires a CI dispatch pipeline (hard blocker)

There is no `.github/workflows/` in this repo. `--mode enforce` has nothing
to run on. Therefore:

- The verifier (`verify-provenance.sh --mode permissive|enforce`, or an
  extension of `verify-family-dispatch.sh`) lands `permissive` first — a
  **no-op for everyone**: a missing signature is a "consistency-bound,
  unsigned" NOTE + exit 0. This is byte-for-byte today's behavior.
- `enforce` is set by the CI pipeline (not the adopter manifest, so an
  adopter cannot silently downgrade CI). It requires a minimal workflow
  that (a) runs the real dispatch on a trusted runner, (b) signs receipts
  with the bot ed25519 key from the CI secret store (or per-run OIDC),
  (c) validates signatures + the nonce registry, (d) publishes the public
  key set in a committed `trusted-signers.yaml` (`authorized_families` +
  validity windows; rotation via overlapping windows).
- **Sequencing:** the signing/verifier work MUST NOT begin before the CI
  pipeline exists, or `enforce` is dead-letter (like a version-gated
  invariant whose enum value never appears). Building the CI dispatch
  pipeline is therefore prerequisite work, tracked separately.

A `present-but-invalid` signature (bad value, unknown/expired key, wrong
signer family, nonce replay, dropped signed field) is **always** exit 64,
regardless of mode — only a *missing* signature is policy-dependent.

---

## Residual 5 — Migration / grandfathering semantics

- **Policy field.** `provenance_policy: { mode: permissive|enforce, since:
  <commit-sha-or-ISO-date> }` (top-level, optional). Absent ⇒ `permissive`.
- **Grandfathering.** Receipts whose `signed_at` (or the dispatch's commit)
  predates `since` are treated as consistency-only and never fail for a
  missing signature, even under `enforce`. This avoids a flag-day break:
  every historical receipt validates unchanged.
- **`since` form.** Recommend a **commit sha** (unambiguous, rebase-stable
  once merged) with an ISO-date alias accepted for human authoring; the
  verifier resolves a date to "first receipt committed on/after that date".
- **Trust story for grandfathered receipts.** They remain exactly as
  trustworthy as today (consistency-bound). The migration does not
  retroactively claim authenticity for pre-`since` receipts — it only
  begins requiring signatures for new ones once CI opts in, after a
  deprecation window.
- **Schema / doc changes land only when the layer ships.** The §P9 / R-22
  text changes only when signing is actually enforced; until then this
  document is the sole record and the boundary text stays verbatim.

---

## Negative fixtures to ship WITH the implementation (not now)

Mirroring `examples/r27-version-signature-fixture.py` and wired into
`verify-all.sh`: forged-unsigned-in-enforce, tampered-hash-under-valid-sig,
wrong-signer-family, replayed-nonce, dropped-signed-field, expired-key,
plus the positive canonical-vector case from Residual 1.

## Re-review triggers

- Framework ships HMAC / signed attestation → close johnny-os#34/#35 as
  superseded, re-validate this design against what shipped.
- §P9 is explicitly closed without implementation → johnny-os decides
  adopter-side residual-risk acceptance.
- A future release materially changes the §P9 text or the receipt model →
  re-pin the citations above before acting.
