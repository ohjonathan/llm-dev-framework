---
id: i205-sboxfs-spec
type: spec
deliverable_id: i205-sboxfs
phase: A
role: spec-author
family: claude
status: completed
---

# Issue 205 OpenCode Sandbox-Filesystem Hardening Spec

> **Rev 8 — scope reset.** Revisions 3–7 expanded this slice far beyond the Phase 0
> charter (synthetic projections, adopter artifact leases/quarantines/reservations, a
> worker-file transaction, an R30-B receipt discriminator, a result/receipt
> linearization refactor). **All of that is deleted.** This spec is bounded by
> `origin/main`'s Phase 0 charter and issue #205, and nothing else.

## Overview

Both OpenCode-routed board seats (attested GLM, advisory Qwen) died before producing
output. Their stderr carried one fatal line:

```
Unknown: FileSystem.open (…/opencode/log/opencode.log)
```

OpenCode was denied opening **its own log file** inside the dispatch sandbox, exited
before any upstream request existed, and the wrapper — seeing an empty capture —
recorded `malformed-output`. That is both a **liveness** defect (every GLM/Qwen seat is
unusable) and a **diagnosis** defect (a local substrate fault reported as a model fault).

Issue #198 is the precedent: classify the substrate failure precisely *and* remove its
cause by giving the support file a writable framework-owned home.

## Requirements

### R1 — Named failure class

Add exactly one member, `sandbox-filesystem-denied`, to the closed
`opencode_dispatch_failure_class` enum, in the producer
(`scripts/dispatch-family-review.sh`), the verifier
(`scripts/verify-family-dispatch.sh`), the deterministic fixture
(`examples/model-routing-opencode-fixture.py`), the live-probe consumer
(`examples/model-routing-neuralwatt-opencode-live-probe.py`),
`templates/02-phase-dispatch-handoff.md`, and `CHANGELOG.md`.

The enum stays closed: an unknown class fails the verifier closed, and the producer
still collapses an unrecognized value to `malformed-output`.

### R2 — Capture-bound sandbox signature

The class is claimed only by a **structurally local open-denial line on the child's
stderr whose path equals THIS capture's generated log path**.

The wrapper computes the two admissible literals for this capture —

```
<XDG_DATA_HOME>/opencode/log/opencode.log            (lexical)
<realpath(XDG_DATA_HOME)>/opencode/log/opencode.log  (resolved)
```

— and builds whole-line patterns from **`re.escape()`** of them. There is no generic
path regex. The **captured path is never lowercased** and is compared **exactly**;
`re.IGNORECASE` applies **only** to the diagnostic words. Matching is line-oriented.
Pre-match normalization is limited to stripping `\r` and normalizing JSON `\/` to `/`.

The line must be a local diagnostic in full: an optional label (`unknown`, `error`,
`fatal`, or a POSIX errno name), `FileSystem.open`, an open paren, one of the two
escaped literals, a close paren, an optional trailing errno phrase, end of line.

**Near misses** (each keeps its existing class): another file; a bare
`FileSystem.open`; an adjacent directory name (`…/notopencode/…`); a `.bak` suffix;
tokens split across lines; prose on stdout; an HTTP/JSON envelope on the same stderr
line; plain stderr prose; and a **foreign root** — a grammatically perfect denial naming
any path that is not one of this capture's two literals.

**Irreducible bound (explicit).** A byte-identical upstream imitation of an admissible
literal is observationally indistinguishable — the wrapper has no provenance channel. It
**will** classify as `sandbox-filesystem-denied`. The bounded consequence is a wrong
**diagnostic label on an already-failed dispatch**; nothing is promoted, attested, or
authorized. The spec does not claim the raw capture disambiguates it.

### R3 — Local precedence, per quiescent attempt, BEFORE M5

For each attempt, **after proven quiescence** (R6), in this order:

1. **raw** Bun/SQLite markers (`bun:sqlite`, `databasemigrations`, `localmigrations`)
   over raw stdout+stderr ⇒ `local-cli-error`;
2. **raw** capture-bound sandbox signature (R2) over raw stderr ⇒
   `sandbox-filesystem-denied`;
3. **bind the local class**;
4. **sanitize** the streams (R4);
5. only if **no** local class matched, run the existing generic classes **unchanged** on
   the sanitized streams: `rate-limit-429`, `auth-401-403`, `not-found-404`,
   `server-5xx`, `timeout`, `missing-auth`, `malformed-output`.

The local passes run on **raw** bytes because the real log path exists only before the
scrub, and they run **before M5** (the 429/capacity retry decision).

**Either local class is terminal and suppresses retry.**

The resulting order is the charter's:
`local-cli-error` → `sandbox-filesystem-denied` → `rate-limit-429` → `auth-401-403` →
`not-found-404` → `server-5xx` → `timeout` → `missing-auth` → `malformed-output`.
The #211 offset-500 behavior is unchanged.

### R4 — Wrapper-owned per-capture XDG runtime root

Created with Python `tempfile.mkdtemp` under a **validated absolute temp parent**, mode
`0700`, identity recorded. It holds **XDG data/state and the ephemeral stdout/stderr
captures — nothing else.**

- `XDG_DATA_HOME` = `<root>/data`, `XDG_STATE_HOME` = `<root>/state`, passed as a
  command-prefix assignment **to the child only**; the caller's environment is never
  mutated.
- **`HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` remain real** — OpenCode keeps
  reading the user's real credentials and config. The user's own OpenCode state is never
  modified or deleted.
- Scoped to the `--version` probe, the config/agent preflights, and the model run of that
  capture; reused across that capture's bounded retries, **never** across captures.

**Sanitization before persistence.** Every spelling of the generated root — lexical,
realpath, JSON-escaped, `file://`, and finally the bare **sentinel** (the root basename)
as a fail-closed backstop — is replaced with `<redacted:runtime-root>`, longest first;
the wrapper then **asserts the sentinel is absent** and fails closed if it is not. Only
**sanitized** stdout/stderr and the derived hashes/tails/results/receipts are persisted.

**Cleanup** is an **identity-checked closed set** — never recursive. On **unproved
quiescence or `SIGKILL`** the mode-`0700` runtime root is **preserved** for manual
cleanup; no XDG cleanup is promised on `SIGKILL`.

**Redacted env markers.** `command_env_redacted` gains exactly
`XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`.

### R5 — Read-only OpenCode capture (closes round-2 CX-1)

CX-1 is closed by **removing the file-write channel**, not by transacting around it.

Every new OpenCode capture runs with a **pinned `llm-dev-review` primary agent** and a
**duplicated top-level + agent READ-ONLY policy**:

- **default deny**;
- allow **only** `read`, `grep`, `glob`, `list`;
- deny `edit` / any write-equivalent, `bash`/shell, `task`, custom/MCP, and
  `external_directory`.

Pin the **global and agent model**. Override `plugin` to **empty** and disable
**formatter, LSP, snapshot, share, and autoupdate**.

**Fail-closed preflights attest the resolved config and the exact primary agent before
model launch** (OpenCode 1.17.18 silently falls back when `--agent` names a missing or
subagent agent, so naming it is not sufficient).

The model runs in the **normal adopter worktree** and can **only return stdout**.
**Prompt bytes remain byte-identical** (R-13 blind review binds `intent.prompt_path` to
`result.prompt_sha256`; dispatcher prompt injection was rejected on 2026-06-21), and the
prompt explicitly says **do not write files**.

`command_argv_redacted` may honestly include `--pure` and `--agent llm-dev-review`. It
**gains no new public contract marker**.

**Preflight secrecy, stated narrowly.** Raw `debug config` output may contain provider
secrets **transiently, in bounded memory**; it is **never written, echoed, teed, or
logged**; diagnostics are **constant**. **No cryptographic zeroization is claimed.**

### R6 — Supervisor and quiescence (closes round-2 CX-2)

Each OpenCode `--version` probe, config/agent preflight, and model run is a **supervised
child in a fresh process group / session**.

- The **Bash-visible supervisor is backgrounded with an interruptible wait** — a
  foreground child would make Bash **defer its traps** until the child exited.
- The **first** `HUP`/`INT`/`TERM` is **latched and forwarded**; then `TERM`, then a
  **bounded `KILL`**.
- **Reaped / proven group quiescence is required before reading or sanitizing the temp
  captures, and before deleting the runtime root.**
- If **quiescence is unproved**: persist **no capture-derived result**, and **preserve the
  private mode-0700 runtime** for manual cleanup.

**Artifact / result / receipt transaction semantics are NOT modified.** The existing
result and receipt locks are untouched.

### R7 — No fallback for the read-only OpenCode path

All i205 board intents use **`fallback_models: []` exactly**. For the new read-only
OpenCode path, a **non-empty list is rejected before launch**, so the existing
`model_to_use` bug cannot fabricate **false fallback metadata**.

**One wrapper model attempt per capture**; a redispatch is a **new capture**. Generic
non-OpenCode fallback is **not redesigned**.

### R8 — No written-file recovery for new OpenCode captures

For a new OpenCode capture, a **claimed or written-file recovery path is a FAILURE, never
an F38 promotion**. The wrapper accepts **only the existing stdout / raw-transcript
promotion path**, after quiescence and sanitization.

**All unmarked historical F38 rows and existing verifier behavior are preserved.** **No
R30-B receipt discriminator is invented**, and no receipt schema changes.

### R9 — Helper / test seam (declared, NOT implemented in Phase A)

`scripts/_lib/opencode_capture.py` is a **narrow allowed internal helper and test seam**
for **runtime-root ownership and portable process-group supervision only**. It is **not**
a projection, transaction, result, receipt, or lock coordinator. It joins the Phase C
allowlist and compile checks, and is **not implemented now**.

### R10 — Explicitly out of scope / unchanged

Result and receipt **locks**; **F38 historical semantics**; **schemas**;
`scripts/_lib/route_attestation.py`; `strict_p3_core`; `scripts/verify-all.sh`; and all
**existing result fields**. No projection, adopter artifact lease/quarantine/reservation,
worker-file transaction, R30-B marker, publication/recovery state machine,
source-commit/review-path field, projection metadata, or route-verifier compatibility
exception exists in this design.

Also preserved: the #211 offset-500 classifier and all existing failure precedence;
advisory vs attested trust tiers; the S6a same-capture binding; the caller's environment;
historical receipt bytes; F19 containment/symlink refusal; R-13 blind review.

### R11 — Live probe

The live probe accepts the new class and distinguishes it from `local-cli-error`, runs
with no externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME`, and still succeeds with a
completed GLM receipt, no failure class, and a valid S6a sidecar.

## Residuals (explicit)

This is **not an OS sandbox**. Hostile same-UID processes, detached/new-session
descendants, direct runtime compromise, and `SIGKILL`-stranded mode-0700 runtime state
remain, requiring manual cleanup.

## Fixture output contract — enumerated; these ARE the manifest counts

Classifier (existing `PASS wrapper …` prefix): **1** observed capture-bound positive,
**3** further positives (HTTP collision, trailing permission-denied, JSON-escaped), **1**
`bun:sqlite` collision remaining `local-cli-error`, and **9** near misses (other file,
bare open, adjacent directory name, `.bak`, cross-line, stdout prose, stderr upstream
envelope, plain stderr prose, foreign root).

`PASS xdg-isolation:` — **8**
1. the runtime root is created via `tempfile.mkdtemp` under a validated absolute temp
   parent, mode `0700`, with its identity recorded
2. it holds XDG data/state and the ephemeral stdout/stderr captures only
3. two captures receive distinct roots, and one root spans the `--version` probe, the
   preflights, and the model run of a capture
4. the caller's `XDG_DATA_HOME`/`XDG_STATE_HOME` are preserved outside the child
5. `HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` remain real, and the user's OpenCode
   state is untouched
6. all five spellings of the generated root are sanitized before persistence, with the
   fail-closed sentinel assertion
7. result and receipt carry `XDG_DATA_HOME`/`XDG_STATE_HOME` = `<redacted>` and no
   generated path fragment on any surface
8. cleanup is an identity-checked closed set, never recursive, and the runtime root is
   preserved on unproved quiescence or `SIGKILL`

`PASS readonly:` — **9**
1. the `llm-dev-review` primary agent is pinned, with the global and agent model pinned
2. the policy is duplicated at top level and on the agent
3. default deny
4. only `read`/`grep`/`glob`/`list` are allowed
5. `edit`/write-equivalent, `bash`/shell, `task`, custom/MCP, and `external_directory`
   are denied
6. `plugin` is overridden to empty and formatter/LSP/snapshot/share/autoupdate are
   disabled
7. fail-closed preflights attest the resolved config and the exact primary agent
   **before model launch**; a fallback/missing-agent diagnostic refuses
8. the model runs in the normal adopter worktree, returns stdout only, and a
   claimed/written-file recovery path is a **failure, never an F38 promotion**
9. prompt bytes are byte-identical and say "do not write files"; raw debug-config
   secrets stay in bounded memory, never written/echoed/teed/logged, with constant
   diagnostics

`PASS supervisor:` — **8**
1. each `--version` probe, preflight, and model run is a supervised child in a fresh
   process group/session
2. the Bash-visible supervisor is backgrounded with an interruptible wait (a foreground
   child would defer Bash traps)
3. the first `HUP`/`INT`/`TERM` is latched and forwarded
4. `TERM`, then a bounded `KILL`
5. reaped / proven group quiescence is required **before** reading or sanitizing the temp
   captures
6. and **before** deleting the runtime root
7. on unproved quiescence, **no capture-derived result is persisted** and the mode-0700
   runtime is preserved for manual cleanup
8. artifact/result/receipt transaction semantics and the existing locks are unmodified

`PASS local-class:` — **7**
1. per quiescent attempt, the raw Bun/SQLite pass runs first
2. then the raw capture-bound sandbox stderr pass
3. the local class is bound, and only then are the streams sanitized
4. the generic 429/auth/HTTP/timeout/output classes run only afterwards and only if no
   local class matched — local precedence sits **before M5**
5. either local class is **terminal and suppresses retry**
6. i205 board intents use `fallback_models: []` exactly, and a non-empty list is rejected
   before launch on the read-only OpenCode path
7. one wrapper model attempt per capture; a redispatch is a new capture

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  8 `PASS xdg-isolation:`, 9 `PASS readonly:`, 8 `PASS supervisor:`, and
  7 `PASS local-class:` lines, plus the classifier lines above.
- The verifier accepts `sandbox-filesystem-denied` on failed generic-OpenCode,
  NeuralWatt-GLM, and NeuralWatt-Qwen rows, and still fails closed on an unknown class.
- Historical F38 rows and existing verifier behavior are byte-for-byte unchanged.
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exits 0.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `python3 -m py_compile scripts/_lib/opencode_capture.py` exits 0 once implemented in
  Phase C (it is not implemented in Phase A).
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
