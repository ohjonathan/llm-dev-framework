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

## Overview

Issue #205 records that both OpenCode-routed board seats (attested GLM and
advisory Qwen) died identically before producing any model output. Their stderr
sidecars carried a single fatal line:

```
Unknown: FileSystem.open (…/opencode/log/opencode.log)
```

OpenCode was denied opening *its own log file* inside the dispatch sandbox. It
exited before any upstream HTTP request existed, and the wrapper — seeing an
empty capture — classified the result as `malformed-output`. That is both a
liveness defect (every GLM/Qwen seat is unusable) and a diagnosis defect (a
local substrate fault is reported as a model/output fault).

This is the same substrate-health shape as issue #198 (AGY sandbox startup
misclassification). #198's fix pattern applies here: classify the substrate
failure precisely *and* remove its cause by pointing the support file at a
writable framework-owned location. The earlier fresh-`XDG_DATA_HOME`-per-dispatch
workaround for the OpenCode SQLite migration fault (`local-cli-error`, #211) is
the precedent for redirecting per-dispatch OpenCode state; this slice promotes
that manual, externally-supplied workaround into wrapper-owned behavior.

## Requirements

### R1 — Named failure class

Extend the closed `opencode_dispatch_failure_class` enum with exactly one new
member, `sandbox-filesystem-denied`, in every place the enum is stated:

1. the producer, `scripts/dispatch-family-review.sh`;
2. the verifier, `scripts/verify-family-dispatch.sh` (`OPENCODE_FAILURE_CLASSES`);
3. the deterministic fixture, `examples/model-routing-opencode-fixture.py`;
4. the live-probe consumer,
   `examples/model-routing-neuralwatt-opencode-live-probe.py` (`FAILURE_CLASSES`);
5. `templates/02-phase-dispatch-handoff.md`; and
6. `CHANGELOG.md`.

The enum remains closed: an unknown class in a result must still fail the
verifier closed, and the producer must still collapse an unrecognized classifier
output to `malformed-output`.

### R2 — Capture-bound local stderr signature

`sandbox-filesystem-denied` is claimed only by a local open-denial diagnostic line
on the child's stderr **whose path is exactly this capture's own wrapper-owned
OpenCode log path**. Syntactic shape alone is never sufficient.

**Staged classification.**

1. **SQLite/Bun prepass over RAW stdout + stderr.** Strong `bun:sqlite`,
   `databasemigrations`, or `localmigrations` markers ⇒ `local-cli-error`.
2. **Sandbox prepass over RAW stderr only.** The capture-bound exact-path signature
   below ⇒ `sandbox-filesystem-denied`.
3. **Sanitize** both streams (R4).
4. **Generic classes, unchanged, on the SANITIZED streams**, and only if steps 1–2
   produced nothing: `rate-limit-429`, `auth-401-403`, `not-found-404`,
   `server-5xx`, `timeout`, `missing-auth`, `malformed-output`.

The prepasses must read raw bytes: the real log path exists only before the scrub.

**Exact-path patterns, not a path regex.** The wrapper computes the two admissible
literals for **this capture**

```
<XDG_DATA_HOME>/opencode/log/opencode.log            (lexical)
<realpath(XDG_DATA_HOME)>/opencode/log/opencode.log  (resolved)
```

and builds the whole-line patterns from **`re.escape()`** of those literals. There
is no generic, whitespace-forbidding, length-bounded path pattern — that is what
admitted plain prose and foreign roots. Only `XDG_DATA_HOME` is admissible; the
observed OpenCode layout puts the log under the data home.

**Case and spacing.** The captured path is **never lowercased** and is preserved
exactly, including case, spaces, and length; comparison is exact. `re.IGNORECASE`
applies **only** to the diagnostic words (`unknown`, `error`, `fatal`, errno names,
`filesystem.open`, the trailing errno phrase).

**Whole-line grammar** (line-oriented, never spanning a newline; written with
`re.VERBOSE` for legibility — that is the correct flag name): an optional local
diagnostic label and colon; `FileSystem.open`; an open paren; **one of the two
`re.escape`d literals**; a close paren; an optional trailing errno phrase; end of
line. Pre-match normalization is limited to stripping `\r` and normalizing JSON
`\/` escapes to `/`.

**Near misses** (each keeps its existing class): another file; a bare
`FileSystem.open`; an adjacent directory name; a `.bak` suffix; tokens split across
lines; prose on stdout; an HTTP/JSON envelope on the same stderr line; plain stderr
prose; and a **foreign root** — a grammatically perfect denial naming any path that
is not one of this capture's two admissible literals.

**Stated limit.** An upstream payload reproducing an admissible literal *exactly* is
observationally indistinguishable without a provenance channel, and the wrapper has
none. It will classify as `sandbox-filesystem-denied`. The bounded consequence is a
wrong **diagnostic label on an already-failed dispatch**; nothing is promoted,
attested, or authorized. The spec does not claim the raw capture disambiguates it.

### R3 — Classifier precedence (canonical)

1. `local-cli-error` — strong Bun/SQLite migration signatures
   (`bun:sqlite`, `databasemigrations`, `localmigrations`), matched anywhere in
   the capture;
2. `sandbox-filesystem-denied` — the structurally-local stderr signature (R2);
3. `rate-limit-429`;
4. `auth-401-403`;
5. `not-found-404`;
6. `server-5xx`;
7. `timeout`;
8. `missing-auth`;
9. `malformed-output`.

`local-cli-error` stays first because a Bun/SQLite migration marker is direct
evidence of the **root-cause** local fault; a log-open denial appearing beside it
is a secondary logger symptom of that same fault. `sandbox-filesystem-denied`
sits immediately below it and above every HTTP, auth, timeout, and
generic-output class.

Collision semantics:

- **strong Bun/SQLite marker anywhere + sandbox signature ⇒ `local-cli-error`.**
- **genuine local denial line + HTTP/auth/output markers elsewhere in the
  capture (or trailing `permission denied` on the denial line itself) ⇒
  `sandbox-filesystem-denied`.**
- **upstream HTTP/JSON envelope on the *same* stderr line as the quoted path ⇒
  near miss**, keeps its existing upstream/output class.

Ordering below position 2 is unchanged, including the #211 offset-500 behavior.

### R4 — Runtime root, sanitization, and the one cleanup owner

**Per-capture runtime root.** `mktemp -d "${TMPDIR:-/tmp}/llm-dev-oc-XXXXXXXX"`,
mode `0700`, created before the `--version` probe. `XDG_DATA_HOME` = `<root>/data`
and `XDG_STATE_HOME` = `<root>/state` are passed as a command-prefix assignment to
the child only; the wrapper's own environment is never mutated. Reused across that
capture's bounded retries, never across captures. `HOME`, `XDG_CONFIG_HOME`, and
`XDG_CACHE_HOME` are never set. The template is fixed so the root can never end in
`opencode`; its basename is the capture **sentinel**.

The runtime root holds the **ephemeral stdout/stderr/probe captures and the
resolved-config attestation input** — nothing else. Child-written artifacts live at
the expected path in the adopter tree (R8).

**Sanitization.** The scrub replaces, longest-first, every spelling of the runtime
root — realpath, lexical, their JSON-escaped forms, their `file://` forms, and
finally the bare **sentinel** as a fail-closed backstop — with
`<redacted:runtime-root>`, then **asserts the sentinel is absent** and fails the
dispatch closed if it is not.

**Unsanitized raw bytes are destroyed, not preserved.** The ephemeral captures and
the resolved config live inside the runtime root and are removed with it. Only
**sanitized** evidence is preserved. The `--version` probe is sanitized before
`cli_version`, `provider_probe_hash`, or the R-27 gate derive anything from it.

**One cleanup owner.** A single script-scope owner is installed **once**,
unconditionally, for every family; no later site installs, replaces, or clears a
competing trap. Its registry holds: the runtime root, the result-file and
receipt-inventory locks, ephemeral captures, and the artifact transaction (its
`.inflight` leaf, reservation, and journalled predecessor mapping) so that cleanup
can perform **rollback and predecessor restoration**, not merely deletion. It is
idempotent and clears its registry.

Cleanup **does** transactionally touch the reserved expected path — that is its
job — but only the one path this run reserved under its own lock, and only per the
journal. It performs **no** adopter-root scan or sweep of any kind (R7).

**Destructive-removal guard.** Any recursive removal refuses a path that is empty,
`/`, not absolute, contains `..`, or whose basename does not match the template
this run created.

**Redacted env markers.** `command_env_redacted` gains exactly
`XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`, in both the
result row and the receipt.

### R5 — Caller and user state are untouched

The wrapper must not set or override `HOME`, `XDG_CONFIG_HOME`, or
`XDG_CACHE_HOME`. OpenCode keeps reading the user's real credentials and
configuration. The wrapper never modifies, moves, or deletes the user's own
OpenCode data/state; it only removes the runtime root it created.

### R6 — OpenCode expected-path-only permission boundary

The pivot: rather than policing the filesystem after the fact, the wrapper uses
**OpenCode's own permission engine** (verified against OpenCode 1.17.18) so the
model can only ever write the one file it is supposed to write.

**Invocation.** `opencode run --pure --agent <wrapper-selected dedicated agent,
e.g. llm-dev-review>`; `--auto` is **omitted** (it auto-approves anything not
explicitly denied). `--dir` stays at the adopter root so the seat can read source.
`OPENCODE_DISABLE_PROJECT_CONFIG=1` is set so a project config cannot broaden the
policy.

**Policy, configured at BOTH the top level and on the dedicated agent** — both,
because an agent override must not be able to broaden the top level:

- `permission` `"*"` ⇒ **deny**
- `read`, `grep`, `glob`, `list` ⇒ **allow**
- `edit`: ordered `"*"` ⇒ **deny**, then the **exact normalized repo-relative
  expected artifact path** ⇒ **allow**
- `external_directory` ⇒ **deny**
- every shell/bash/task/custom/MCP and other tool ⇒ **deny**

**Metacharacter refusal.** An expected path containing OpenCode
permission-pattern metacharacters is **rejected pre-launch** unless a proven
literal-escaping mechanism exists. The wrapper does not guess at escaping.

**Pre-launch attestation.** Before any child runs, the wrapper executes
`opencode debug config --pure` **inside the private runtime root** and parses and
attests **only the effective permission/plugin subset**: it requires `plugin: []`
and the exact rule order and shape above, and **fails closed** on any mismatch,
unsupported version, or missing capability.

**The resolved config is a secret.** It may contain provider credentials. It is
**never logged, never committed, and never persisted** to any evidence surface; it
lives only inside the private runtime root and is destroyed with it.

**Prompt bytes are preserved exactly** and the executed prompt hash is pinned
(R-13 blind review binds `intent.prompt_path` to `result.prompt_sha256`;
dispatcher prompt injection was rejected on 2026-06-21).

### R7 — What is removed, what is disabled, and what is actually claimed

**Removed: the adopter-root sentinel sweep.** The previous revision proposed
scanning and rewriting files across the adopter root to scrub a leaked sentinel.
That is **deleted in full**. It was never authorized, and rewriting files the
wrapper does not own can corrupt unrelated work. There is **no** adopter-root
scan, sweep, or in-place rewrite anywhere in this design.

**Disabled: F38 production under the constrained policy.** With the
expected-path-only boundary active, the model cannot write a sibling file at all,
so F38 has nothing legitimate to recover. F38 **production is disabled** whenever
this policy is active. A constrained row may only carry `worker_file` or the
existing F36 `raw_transcript_promoted`.

- **Historical F38 result/receipt verification remains valid and unchanged.** Old
  rows keep their semantics; nothing is retroactively invalidated.
- **No durable-F38-source verifier machinery is added** for this slice. The
  previous revision's `.raw` durable-source checks are dropped.
- **New-row discriminator, mechanical.** A constrained row is identified by a field
  this slice introduces — the **XDG isolation / policy attestation marker** — so a
  constrained row **cannot opt into historical F38 semantics**, and an old row is
  never judged by the new rule. The discriminator is a field check, not a date or a
  heuristic.

**The narrowed, provable claim.** This slice claims exactly this and no more:

> **No unsanitized runtime-root bytes enter any wrapper-controlled artifact or
> evidence surface.** An unexpected out-of-policy write **fails and is reported**,
> and is **not mutated** by the wrapper.

**Explicit residuals** (named, not papered over): a hostile replacement binary or a
bypass of OpenCode's permission engine; unmanaged same-UID writers; and writes
outside the adopter root. The wrapper does not see, sweep, or claim to control
these.

### R8 — Single expected-path transaction

One transaction guards the **expected artifact path only** (there is no F38
candidate set to guard — R7).

**Lock.** One stable lock keyed by the **real adopter root + the normalized
expected artifact path**. It is a **persistent regular lock file** under a
mode-`0700`, wrapper-owned temp lock directory, held with Python
`fcntl.flock`. The lock file is **never unlinked** — unlinking is what allows two
holders to believe they own the same name. After acquiring the lock, a surviving
`.inflight` transaction causes **fail-closed manual recovery** (below).

**Traversal.** All parent traversal and artifact operations are **dirfd-relative
and no-follow**.

**Pre-launch disposition of the expected path:**

- **absent** ⇒ predecessor is *none*;
- **regular file** ⇒ quarantined **once per capture transaction**, on the same
  filesystem, by `renameat`;
- **symlink (including dangling), directory, or special entry** ⇒ the dispatch is
  **refused pre-launch, untouched**. The existing F19 refusal is preserved.

**Journal.** The predecessor mapping is **journalled and `fsync`ed before, or
atomically with, any mutation**, inside **signal-masked / deferred critical
sections**, so a crash cannot leave a mutation with no record of how to undo it.

**Per-attempt reservation.** Each attempt creates a **fresh**
`O_CREAT|O_EXCL|O_NOFOLLOW`, mode-`0600` reservation and pins its dev/inode. The
**original predecessor is preserved capture-wide** — it is quarantined once, not
per attempt. A retry destroys **only that attempt's output** and creates a fresh
reservation, so **failed primary bytes cannot seed a fallback**.

**Staging.** After the process group is **drained and proved gone** (R9), the
wrapper renames the current leaf into transaction storage, opens it **once** with
`O_NOFOLLOW`, **requires a regular file**, `fstat`-pins it, and reads **one stable
byte buffer**. Every validation, hash, redaction, and result consumer uses those
**staged sanitized bytes only**.

**Outcomes.**

- **Failure or signal** ⇒ the original predecessor is restored **byte- and
  metadata-identically** by rename, or the expected path is **left absent** if
  there was none.
- **Success** ⇒ the sanitized `worker_file` / F36 output is published atomically.
  The lock and the rollback record are **held until the result row durably binds
  the hash and source**; only then is the predecessor discarded and the transaction
  finalized.

**No automatic `SIGKILL` recovery.** A stale `.inflight` **fails closed for manual
recovery**. The wrapper **never signals a journalled stale PGID** — that PID may
have been recycled.

### R9 — Supervisor and signal handling

**Shell side.** The shell creates a cancel marker / control channel, starts the
Python supervisor, and records `$!` **immediately**. Its traps **only** record the
first signal/cancellation and notify — then continue an **interruptible wait**.
**No artifact cleanup happens in the shell**; the shell is not a safe place to run
a transaction rollback mid-signal.

**Supervisor side.** The supervisor installs its handlers, signals `READY`, and
**checks cancellation before any mutation**. It **blocks `HUP`/`INT`/`TERM` around
`Popen(start_new_session=True)` plus the PGID journal + `fsync`**, then unblocks —
closing the window in which a signal could orphan a child whose PGID was not yet
recorded.

**Draining, on signal *and* on normal direct-child exit.** The supervisor keeps the
leader **unreaped** using `waitid(WNOWAIT)`, sends `TERM` to the **whole group**,
escalates to `KILL` after a bounded grace, reaps, and **requires
`killpg(pgid, 0)` ⇒ `ESRCH` before any artifact is consumed**. This runs on a
normal exit too: a lingering descendant could otherwise rewrite the artifact after
the leader exited but before the wrapper read it.

**Statuses.** The shell waits for the supervisor and preserves **129 / 130 / 143**
for `HUP` / `INT` / `TERM`.

**Kill semantics.** A `SIGKILL` to the **wrapper** may be handled via the
supervisor / control-channel EOF. A `SIGKILL` to the **supervisor** leaves a
fail-closed `.inflight` for manual recovery (R8) — it is never auto-reclaimed.

Only **direct children** are reaped (POSIX permits no other); the group is
**proved** gone rather than claimed to be `wait()`-reaped.

### R10 — Preserved invariants

- the #211 offset-500 classifier, the strong Bun/SQLite `local-cli-error` class and
  its first position, and every existing failure-class precedence;
- advisory (`self-asserted-router`) vs attested (`attested-third-party`) trust tiers;
- the S6a same-capture binding and route-attestation sidecar semantics;
- the caller's environment, and the user's own OpenCode state;
- historical receipt bytes, receipt schema versions, manifest schema versions, and
  **historical F38 result/receipt semantics**;
- the existing F19 containment/symlink refusal;
- R-13 blind review and the 2026-06-21 output-location contract;
- `scripts/_lib/route_attestation.py`, route-attestation profiles, `strict_p3_core`,
  AGY health code, and `scripts/verify-all.sh`.

### R11 — Live-probe consumer

The live probe accepts the new class and, on an attested leg, prints a hint
distinguishing it from `local-cli-error`: the sandbox class means OpenCode was
denied its own log inside the wrapper-owned runtime root — a framework defect, not
a provider fault and not a stale-user-data-dir fault. The probe must run with no
externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME` and still succeed.

## Design

### Producer (`scripts/dispatch-family-review.sh`)

1. **Cleanup owner** installed once for every family; registry covers the runtime
   root, both locks, ephemeral captures, and the artifact transaction with its
   journalled predecessor mapping (R4).
2. **Runtime root** created; XDG children exported to the child only (R4).
3. **Policy attestation**: `opencode debug config --pure` inside the runtime root;
   parse and attest only the effective permission/plugin subset; require
   `plugin: []` and the exact rule order/shape; fail closed on mismatch or
   unsupported version. Never log, commit, or persist the resolved config (R6).
4. **Expected-path transaction**: acquire the `flock` lock keyed by real adopter
   root + normalized expected path (persistent lock file, never unlinked); fail
   closed on a surviving `.inflight`; refuse symlink/dangling/dir/special
   pre-launch untouched (F19 preserved); quarantine a regular predecessor once per
   capture; journal+`fsync` the mapping in a signal-masked critical section;
   create a fresh per-attempt `O_CREAT|O_EXCL|O_NOFOLLOW` `0600` reservation and
   pin dev/inode (R8).
5. **Supervised attempt**: shell records `$!` immediately and waits interruptibly
   with no cleanup in its traps; supervisor blocks `HUP`/`INT`/`TERM` around
   `Popen(start_new_session=True)` + PGID journal/`fsync`; drains the group with
   `waitid(WNOWAIT)` → `TERM` → bounded `KILL` → reap → `killpg(...,0)==ESRCH`
   before consumption, on signal **and** on normal exit (R9).
6. **Classify**: SQLite/Bun over raw stdout+stderr; then the capture-bound
   exact-path sandbox signature over raw stderr only; then sanitize; then the
   unchanged generic classes on sanitized streams (R2).
7. **Stage and publish**: rename the leaf into transaction storage, open once
   `O_NOFOLLOW`, require regular, `fstat`-pin, read one stable buffer; all
   consumers use staged sanitized bytes. Success publishes `worker_file`/F36
   atomically and holds the lock + rollback record until the result row durably
   binds hash and source; failure/signal restores the predecessor byte- and
   metadata-identically, or leaves the path absent (R8).
8. **F38 production disabled** under the constrained policy; the constrained row is
   marked with the XDG isolation / policy attestation marker (R7).

### Verifier (`scripts/verify-family-dispatch.sh`)

`OPENCODE_FAILURE_CLASSES` gains `"sandbox-filesystem-denied"` — a LOCAL sandbox
denial on OpenCode's own log, ranked below the strong Bun/SQLite root-cause class
and above every upstream class. Permitted only on failed OpenCode route results;
unknown classes still fail closed.

The **new-row discriminator** is mechanical: a row carrying this slice's XDG
isolation / policy attestation marker is a **constrained** row and may present only
`worker_file` or F36 `raw_transcript_promoted`; it **cannot** claim F38 semantics.
Rows without the marker are **historical** and keep their existing F38
result/receipt semantics unchanged. No durable-F38-source machinery is added.

### Fixture output contract — enumerated, and the counts below ARE the manifest counts

`PASS policy:` — **9**
1. effective top-level policy attested (`"*"` deny; read/grep/glob/list allow; edit
   `"*"` deny then exact expected allow; `external_directory` deny)
2. dedicated-agent policy attested identically, so an agent override cannot broaden
3. `plugin: []` attested and `--pure` in effect
4. project config cannot broaden (`OPENCODE_DISABLE_PROJECT_CONFIG=1`)
5. a write to the exact expected path succeeds
6. a sibling write is denied
7. a dynamic/announced path write is denied
8. bash/task/shell/custom/MCP tools are denied; `external_directory` write denied
9. an expected path bearing permission metacharacters is refused pre-launch; an
   unsupported version or a `debug config` mismatch fails closed

`PASS xdg-isolation:` — **10**
1. two captures receive distinct roots
2. one root is shared by the `--version` probe and every attempt of a capture
3. caller `XDG_DATA_HOME`/`XDG_STATE_HOME` are preserved outside the child
4. both child homes are writable
5. roots are removed and both locks remain reacquirable
6. result and receipt carry the fixed `<redacted>` markers and a clean sentinel scan
7. alias-leak scrub catches lexical/realpath/JSON/`file://`/bare-sentinel spellings
8. a sanitized `worker_file` is hashed from the sanitized bytes
9. a sanitized F36 `raw_transcript_promoted` is hashed from the sanitized bytes
10. the resolved config is never persisted and is destroyed with the runtime root

`PASS supervisor:` — **10**
1–6. for each of `HUP`/`INT`/`TERM`: bounded termination with exit `129`/`130`/`143`
   (2 lines each — status, and group proved `ESRCH` with direct children reaped)
7. a signal arriving **before PGID publication** orphans nothing and still exits
   with the correct status
8. on **normal** leader exit a lingering descendant is drained and the group proved
   gone **before** any file is consumed
9. wrapper-only `SIGKILL` is handled via supervisor/control-channel EOF
10. supervisor `SIGKILL` leaves a fail-closed `.inflight` (never auto-reclaimed)

`PASS artifact-txn:` — **14**
1. the lock is keyed by real adopter root + normalized expected path
2. the persistent lock file is never unlinked
3. a concurrent wrapper blocks on `flock`
4. a competing `O_CREAT|O_EXCL` create loses to the reservation
5. a symlink (including dangling) at the expected path refuses pre-launch, untouched
6. a directory at the expected path refuses pre-launch, untouched
7. a special entry at the expected path refuses pre-launch, untouched
8. an absent predecessor stays absent on failure/signal
9. a regular predecessor is quarantined once per capture, journalled and `fsync`ed
   before mutation
10. failure/signal restores the predecessor byte- and metadata-identically
11. success publishes atomically and discards the predecessor only after the result
    row durably binds hash and source
12. a retry destroys only that attempt's output and takes a fresh reservation
13. failed primary bytes cannot seed the fallback
14. a stale `.inflight` fails closed for manual recovery, and no journalled stale
    PGID is ever signalled

Sandbox classifier lines keep their existing `PASS wrapper …` prefix: 1 observed
positive, 3 further positives (HTTP collision, trailing permission-denied,
JSON-escaped), 1 `bun:sqlite` collision ⇒ `local-cli-error`, and **9** near misses
(other file, bare open, adjacent directory name, `.bak`, cross-line, stdout prose,
stderr upstream envelope, plain stderr prose, foreign root).

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  9 `PASS policy:`, 10 `PASS xdg-isolation:`, 10 `PASS supervisor:`, and 14
  `PASS artifact-txn:` lines.
- The OpenCode child can write **only** the exact expected artifact path; sibling,
  dynamic, external-directory, bash, task, and MCP writes are denied by OpenCode's
  own permission engine, attested pre-launch via `opencode debug config --pure`.
- The resolved config is never logged, committed, or persisted, and dies with the
  runtime root.
- Executed prompt bytes are byte-identical to the canonical prompt;
  `result.prompt_sha256` still binds `intent.prompt_path` (R-13 intact).
- The observed denial, an HTTP-collision capture, a trailing-permission-denied
  variant, and a JSON-escaped path resolve to `sandbox-filesystem-denied`; a
  `bun:sqlite` collision resolves to `local-cli-error`; all nine near misses,
  including **foreign root**, do not.
- The verifier accepts the new class on failed generic/GLM/Qwen rows, fails closed
  on unknown classes, and mechanically discriminates constrained rows (marker
  present ⇒ `worker_file`/F36 only, never F38) from historical rows (unchanged).
- A pre-existing regular expected artifact is restored byte- and
  metadata-identically on failure and every signal, and superseded only by validated
  sanitized bytes on success. Symlink/dangling/directory/special entries refuse
  pre-launch untouched.
- A stale `.inflight` fails closed for manual recovery; no automatic `SIGKILL`
  recovery; no journalled stale PGID is signalled.
- Signalling the wrapper — including before PGID publication — yields
  `129`/`130`/`143` within a bounded deadline, and the group is proved gone before
  any file is consumed, on signal **and** on normal exit.
- **No adopter-root scan, sweep, or in-place rewrite exists anywhere.**
- Existing fixtures (offset-500, `local-cli-error`, the three server-5xx negative
  controls, `run_opencode_temp_escape`, historical F38 rows) remain green.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
