---
id: i205-sboxfs-D.2-r7-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 7 — Codex Host Pin Record (pre-wave verified; launch REJECTED at the host approval layer)

**This is CONTROL-PLANE / ROUTING PROVENANCE ONLY.** It records the operator's process-local route
verification for the Round-7 Codex invocation, and the fact that **the invocation was never created**.
It makes **no** statement about any verdict, any finding, any seat's countability, or the D.2 gate.

**NO CODEX ROUND-7 SEAT RAN.** See "Launch attempt" below. **Nothing in this record may be read as a
claim that a Codex seat executed.**

**This is a fresh Round-7 record.** It is independent of the Round-6 host-pin record and carries
nothing forward from it.

## The route

The route **prepared** for the Round-7 Codex wrapper invocation — and **only** that invocation — was a
process-local `PATH` selecting `/Applications/ChatGPT.app/Contents/Resources/codex` and its
**adjacent** `/Applications/ChatGPT.app/Contents/Resources/codex-code-mode-host`. **The invocation was
never created**, so this route was prepared and pinned but never exercised.

- `CODEX_CODE_MODE_HOST_PATH` was **unset**, and **remained unset** throughout.
- The **Gemini and GLM invocations receive NO path override.**
- **Nothing is installed, linked, upgraded, or changed globally.** The override is process-local to the
  Codex dispatch only.
- The reviewer seat itself must **not** inspect, probe, hash, sign-check, enumerate, relocate, or alter
  the Codex installation. This verification is the **operator's alone**, performed outside the reviewer
  session.

## Pre-wave verification — `2026-07-13T01:27:59Z`

Verified **before** the Round-7 packet is dispatched, so the pins cannot be written after the fact:

- `CODEX_CODE_MODE_HOST_PATH` **unset**;
- **host-level strict `codesign` verification passes on both** executables, and **both satisfy their
  designated requirements**;
- both executables carry OpenAI `TeamIdentifier` **`2DC432GLL2`**;
- version **`codex-cli 0.144.0-alpha.4`**.

### Content pins — pre-wave

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

## Target binding

The **seven authorized product paths** are **cleanly bound** to the frozen target
`2d7442b572525dc001542482ef4d0658b5480a2e`: at **HEAD** and in the **working tree** they are
**byte-identical** to that target. **No product-path residue is outstanding.**

## Launch attempt — REJECTED at the host approval layer

At the concurrent Round-7 launch attempt, **the host approval layer rejected the Codex external review
as high-risk external data egress.**

The rejection occurred **before any Codex process was created** and **before the reviewer prompt was
transmitted**. Consequently, **none of the following exists for Round-7 Codex**:

- no capture; no prompt snapshot; no raw or stderr capture;
- no result row; no receipt; no artifact;
- no reviewer session; no verdict; no evidence label.

**What this is, stated exactly.** This is **control-plane / routing provenance**: an approval-layer
decision taken **upstream of the provider**. It is **NOT**:

- **not** a provider or model failure — no provider was reached;
- **not** a product finding — no product code was executed or reviewed;
- **not** a fallback trigger — there is nothing to fall back from, and no fallback is authorized;
- **not** a review seat — **no Codex seat ran, in any degraded, partial, or downgraded form.**

**No failed dispatch row may be invented for this.** There was no dispatch. A synthesized failure row
would fabricate a capture that does not exist.

## Post-attempt verification — `2026-07-13T01:51:34Z`

Verified **after** the rejected launch attempt, against the exact pre-wave pins:

- Codex CLI sha256 **unchanged**:
  `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4`;
- adjacent code-mode host sha256 **unchanged**:
  `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713`;
- **host-level strict `codesign` passes on both**, and **both satisfy their designated requirements**;
- both executables carry OpenAI `TeamIdentifier` **`2DC432GLL2`**;
- `CODEX_CODE_MODE_HOST_PATH` **remained unset** throughout;
- version **`codex-cli 0.144.0-alpha.4`**.

**Both pins matched. The route stayed coherent and unchanged across the attempt** — which is expected,
since nothing was ever launched through it.

## No later Round-7 Codex launch is authorized

**A Codex launch after this rejection would be sequential stitching — a same-wave cure — and is
therefore NOT authorized.** Round 7 was dispatched as **one concurrent wave**; bolting a later Codex
run onto it would stitch a sequential seat into a concurrent board and manufacture the appearance of a
wave that never happened. **The remedy is never a late seat.**

## Scope, stated exactly

- **Control-plane / routing provenance only.** This record makes **no** product claim, **no** verdict,
  **no** finding, **no** countability statement, and **no** gate statement.
- **It does not claim, in any form, that a Codex seat ran.** It claims the opposite: none did.
- The board-level consequence of a missing Codex seat is **adjudicated separately**, on the wrapper
  evidence — **not here**.

## Verdict

Process-local Codex CLI/host pair verified **pre-wave** and **post-attempt**, **unchanged**, with the
override unset and the frozen seven-path target cleanly bound. **The Round-7 Codex launch was rejected
by the host approval layer as high-risk external data egress, before any process was created and before
the prompt was transmitted; no capture, result row, receipt, artifact, session, verdict, or evidence
label exists, and no Codex seat ran.** Control-plane routing provenance only — no product claim, no
verdict, no finding, no countability statement, and no gate statement. **No later Round-7 Codex launch
is authorized.**
