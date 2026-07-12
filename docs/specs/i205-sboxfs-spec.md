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

`sandbox-filesystem-denied` is claimed only by a **local open-denial diagnostic
line on the child's stderr whose path is exactly this capture's own generated
OpenCode log path**. Syntactic shape alone is never sufficient.

**Two-stage classification.** The wrapper runs a **RAW LOCAL PREPASS** on the
unsanitized ephemeral stderr, in this order:

1. strong Bun/SQLite migration markers ⇒ `local-cli-error`;
2. the capture-bound sandbox signature (below) ⇒ `sandbox-filesystem-denied`;
3. otherwise ⇒ *none*.

The streams are then **sanitized** (R6). The existing generic classification
(`rate-limit-429`, `auth-401-403`, `not-found-404`, `server-5xx`, `timeout`,
`missing-auth`, `malformed-output`) runs **unchanged, and only if the local
preclass is *none***. The prepass must see raw bytes because the real log path is
present only before the scrub.

**Path equality, not a path regex.** The wrapper does **not** use a generic
whitespace-forbidding, length-bounded path pattern — that is what let plain prose
and foreign roots through. Instead it computes the two admissible literals

```
<XDG_DATA_HOME>/opencode/log/opencode.log            (lexical)
<realpath(XDG_DATA_HOME)>/opencode/log/opencode.log  (resolved)
```

for **this capture**, and builds the whole-line pattern from
`re.escape(...)` of those literals. Only `XDG_DATA_HOME` is admissible: the
observed OpenCode layout puts the log under the data home, and no observed layout
justifies the state home.

**Case handling.** The **captured path is never lowercased** and is compared
**exactly**; case-insensitivity (`re.IGNORECASE`) applies **only** to the
diagnostic words (`unknown`, `error`, `fatal`, errno names, `filesystem.open`,
the trailing errno phrase). Lowercasing the path would break exact comparison on a
case-sensitive filesystem.

**Whole-line grammar.** Matching is line-oriented; no pattern spans a newline. Each
line must match, in full (the pattern is written with `re.VERBOSE` for legibility;
`re.VERBOSE` is the correct flag name):

- an optional local diagnostic label (`unknown`, `error`, `fatal`, or a POSIX
  errno name) and colon; then
- `FileSystem.open`; then
- an open paren, optional whitespace, **one of the two `re.escape`d literals
  above**, optional whitespace, a close paren; then
- an optional trailing errno phrase (`permission denied`, `operation not
  permitted`, `read-only file system`, `access denied`, `no such file or
  directory`); then end of line.

Normalization before matching is limited to stripping `\r` and normalizing
JSON `\/` escapes to `/`. Nothing else is rewritten.

**Consequences.** An upstream imitation must reproduce **this capture's random
wrapper root byte-for-byte**, which it cannot know. Every one of the following is
a **near miss** and keeps its existing class: another file; a bare
`FileSystem.open`; an adjacent directory name; a `.bak` suffix; tokens split
across lines; prose on stdout; an HTTP/JSON envelope on the same stderr line;
plain stderr prose (`provider said FileSystem.open (...)`); and a **foreign root**
— a grammatically perfect denial naming any path that is not one of this capture's
two admissible literals.

**Stated limit (accepted, not papered over).** An upstream multiline payload that
reproduces an admissible literal *exactly* is observationally indistinguishable
without a provenance channel, and the wrapper has none. It **will** classify as
`sandbox-filesystem-denied`. The spec does not invent unobservable provenance, and
does not claim the raw capture disambiguates it — the bytes are identical. The
bounded consequence is a wrong **diagnostic label on an already-failed dispatch**;
nothing is promoted, attested, or authorized.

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

### R4 — Runtime root, cleanup owner, and supervised child

**Per-capture runtime root.** Each OpenCode capture gets one private writable
runtime root: `mktemp -d "${TMPDIR:-/tmp}/llm-dev-oc-XXXXXXXX"`, mode `0700`,
created before the `--version` probe, with `XDG_DATA_HOME` = `<root>/data` and
`XDG_STATE_HOME` = `<root>/state` passed as a command-prefix assignment to the
child only (the wrapper's own environment is never mutated). It is reused across
that capture's bounded retries and never across captures. `HOME`,
`XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` are never set. The template is fixed so
the root can never end in `opencode`; its basename is the capture **sentinel**.

The runtime root holds the **ephemeral stdout/stderr/probe captures only**. It
does **not** hold child-written artifacts — those live in the adopter tree
(R6), because OpenCode may refuse model-tool writes outside `--dir`.

**ONE cleanup owner.** A single script-scope owner is installed **once**,
unconditionally, for every family. No later site installs, replaces, or clears a
competing trap. Its registry holds every resource that can outlive a crash:

- the runtime root;
- the result-file lock and the receipt-inventory lock;
- ephemeral capture files;
- the **artifact-transaction lease**;
- the `.inflight` transaction leaves;
- **open artifact transactions** — the reserved paths and their quarantined
  predecessors — so that cleanup performs **predecessor restoration** and
  **reservation rollback**, not just deletion.

`dispatch_cleanup_all()` is idempotent and clears the registry, so a second
invocation is a no-op. It **does** transactionally touch reserved adopter-tree
paths — that is its job — but only ones this run reserved under its own lease.

**Signal exits.** `trap 'dispatch_cleanup_all' EXIT`, plus `INT`/`HUP`/`TERM`
handlers that terminate the supervised child and then exit `130`/`129`/`143`
through the single EXIT cleanup. A handler that merely cleaned up and returned
would swallow the signal and report success.

**Supervised child (portable, no `setsid(1)`).** macOS ships no `setsid`, so the
OpenCode child runs under an inline **Python supervisor**:

- The wrapper records `_active_supervisor_pid` **immediately** after `Popen`, and
  then **waits interruptibly** — never in a form that defers a trapped signal
  until the child exits.
- The supervisor **blocks and handles signals across the window** spanning
  `Popen(start_new_session=True)` and PGID publication, so a signal arriving
  *before* the PGID is known cannot orphan the child. This closes the
  pre-publication window explicitly.
- The supervisor forwards `TERM`, then `KILL` after a bounded grace, and **reaps
  the OpenCode process** (its own direct child).
- The wrapper **always signals and waits on the supervisor**, and uses the PGID as
  a fallback **only after publication**. It never signals PGID `0` (that would hit
  its own group).
- **Direct children only.** POSIX permits `wait()` only on one's own children. The
  supervisor reaps OpenCode; the wrapper reaps the supervisor. Neither claims to
  `wait()`-reap non-child descendants; the group is instead **proved gone** via
  `kill(-pgid, 0)` → `ESRCH`.
- **On normal leader exit**, the wrapper still **drains and proves the child group
  is gone before consuming any file** — a lingering descendant could otherwise
  rewrite an artifact after the leader exited but before the wrapper read it.

**Destructive-removal guard.** Any `rm -rf` refuses a path that is empty, `/`, not
absolute, contains `..`, or whose basename does not match the template this run
created.

**Honest OS boundary.** Guarantees cover **framework-cooperating concurrency** via
the identity-checked lease plus the supervised process group. Residuals, absent an
OS sandbox: an arbitrary hostile same-UID writer; `SIGKILL` to the wrapper (see
the fail-closed rule in R6 — there is **no automatic recovery**); a descendant that
deliberately daemonizes into a new session; and writes **outside** the adopter
root, which the wrapper cannot see or sweep.

### R5 — Caller and user state are untouched

The wrapper must not set or override `HOME`, `XDG_CONFIG_HOME`, or
`XDG_CACHE_HOME`. OpenCode keeps reading the user's real credentials and
configuration. The wrapper never modifies, moves, or deletes the user's own
OpenCode data/state; it only removes the runtime root it created.

### R6 — Artifact transactions, sanitization, and evidence

The executed prompt bytes are **unchanged**: R-13 blind review binds
`intent.prompt_path` to `result.prompt_sha256`, and
`docs/logs/2026-06-21_opencode-output-location-contract.md` rejected
dispatcher-level prompt injection. `--dir` stays at the adopter root. The child
keeps writing to the **unchanged, prompt-named** expected artifact; the wrapper
makes that safe by owning the inode behind it.

#### R6.1 One identity-checked artifact-transaction lease

A **single lease** covers the **sorted, de-duplicated union** of the expected
artifact path and the **closed F38 candidate set** (below). One lease over the
whole set — rather than a lock per path — removes lock-ordering deadlock entirely.
(If a future change needs multiple locks, they must be acquired in a defined total
order.)

The lease payload binds **PID + a random nonce + capture/attempt id + the lease
file's own inode**. Every release or unlink **re-checks that identity first**, so a
wrapper can never unlink a lease another run recreated at the same path. The lease
is registered with the cleanup owner.

#### R6.2 No automatic SIGKILL recovery — fail closed

`SIGKILL` runs no handler, and a PID lock is **not a journal**: after a hard kill
there is no durable record of which predecessors were quarantined where. Automatic
reclamation would therefore risk destroying a user's artifact.

So: **if the lease owner is dead and a surviving `.inflight` transaction exists,
the wrapper fails closed** — it does **not** launch a child, does **not** reclaim,
and does **not** quarantine or delete anything. It preserves the transaction and
reports it for **explicit operator recovery**. This is tested.

#### R6.3 Pre-launch: refuse, quarantine, reserve — per attempt

Under the lease, for each path in the set, using `lstat` and `O_NOFOLLOW`:

- **Refuse, untouched:** a **symlink (including dangling)**, a **directory**, or
  any **special** entry at a target path causes the dispatch to be **refused
  pre-launch**, with the entry left exactly as it is. The existing **F19**
  containment/symlink refusal is preserved unchanged.
- **Quarantine:** a pre-existing **regular** file is atomically `renameat`d into
  the `.inflight` transaction leaf. It is never opened, followed, or truncated.
- **Reserve:** the wrapper then creates a wrapper-owned regular inode at the
  unchanged path with `O_CREAT|O_EXCL|O_NOFOLLOW`.

**Reservations and quarantines are per ATTEMPT, under the capture-wide lease.** A
failed primary attempt must not seed a fallback: before a fallback runs, its
reserved inodes are **reset fresh**, so a fallback can never promote bytes the
primary wrote.

The `.inflight` leaf is `<artifact-root>/.inflight/<capture-id>/<attempt-n>/`,
exclusively created, mode `0700`, on the **same filesystem** as the artifact root
(so `renameat` is atomic). Failed creation or a failed ownership check refuses the
dispatch.

#### R6.4 Post-child: quarantine, pin, consume

After the child returns — and only after the process group is **proved gone**
(R4), including on a normal leader exit — the wrapper `renameat`-quarantines the
current inode at each reserved path, opens it **once** with `O_NOFOLLOW`, pins it
by `fstat` (dev+inode), and reads it into a **quarantined buffer**. Every
consumer — scrub, sentinel assertion, shape validation, hashing, F36/F38 promotion
and provenance, evidence-cap post-scan, route-attestation evidence — reads those
**fd-stable bytes**, never a second open by pathname.

#### R6.5 Outcomes

- **Success** (sanitized bytes validated): the expected artifact is atomically
  replaced with the sanitized bytes. This **may intentionally supersede a
  pre-existing *regular* expected artifact** — that is the point of a successful
  dispatch — but **only** after sanitized validation. A destination symlink is
  never followed (it was refused pre-launch anyway).
- **Failure or signal:** the expected artifact's quarantined predecessor is
  **atomically restored byte-identically**, and reservations are rolled back.
- **Every pre-existing F38 regular predecessor is restored on *every* outcome**,
  success included — an F38 candidate path is scratch space, never a deliverable.

#### R6.6 Sanitization and the destruction of raw bytes

The scrub replaces, longest-first, every spelling of the runtime root — realpath,
lexical, their JSON-escaped forms, their `file://` forms, and finally the bare
**sentinel** (the root basename) as a fail-closed backstop — with
`<redacted:runtime-root>`, then **asserts the sentinel is absent** and fails the
dispatch closed if it is not.

**Unsanitized raw bytes are destroyed, not preserved.** The ephemeral captures live
inside the runtime root and are removed with it. What is preserved as evidence is
the **sanitized** capture only. The spec claims nothing more.

#### R6.7 F38: closed set, durable sanitized source, verifier-enforced

F38 candidate discovery **narrows** from arbitrary announced write-message paths to
a **closed, pre-reserved bounded set** (the existing deterministic fallback names).
An arbitrarily announced path cannot be reserved before the child names it, so it
**stays unpromoted** — the same fail-closed posture already applied to an
outside-root write.

The **original F38 source is replaced by a durable sanitized copy**: accepted bytes
are atomically published to `…/.raw/<capture-id>.opencode-written.md`, and
`opencode_promoted_artifact_path` / `opencode_promoted_artifact_sha256` and all
downstream evidence bind to **that copy**. No unsanitized source survives.

`scripts/verify-family-dispatch.sh` **enforces this for new rows**: the durable
source must pass `lstat` as a **regular file, not a symlink**; be a **contained,
capture-specific** path; match its **recomputed hash**; pass **shape** and
**redaction** checks; and be **byte-equal to the promoted/final sanitized bytes**.

#### R6.8 Sentinel sweep for unpromoted child writes

An unpromoted announced path is not consumed — but it can still have the capture's
sentinel written into it. After the process group is proved gone, the wrapper runs
a **no-follow, adopter-root sentinel sweep**: any **regular** file created or
modified during this dispatch that contains this capture's sentinel is
**atomically scrubbed in place** — and **not deleted** (the wrapper does not own
it). Symlinks are never followed.

Writes **outside** the adopter root are an **existing OS residual**: the wrapper
cannot see or sweep them, and does not claim to.

#### R6.9 Redacted env markers

`command_env_redacted` gains exactly `XDG_DATA_HOME: "<redacted>"` and
`XDG_STATE_HOME: "<redacted>"`, in both the result row and the receipt.

### R7 — Preserved invariants

- the #211 offset-500 classifier, the strong Bun/SQLite `local-cli-error` class
  and its first position, and every existing failure-class precedence;
- advisory vs attested trust-tier distinctions;
- the S6a same-capture binding and route-attestation sidecar semantics;
- the caller's environment;
- historical receipt bytes, receipt schema versions, manifest schema versions;
- `scripts/_lib/route_attestation.py`, route-attestation profiles,
  `strict_p3_core`, AGY health code, `scripts/verify-all.sh`.

### R8 — Live-probe consumer

The live probe accepts the new class and, on an attested leg, prints a hint
distinguishing it from `local-cli-error`: the sandbox class means OpenCode was
denied its own log file *inside the wrapper-owned runtime root* — a framework
defect, not a provider fault and not a stale-user-data-dir fault. The probe must
run with no externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME` and still
succeed, because wrapper ownership is now the contract.

## Design

### Producer (`scripts/dispatch-family-review.sh`)

1. **Cleanup owner** — one script-scope owner + `EXIT`/`INT`/`HUP`/`TERM` traps,
   installed once for every family. Registry: runtime root, both locks, ephemeral
   captures, the artifact-transaction lease, `.inflight` leaves, and **open artifact
   transactions** (reserved paths + quarantined predecessors) so cleanup performs
   predecessor restoration and reservation rollback (R4).
2. **Runtime root** — `mktemp -d`, `chmod 700`, realpath, sentinel, XDG children;
   holds **ephemeral captures only** (R4).
3. **Version probe** — runs under the two XDG vars, captured ephemerally, scrubbed
   before `cli_version` / `provider_probe_hash` / the R-27 gate are derived.
4. **Artifact transaction** — acquire the identity-checked lease over the sorted,
   de-duplicated expected+closed-F38 set; refuse pre-launch on a dead lease with a
   surviving `.inflight` transaction; refuse symlink/directory/special entries
   untouched (F19 preserved); `renameat`-quarantine regular predecessors;
   `O_CREAT|O_EXCL|O_NOFOLLOW` reserve — **per attempt**, resetting fresh reserved
   inodes before a fallback (R6.1–R6.3).
5. **Supervised attempt** — inline Python supervisor,
   `Popen(start_new_session=True)`, `_active_supervisor_pid` recorded immediately,
   interruptible wait, signal-safe across PGID publication, TERM→KILL forwarding,
   reaps OpenCode; wrapper signals/waits the supervisor with PGID fallback after
   publication; group proved gone before any file is consumed, **including on
   normal leader exit** (R4).
6. **Classify raw, then sanitize** — RAW LOCAL PREPASS (SQLite → capture-bound
   sandbox → none) on unsanitized stderr; then scrub + sentinel assert; then the
   unchanged generic classifier **only if** the preclass is none (R2, R6.6).
7. **Consume + publish** — post-child quarantine, single `O_NOFOLLOW` open,
   `fstat` pin, fd-stable bytes to every consumer; atomic sanitized publication of
   the expected artifact on success (superseding a pre-existing regular file only
   then); byte-identical predecessor restore on failure/signal; F38 predecessors
   restored on **every** outcome; durable sanitized `.raw` F38 copy bound to the
   promoted-path/hash fields; `.inflight` torn down; lease released after identity
   recheck (R6.4–R6.7).
8. **Sentinel sweep** — no-follow adopter-root sweep scrubbing (never deleting) any
   regular child-created/modified file carrying this capture's sentinel (R6.8).
9. **Redacted env** — the two fixed `<redacted>` markers (R6.9).

### Verifier (`scripts/verify-family-dispatch.sh`)

`OPENCODE_FAILURE_CLASSES` gains `"sandbox-filesystem-denied"` — a LOCAL sandbox
denial on OpenCode's own log, ranked below the strong Bun/SQLite root-cause class
and above every upstream class. Permitted only on failed OpenCode route results;
unknown classes still fail closed.

For **new rows**, the F38 durable source is enforced: `lstat` regular / not a
symlink; contained capture-specific path; recomputed hash match; shape; redaction;
and byte-equality with the promoted/final sanitized bytes (R6.7).

### Deterministic fixture (`examples/model-routing-opencode-fixture.py`)

Classifier cases: the observed denial (built from the child's **real**
`XDG_DATA_HOME`); a collision with HTTP 500/401 on other lines; a trailing
permission-denied variant; a JSON-escaped path; a `bun:sqlite` collision ⇒
`local-cli-error`; and the near misses — other file, bare open, adjacent directory
name, `.bak`, cross-line, stdout prose, stderr upstream envelope, plain stderr
prose, and **foreign root**.

### Fixture output contract (counts pinned in the manifest)

Two **distinct** prefixes so the manifest's cardinality assertions cannot
double-count.

`PASS xdg-isolation:` — **16 lines**
- runtime-root isolation (6): distinct roots per capture; one root shared by the
  probe and every attempt; caller XDG preserved; both homes writable; roots removed
  and both locks reacquirable; redaction markers + sentinel scan clean.
- alias-leak scrub (1).
- wrapper signal handling (6): for each of `HUP`/`INT`/`TERM`, one line for bounded
  termination with status `129`/`130`/`143`, and one line for supervisor+child
  reaped, group proved gone, nothing stranded.
- child-written artifact scrubbing (3): worker-file sanitized and hashed from
  sanitized bytes; F38 promoted destination sentinel-clean; durable `.raw`
  provenance copy sentinel-clean.

`PASS artifact-lease:` — **12 lines**
- competing exclusive create refused by reservation; a competing wrapper blocks on
  the lease rather than quarantining our reservation;
- symlink (including dangling), directory, and special entries **refused
  pre-launch, untouched** (F19 preserved);
- pre-existing regular expected artifact **restored byte-identical** on
  failure/signal;
- pre-existing regular expected artifact **intentionally superseded on success**,
  only after sanitized validation;
- every pre-existing F38 regular predecessor **restored on every outcome**,
  success included;
- inode swap after scrub cannot reach any consumer;
- `.inflight` creation failure refuses the dispatch;
- **stale `.inflight` from a dead lease refuses the dispatch and is preserved for
  operator recovery** (no automatic reclamation);
- **fallback contamination**: a primary that wrote an artifact then failed cannot
  seed the fallback; fresh reserved inodes, fallback succeeds on its own bytes;
- **early signal before PGID publication** leaves no orphan and still exits
  `129`/`130`/`143`;
- **normal leader exit with a lingering descendant**: the group is drained and
  proved gone before any file is consumed;
- F38 announced path outside the closed set stays unpromoted, **and its
  sentinel-bearing bytes are scrubbed in place by the sweep without being
  deleted**;
- `.inflight` torn down, lease released after identity recheck, no unsanitized
  source anywhere.

`PASS f38-verifier:` — **1 line**: the verifier rejects a new row whose durable
`.raw` F38 source is a symlink, hash-mismatched, uncontained, shape-invalid,
redaction-dirty, or unequal to the promoted sanitized bytes.

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0.
- The observed denial, an HTTP-collision capture, a trailing-permission-denied
  variant, and a JSON-escaped path all resolve to `sandbox-filesystem-denied`; a
  `bun:sqlite` collision resolves to `local-cli-error`.
- All nine near misses — including **foreign root** and **plain stderr prose** — do
  not resolve to the new class.
- The verifier accepts the new class on failed generic/GLM/Qwen rows, fails closed
  on an unknown class, and enforces the F38 durable-source checks on new rows.
- The executed prompt bytes are byte-identical to the canonical prompt;
  `result.prompt_sha256` still binds to `intent.prompt_path` (R-13 intact).
- A competing exclusive create at a reserved path loses; a concurrent wrapper blocks
  on the lease.
- Symlink/dangling-symlink/directory/special entries are refused pre-launch and left
  untouched; F19 refusal is unchanged.
- A pre-existing regular expected artifact is restored byte-identically on failure
  and on every signal, and is superseded only by validated sanitized bytes on
  success. Every pre-existing F38 regular predecessor is restored on every outcome.
- A dead lease with a surviving `.inflight` transaction **fails closed** with no
  child launched and preserves the transaction for operator recovery.
- A failed primary cannot seed a fallback; fresh reservations precede the fallback.
- Signalling the wrapper `HUP`/`INT`/`TERM` — including **before PGID
  publication** — terminates within a bounded deadline with exit `129`/`130`/`143`,
  reaps the supervisor and OpenCode, and proves the group gone. A lingering
  descendant after a **normal** leader exit is drained before any file is consumed.
- An inode swap between scrub and publication cannot reach any consumer.
- No spelling of the generated root survives on any persisted surface (sentinel
  scan), including a file written to a dynamic announced path, which is **scrubbed
  in place, not deleted**.
- Existing fixtures (offset-500, `local-cli-error`, the three server-5xx negative
  controls, `run_opencode_temp_escape`) remain green.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
