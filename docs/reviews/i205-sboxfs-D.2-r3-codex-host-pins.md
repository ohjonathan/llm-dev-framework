---
id: i205-sboxfs-D.2-r3-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 3 — Codex Host Pin Record

This durable operator attestation records the process-local Codex route used by the Round-3 wave.
It is routing evidence only, not a verdict or counted review.

Only the Codex wrapper invocation received a process-local `PATH` selecting
`/Applications/ChatGPT.app/Contents/Resources/codex`; its matching code-mode host was adjacent.
`CODEX_CODE_MODE_HOST_PATH` was unset. Nothing was installed, linked, upgraded, or changed globally,
and Gemini/GLM did not receive the path override.

Immediately before and immediately after the concurrent wave, strict signature verification passed
on both executables; both carried OpenAI team `2DC432GLL2`; and these sha256 pins were unchanged:

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

The wrapper result independently records the app CLI path/realpath and version
`codex-cli 0.144.0-alpha.4`. The completed Codex capture proves repository commands executed, and
the Round-2 provider-safety refusal did not recur. The host route was coherent and unchanged across
the wave; this record makes no statement about the review's verdict or the overall D.2 gate.

## Verdict

Process-local Codex CLI/host pair remained coherently pinned across D.2 Round 3; routing evidence
only; no review certification.
