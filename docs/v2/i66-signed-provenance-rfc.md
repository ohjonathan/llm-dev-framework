---
id: v2-i66-signed-provenance-rfc
type: atom
role: design-rfc
bundle: llm-dev-v2
status: design
date: 2026-06-26
target_release: v2.0.0
ship_now: false
issue: 66
inputs:
  - docs/v2/v2-proposal.md
  - framework.md
related:
  - R-28
  - R-29
---

# RFC (design-only): signed dispatch provenance — R-28 / R-29 (#66)

> **Design-only. Ships no crypto in v2.0.** This RFC records the design
> for the authenticity rung of the provenance ladder so it can be
> evaluated on the maintainer's own schedule. It does **not** move the
> Section P9 deferral and it incurs **no** dependency. No ed25519
> CI-tier verifier, no HMAC-SHA256 local-tier verifier, no signing
> primitive, and no schema enforcing signatures lands in v2.0.
> Implementation is contingent on explicit maintainer authorization.
> Section P9 text (`framework.md:535`/`:560`) stays verbatim: local
> receipts remain "consistency-bound but unsigned; HMAC + GitHub
> attestation is the CI hardening path and remains future work."

## 1. Status and scope

- **Status:** `design`. `ship_now: false`.
- **Issues:** #66 (framework), with adopter-side counterparts
  ohjonathan/johnny-os#34 (R-28) and ohjonathan/johnny-os#35 (R-29).
- **Provenance ladder position:** authenticity is **rung 3**. Rung 1 is
  consistency (shipped: `verify-family-dispatch.sh --require-complete`
  recomputes sha256 over the declared capture paths). Rung 2 is coverage
  (`reviewed_tree_digest`, the v2 durable-state work). Rung 3 is
  authenticity — **this RFC** — and it is deliberately the *last* rung,
  because a signature over a coverage-incorrect receipt proves only that
  a forger signed the wrong thing. Authenticity depends on coverage
  being real first; see `docs/v2/v2-proposal.md` §RC-3 / the provenance
  ladder section.
- **What this RFC is NOT:** it is not a wire protocol, not a schema
  change, not a verifier. It is the design a maintainer would implement
  *if and when* Section P9's CI-hardening path is authorized.

## 2. Threat model

### 2.1 What is shipped today (rung 1, consistency)

A `dispatch-result.yaml` is **consistency-bound**: the verifier
recomputes sha256 over the declared `prompt_path` / `stdin_path` /
`raw_output_path` / `stderr_path`, enforces path anchoring under the
artifact root, supersession integrity, and model-pin rules. This
guarantees the *bytes on disk match the hashes in the receipt*.

### 2.2 The gap (R-28 / R-29)

Consistency is **not authenticity**. Nothing cryptographically binds
the captured bytes to an *actual provider invocation*. A hand-authored
`dispatch-result.yaml` whose hashes are internally consistent with
hand-placed on-disk capture files passes
`verify-family-dispatch.sh --require-complete`. The verifier cannot
distinguish a genuine dispatch from a forged one whose hashes happen to
be self-consistent.

### 2.3 Adversary

| Property | In scope | Out of scope |
| --- | --- | --- |
| **Capabilities** | Can write any bytes to the working tree and author any `dispatch-result.yaml` with self-consistent hashes (the rung-1 forgery). | Compromise of the CI secret store / signing key itself (a different trust boundary — key custody, not receipt forgery). |
| **Goal** | Manufacture a strict-P3 receipt for a dispatch that never ran, or alter a real receipt's identity/hash fields and re-pass consistency. | Denial of service; supply-chain attacks on the CLI binaries themselves. |
| **What signing defeats** | Forgery and tampering of the **signed fields** (identity + hash fields a forger would need) once a key the verifier trusts is required. A present-but-invalid signature is always rejected. | Forgery on a host where the local HMAC key is already known to the adversary — by design the local tier is explicitly weaker (see §3.2). |

### 2.4 Trust boundary

- **CI tier (strong):** the signing key is bot-owned and lives in the CI
  secret store (or is a per-run OIDC identity). An adversary with only
  working-tree write access cannot produce a valid CI-tier signature.
- **Local tier (explicitly weak):** the HMAC key lives on the developer
  box, so an adversary with box access can sign. The local tier is
  therefore **not** marketed as tamper-proof; local receipts stay
  "consistency-bound but unsigned" in the Section P9 sense. The local
  tier's only purpose is to let a developer opt into a self-check, never
  to make a local receipt authoritative.

## 3. Design sketch

### 3.1 (a) Signed envelope

An optional `provenance_signature` block per result entry:

- `alg` — `ed25519` (CI tier) or `hmac-sha256` (local tier).
- `key_id` — identifies the verifying key in `trusted-signers.yaml`.
- `signed_fields` — the ordered list of identity + hash fields a forger
  would need to fabricate (all identity fields: `family`,
  `actual_executed_family`, `execution_cli`, `deliverable_id`, `phase`,
  `role`; all capture hashes; plus `nonce` and `signed_at`).
  `signed_fields` is itself **inside** the signed payload, so a forger
  cannot silently drop a field from coverage.
- `nonce` — anti-replay.
- `signed_at` — timestamp inside the signed payload.
- `value` — the signature.

Omittable entirely under `permissive` mode (§3.5).

### 3.2 (b) Keys and rotation

- **CI tier:** a bot-owned ed25519 key in the CI secret store (or
  per-run OIDC). Public keys live in a committed `trusted-signers.yaml`
  with `authorized_families` and validity windows. Rotation uses
  overlapping validity windows so a rotation is never a flag-day break.
- **Local tier:** an optional HMAC key on the dev box, **explicitly
  weaker** by the §2.4 trust boundary. Choosing the local tier does not
  change the Section P9 caveat — local receipts stay consistency-bound.

### 3.3 (c) Verifier (design only)

`verify-provenance.sh --mode permissive|enforce` (or an extension of
`verify-family-dispatch.sh`), aligned with the R-27 `exit 64`
hard-refusal convention:

- **Missing** signature → policy-dependent: `enforce` → `exit 64`;
  `permissive` → `exit 0` plus a "consistency-bound, unsigned" NOTE.
- **Present-but-invalid** signature (bad value, unknown/expired key,
  wrong signer family, nonce replay, a dropped `signed_field`) →
  **always** `exit 64`, regardless of mode.
- **Missing prerequisites** (no key material, no signer registry) →
  `exit 2`.

### 3.4 (d) CI vs local

CI runs `enforce`, set by the pipeline and **not** by the adopter
manifest, so adopters cannot silently downgrade CI to `permissive`.
Local-dev defaults to `permissive`, which is byte-for-byte today's
behavior.

### 3.5 (e) Migration: `permissive` → `enforce`

A `provenance_policy: { mode, since }` field governs the rollout:

1. The verifier lands in `permissive` first — a **no-op for everyone**.
   Every existing receipt passes; nothing is invalidated, restamped, or
   downgraded.
2. Receipts predating `since` are **grandfathered** as consistency-only
   (see §4 on the `unsigned-legacy` label).
3. CI opts into `enforce` only after a deprecation window. There is no
   flag-day break: a present-but-invalid signature is rejected from day
   one, but a *missing* signature on a grandfathered receipt is not.
4. Section P9 / R-22 doc text changes **only when the layer actually
   ships** — not in v2.0.

### 3.6 (f) Negative fixtures (design list, not shipped)

When the layer ships, it must ship: forged-unsigned, tampered-hash-
under-valid-sig, missing-sig-in-enforce, wrong-signer, replayed-sig,
plus a positive case — as `examples/r28r29-*-fixture.py` wired into
`verify-all.sh`, mirroring the existing
`examples/r27-version-signature-fixture.py`. **None of these ship in
v2.0**; they are listed so the eventual acceptance bar is explicit.

## 4. Legacy grandfathering — `unsigned-legacy` vs `legacy-unattested`

The per-receipt **signing-status** label is **`unsigned-legacy`**. A
receipt that predates `provenance_policy.since`, or that carries no
signature under `permissive`, is labeled `unsigned-legacy` — it is
consistency-bound but not authenticity-bound.

`unsigned-legacy` is a **distinct string** from the route-eligibility
tier **`legacy-unattested`** (a value of `evidence_trust_tier`, derived
by `scripts/_lib/route_trust.py`). The two answer different questions on
different axes and **must never be conflated**:

| Axis | Label | Question it answers | Derived by |
| --- | --- | --- | --- |
| Receipt signing status (authenticity, #66) | `unsigned-legacy` | Does this receipt carry a valid signature? | the (future) provenance verifier |
| Route eligibility tier | `legacy-unattested` | Is this route's lineage eligible to certify? | `scripts/_lib/route_trust.py` |

The authenticity label **never** feeds the strict-P3 cardinality /
eligibility derivation. This de-collision matches `v2-proposal.md` §4.3
and its axis note — the two concepts deliberately do not share a token.

## 5. Provenance ladder (design context)

```mermaid
flowchart TD
  R1["Rung 1 — Consistency (SHIPPED): sha256 over declared capture paths"]
  R2["Rung 2 — Coverage (v2 durable state): reviewed_tree_digest binds the tree"]
  R3["Rung 3 — Authenticity (#66, DESIGN-ONLY): signed receipt, HMAC local / ed25519 CI"]
  R1 --> R2
  R2 -.->|"deferred, Section P9 preserved verbatim"| R3
```

The dashed edge is the point: rung 3 is *designed*, not *built*. The
local default adds no dependency and local receipts stay
"consistency-bound but unsigned" exactly as Section P9 states.

## 6. Why this preserves Section P9

- Default `permissive` mode is the **current** behavior, unchanged.
- Signing is confined to the CI tier — precisely the "HMAC + GitHub
  attestation is the CI hardening path" that Section P9 already names as
  future work.
- The deferral recommendation declined to *ship* signing; this RFC
  answers a different question — "when the §P9 work is chosen, what is
  the design?" — without pre-empting the choice.

## 7. Open implementation questions (design residuals)

1. **Canonical-serialization byte spec + test vectors** — exact
   sorted-key UTF-8 encoding (list ordering, null handling, float/int
   forms) must be specified and vectored before any signature is
   interoperable (RFC 8785 JCS is the candidate).
2. **Nonce persistence / replay-window registry** — where verified
   nonces live, how the skew window is bounded, how the registry is
   protected.
3. **Crypto dependency choice** — HMAC-SHA256 is Python-stdlib; ed25519
   requires a new dependency (`cryptography` / PyNaCl) or shelling to
   `openssl`. The v2.0 footprint adds **none** of these.
4. **Enforce-mode gating needs a real CI dispatch path** — `enforce`
   has nothing to run on until a CI dispatch pipeline exists.
5. **Migration/grandfathering semantics** — `provenance_policy.since` as
   commit vs date, and the trust story for grandfathered
   consistency-only receipts.

## 8. Re-review triggers

- Framework ships HMAC / signed attestation → close
  ohjonathan/johnny-os#34 / ohjonathan/johnny-os#35 as superseded and
  re-validate this design against what shipped.
- Section P9 is explicitly closed without implementation → the adopter
  decides residual-risk acceptance on its trackers.
- A future release materially changes the Section P9 text or the receipt
  model → re-pin this RFC's citations before acting on it.

## 9. Execution status

Design-only. `ship_now: false`. Section P9 boundary preserved verbatim.
No crypto, schema, or signing verifier ships for #66 in v2.0.
Implementation is contingent on explicit maintainer authorization.
