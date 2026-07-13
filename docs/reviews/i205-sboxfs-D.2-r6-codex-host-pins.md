---
id: i205-sboxfs-D.2-r6-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 6 — Codex Host Preflight (PRE-WAVE routing evidence)

**This is PRE-WAVE routing evidence only.** It records an operator verification performed **before**
any Round-6 packet dispatch. **No provider has been called.** It makes **no** statement about any
verdict, about any seat's countability, or about the D.2 gate.

## Preflight verification

At **`2026-07-13T00:38:47Z`**, before the Round-6 packet was dispatched, the operator verified the
process-local route **candidate**: the signed ChatGPT.app `Resources` directory — its `codex` CLI
with the **adjacent** `codex-code-mode-host`. Verified:

- `CODEX_CODE_MODE_HOST_PATH` **unset**;
- **strict** signature verification **passes on both** executables;
- both executables carry OpenAI team `2DC432GLL2`;
- version `codex-cli 0.144.0-alpha.4`.

Verified content pins:

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

## Scope and obligations, stated exactly

- **Pre-wave only.** This is a route **candidate** check taken before dispatch. **No provider call has
  occurred**, no seat has run, and no artifact, result row, receipt, or capture exists for Round 6.
- **No verdict, no countability, no gate statement.** Nothing here speaks to what any Round-6 seat
  will produce, whether any seat will be countable, or whether the D.2 gate will open.
- **Post-wave pins are still REQUIRED.** After the wave, the same CLI and host content hashes, strict
  signatures, and signing-team identity **must be re-verified and must match** these values. A
  mismatch — or a missing post-wave verification — leaves the Codex seat **non-countable** regardless
  of what it produces.
- The reviewer seat itself must **not** inspect, probe, hash, sign-check, or alter the Codex
  installation; this verification is the operator's alone.

## Verdict

Pre-wave Codex CLI/host route candidate verified and pinned for D.2 Round 6; routing evidence only;
no provider call yet, no review certification, no countability statement, and no gate statement;
matching post-wave pins remain required.
