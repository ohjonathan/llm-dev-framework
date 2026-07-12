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

> **Rev 10 — return to Move-1 scope.** Revisions 3–7 expanded this slice far beyond the
> Phase 0 charter (projections, artifact leases/quarantines/transactions, an R30-B
> discriminator, a linearization refactor). Rev 9 then added an **unauthorized read-only
> OpenCode design** whose premise official OpenCode v1.17.18 source **falsified**: custom
> tool modules execute **before** permission filtering, `debug agent` exposes **no origins**,
> `--pure` does **not** disable tools/MCP/skills/global config, and there is **no built-in
> `list` tool. A read-only guarantee is **not enforceable** with a real `XDG_CONFIG_HOME`.
> **All of that is deleted — not patched.** This spec is bounded by the user's exact Move-1
> scope: the failure class, a wrapper-owned XDG runtime root, sanitization of the generated
> root, and a narrow supervisor that makes capture/runtime cleanup safe.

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

For each attempt, **after proven quiescence** (R5), in this order:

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

**Either local class suppresses wrapper fallback.** Otherwise the existing fallback
behavior is **unchanged** — this slice does not redesign it.

The resulting order is the charter's:
`local-cli-error` → `sandbox-filesystem-denied` → `rate-limit-429` → `auth-401-403` →
`not-found-404` → `server-5xx` → `timeout` → `missing-auth` → `malformed-output`.
The #211 offset-500 behavior is unchanged.

### R4 — Wrapper-owned per-capture XDG runtime root

Created with Python `tempfile.mkdtemp` under a **validated absolute temp parent**, mode
`0700`, identity recorded. It holds **XDG data/state and the ephemeral wrapper-owned
stdout/stderr captures — nothing else.**

- `XDG_DATA_HOME` = `<root>/data`, `XDG_STATE_HOME` = `<root>/state`, passed as a
  command-prefix assignment **to the child only**; the caller's environment is never
  mutated.
- **`HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` remain real.** The **wrapper** never
  deletes, relocates, or directly writes them. The spec makes **no claim** about OpenCode's
  ordinary config-loader behavior.
- **Scope:** the OpenCode `--version` probe and **every existing primary/fallback model
  attempt** of that capture. **One capture owns one runtime root, reused across its existing
  bounded attempts**, and never shared across captures.

#### R4.1 Sanitization scope — precise

**Before persistence**, the wrapper scrubs every spelling of the generated root — lexical,
realpath, JSON-escaped, `file://`, and finally the bare **sentinel** (the root basename) as
a fail-closed backstop — replacing them with `<redacted:runtime-root>`, longest-first, then
**asserting the sentinel is absent** and failing closed if it is not.

The scrub covers exactly these **wrapper-owned** surfaces:

- the wrapper-owned stdout/stderr captures;
- raw sidecars;
- stderr tails;
- hashes;
- result/receipt metadata;
- wrapper logs;
- route-attestation evidence **derived from those captures**.

`command_env_redacted` gains **both** XDG keys, exactly `<redacted>`. **If either XDG key is
present in a new result/receipt, both exact markers are required.** Historical rows with
**neither** key are **unchanged**. **There is no `artifact_source` predicate.**

#### R4.2 Cleanup

**After proven quiescence only** (R5), the wrapper performs an identity- and
boundary-checked, **fd-rooted, no-follow recursive** deletion of the exact private mode-`0700`
runtime root: open directories `O_DIRECTORY|O_NOFOLLOW`; unlink non-directories and symlinks
**without following**; `rmdir` children, then the root; **abort and preserve** on any
identity/boundary ambiguity.

On **unproved quiescence or `SIGKILL`**, the mode-`0700` runtime root is **preserved** for
manual cleanup. **Private residue there is permitted.** The spec makes **no absolute
"no stranded output" claim**.

### R5 — Supervisor and quiescence (CX-2, narrowly scoped)

Scoped **only** to wrapper-owned temp captures and runtime-root cleanup.

- Each OpenCode `--version` probe **and each existing primary/fallback model attempt** is
  supervised in a **fresh process group / session**.
- The Bash-visible supervisor is **backgrounded with an interruptible wait** — a foreground
  child would make Bash **defer its traps** until the child exited.
- On a catchable signal, the **first** `HUP`/`INT`/`TERM` is **latched and forwarded**; the
  wrapper **terminates and drains the active group** (`TERM`, then a bounded `KILL`).
- **A status code alone is NOT quiescence proof.** Proof requires a **nonce/pipe-bound
  acknowledgement**, **direct-child reap**, and **`ESRCH` on the original PGID**, with the
  leader kept unreaped while destructive group signals are issued, where supported. The
  windows covered are a **signal before PGID publication**, **descendants surviving a normal
  exit**, and **supervisor death**.
- The wrapper **cleans only after proven quiescence**, and does not read, sanitize, or delete
  the temp captures before it.
- On **unproved quiescence or `SIGKILL`**: persist **nothing capture-derived**, and preserve
  the **private mode-0700 residue** for manual cleanup.

**No result/artifact transaction changes.** Artifact, result, and receipt **locks and
semantics are untouched**.

**Detached / new-session descendants remain an explicit residual** — `ESRCH` on the original
PGID proves only that that group is gone.

### R6 — Round-2 CX-1, re-adjudicated

CX-1 attacked a **voluntarily expanded** promise — that the wrapper would sanitize and
transact around **model-created files** in the adopter tree. **That promise is no longer part
of this issue**, so the attack no longer has a target, and the elaborate lease/quarantine/
transaction/projection machinery built to satisfy it is **withdrawn in full**.

Rev 10 sanitizes and governs **only**:

- wrapper-owned OpenCode **stdout/stderr captures**, and
- wrapper-**derived** metadata/evidence (R4.1).

**Existing external-CLI worker-file and F38 side effects and promotion semantics are
unchanged and out of this slice.**

**The spec does NOT claim that arbitrary adopter files written by the external CLI are
cleaned or scrubbed.** They are not.

### R7 — Preserved, unchanged, and explicitly NOT added

**Preserved unchanged:** the existing OpenCode **argv**, **config discovery**, **prompt**,
and **model fallback**; **`worker_file`**, **F36**, and **F38** promotion semantics;
**artifact/result/receipt locks**; **schemas**; **route attestation**; and **verifier
behavior**.

**Qualification.** "Verifier behavior unchanged" means **unrelated and historical** verifier
behavior. This slice does make exactly **two** declared verifier additions: (a) the new
`sandbox-filesystem-denied` **enum member**, and (b) the **both-or-neither XDG marker
validation** (a new result/receipt presenting either XDG key must present both, exactly
`<redacted>`). Nothing else in the verifier changes, and rows with **neither** XDG key are
untouched.

**Explicitly NOT added by this slice** (the rev-9 read-only design is removed, not patched):

- `--pure`, `--agent`, or any argv change;
- config/agent **preflights**;
- **permission policies** or ordered permission maps;
- `OPENCODE_DISABLE_PROJECT_CONFIG`;
- tool / MCP / skill checks or a tool-origin inventory;
- **read-only** claims or **stdout-only** claims;
- **cutover artifact-source rules**;
- **F38 key rejection**.

**Why rev 9 was rejected.** Official OpenCode v1.17.18 source falsified its premise: **custom
tool modules execute before permission filtering**; **`debug agent` exposes no origins**;
**`--pure` does not disable tools, MCP, skills, or global config**; and **there is no built-in
`list` tool**. A read-only guarantee is therefore **not enforceable** with a real
`XDG_CONFIG_HOME`. The security predicate is **not patched** — it is **deleted**.

Also preserved: the #211 offset-500 classifier and all existing failure precedence; advisory
vs attested trust tiers; the S6a same-capture binding; the caller's environment; historical
receipt bytes; F19 containment/symlink refusal; R-13 blind review;
`scripts/_lib/route_attestation.py`; `strict_p3_core`; and `scripts/verify-all.sh`.

### R8 — Helper / test seam (declared, NOT implemented in Phase A)

`scripts/_lib/opencode_capture.py` is kept **only** as the narrow process-supervisor helper
that makes **runtime-root and capture cleanup safe**. It is **not** a projection,
transaction, result, receipt, lock, or policy coordinator. It joins the Phase C allowlist and
the compile checks (smoke **and** G-test), and is **not implemented now**.

### R9 — Live probe

The live probe accepts the new class and distinguishes it from `local-cli-error`, runs with no
externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME`, and still succeeds with a completed GLM
receipt, no failure class, and a valid S6a sidecar.

## Residuals (explicit)

This is **not an OS sandbox** and makes **no read-only guarantee**. The external CLI retains
whatever filesystem access its own configuration grants it. Hostile same-UID processes,
detached/new-session descendants, direct runtime compromise, and `SIGKILL`-stranded mode-0700
runtime residue all remain, requiring manual cleanup.

## Fixture output contract — enumerated; these ARE the manifest counts

Classifier (existing `PASS wrapper …` prefix): **1** observed capture-bound positive, **3**
further positives, **1** `bun:sqlite` collision remaining `local-cli-error`, and **9** near
misses (other file, bare open, adjacent directory name, `.bak`, cross-line, stdout prose,
stderr upstream envelope, plain stderr prose, foreign root).

`PASS xdg-isolation:` — **8**
1. the runtime root is created via `tempfile.mkdtemp` under a validated absolute temp parent,
   mode `0700`, with its identity recorded
2. it holds XDG data/state and the ephemeral wrapper-owned stdout/stderr captures only
3. two captures receive distinct roots, and **one capture owns one root reused across its
   `--version` probe and every existing primary/fallback attempt**
4. the caller's `XDG_DATA_HOME`/`XDG_STATE_HOME` are preserved outside the child
5. `HOME`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` remain real, and the wrapper never deletes,
   relocates, or directly writes them
6. all five spellings of the generated root are scrubbed before persistence from the
   wrapper-owned captures, raw sidecars, stderr tails, hashes, result/receipt metadata, logs,
   and route-attestation evidence derived from those captures, with a fail-closed sentinel
   assertion
7. `command_env_redacted` carries **both** XDG keys exactly `<redacted>`; a new result/receipt
   with **either** key present requires **both**; historical rows with **neither** are
   unchanged
8. cleanup is fd-rooted, no-follow, recursive, after proven quiescence, aborting on ambiguity —
   and on unproved quiescence or `SIGKILL` the mode-0700 residue is **preserved**

`PASS supervisor:` — **8**
1. each `--version` probe and each existing primary/fallback model attempt is supervised in a
   fresh process group/session
2. the Bash-visible supervisor is backgrounded with an interruptible wait (a foreground child
   would defer Bash traps)
3. the first catchable `HUP`/`INT`/`TERM` is latched and forwarded, and the **active group** is
   terminated and drained (`TERM`, then bounded `KILL`)
4. **a status code alone is not quiescence proof**: a nonce/pipe-bound acknowledgement **and**
   direct-child reap **and** original-PGID `ESRCH` are required
5. a **signal before PGID publication** is covered
6. **descendants surviving a normal exit** and **supervisor death** are covered
7. captures are not read, sanitized, or deleted before proven quiescence; on unproved
   quiescence or `SIGKILL`, nothing capture-derived is persisted and the private residue is
   preserved
8. **no result/artifact transaction changes**: artifact, result, and receipt locks and
   semantics are untouched

`PASS local-class:` — **6**
1. per attempt, **before M5**, the raw Bun/SQLite pass runs first
2. then the raw capture-bound signature matching this capture's exact generated
   `XDG_DATA_HOME/opencode/log/opencode.log` spelling, on stderr
3. the local class is bound
4. the streams are sanitized
5. the **unchanged** generic classes run only afterwards, only if no local class matched
6. **either local class suppresses wrapper fallback**; otherwise existing fallback behavior is
   **unchanged**

`PASS historical-compat:` — **4**
1. the existing OpenCode argv, config discovery, prompt, and model fallback are unchanged — no
   `--pure`, no `--agent`, no preflights, no permission policy, no
   `OPENCODE_DISABLE_PROJECT_CONFIG`, no tool/MCP/skill checks
2. `worker_file`, F36, and F38 promotion semantics are unchanged; there is **no
   `artifact_source` predicate** and **no F38 key rejection**
3. artifact/result/receipt locks, schemas, and route attestation are unchanged, and verifier
   behavior is unchanged for all **unrelated/historical** behavior — the only declared
   additions are the new enum member and the both-or-neither XDG marker validation
4. historical rows with **neither** XDG key are byte-for-byte unchanged in verifier behavior

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  8 `PASS xdg-isolation:`, 8 `PASS supervisor:`, 6 `PASS local-class:`, and
  4 `PASS historical-compat:` lines, plus the classifier lines above.
- The verifier accepts `sandbox-filesystem-denied` on failed generic-OpenCode,
  NeuralWatt-GLM, and NeuralWatt-Qwen rows, and still fails closed on an unknown class.
- No read-only, stdout-only, cutover, or F38-rejection behavior exists **in the active
  rev10 contract**. (The living B.3 and tracker intentionally **retain rejected design history**
  as audit evidence; that history is not active contract.)
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exits 0.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `python3 -m py_compile scripts/_lib/opencode_capture.py` exits 0 once implemented in Phase C
  (it is **not** implemented in Phase A) — in smoke checks **and** G-test-2.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
