---
id: i205-sboxfs-D.2-r5-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 5 — Codex Host Pin Record

This durable operator attestation records the process-local Codex route used by the Round-5 wave.
**It is routing evidence only. It is not a verdict, it makes no statement about any seat's
countability, and it makes no statement about the D.2 gate.**

Only the **Codex** wrapper invocation received a process-local `PATH` selecting the signed
ChatGPT.app `Resources` directory: the `codex` CLI with its **adjacent** `codex-code-mode-host`.
`CODEX_CODE_MODE_HOST_PATH` was **unset**. Nothing was installed, linked, upgraded, or changed
globally, and the Gemini and GLM invocations did **not** receive the path override.

Immediately **before** and immediately **after** the concurrent wave, strict signature verification
passed on both executables; both carried OpenAI team `2DC432GLL2`; and these sha256 pins were
**unchanged** across the wave:

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

The wrapper result independently records the app CLI path/realpath and version
`codex-cli 0.144.0-alpha.4`.

**Scope of this record, stated exactly.** It attests that the process-local Codex CLI/host pair was
coherently pinned and unchanged across D.2 Round 5. It makes **no** statement about the Codex seat's
verdict or findings, about any seat's countability, or about the outcome of the D.2 gate. Those are
adjudicated separately, on the wrapper evidence committed at `73f6cc9f`.

## Verdict

Process-local Codex CLI/host pair remained coherently pinned across D.2 Round 5; routing evidence
only; no review certification, no countability statement, and no gate statement.
