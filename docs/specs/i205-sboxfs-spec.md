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
- **`HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` remain real** — OpenCode keeps reading
  the user's real credentials and config.
- **User-state wording, narrowed:** the **wrapper** never deletes, relocates, or directly
  writes the user's real `HOME`/config/cache. **OpenCode itself may perform its ordinary,
  trusted global-config load behavior.** The spec does **not** promise the OpenCode process
  can never touch its own config tree. XDG **data/state** remain wrapper-owned and isolated.
- **XDG scope** = the `--version` probe, the config/agent preflights, and **exactly one
  model attempt**. There is **no wrapper fallback and no wrapper retry** (R7), so there are
  no "primary/fallback" attempts and no "bounded retries". Never shared across captures.

**Sanitization before persistence.** Every spelling of the generated root — lexical,
realpath, JSON-escaped, `file://`, and finally the bare **sentinel** (the root basename)
as a fail-closed backstop — is replaced with `<redacted:runtime-root>`, longest first;
the wrapper then **asserts the sentinel is absent** and fails closed if it is not. Only
**sanitized** stdout/stderr and the derived hashes/tails/results/receipts are persisted.

**Cleanup.** Arbitrary XDG state is **nested**, so a "closed set, never recursive" rule is
impossible and is **withdrawn**. **After proven quiescence only** (R6), the wrapper performs
an **identity- and boundary-checked, fd-rooted, no-follow postorder recursive deletion** of
the exact private mode-`0700` runtime root:

- open directories with `O_DIRECTORY|O_NOFOLLOW`;
- `unlink` non-directories **and symlinks without following them**;
- `rmdir` children, then the root;
- **abort and preserve** on any identity or boundary ambiguity.

On **unproved quiescence or `SIGKILL`**, the runtime root is **preserved** for manual
cleanup. **Private residue under the mode-0700 runtime root is permitted and expected in
those cases** — the spec makes **no "no stranded raw bytes" claim**.

**Redacted env markers.** `command_env_redacted` gains exactly
`XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`.

### R5 — Read-only OpenCode capture (closes round-2 CX-1)

CX-1 is closed by **removing the file-write channel**, not by transacting around it.

#### R5.1 Exact, mechanically attestable invocation

`argv` must be **exactly** this shape, in the existing invocation form:

```
opencode run --pure --agent llm-dev-review --model <exact opencode_model_ref>              --dir <repo-root> <prompt>
```

- `--pure` appears **exactly once**;
- `--agent`, `--model`, and `--dir` each appear **exactly once**, each immediately followed
  by the stated value (`llm-dev-review`, the exact `opencode_model_ref`, and the repo root);
- **no `--auto` and no `--auto=*`**.

`OPENCODE_DISABLE_PROJECT_CONFIG=1` is set.

#### R5.2 Pinned config and ordered, duplicated permission maps

Pin `default_agent: llm-dev-review`, `mode: primary`, and **both the global and the agent
model**. The permission map is **ordered** and **duplicated** at top level *and* on the
agent:

1. `"*"` ⇒ **deny** (first);
2. then **only** `read`, `grep`, `glob`, `list` ⇒ **allow**.

**All other tools remain denied** — `edit`/any write-equivalent, `bash`/shell, `task`,
custom, and MCP.

#### R5.3 Threat model: trusted operator-owned global config

Because `HOME`/`XDG_CONFIG_HOME` **must remain real** (the route needs the user's real
credentials), the boundary is **explicitly bounded to a trusted, operator-owned global
config**. The wrapper still **fails closed on ambiguity**:

- `--pure` is **mandatory**;
- `plugin` is `[]` and **MCP is empty**;
- **no project config** (`OPENCODE_DISABLE_PROJECT_CONFIG=1`);
- **no active custom tools/skills**;
- the **exact effective enabled-tool inventory and origins** must be the **four built-ins
  only** (`read`, `grep`, `glob`, `list`);
- **refuse** on a recognized user custom-tool/skill root, or on any resolved tool/MCP entry
  — **including a name collision with `read`/`grep`/`glob`/`list`**.

**The spec does NOT claim `--pure` alone disables all custom tools.** `--pure` disables
external plugins; the enabled-tool **inventory and origin** attestation is what closes the
rest.

The stated **same-UID / detached-descendant residual** is preserved.

#### R5.4 Stdout-only, byte-identical prompts

Fail-closed preflights attest the resolved config and the exact primary agent **before model
launch** (OpenCode 1.17.18 silently falls back when `--agent` names a missing or subagent
agent).

The model runs in the **normal adopter worktree** and can **only return stdout**. **Prompt
bytes remain byte-identical** (R-13; dispatcher prompt injection was rejected on 2026-06-21)
and the prompt explicitly says **do not write files**.

`command_argv_redacted` may honestly include `--pure` and `--agent llm-dev-review`. It gains
**no new public contract marker**.

### R6 — Supervisor and quiescence (closes round-2 CX-2)

Each OpenCode `--version` probe, config/agent preflight, and the single model run is a
**supervised child in a fresh process group / session**.

- The **Bash-visible supervisor is backgrounded with an interruptible wait** — a foreground
  child would make Bash **defer its traps** until the child exited.
- The **first** `HUP`/`INT`/`TERM` is **latched and forwarded**; then `TERM`, then a
  **bounded `KILL`**.

**A status code alone is NOT proof of quiescence.** Proof requires **all** of:

1. a **nonce/pipe-bound acknowledgement** from the supervisor;
2. **direct-child reap**; and
3. **`ESRCH` on the original PGID**.

The leader is kept **unreaped while destructive group signals are issued**, where supported.

Three windows are covered explicitly:

- a **signal arriving before PGID publication**;
- **descendants surviving a normal exit**;
- **supervisor death**.

**If proof is unavailable, the wrapper preserves the runtime root and persists NOTHING
capture-derived.** Reading, sanitizing, or deleting the temp captures — and deleting the
runtime root — all require proven quiescence first. **Catchable-signal cleanup happens only
after proven quiescence**; there is no unconditional signal cleanup.

**Detached / new-session descendants remain an explicit residual** — `ESRCH` on the original
PGID proves only that that group is gone.

**Artifact / result / receipt transaction semantics are NOT modified**, and the existing
result and receipt locks are untouched.

### R6.1 Preflight output is exceptional — bounded in-memory only

`opencode debug config` **may expand provider secrets**. Therefore, for the config/agent
preflights **only**:

- **stdout AND stderr are consumed only by a bounded, in-memory parser**;
- they are **never written to the runtime capture files, logs, diagnostics, the result, or
  the receipt**;
- an **explicit byte ceiling** applies; on **overflow** the supervised child is **killed and
  drained**, and the wrapper **fails closed**;
- only **constant pass/fail diagnostics** are emitted. No payload text, ever.
- Buffers are discarded by the parser and by process exit. **No cryptographic zeroization is
  claimed.**

**Model-run stdout/stderr alone use the runtime temp captures** (R4).

### R7 — No wrapper fallback and no wrapper retry

All i205 board intents use **`fallback_models: []` exactly**. For the read-only OpenCode
path, a **non-empty list is rejected before launch**, so the existing `model_to_use` bug
cannot fabricate **false fallback metadata**.

**Exactly one wrapper model attempt per capture.** There is **no wrapper fallback and no
wrapper retry** — no "primary/fallback" attempts, no "bounded retries". A redispatch is a
**new capture**. Generic non-OpenCode fallback is **not redesigned**.

Combined with R3, **either local class is terminal**, and there is nothing for it to
suppress beyond the single attempt.

### R8 — Forward-only cutover predicate and verifier rule

For a new OpenCode capture, a **claimed or written-file recovery path is a FAILURE, never an
F38 promotion**. Only the existing **stdout / raw-transcript** promotion path is accepted,
after quiescence and sanitization.

This is enforced by a **narrow, forward-only** rule over **fields this slice already
introduces** — **not** a schema field, and **not** rev 7's projection R30-B.

#### R8.1 Attempt detection

A result **attempts the new read-only contract** when `execution_cli == opencode` **and**
either:

- either `command_env_redacted` XDG key is present, **or**
- any of `--pure`, `--agent`, or `llm-dev-review` appears in `command_argv_redacted`.

**Partial tuples fail.**

#### R8.2 The full tuple

- **both** `command_env_redacted.XDG_DATA_HOME` **and** `.XDG_STATE_HOME` are exactly
  `"<redacted>"`;
- the **exact argv/config tuple of R5.1–R5.2**;
- **no written-file keys**.

#### R8.3 Source rules

- **Full-tuple `completed` row** ⇒ `artifact_source` must be exactly
  **`raw_transcript_promoted`**.
- **Full-tuple `failed` row** ⇒ `artifact_source` must be exactly **`worker_file`**, with no
  promoted-artifact keys and a class from the **closed failure enum**.

  *Pinned after inspecting current behavior, which contradicts the `raw_stdout` preference:*
  `artifact_source="raw_stdout"` is set **only** in the `family == "gemini"` branch
  (`dispatch-family-review.sh:3587`) and `verify-family-dispatch.sh:4000` **restricts it to
  Gemini**, so it is **not verifier-valid for OpenCode**. Every failed OpenCode row in the
  corpus (**41/41**) carries the initialized default **`worker_file`**, which *is* in the
  verifier's capture allowlist. `worker_file` on a failed row denotes "no promotion fired",
  not a promoted file.

- **Both**: `opencode_written_file_promoted` and **every** `opencode_promoted_artifact_*`
  key are rejected **by KEY PRESENCE — including `null`/empty values**.

#### R8.4 Historical rows

Rows with **zero cutover components** retain **existing verifier behavior byte-for-byte**.
No schema changes; no receipt discriminator; no F38 machinery.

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

Classifier (existing `PASS wrapper …` prefix): **1** observed capture-bound positive, **3**
further positives, **1** `bun:sqlite` collision remaining `local-cli-error`, and **9** near
misses (other file, bare open, adjacent directory name, `.bak`, cross-line, stdout prose,
stderr upstream envelope, plain stderr prose, foreign root).

`PASS readonly:` — **12**
1. argv is exactly `opencode run --pure --agent llm-dev-review --model <exact opencode_model_ref> --dir <repo-root> <prompt>`
2. `--pure` exactly once; `--agent`/`--model`/`--dir` exactly once each with the stated
   following values
3. no `--auto` and no `--auto=*`
4. `OPENCODE_DISABLE_PROJECT_CONFIG=1` is set, and a project config cannot broaden the policy
5. `default_agent: llm-dev-review`, `mode: primary`, and **both** the global and agent model
   are pinned
6. the permission map is **ordered and duplicated** at top level and on the agent: `"*"` deny
   first, then only `read`/`grep`/`glob`/`list` allow
7. all other tools remain denied: `edit`/write-equivalent, `bash`/shell, `task`, custom, MCP
8. `plugin` is `[]` and MCP is empty
9. the **effective enabled-tool inventory and origins are the four built-ins only**
10. a recognized user custom-tool/skill root, or any resolved tool/MCP entry — **including a
    name collision with `read`/`grep`/`glob`/`list`** — is **refused** (hostile custom
    tool/MCP refusal)
11. fail-closed preflights attest the resolved config and the exact primary agent **before
    model launch**; a fallback/missing-agent diagnostic refuses
12. the model runs in the normal adopter worktree, returns stdout only, prompts are
    byte-identical and say "do not write files", and a claimed/written-file recovery path is
    a **failure, never an F38 promotion**

`PASS preflight:` — **4**
1. config/agent preflight stdout **and** stderr are consumed only by a bounded **in-memory**
   parser
2. they are never written to runtime capture files, logs, diagnostics, the result, or the
   receipt
3. an explicit **byte ceiling** applies; **overflow kills and drains** the supervised child
   and **fails closed**
4. only constant pass/fail diagnostics are emitted; model-run stdout/stderr alone use the
   runtime temp captures

`PASS xdg-isolation:` — **8**
1. the runtime root is created via `tempfile.mkdtemp` under a validated absolute temp parent,
   mode `0700`, identity recorded
2. it holds XDG data/state and the ephemeral model-run stdout/stderr captures only
3. two captures receive distinct roots; one root spans the `--version` probe, both
   preflights, and the **single** model attempt
4. the caller's `XDG_DATA_HOME`/`XDG_STATE_HOME` are preserved outside the child
5. `HOME`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` remain real; the **wrapper** never deletes,
   relocates, or directly writes the user's real HOME/config/cache
6. all five spellings of the generated root are sanitized before persistence, with the
   fail-closed sentinel assertion, and the two `<redacted>` env markers are recorded
7. cleanup is an identity- and boundary-checked, **fd-rooted, no-follow postorder recursive**
   deletion (`O_DIRECTORY|O_NOFOLLOW`; symlinks unlinked, never followed), aborting and
   preserving on ambiguity — proving **nested** and **symlinked** state is removed without
   following
8. on unproved quiescence or `SIGKILL` the mode-0700 root is **preserved**, and private
   residue there is permitted

`PASS supervisor:` — **10**
1. each probe, preflight, and the single model run is a supervised child in a fresh process
   group/session
2. the Bash-visible supervisor is backgrounded with an interruptible wait (a foreground child
   would defer Bash traps)
3. the first `HUP`/`INT`/`TERM` is latched and forwarded; then `TERM`, then a bounded `KILL`
4. **a status code alone is not quiescence proof**: proof requires a nonce/pipe-bound
   acknowledgement **and** direct-child reap **and** original-PGID `ESRCH`
5. the leader is kept unreaped while destructive group signals are issued, where supported
6. a **signal arriving before PGID publication** is covered
7. **descendants surviving a normal exit** are covered
8. **supervisor death** is covered
9. `kill(wrapper_pid)` while the child blocks ⇒ bounded completion and no post-signal write
10. on **unproved quiescence**: nothing capture-derived is persisted, the runtime is
    preserved (residue permitted), and captures are neither read, sanitized, nor deleted

`PASS local-class:` — **6**
1. per quiescent attempt, the raw Bun/SQLite pass runs first
2. then the raw capture-bound sandbox stderr pass
3. the local class is bound, and only then are the streams sanitized
4. the generic 429/auth/HTTP/timeout/output classes run only afterwards and only if no local
   class matched — local precedence sits **before M5**
5. either local class is terminal
6. `fallback_models: []` exactly; a non-empty list is rejected before launch; exactly one
   wrapper model attempt per capture and a redispatch is a new capture

`PASS cutover:` — **7**
1. attempt detection: `execution_cli == opencode` **and** (either XDG key present **or** any
   of `--pure`/`--agent`/`llm-dev-review` in argv)
2. a **partial tuple fails**
3. the full tuple requires both XDG keys exactly `<redacted>`, the exact argv/config tuple,
   and no written-file keys
4. a full-tuple **completed** row requires `artifact_source` exactly
   `raw_transcript_promoted`
5. a full-tuple **failed** row requires `artifact_source` exactly `worker_file`, no promoted
   artifact keys, and a class from the closed enum
6. `opencode_written_file_promoted` and every `opencode_promoted_artifact_*` key are rejected
   **by key presence**, including `null`/empty
7. a historical row with **zero** cutover components retains existing verifier behavior
   byte-for-byte

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  12 `PASS readonly:`, 4 `PASS preflight:`, 8 `PASS xdg-isolation:`, 10 `PASS supervisor:`,
  6 `PASS local-class:`, and 7 `PASS cutover:` lines, plus the classifier lines above.
- The verifier accepts `sandbox-filesystem-denied` on failed generic-OpenCode,
  NeuralWatt-GLM, and NeuralWatt-Qwen rows, and still fails closed on an unknown class.
- Historical rows with zero cutover components are byte-for-byte unchanged in verifier
  behavior; **41/41** failed OpenCode corpus rows keep `worker_file`.
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exits 0.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `python3 -m py_compile scripts/_lib/opencode_capture.py` exits 0 once implemented in Phase C
  (it is **not** implemented in Phase A). This is a **G-test-2 gate**, not only a smoke check.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
