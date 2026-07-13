---
id: i205-sboxfs-D.2-r2-codex-host-pins
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 2 — Codex Host Pin Record

This is a durable operator attestation for the process-local Codex route used by the corrected
Round-2 wave. It is routing evidence only, not a review, verdict, fallback, or counted seat.

## Selected process-local route

Only the Codex wrapper invocation received a process-local `PATH` prefix selecting:

`/Applications/ChatGPT.app/Contents/Resources/codex`

The matching `codex-code-mode-host` was adjacent to that executable.
`CODEX_CODE_MODE_HOST_PATH` was unset. Nothing was installed, copied, linked, upgraded, or changed
globally. Gemini and GLM did not receive this path override.

The wrapper result independently records the resolved CLI path and realpath above and version
`codex-cli 0.144.0-alpha.4`. The Round-2 Codex capture proves repository commands executed, so the
Round-1 missing-host failure did not recur.

## Pre-wave pins

Immediately before the corrected concurrent wave, the operator ran strict signature verification
and sha256 checks on both executables. Both strict signature checks passed, and both binaries carried
OpenAI team identifier `2DC432GLL2`.

| Component | sha256 |
|---|---|
| Codex CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent code-mode host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

## Post-wave pins

Immediately after all three corrected-wave wrappers terminated, the operator repeated the same
strict signature, team-identifier, and sha256 checks. Both strict checks passed, both team identifiers
remained `2DC432GLL2`, and both hashes were byte-for-byte unchanged from the pre-wave values.

No mid-wave CLI or adjacent-host change was observed. The route pin therefore passed. This does not
make the failed Codex seat countable: that seat later exited on a provider safety refusal with no
artifact or receipt, as recorded by the Round-2 failed-gate adjudication.

## Verdict

Process-local Codex CLI/host pair remained coherently pinned across D.2 Round 2; routing evidence
only; no review certification.
