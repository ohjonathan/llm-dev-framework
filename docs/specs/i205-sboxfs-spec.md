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

The runtime root holds the **ephemeral stdout/stderr/probe captures** — nothing
else. The preflight raw config/agent output is **never written to disk**: it exists
only in **bounded process memory** (R6.1). Child-written artifacts live at the
expected path in the adopter tree (R8); the transaction state lives outside the tree
(R8).

**Sanitization.** The scrub replaces, longest-first, every spelling of the runtime
root — realpath, lexical, their JSON-escaped forms, their `file://` forms, and
finally the bare **sentinel** as a fail-closed backstop — with
`<redacted:runtime-root>`, then **asserts the sentinel is absent** and fails the
dispatch closed if it is not.

**Unsanitized raw bytes are not preserved.** The ephemeral captures live inside the
runtime root and are removed with it; only **sanitized** evidence is preserved. The
preflight raw output never reaches disk at all — its buffers are **discarded by the
parser and by process exit**. The spec claims **no cryptographic zeroization**.

**Runtime-root removal is qualified.** The runtime root (and the transaction root)
are removed on **success, ordinary failure, early exit, and catchable signals**. A
**`SIGKILL` can strand** the mode-`0700` private runtime root and the transaction
root; both then require **manual cleanup**. The spec does **not** promise XDG cleanup
on `SIGKILL`.

The `--version` probe is sanitized before `cli_version`, `provider_probe_hash`, or the
R-27 gate derive anything from it.

**One cleanup owner — coordination, not mutation.** A single script-scope shell
owner is installed **once**, unconditionally, for every family; no later site
installs, replaces, or clears a competing trap, and no competing trap clears the
result/receipt cleanup. Its registry holds the runtime root, the result-file and
receipt-inventory locks, and the ephemeral captures.

Crucially, the trap **coordinates cancellation and waits — it never directly
mutates transaction state**. Journalled rollback of the artifact transaction (R8)
is invoked **only after the supervisor proves quiescence** (R9), and never from
inside a signal handler. Cleanup **does** transactionally touch the one reserved
expected path — that is the transaction's job — but only that path, only under this
run's own lease, and only per the journal. It performs **no** adopter-root scan,
sweep, or in-place rewrite of any kind (R7).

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

### R6 — Effective OpenCode boundary (agent pinned fail-closed)

Verified against OpenCode 1.17.18. The boundary is enforced by OpenCode's own
permission engine, but **only if the agent actually selected is the one we
configured** — 1.17.18 **silently falls back** when `--agent` names a missing agent
or a subagent. So the agent is pinned, and then *attested*.

**Inline config must define the agent, not just name it.**

- `default_agent: llm-dev-review`, **and** `llm-dev-review` defined with
  `mode: primary`, the exact selected provider/model, and the **duplicated**
  restrictive permission policy (an agent override must not be able to broaden the
  top level).
- The **global model is pinned too**, not only the agent model — an unpinned global
  model is a second selection surface.
- Invocation: `opencode run --pure --agent llm-dev-review`; `--auto` **omitted**;
  `OPENCODE_DISABLE_PROJECT_CONFIG=1`.

**Two preflights, both fail-closed.** Before any model launch or artifact mutation:

- `opencode debug config --pure`, and
- `opencode debug agent llm-dev-review --pure`.

Any **missing-agent or fallback diagnostic**, wrong `mode`, wrong model, an extra
enabled tool, a wrong rule order, or any mismatch ⇒ **refuse**, before mutation and
before launch. `--pure` on the agent preflight is subject to local capability
validation; absence of the capability is itself fail-closed.

**Attest effective LAST-MATCH semantics, not a minimal permission array.** OpenCode
resolves permissions as **baseline + global + agent**, with **last match winning**.
The wrapper therefore attests the **effective resolved posture under those semantics**
— it does **not** merely check that a minimal permission array is present, which a
later-matching rule could silently override.

**The only active generated external allow** is the lexical
`XDG_DATA_HOME/opencode/tool-output/*` path. That single generated exception is
explicitly permitted (it is inside the wrapper-owned ephemeral runtime root);
everything else, including the transaction root, stays denied.

**Permission policy** (top level *and* agent): `"*"` deny; `read`/`grep`/`glob`/
`list` allow; `edit` ordered `"*"` deny then the **exact normalized repo-relative
expected artifact** allow; `external_directory` deny (except the generated
wrapper-owned XDG exception above); all shell/bash/task/custom/MCP tools denied.

**The attested final `external_directory` deny MUST cover the transaction root**
(R8). This is load-bearing: `read`/`glob`/`grep`/`list` are allowed, and a real
OpenCode 1.17.18 probe proved a **broad glob/grep reaches an in-tree file's path and
content even when path-specific `read`/`list` denies exist**. Confidentiality is
therefore achieved by keeping transaction state **outside the worktree**, not by
denying paths inside it.

**Non-permission write controls, also attested:** inline `plugin: []`,
`formatter: false`, `lsp: false`, `snapshot: false`, `share: disabled`,
`autoupdate: false`, and `enabled_providers` limited to the selected provider —
each subject to local capability validation. `--pure` is still required. **If this
exact resolved posture cannot be proven, the wrapper refuses before artifact
mutation and before model launch.**

**The narrowed claim.** *The only adopter-tree write permission is the exact
expected artifact.* Internal writes under the wrapper-owned XDG data/state root are
allowed and are destroyed with it.

#### R6.1 Preflight must never materialize provider secrets

`opencode debug config` **expands `{env:API_KEY}` to the real secret on stdout.**
Therefore:

- Both preflights run **in the adopter repo cwd**, with the **same private XDG
  root and config shape** as the real run, but with **safe placeholder API-key and
  endpoint env values**.
- Their raw stdout/stderr pass **only through bounded process memory** into a
  parser that emits **constant pass/fail diagnostics**. They are **never** written,
  teed, shell-traced, echoed, or included in an error message. Buffers are
  destroyed immediately.
- The preflights must attest the **same cwd/worktree and the same selected
  model/policy shape** as the real `--dir` adopter-root run.

**XDG scope** covers the `--version` probe, **both policy preflights**, and every
primary and fallback attempt of the capture.

#### R6.2 Path semantics

OpenCode `edit` patterns are relative to **`instance.worktree`**, not blindly to
`--dir`. The wrapper therefore requires
`git -C <adopter> rev-parse --show-toplevel` and **realpath equality** with
`adopter_root` (or computes the pattern relative to the verified git top).

The expected path is normalized to a **POSIX repo-relative** path and **rejected**
if it is empty, absolute, contains `.` or `..` components, contains control
characters, or contains the wildcard metacharacters `*` or `?`. Other characters
are **literal** per the verified syntax.

### R7 — Removals, and the mechanical constrained-row discriminator (R30-B)

**Removed in full: the adopter-root sentinel sweep** and every adopter-root scan,
rewrite, or in-place mutation. It was unauthorized and could corrupt unrelated
files. Nothing in this design scans or mutates the adopter tree outside the single
expected-path transaction.

**No receipt-schema change.** The discriminator is defined **entirely from
already-valid result fields**.

#### R7.1 The exact predicate

A **constrained** OpenCode row is one whose result satisfies **all** of:

- `command_env_redacted.XDG_DATA_HOME == "<redacted>"`, **and**
- `command_env_redacted.XDG_STATE_HOME == "<redacted>"`, **and**
- `command_argv_redacted` is a **`list[str]`** that
  - begins **exactly** `["opencode", "run"]`,
  - has `count("--pure") == 1`,
  - has `count("--agent") == 1`, with the **immediately following token exactly
    `llm-dev-review`**,
  - and **does not contain `--auto`**.

Duplicated flags, the `--agent=<value>` joined form, a wrong or missing token after
`--agent`, or a non-`list[str]` argv all **fail**.

**Attempt detection.** A row is treated as *attempting* constrained semantics if
**any** of the following appears: either XDG key, `--pure`, the **literal `--agent`
flag itself**, or the `llm-dev-review` token. It must then satisfy the **complete
exact tuple above**; a **partial marker fails**.

The producer emits the complete tuple on **every** new OpenCode row, and receipt XDG
metadata where already supported.

**Corpus proof (verified, not asserted).** All **124** OpenCode result rows currently
in the repository carry **zero** marker components, so every one of them is
**mechanically historical** and cannot be caught by the new rule. This spec claims
nothing about the *schema* validity of historical F38 receipts — only that **verifier
behavior** for unmarked rows is unchanged. (A pre-existing schema/verifier
inconsistency exists and is **out of i205 scope**.)

#### R7.2 R30-B contract change, scoped to that tuple only

When the constrained predicate is **active**, the row's `artifact_source` must be
**explicitly present** and **exactly** `worker_file` or `raw_transcript_promoted`.

A constrained row is **rejected by KEY PRESENCE / prefix** if it carries
`opencode_written_file_promoted` or **any** `opencode_promoted_artifact_*` key —
**even if the value is `null` or empty**. The existing *truthiness* behavior is
preserved **only for unmarked history**.

**Manifest interaction.** An explicit manifest `writes_files_non_interactively: false`
**still forbids** a constrained `worker_file` — the constrained tuple does not override
a declared capability denial.

**Marker validity and the `opencode_promoted_artifact_*` prefix rejection run even
without `--manifest`.** Only the **R30-B capability exception is manifest-aware**; the
predicate itself is not.

**Unmarked historical rows retain current R30-B / F38 verifier behavior
byte-for-byte.** No receipt schema is added or changed, and no durable-F38-source
machinery is added.

**Stated trust assumption.** Complete marker emission is a **wrapper trust
assumption**: a row from which **every** marker component has been removed is
**indistinguishable from history**, so the verifier cannot force a producer to
self-identify. The predicate defends against *partial* or *inconsistent* markers, not
against a producer that emits none at all.

### R8 — Identity-checked transaction root, OUTSIDE the adopter tree

**Proven blocker (rev 6).** An earlier revision placed the lease, journal,
quarantined predecessor, and attempt leaves *adjacent to the expected artifact*, i.e.
**inside `instance.worktree`**. A real OpenCode 1.17.18 probe showed that with
`read` + `glob` + `grep`/`list` allowed, a **broad glob/grep still returns an in-tree
quarantined file's path and content even when path-specific `read`/`list` denies
exist**. That breaks blind review and lets **failed-primary bytes seed a fallback**.
The in-tree/"adjacent" design is therefore **withdrawn in full**.

**Nothing confidential lives in the worktree.** The lease, the journal, the
quarantined predecessor, and every failed-attempt leaf live **outside the real
adopter root**.

**Transaction root.** A deterministic, identity-checked, mode-`0700` transaction root
under a **wrapper-validated same-filesystem sibling control root beneath
`adopter_root.parent`** — never inside `adopter_root`. It is keyed by

```
sha256(real_adopter_root + NUL + normalized_expected_path)
```

**Validated BEFORE any mutation:** every component opened **no-follow**; the control
root and transaction root are **regular directories**, `owner == euid`, mode `0700`;
and

```
fstat(txn_root).st_dev == fstat(expected_parent).st_dev
```

so `rename` between the transaction root and the expected artifact's directory is
atomic.

**If no outside-adopter, same-device location can be created, the wrapper FAILS
CLOSED. It never falls back in-tree.**

**The attested `external_directory` deny must cover this transaction root** (R6) — the
only generated `external_directory` allow remains the wrapper-owned ephemeral XDG
runtime path.

**What stays inside the adopter tree:** only the **per-attempt reservation** at the
expected path, and the **eventual published expected artifact**. Nothing else.

**Acquire.** The transaction root is created with **`mkdir`, whose `EEXIST` failure IS
the exclusivity primitive** — there is no `mkdir` `O_EXCL` flag and the spec does not
invoke one. It stores **PID + nonce + capture id + lease inode**. Normal removal **re-checks the full
identity and inode**. An existing transaction root is **never auto-reclaimed and never
signalled**; any survivor ⇒ **fail closed, manual recovery**.

**Durability ordering.** Journal + `fsync` the transaction root **and its parent
BEFORE the first rename**; `fsync` every affected directory **after every rename**.

**Pre-launch disposition of the expected path:**

- **absent** ⇒ predecessor is *none* (left absent on failure);
- **regular file** ⇒ the **original** predecessor is renamed **once, capture-wide**,
  into the transaction root (outside the worktree, so no glob/grep can reach it);
- **symlink (including dangling), directory, or special entry** ⇒ **refused
  pre-launch, untouched** (F19 preserved).

**Per-attempt reservation.** Each attempt takes a **fresh**
`O_CREAT|O_EXCL|O_NOFOLLOW`, mode-`0600` reservation at the expected path, with
dev/inode pinned. A retry removes **only that attempt's leaf** (which lives in the
transaction root, outside the tree); the original predecessor stays quarantined. A
failed primary's bytes are therefore both **unreadable** by the model and unable to
seed a fallback.

**Foreign identity at the expected leaf ⇒ do not touch it.** If, at consumption time,
the expected leaf has become a **symlink, directory, or special file**, or is an inode
whose identity is **unrecognized/foreign** (not the reservation this attempt pinned),
the wrapper **does not mutate it and does not restore over it**. It preserves the
predecessor **and** the transaction for **manual recovery**. Only an **absent leaf**,
or **authorized regular capture output** (the pinned reservation inode), permits normal
rollback or commit.

*Probed behavior (OpenCode 1.17.18):* a write to the expected path **preserves the
precreated reservation inode** rather than replacing it — so the pinned identity holds
across a normal write. That behavior is pinned by fixture, not assumed.

**Capability failures happen BEFORE mutation.** If `fsync` on a required directory is
unsupported, or the transaction root and the expected parent are not on the same device
(an `EXDEV` rename), the wrapper **fails pre-mutation**. There is **no copy fallback** —
a copy would break the atomic-rename and original-inode guarantees.

**Transaction cleanup is a CLOSED SET, never recursive.** Teardown unlinks/`rmdir`s only
the **identity-checked, enumerated** members it created (lease file, journal, predecessor,
attempt leaves, then the root). There is **no `rm -rf`** of the transaction root.

**Rollback restores the ORIGINAL INODE** by rename, preserving **bytes, mode, owner,
ACL/xattrs, and mtime**. Rename-induced **ctime** and **parent-directory timestamp**
changes are **explicitly excluded**; that enumerated list is the whole promise.

### R9 — Supervisor, signals, and proven quiescence

**`Popen` under a blocked signal mask is invalid** — the child inherits the blocked
mask. The wrapper therefore spawns via a **feature-gated
`os.posix_spawn(..., setsid=True, setsigmask=(), setsigdef=(SIGHUP, SIGINT,
SIGTERM), file_actions=...)`**, which gives the child a new session (PGID == PID),
an **empty** signal mask, and **default** dispositions. *(Verified locally: this
combination is supported and yields PGID == PID.)* If the required `posix_spawn` or
`waitid` capabilities are absent, the wrapper **fails before any mutation**.

**The supervisor blocks signals across the spawn/journal window — the child does
not.** The supervisor **blocks `HUP`/`INT`/`TERM`**, then `posix_spawn`s, then
**persists the child's PID/PGID + journal + `fsync`**, then **unblocks**. The child is
unaffected: `posix_spawn(setsigmask=(), setsigdef=…)` gives it an **empty mask and
default dispositions**, so it never inherits the block. This closes the window in
which a signal could arrive after the fork but before the PGID was durable.

**On spawn or journal failure**, the **returned PID's group is boundedly drained**
before any rollback — a child may exist even though the journal write failed.

**Cancellation and normal exit are separate orderings.** The supervisor polls
`waitid(WNOHANG|WNOWAIT)`; it **never blocks on `waitid` before sending `TERM` to a
live child**, and it **never enters a blocking reap if the leader misses its
deadline** — a missed deadline is a conservative failure, not something to wait out.

**The group leader is kept UNREAPED while every destructive group signal is
issued** — reaping it first would free the PGID for reuse and turn a group signal
into a stranger-killing bug.

- **On cancellation:** signal the **live group**; observe leader exit with
  `WNOWAIT`; bounded `KILL` grace.
- **On normal leader exit:** keep the **zombie leader**; drain lingering descendants
  with `TERM`, then `KILL`.
- **Only after all destructive signals are finished** is the direct leader reaped.
- **After the reap, only signal-0 probes are used; that PGID is never signalled
  again.**

**Quiescence gate.** `ESRCH` from the signal-0 probe **permits artifact
consumption** — but it proves only that the **original process group** is gone. A
descendant that **detaches into a new session/process group** is outside that proof and
is an **explicit residual**, alongside a hostile same-UID writer and writes outside the
adopter root. **Any non-`ESRCH` at the deadline is a conservative failure** (the
PGID may have been reused): the transaction and the transaction root are **left intact**, and
the wrapper **consumes, hashes, attests, and restores NOTHING**.

**Catchable `HUP`/`INT`/`TERM` — the promise defers to commit state (R10.1):**

- a signal **observed before the commit critical section** ⇒ after **proven
  quiescence**, roll back and exit **129 / 130 / 143**;
- a signal **arriving during or after linearization** ⇒ the commit is **completed**, the
  **committed artifact is preserved**, and the signal status is returned **without any
  rollback**.

**If quiescence is not proven, fail closed** with the predecessor quarantined and the
reservation untrusted.

**`SIGKILL` to the wrapper *or* the supervisor is outside automatic rollback.** It
leaves the `fsync`ed lease/journal/transaction for **manual recovery**; the next
invocation **refuses**; and **no stale journalled PGID is ever signalled**. The
previous wrapper-`SIGKILL`-via-FIFO claim and its fixture are **removed**.

**Cleanup-owner wording, reconciled.** There is **one** shell owner/trap. It
**coordinates cancellation and waits**; it **never directly mutates transaction
state inside a trap**. Journalled rollback is invoked **only after the supervisor
proves quiescence**. No competing trap clears result/receipt cleanup.

### R10 — worker_file vs F36, and the commit boundary

Two **separate branches**, after proven quiescence (R9):

- **`worker_file`:** quarantine, open **once** with `O_NOFOLLOW`, require regular,
  `fstat`-pin, and read the expected-path reservation into **one stable byte
  buffer**; sanitize, validate, hash those stable bytes; stage them.
- **F36 `raw_transcript_promoted`:** if `worker_file` is **absent or invalid** but
  the **sanitized stdout** yields a valid verdict, **discard the attempt reservation
  and its output** and stage the **sanitized, normalized stdout**. The source is
  recorded honestly as `raw_transcript_promoted` — the wrapper does **not** pretend
  the bytes came from the expected leaf.

Both branches **atomically publish the staged sanitized bytes** to the expected
artifact. **F38 has no constrained branch.**

#### R10.1 The durable result rename is the linearization point

**Correction (rev 6).** The linearization point is the **atomic rename of the durable
completed result plus the `fsync` of the result directory** — **not** the later
`RESULT_COMMITTED` journal write. The previous wording ("before `RESULT_COMMITTED` may
roll back") dangerously included the window in which the **result is already durably
committed but the journal marker has not yet been written**; rolling back there would
delete an artifact that a durable, completed result already claims.

Ordering, under the existing result-before-receipt order:

1. prepare + `fsync` the result temp **under the result lock**;
2. **publish + `fsync` the sanitized artifact**;
3. **atomically rename the completed result + `fsync` the result directory** ⟵ **the
   linearization point**;
4. journal + `fsync` `RESULT_COMMITTED` — this merely **records an already-committed
   fact**.

**Steps 2–4 are one critical section**: catchable-signal cleanup is **blocked/deferred
across the artifact publish, the completed-result rename/`fsync`, and the
`RESULT_COMMITTED` journal/`fsync`**.

**Cancellation is checked immediately before the critical section**, not during it.

**The `fsync`-failure window is ambiguous and must not roll back.** If `os.replace` of
the result **succeeds** but the result-parent `fsync` then **fails**, the visible result
**may already bind the artifact**. That state is **ambiguous**: the wrapper **preserves
the transaction, performs NO rollback**, and reports for manual recovery.

**After a successful `fsync`, an in-memory `committed` flag is set BEFORE any further
fallible operation and before unblocking signals** — so no later failure or signal can
observe a committed result and still attempt a rollback.

- **Before** the durable result commit (step 3): rollback **may** occur, after proven
  quiescence.
- **From the moment the durable result rename is issued** onward: the artifact is
  **NEVER** rolled back — even if the `fsync` failed, even if the journal marker was
  never written. **The absence of `RESULT_COMMITTED` never authorizes a rollback.**
  Recovery reads the durable result, not the journal.

#### R10.2 The receipt is held under the lease, and never falsifies the result

The lease is **held through the receipt append attempt**. A receipt failure leaves
an **honest artifact plus a completed result but no receipt** — which correctly
**fails verification**. It must **not** restore the predecessor and thereby falsify
the completed result. The predecessor is finalized or discarded **according to the
committed result**.

#### R10.3 Ambiguity fails closed

If a crash leaves an ambiguous journal/result state, the **next invocation fails
closed for manual recovery**. There is no broad automatic recovery.

### R11 — Preserved invariants

- the #211 offset-500 classifier, the strong Bun/SQLite `local-cli-error` class and
  its first position, and every existing failure-class precedence;
- advisory vs attested trust tiers; the S6a same-capture binding and sidecar
  semantics;
- the caller's environment and the user's own OpenCode state;
- historical receipt bytes, **receipt schemas (unchanged — no new schema)**, manifest
  schema versions, and **historical R30-B / F38 behavior byte-for-byte**;
- the existing F19 containment/symlink refusal;
- R-13 blind review and the 2026-06-21 output-location contract (prompt bytes are
  preserved exactly; the executed prompt hash is pinned);
- `scripts/_lib/route_attestation.py`, route-attestation profiles, `strict_p3_core`,
  AGY health code, and `scripts/verify-all.sh`.

### R12 — Live-probe consumer

The live probe accepts the new class and, on an attested leg, distinguishes it from
`local-cli-error`: the sandbox class means OpenCode was denied its own log inside
the wrapper-owned runtime root — a framework defect, not a provider fault. The probe
runs with no externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME` and still
succeeds.

## Design

The producer implements R2 (staged classification), R4 (runtime root, sanitization,
one cleanup owner), R6 (agent-pinned boundary + secret-safe preflights + path
semantics), R7 (R30-B predicate), R8 (transaction directory), R9 (supervisor and
quiescence), and R10 (worker_file/F36 branches and the commit boundary). The
verifier implements the R7 predicate. No product code is written in Phase A.

## Fixture output contract — enumerated; these ARE the manifest counts

`PASS policy:` — **17**
1. inline config sets `default_agent: llm-dev-review` and defines it `mode: primary`
   with the exact selected provider/model
2. the duplicated restrictive policy is present at top level and on the agent
3. invocation passes `--pure` and `--agent llm-dev-review`, omits `--auto`, sets
   `OPENCODE_DISABLE_PROJECT_CONFIG=1`
4. `debug config --pure` attests the exact permission rule order/shape
5. `debug agent llm-dev-review --pure` attests mode/model/tools
6. a missing/subagent/fallback diagnostic, wrong mode, wrong model, extra enabled
   tool, or wrong rule order fails closed **before launch and before mutation**
7. the effective agent is attested (not merely raw config); the only adopter-tree
   write permission is the exact expected artifact
8. the generated `external_directory` allow is permitted **only** for the
   wrapper-owned ephemeral XDG runtime path
9. non-permission controls attested: `plugin: []`, `formatter: false`, `lsp: false`,
   `snapshot: false`, `share: disabled`, `autoupdate: false`, `enabled_providers`
   limited to the selected provider
10. a write to the exact expected path succeeds
11. sibling, dynamic/announced, multi-file-patch, arbitrary-external, bash, task,
    custom, and MCP writes are all denied
12. path semantics: git-toplevel realpath equality is required; empty, absolute,
    `.`/`..`, control-character, and `*`/`?` expected paths are rejected pre-launch
13. preflight never materializes provider secrets: placeholder env, bounded memory,
    constant diagnostics, buffers discarded by parser/process exit, nothing
    written/teed/echoed
14. the attested final `external_directory` deny **covers the transaction root**
15. **planted-secret confidentiality probe**: with `read`/`glob`/`grep`/`list`
    allowed, OpenCode cannot expose the transaction root's path or content by
    `read`, `glob`, `grep`, or `list` — while the wrapper can still `rename` the
    predecessor same-filesystem
16. the **global model is pinned** as well as the agent model
17. attestation evaluates **effective baseline+global+agent last-match semantics**
    (not a minimal permission array), and the only active generated external allow is
    the lexical `XDG_DATA_HOME/opencode/tool-output/*`

`PASS xdg-isolation:` — **10**
1. two captures receive distinct runtime roots
2. one root spans the `--version` probe, **both policy preflights**, and every
   primary/fallback attempt
3. caller `XDG_DATA_HOME`/`XDG_STATE_HOME` preserved outside the child
4. both child homes are writable
5. roots removed; result and receipt locks reacquirable
6. result/receipt carry the fixed `<redacted>` markers; sentinel scan clean
7. alias-leak scrub catches lexical/realpath/JSON/`file://`/bare-sentinel spellings
8. a sanitized `worker_file` is hashed from the staged stable bytes
9. a sanitized F36 `raw_transcript_promoted` is hashed from the staged stable bytes
10. resolved-config and agent-preflight output are never persisted and die with the
    runtime root

`PASS supervisor:` — **17**
1. `posix_spawn(setsid=True, setsigmask=(), setsigdef=HUP/INT/TERM)` — the child is
   never born with a blocked mask; PGID == PID
2. absent `posix_spawn`/`waitid` capability fails **before mutation**
3. `waitid(WNOHANG|WNOWAIT)` polling; never blocks on `waitid` before `TERM`ing a
   live child
4. cancellation: the **live group** is signalled, leader exit observed `WNOWAIT`,
   bounded `KILL` grace
5. normal leader exit: the **zombie leader is kept**, lingering descendants drained
   `TERM` then `KILL`
6. the leader is reaped **only after every destructive signal is finished**
7. after the reap, only signal-0 probes are used; that PGID is never signalled again
8. `ESRCH` permits artifact consumption
9. non-`ESRCH` at deadline ⇒ conservative failure: nothing consumed, hashed,
   attested, or restored; transaction left intact
10. catchable `HUP` ⇒ rollback after proven quiescence, exit **129**
11. catchable `INT` ⇒ rollback after proven quiescence, exit **130**
12. catchable `TERM` ⇒ rollback after proven quiescence, exit **143**
13. `SIGKILL` to wrapper **or** supervisor ⇒ no automatic rollback; the `fsync`ed
    transaction root and journal are preserved; the private runtime root and
    transaction root **may be stranded and require manual cleanup**; the next
    invocation refuses; no stale PGID is signalled
14. the **supervisor** blocks `HUP`/`INT`/`TERM` across `posix_spawn` → persist
    PID/PGID + journal + `fsync` → unblock, while the **child** gets an empty mask and
    default dispositions via `setsigmask=()`/`setsigdef`
15. on spawn or journal failure, the returned PID's group is **boundedly drained**
    before any rollback
16. the supervisor **never enters a blocking reap** when the leader misses its
    deadline
17. `ESRCH` proves only the **original process group** is gone; a descendant that
    **detaches into a new session** is an explicit residual, not a covered case

`PASS artifact-txn:` — **23**
1. the transaction root is **OUTSIDE the real adopter root**, under a
   wrapper-validated same-filesystem sibling control root beneath
   `adopter_root.parent` — never in-tree
2. it is keyed by `sha256(real adopter root + NUL + normalized expected path)`
3. `fstat(txn_root).st_dev == fstat(expected_parent).st_dev` is validated **before any
   mutation**, so the rename is atomic
4. if no outside-adopter same-device location can be created, the wrapper **fails
   closed and never falls back in-tree**
5. acquired via **`mkdir` (EEXIST is the exclusivity primitive; no `O_EXCL` flag)**,
   mode `0700`; control root and txn root are regular directories with `owner == euid`
6. component-wise `dirfd`/`O_DIRECTORY`/`O_NOFOLLOW` traversal (every parent
   component, not just the final one)
7. stores PID + nonce + capture id + lease inode; removal re-checks full identity
   and inode
8. an existing transaction root is never auto-reclaimed and never signalled; a
   survivor fails closed for manual recovery
9. the journal, the original predecessor, and every attempt leaf live inside the
   transaction root — **outside the worktree**, so no glob/grep can reach them
10. journal + `fsync` of the txn root and its parent **before the first rename**;
    `fsync` of affected dirs **after every rename**
11. symlink (including dangling) at the expected path refuses pre-launch, untouched
12. a directory at the expected path refuses pre-launch, untouched
13. a special entry at the expected path refuses pre-launch, untouched
14. an absent predecessor stays absent
15. a regular original predecessor is renamed **once, capture-wide**, out of the tree
16. rollback restores the **original inode** by rename, preserving bytes, mode,
    owner, ACL/xattrs, and mtime (ctime and parent-dir timestamps excluded)
17. each attempt takes a fresh `O_EXCL`/no-follow `0600` reservation at the expected
    path, with dev/inode pinned; only the reservation and the eventual published
    artifact are ever in-tree
18. a retry removes only that attempt's leaf (out of tree); the original predecessor
    stays quarantined, so failed primary bytes are **unreadable by the model** and
    cannot seed a fallback
19. a **foreign/unrecognized identity** at the expected leaf (symlink/dir/special, or
    an inode that is not the pinned reservation) is **neither mutated nor restored
    over**; the predecessor and transaction are preserved for manual recovery
20. only an **absent leaf** or **authorized regular capture output** (the pinned
    reservation inode) permits normal rollback or commit
21. probed OpenCode 1.17.18 behavior is pinned: a write to the expected path
    **preserves the precreated reservation inode**
22. an unsupported directory `fsync`, or an `EXDEV` (cross-device) rename, **fails
    pre-mutation**; there is **no copy fallback**
23. transaction teardown is an **identity-checked CLOSED SET** of `unlink`/`rmdir`
    calls — never a recursive removal

`PASS commit:` — **12**
1. `worker_file` branch stages from the reservation, opened once and `fstat`-pinned
2. F36 branch: `worker_file` absent/invalid + valid sanitized stdout ⇒ attempt
   reservation and output discarded, sanitized normalized stdout staged
3. the F36 source is recorded honestly as `raw_transcript_promoted`
4. both branches publish the staged sanitized bytes atomically to the expected
   artifact
5. F38 has no constrained branch
6. ordering: result temp prepared+`fsync`ed under the result lock; artifact
   published+`fsync`ed; completed result renamed+`fsync`ed (**the linearization
   point**); then `RESULT_COMMITTED` journalled+`fsync`ed — and catchable-signal
   cleanup is blocked/deferred across that whole critical section
7. **before** the durable completed-result rename, catchable cleanup may roll back
   after quiescence
8. **after** the durable completed-result rename the artifact is never rolled back —
   **even in the result-committed / journal-not-yet-written window**
9. the lease is held through the receipt append; a receipt failure leaves the honest
   artifact and completed result with no receipt (verification fails) and does
   **not** restore the predecessor
10. `os.replace` succeeds but the result-parent `fsync` **fails** ⇒ ambiguous: the
    transaction is preserved, **no rollback**, reported for manual recovery
11. cancellation is checked **immediately before** the commit critical section, and an
    in-memory `committed` flag is set **after a successful `fsync`, before any further
    fallible operation and before unblocking**
12. the **absence of `RESULT_COMMITTED` never authorizes a rollback**; recovery reads
    the durable result, not the journal

`PASS r30b:` — **11**
1. a partial marker — only the XDG keys, or only `--pure`, or only the literal
   `--agent` flag, or only the `llm-dev-review` token — **fails**
2. argv shape: not `list[str]`, not beginning `["opencode","run"]`, duplicate
   `--pure`/`--agent`, the `--agent=<value>` joined form, or a wrong/missing token
   after `--agent` all **fail**
3. `--auto` present ⇒ **fail**
4. complete tuple + `worker_file` ⇒ pass
5. complete tuple + `raw_transcript_promoted` ⇒ pass
6. complete tuple with `artifact_source` **absent** ⇒ fail (it must be explicitly
   present)
7. complete tuple + `opencode_written_file_promoted` ⇒ fail
8. complete tuple + any `opencode_promoted_artifact_*` key ⇒ fail **by key presence**,
   even when the value is `null`/empty
9. an unmarked historical F38 row ⇒ passes with current verifier behavior
   byte-for-byte (all 124 corpus rows are mechanically historical)
10. an explicit manifest `writes_files_non_interactively: false` **still forbids** a
    constrained `worker_file`
11. marker validity and `opencode_promoted_artifact_*` prefix rejection run **even
    without `--manifest`**; only the R30-B capability exception is manifest-aware

`PASS no-sweep:` — **4** (behavioral, not a name grep)
1. a constrained sibling/dynamic write is denied and the file is absent
2. an unrelated pre-existing sentinel-bearing sibling is **byte-unchanged**
3. no adopter-root scan or mutation occurs outside the single expected-path
   transaction
4. **outside-root read denial**: a planted secret in the transaction root is not
   exposed by OpenCode `read`, `glob`, `grep`, or `list`

Sandbox classifier keeps its `PASS wrapper …` prefix: 1 observed positive, 3 further
positives, 1 `bun:sqlite` ⇒ `local-cli-error`, and **9** near misses.

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  17 `PASS policy:`, 10 `PASS xdg-isolation:`, 17 `PASS supervisor:`,
  23 `PASS artifact-txn:`, 12 `PASS commit:`, 11 `PASS r30b:`, and 4 `PASS no-sweep:`.
- **No lease, journal, quarantined predecessor, or failed-attempt leaf exists anywhere
  inside `instance.worktree`**; a planted-secret probe proves OpenCode's allowed
  `read`/`glob`/`grep`/`list` cannot reach the transaction root, while the wrapper can
  still `rename` the predecessor same-filesystem.
- The agent is pinned and attested; a fallback/missing-agent diagnostic refuses
  before launch and before mutation. Preflights never materialize provider secrets.
- The only adopter-tree write permission is the exact expected artifact; the sole
  generated `external_directory` exception is the wrapper-owned ephemeral XDG path.
- Restoration promises hold **for catchable signals only and only after proven
  quiescence**. On unprovable quiescence or `SIGKILL`, the transaction is preserved
  for manual recovery and nothing is consumed or restored.
- The R30-B predicate is exact: complete tuple ⇒ `worker_file`/`raw_transcript_promoted`
  only; partial markers fail; unmarked historical rows unchanged. No receipt schema
  changes.
- Classifier, near misses, and precedence are unchanged from R2/R3.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0; `git diff --check` is clean; historical r1/r2 evidence is byte-unchanged.
- `bash scripts/verify-all.sh` exits 0.
