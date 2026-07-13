---
id: i205-sboxfs-D.2-r6-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 6 — Codex Host Pin Record (pre-wave and post-wave)

**This is ROUTING EVIDENCE ONLY.** It records the operator's process-local route verification for the
Round-6 Codex invocation, **before** and **after** the wave. It makes **no** statement about any
verdict, any finding, any seat's countability, or the D.2 gate.

## The route

Only the **Codex** wrapper invocation received a process-local `PATH` selecting the signed
ChatGPT.app `Resources` directory — its `codex` CLI with the **adjacent** `codex-code-mode-host`.
`CODEX_CODE_MODE_HOST_PATH` was **unset** and **remained unset** across the wave. Nothing was
installed, linked, upgraded, or changed globally, and the **Gemini and GLM invocations did NOT receive
the path override**.

## Pre-wave verification — `2026-07-13T00:38:47Z`

Verified **before** the Round-6 packet was dispatched, and **committed independently at `a544dcf6`
before the packet was frozen and before any dispatch**, so the pins could not be written after the
fact:

- `CODEX_CODE_MODE_HOST_PATH` **unset**;
- **strict** signature verification **passes on both** executables;
- both executables carry OpenAI team `2DC432GLL2`;
- version `codex-cli 0.144.0-alpha.4`.

## Post-wave verification — `2026-07-13T00:56:48Z`

Verified **after** the wave, against the same pins:

- Codex CLI sha256 **unchanged**;
- adjacent code-mode host sha256 **unchanged**;
- **strict** signature verification **passes on both** executables;
- both executables carry OpenAI team `2DC432GLL2`;
- `CODEX_CODE_MODE_HOST_PATH` **remained unset** throughout;
- version `codex-cli 0.144.0-alpha.4`.

## Content pins — identical pre-wave and post-wave

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

**Both pins matched across the wave. The route was coherent and unchanged.**

## Scope, stated exactly

- **Routing evidence only.** The Codex invocation **terminated** and a **wrapper artifact exists**, but
  **this record makes no claim about it** — not about its verdict, its findings, its evidence, its
  countability, or the outcome of the D.2 gate. Those are adjudicated separately, on the wrapper
  evidence.
- The reviewer seat itself must **not** inspect, probe, hash, sign-check, or alter the Codex
  installation; this verification is the **operator's alone**, performed outside the reviewer session.

## Verdict

Process-local Codex CLI/host pair verified **pre-wave and post-wave** and **unchanged** across D.2
Round 6; routing evidence only; no verdict, no findings, no countability statement, and no gate
statement.
