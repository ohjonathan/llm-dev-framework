---
id: i205-sboxfs-D.2-r7-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: pending
---

# D.2 Round 7 — Codex Host Pin Record (pre-wave; post-wave PENDING)

**This is ROUTING EVIDENCE ONLY.** It records the operator's process-local route verification for the
Round-7 Codex invocation, performed **before** the wave. It makes **no** statement about any verdict,
any finding, any seat's countability, or the D.2 gate.

**This is a fresh Round-7 record.** It is independent of the Round-6 host-pin record and carries
nothing forward from it.

## The route

Only the **Codex** wrapper invocation will receive a process-local `PATH` selecting
`/Applications/ChatGPT.app/Contents/Resources/codex` and its **adjacent**
`/Applications/ChatGPT.app/Contents/Resources/codex-code-mode-host`.

- `CODEX_CODE_MODE_HOST_PATH` is **unset**, and must remain unset across the wave.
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

## Post-wave verification — PENDING

**Required after the wave, against the exact pre-wave pins above:**

- Codex CLI sha256 **identical** to `e48ce8a0…f2f4`;
- adjacent code-mode host sha256 **identical** to `3b7a1a7b…2713`;
- **host-level strict `codesign` passes on both**, and **both still satisfy designated requirements**;
- `TeamIdentifier` **`2DC432GLL2`** on both;
- `CODEX_CODE_MODE_HOST_PATH` **still unset**;
- version still **`codex-cli 0.144.0-alpha.4`**.

**Any mismatch on any of these — hash, signature, designated requirement, team identifier, override
state, or version — makes the Round-7 Codex seat NON-COUNTABLE, regardless of what it produced.**

## Scope, stated exactly

- **Routing evidence only.** This record makes **no** claim about the Codex seat's output — not about
  its verdict, its findings, its evidence, its countability, or the outcome of the D.2 gate. Those are
  adjudicated separately, on the wrapper evidence.
- The post-wave section is **PENDING** and must be completed from a real post-wave verification. It may
  not be pre-filled.

## Verdict

Process-local Codex CLI/host pair verified **pre-wave** for D.2 Round 7 with the override unset and the
frozen target cleanly bound; **post-wave verification is PENDING**. Routing evidence only — no verdict,
no findings, no countability statement, and no gate statement.
