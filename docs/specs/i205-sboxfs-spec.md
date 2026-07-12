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

### R2 — Strong, narrow, structurally-local stderr signature

`sandbox-filesystem-denied` is claimed only by a **local open-denial diagnostic
line on the child's stderr**. Three conditions must all hold. Stderr-only is
necessary but **not sufficient**: an upstream HTTP/JSON error body can be
emitted on stderr and can quote the log path, and must remain a near miss.

**Stream.** The signature is matched against **stderr only**. The observed
denial is a fatal local diagnostic on stderr; stdout in this failure is empty.

**Engine.** The classifier is the inline Python block in
`scripts/dispatch-family-review.sh`; the engine is Python's `re`. It is not
`grep -E`, where `[^\n]` inside a bracket expression is not portable.

**Normalization.** Before matching, the stderr capture is lowercased and JSON
escape sequences of the form `\/` are normalized to `/`.

**Matching is line-oriented.** No pattern spans a newline, so `FileSystem.open`
on one line and the log path on another do not combine.

**Condition 1 — whole-line local-diagnostic grammar.** Adjacency alone is *not*
sufficient. A line such as

```
provider said FileSystem.open (/tmp/x/opencode/log/opencode.log)
```

is plain upstream prose with no HTTP or JSON marker at all, yet it satisfies any
adjacency-only rule. The signature is therefore **anchored to the whole line**
and must match the grammar an OpenCode-local open denial actually emits — nothing
may precede the diagnostic label and nothing may follow the closing paren except
an optional errno phrase:

```
^\s*(?:unknown|error|fatal|eacces|eperm|einval)?\s*:?\s*
filesystem\.open\s*\(\s*
/[^\s'")\]]{0,200}/opencode/log/opencode\.log
\s*\)\s*
(?::?\s*(?:permission denied|operation not permitted|read-only file system|access denied|no such file or directory))?
\s*$
```

(written here across lines for legibility; it is one anchored pattern applied
per line, with `re.VERBATIM`-equivalent whitespace stripped).

The observed denial — `Unknown: FileSystem.open (…/opencode/log/opencode.log)` —
matches. The **only** justified variants are: the optional local diagnostic label
(`unknown`, `error`, `fatal`, or a POSIX errno name), and an optional trailing
errno phrase. Any other leading prose (`provider said …`), any trailing prose,
any surrounding JSON or HTTP envelope, or any embedding in a larger message fails
the `^`/`$` anchors and is a **near miss**.

The leading `/` and the `/opencode/log/` slash boundaries reject an adjacent
directory name (`…/notopencode/log/opencode.log`); requiring `opencode.log` to be
immediately followed by `\s*\)` rejects a different file
(`…/opencode.log.bak`).

**Condition 2 — the path must be THIS capture's generated log path.** Syntactic
shape is not enough: any absolute path of the right form would otherwise qualify.
The wrapper **extracts the matched path** from the whole-line grammar and requires
it to be string-equal to either the **lexical** or the **realpath** form of

```
<this capture's XDG_DATA_HOME>/opencode/log/opencode.log
```

Only `XDG_DATA_HOME` is used: the observed OpenCode layout places the log under the
data home (`…/.local/share/opencode/log/opencode.log`), and no observed layout
justifies accepting a state-home path, so accepting one would only widen the rule
without evidence.

This is the strongest available binding. It is checkable precisely because the
classifier runs on the **raw** ephemeral stderr, before the scrub replaces the root
(R6) — the real path is still present at classification time. Its consequence for
CX-3 is significant: an upstream imitation must now reproduce **this capture's
random wrapper root**, which it cannot know. A syntactically perfect denial naming
any *other* absolute path is now a **near miss**.

**Condition 3 — precedence.** A strong Bun/SQLite migration marker anywhere in
the capture still wins first (R3).

**Stated limit of the rule (B.1 r2 CX-3) — accepted, not papered over.** This is
a *syntactic* rule over a byte stream. If an upstream multiline payload places its
HTTP/JSON envelope on one line and reproduces an accepted local-diagnostic line
**byte-for-byte** on the next, the same-line envelope test does not fire, and
HTTP markers on other lines are deliberately lower precedence (R3). Such a
payload is **observationally indistinguishable** from a genuine local denial
without a separate provenance channel — and the wrapper has none: stderr is a
single undifferentiated stream, and OpenCode does not tag its own diagnostics.

Condition 2 shrinks this hole to its irreducible core: the payload must reproduce
**this capture's random wrapper root** byte-for-byte, which an upstream provider
has no way to learn. What remains is only the case of an **exact** reproduction,
and that case is **explicitly bounded and accepted**: it **will** classify as
`sandbox-filesystem-denied`. This spec does **not** invent unobservable provenance
to pretend otherwise, and it does **not** claim the raw capture disambiguates it —
by construction the bytes are identical, so inspection cannot separate them
either.

The bounded consequence is precisely this: **the diagnostic label on an
already-failed dispatch may be wrong.** The class promotes nothing, attests
nothing, and authorizes nothing; the leg has failed either way; and the full raw
evidence is preserved for the operator. Narrowing the grammar further would trade
this bounded mislabel for false *negatives* on genuine denials — the strictly worse
error, since those are the failures this slice exists to make diagnosable. The
requested precedence and the narrow whole-line grammar are retained unchanged.

Because the grammar is whole-line anchored, an upstream HTTP/JSON envelope cannot
match by construction — there is no need for a separate envelope-marker guard,
and no risk that a legitimate 3-digit path component (a uid such as `/501/`, or a
`/var/folders/` segment) inside the path suppresses a genuine denial. A trailing
`permission denied` is an explicitly allowed local variant and still claims the
class.

Explicit non-matches (negative controls, each retaining its existing class):

- **another file** — `FileSystem.open (/some/other/path/notes.txt)`;
- **bare open** — `FileSystem.open` with no path argument;
- **adjacent directory name** — `…/notopencode/log/opencode.log`;
- **`.bak` suffix** — `…/opencode/log/opencode.log.bak`;
- **cross-line tokens** — `FileSystem.open` and the log path on different lines;
- **stdout prose** — any mention of the log on stdout;
- **stderr upstream envelope** — an HTTP/JSON error body on **stderr** that
  quotes `FileSystem.open …/opencode/log/opencode.log` inside its message;
- **plain stderr prose** — `provider said FileSystem.open
  (/tmp/x/opencode/log/opencode.log)` on stderr: no HTTP or JSON marker at all,
  but the leading prose breaks the `^` anchor, so it is a near miss;
- **foreign root** — a grammatically perfect denial line naming a log path that is
  **not this capture's** generated `XDG_DATA_HOME` log path (Condition 2). This is
  the near miss that makes an upstream imitation infeasible.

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

### R4 — Wrapper-owned per-capture runtime root

Every OpenCode capture gets **one private writable runtime root**, owned by the
dispatch wrapper itself.

- Created once per wrapper invocation, only when the OpenCode route is active
  (`opencode_route == 1`), before the provider `--version` probe.
- Created with `mktemp -d` under `${TMPDIR:-/tmp}` (mode `0700`) from the fixed
  template `llm-dev-oc-XXXXXXXX`. The template is fixed so the root can **never**
  end in `opencode` — a root ending in `/opencode` would, under the R6 scrub,
  rewrite `…/opencode/log/opencode.log` and destroy the signature. The basename
  `llm-dev-oc-xxxxxxxx` is the capture's **sentinel**.
- Children `<root>/data` (`XDG_DATA_HOME`) and `<root>/state`
  (`XDG_STATE_HOME`) are exported to the child as a command-prefix assignment
  only — never into the wrapper's own environment — so the caller's environment
  is observably unchanged outside the child.
- Scope: the OpenCode `--version` probe and **every** primary and fallback
  attempt of that capture. Reused across that capture's bounded retries; **never**
  shared across captures.

**One cleanup owner, installed once.** There is exactly one cleanup owner. It is
installed **once**, unconditionally and early, at script scope, for every family.
No later site installs, replaces, or clears a competing trap.

- A registry of resources to release: `_cleanup_lock_files[]` (result-file and
  receipt-inventory locks), `_cleanup_ephemeral_files[]` (the probe/attempt temp
  captures), and `_cleanup_runtime_root` (the exact generated directory).
- `dispatch_cleanup_all()` — idempotent; unlinks each registered lock and
  ephemeral file, then removes the runtime root; clears the registry so a second
  invocation is a no-op.
- The existing lock sites **register and unregister** their exact paths on
  acquire/release. They no longer run `trap … EXIT` or `trap - EXIT`. The
  observable behavior of their `rm -f` releases is unchanged, and both locks
  remain reacquirable after the wrapper exits.

**Signal handling must stop and reap the child first (B.1 r2 CX-2).** Two bash
facts break a naive `trap 'exit N'` design:

- Bash **defers a trapped signal while it waits on a synchronous foreground
  child**, running the handler only after that child exits. A fixture that merely
  observes exit `143` therefore proves *nothing* about prompt trap execution — the
  status would appear even if the wrapper had simply waited for the child to
  finish naturally.
- If the handler exits while the child is **still alive**, the child can go on
  writing — recreating a file *after* the one-shot cleanup ran — and strand
  unsanitized bytes.

So the wrapper tracks the active child and terminates it before cleaning.

**Portable process-group creation (no `setsid` assumption).** macOS ships no
`setsid(1)`, so the wrapper must not rely on it. The OpenCode child is launched
through a small **inline Python supervisor** (already an allowed dependency —
the wrapper runs `python3` throughout) using
`subprocess.Popen(..., start_new_session=True)`, which calls `setsid(2)` in the
child between fork and exec. The child is thus the leader of a new process group
whose PGID equals its PID, portably on macOS and Linux alike. The supervisor
publishes that PGID to the wrapper, which records it in `_active_child_pgid` while
the attempt runs and clears it once the child is reaped.

**Signal windows around PGID publication are handled explicitly.** A signal can
arrive *before* the PGID is published (the child may not exist yet, or may exist
but be unpublished) or *after*. The supervisor therefore installs its own handlers
and owns termination of its direct child, and the wrapper treats an unpublished
PGID as "no group to signal" rather than signalling `0` or `-1` — signalling a
PGID of `0` would hit the wrapper's **own** group, which must never happen.

**On `HUP`/`INT`/`TERM` the handler performs, in order:**

1. `TERM` the child's **process group** (if a PGID is published);
2. wait a **bounded** grace period;
3. `KILL` the group if it is still alive;
4. **reap the direct child** and confirm the group is gone. The wrapper is honest
   about its limits here: POSIX lets a process `wait()` only for its **own
   children**, so the wrapper reaps its direct child and then *proves* the group is
   gone by `kill(-pgid, 0)` failing with `ESRCH`. It does **not** claim to
   `wait()`/reap non-child descendants — after the group `KILL` they are reparented
   and reaped by `init`, and the `kill(-pgid, 0)` probe is what establishes that
   none survive to write again;
5. only then run `dispatch_cleanup_all()` to remove owned resources — by which
   point nothing in that group can recreate them;
6. exit with the conventional status, preserving **129 / 130 / 143** for
   `HUP` / `INT` / `TERM`.

Because all child-created files now live inside the runtime root's private
namespace (R6), removing the root removes them, and a post-signal write by a
surviving descendant is impossible once the group has been killed and reaped.

**Destructive-removal guard.** `dispatch_cleanup_all()` refuses to `rm -rf` a
path that is empty, `/`, not absolute, contains `..`, or whose basename does not
match the `llm-dev-oc-*` template the wrapper itself created — so an inherited,
empty, or attacker-influenced variable can never widen the removal.

### R5 — Caller and user state are untouched

The wrapper must not set or override `HOME`, `XDG_CONFIG_HOME`, or
`XDG_CACHE_HOME`. OpenCode keeps reading the user's real credentials and
configuration. The wrapper never modifies, moves, or deletes the user's own
OpenCode data/state; it only removes the runtime root it created.

### R6 — Classify raw, bind to the attempt, then sanitize atomically

**Per attempt, in this exact order:**

1. The child writes stdout and stderr to **ephemeral files inside the runtime
   root** (registered with the cleanup owner), never directly to a durable path.
2. The child's exit status is captured.
3. The **raw ephemeral stderr is classified** (R2/R3). The resulting class is
   **bound to that attempt** — it is never recomputed later from sanitized bytes.
   Classifying raw is what lets the R2 structural-adjacency rule see a real
   absolute path rather than a redaction marker.
4. Both streams are **sanitized and atomically moved** onto the canonical capture
   paths (write temp + `os.replace`), so a durable path is never observed
   half-written or unsanitized.
5. Only *after* sanitization do the downstream consumers run: 429 detection,
   stdout-substantiveness, fallback selection, hashing, F36 fence promotion, F38
   written-file promotion, verdict-shape classification, `stderr_tail_200`,
   result YAML, lifecycle receipts, wrapper log output, and route-attestation
   evidence. Every one of them reads only sanitized bytes.

The `--version` probe is the same kind of surface — it feeds `cli_version`,
`provider_probe_hash`, the R-27 signature gate, and log output — so it is also
captured ephemerally and sanitized before any of those values are derived.

**Child-created files are a third leak surface.** stdout and stderr are not the
only bytes the child produces. OpenCode may write the verdict **directly to the
expected `--artifact-path`** (the ordinary `worker_file` source), or write a
**verdict-shaped sibling file** under the adopter root that the F38 recovery then
promotes — and F38 *preserves the source sibling* as provenance. All of those are
files the child authored, so they can carry the runtime-root path in any
spelling, and none of them flow through the stdout/stderr scrub.

**A pathname is not an identity, and absence is not ownership (B.1 r2 CX-1).**
An earlier draft snapshotted "does this path exist?" and treated a proven-absent
path as owned. That model is race-prone and is **withdrawn**:

- a third party can create the path *after* the snapshot, so cleanup would delete
  a file the wrapper never created;
- a **dangling symlink** reads as absent under `-e`, so it would be registered and
  followed;
- a **pre-existing** expected artifact was deliberately *not* registered, yet its
  pathname was still handed to the child via `--artifact-path` — so the child
  could truncate it and write unsanitized bytes that a signal then strands,
  because cleanup neither owned nor deleted it;
- re-opening an F38 source *by pathname* after scrubbing permits a symlink or
  inode swap between the scan and the promotion, so unsanitized bytes could be
  hashed, promoted, or attested.

**Race-safe child-artifact contract — exclusive lease + quarantine at the
UNCHANGED canonical paths.**

*Two designs are ruled out before this one.* (a) Rewriting the prompt to point the
child at a private target is **forbidden**: R-13 blind review binds
`intent.prompt_path` bytes directly to `result.prompt_sha256`, and
`docs/logs/2026-06-21_opencode-output-location-contract.md` explicitly **rejected
dispatcher-level prompt injection** because it breaks blind review for
`prompt_inputs` dispatches. **The executed prompt bytes remain exactly the
canonical prompt bytes.** (b) Staging outside `--dir` is also ruled out: OpenCode
may refuse model-tool writes outside the repo it was pointed at, recreating this
slice's own filesystem denial. `--dir` stays at the adopter root.

The child therefore keeps writing to the **canonical, prompt-named path**. The
wrapper makes that path safe by *owning the inode behind it* before the child
runs.

1. **Per-artifact exclusive lease.** Before touching any canonical expected/F38
   path, the wrapper acquires a stable per-artifact **lease lock** (a fixed name
   derived from the artifact path, not from the capture id, so concurrent wrappers
   contend on the same lock and cannot quarantine each other's reservations). It
   reuses the wrapper's existing stale-owner semantics (PID file; a dead owner's
   lock is reclaimed). The lease is registered with the single cleanup owner.
2. **Same-filesystem in-flight directory.** `<artifact-root>/.inflight/<capture-id>/`
   is created exclusively (mode `0700`) on the **same filesystem** as the artifact
   root, so `rename` between them is atomic. Failure to create it exclusively, or
   any failed ownership/`lstat` check, **refuses the dispatch** — no child is
   launched.
3. **Pre-launch quarantine + reservation, at the unchanged path.** Under the lease,
   using `lstat`/no-follow and `dirfd`-relative operations:
   - any **pre-existing canonical entry** (regular file, symlink, or directory) is
     **atomically quarantined** by `renameat` into the in-flight directory — it is
     never opened, followed, truncated, or deleted;
   - the wrapper then **reserves** the canonical path with
     `O_CREAT|O_EXCL|O_NOFOLLOW`, creating a **wrapper-owned regular inode** and
     exposing it at the *unchanged, prompt-named* path.

   The child writes to the same path the prompt names, but the inode behind it is
   one the wrapper created and owns. No prompt bytes change, and no third-party
   file is ever deleted.
4. **F38 must fail closed on arbitrary announced paths.** Today F38 discovers
   candidates from **arbitrary write-messages** on stdout/stderr *plus* a bounded
   fallback set. An arbitrarily announced path cannot be safely owned pre-launch —
   there is nothing to reserve before the child names it. F38 discovery therefore
   **narrows to a CLOSED, pre-reserved bounded set**: the existing deterministic
   fallback names anchored at the adopter root and at the expected artifact's own
   directory. Those names are reserved, quarantined, and restored under the same
   lease. A dynamically announced path outside that closed set is **not promoted**
   — it fails closed exactly as an outside-root write does today.
5. **Consume fd-stable bytes.** After the child returns (or is killed and reaped),
   the wrapper **quarantines the current inode** at each reserved path via
   `renameat`/`dirfd` into the in-flight directory, then opens it **once** with
   `O_NOFOLLOW`, pins it by `fstat` (device + inode), and reads its bytes into a
   quarantined buffer. The scrub, sentinel assertion, verdict-shape validation,
   hashing, F36/F38 promotion and provenance, the evidence-cap post-scan, and
   route-attestation evidence all consume **those fd-stable bytes** — never a
   second open by pathname. A pathname or inode swap after the scrub cannot reach
   any consumer.
6. **Failure/signal path: restore predecessors.** On any failure or signal, after
   the child's process group is killed and reaped (R4), the wrapper quarantines the
   current reserved-path bytes, removes **only the lease-owned entries** it
   created, and **atomically restores the quarantined predecessors** to their
   canonical paths. A pre-existing canonical artifact is therefore
   **byte-unchanged** across every failure and signal path.
7. **Success path: supersede only after validation.** Only after the quarantined
   bytes are scrubbed, sentinel-clean, and shape-validated does the wrapper
   atomically replace the canonical expected path with the **sanitized** bytes
   (`os.replace` within the same directory; a destination symlink is replaced, never
   followed). A pre-existing expected artifact is superseded **only then** — never
   before, never partially, never with unsanitized content.
8. **Durable F38 provenance.** Accepted F38 bytes are persisted **only** as a
   sanitized, capture-specific `.raw` provenance copy
   (`…/.raw/<capture-id>.opencode-written.md`), to which
   `opencode_promoted_artifact_path` / `opencode_promoted_artifact_sha256` and every
   downstream evidence consumer bind. **No unsanitized source remains anywhere.**
9. **Guarded teardown.** The cleanup owner releases the lease, removes the runtime
   root, and removes the in-flight directory — after re-verifying under `lstat`
   that it is exactly `<artifact-root>/.inflight/<capture-id>`, a real directory,
   and the one this run created. It deletes **nothing else** in the adopter tree.
10. **Threat model — the honest OS boundary.** What this model **does** guarantee:
   correctness against **framework-cooperating concurrent dispatches** — other
   wrappers, retries, and stale runs — via the identity-checked per-artifact lease
   plus the child process group.

   What it explicitly does **not** guarantee, absent an OS sandbox:
   - an **arbitrary hostile same-UID writer** can defeat any user-space
     pathname-ownership scheme (win a create race, swap inodes, manipulate the
     lease);
   - **`SIGKILL`** to the wrapper runs no handler, so quarantined predecessors are
     restored on the next run's lease reclamation, not instantly;
   - a descendant that **deliberately daemonizes into a new session** leaves the
     child's process group and is therefore not covered by the group kill.

   The spec does not claim user-space pathname logic can distinguish these. They
   are residuals, named as such.

**The scrub covers every spelling of the root.** A literal substitution of one
spelling is insufficient. Needles are replaced with `<redacted:runtime-root>`,
**longest first**:

1. the **realpath** spelling (macOS resolves `/tmp/x` as `/private/tmp/x`);
2. the **lexical** spelling as returned by `mktemp`;
3. the **JSON-escaped** form of each (`\/` separators);
4. the **file-URI** form of each (`file://` + path);
5. finally the **bare sentinel** (`llm-dev-oc-xxxxxxxx`).

The bare sentinel is the **fail-closed backstop**: last and shortest, it catches
any quoted, percent-encoded, basename-only, or otherwise re-spelled residue that
survived the four path forms. Its `llm-dev-oc-` prefix makes it collision-proof
against legitimate model output. After scrubbing, the wrapper **asserts** the
sentinel is absent and fails the dispatch closed if it is not.

**Non-persistence is proved by sentinel scan, not asserted.** Acceptance scans
every persisted surface — result YAML, lifecycle receipts, raw stdout capture,
redacted stderr capture, the expected/`worker_file` artifact, every F38 candidate
sibling **including the preserved source**, the promoted verdict artifact,
route-attestation sidecars, and the wrapper's own captured stdout/stderr — for
each capture's sentinel and requires zero occurrences, on the normal path **and**
on the early-exit/signal paths.

**Redacted env markers.** `command_env_redacted` gains exactly two keys and no
others: `XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`, in both
the result row and the appended lifecycle receipt.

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

1. **Cleanup owner** — the resource registry, `dispatch_cleanup_all()`, the
   destructive-removal guard, and the `EXIT`/`INT`/`HUP`/`TERM` traps are
   installed once, early, at script scope, for every family (R4). Existing lock
   sites are converted to register/unregister and stop installing traps.
2. **Runtime root allocation** — before the provider probe, guarded on
   `opencode_route == 1`: `opencode_runtime_root`,
   `opencode_runtime_root_real`, `opencode_runtime_sentinel`,
   `opencode_xdg_data_home`, `opencode_xdg_state_home`.
3. **Version probe** — runs under the two XDG variables, captured ephemerally,
   sanitized, and only then used to derive `probe_out` / `cli_version` /
   `provider_probe_hash`.
4. **Attempts** — the `glm|qwen` arm of `invoke_cli_attempt()` adds the two XDG
   variables to the existing `OPENCODE_CONFIG_CONTENT` prefix, launches the child
   in **its own process group** (recording `_active_child_pgid`), waits
   interruptibly, redirects to ephemeral files, captures status, classifies raw
   stderr into a bound per-attempt class, sanitizes and atomically moves both
   streams onto the caller's `stdout_path`/`stderr_path`, clears
   `_active_child_pgid`, and re-raises the child's status. On a signal the handler
   TERMs the group, bounded-KILLs it, reaps it, and only then cleans (R4).
5. **Scrub** — `scrub_runtime_root_paths()` applies the five-needle set
   longest-first and asserts the sentinel is gone.
5a. **Child-created artifact surfaces — exclusive lease + quarantine.**
   **The executed prompt bytes are unchanged** (R-13 blind review binds
   `intent.prompt_path` to `result.prompt_sha256`, and dispatcher prompt injection
   was rejected on 2026-06-21), and `--dir` stays at the adopter root. The child
   keeps writing to the canonical, prompt-named path; the wrapper owns the inode
   behind it. Under a stable per-artifact **lease**, it exclusively creates
   same-filesystem `<artifact-root>/.inflight/<capture-id>/`, `renameat`-quarantines
   any pre-existing canonical entry into it (never opened, followed, or deleted),
   and reserves the canonical path with `O_CREAT|O_EXCL|O_NOFOLLOW`. Failure to
   create or verify the leaf **refuses the dispatch** with no child launched. F38
   discovery narrows to a **closed, pre-reserved bounded set** — the existing
   deterministic fallback names — and an arbitrarily announced path **fails
   closed**. After the child returns or is reaped, each reserved path's current
   inode is `renameat`-quarantined, opened once with `O_NOFOLLOW`, pinned by
   `fstat`, and consumed as fd-stable bytes by every downstream consumer. On
   failure/signal the wrapper removes only lease-owned entries and **atomically
   restores the quarantined predecessors**. On success it atomically replaces the
   canonical path with sanitized, validated bytes, persists accepted F38 bytes only
   as a sanitized `…/.raw/<capture-id>.opencode-written.md` provenance copy to which
   the promoted-path/hash fields bind, then tears down the leaf and releases the
   lease. Cleanup deletes only the runtime root, the re-verified leaf, and the
   lease.

6. **Classifier** — the R2 branch is inserted after the strong Bun/SQLite
   `local-cli-error` branch and before `rate-limit-429`. The post-dispatch
   classifier consumes the **bound** per-attempt class rather than re-reading
   the sanitized files. `sandbox-filesystem-denied` joins the shell `case`
   allowlist that collapses unknown values to `malformed-output`.
7. **Redacted env** — `opencode_command_env_redacted_json` gains the two fixed
   markers; the result-row and receipt writers already consume that JSON.

### Verifier (`scripts/verify-family-dispatch.sh`)

`OPENCODE_FAILURE_CLASSES` gains `"sandbox-filesystem-denied"`, documented as a
LOCAL sandbox denial on OpenCode's own log — ranked below the strong Bun/SQLite
root-cause class and above every upstream class. Permitted only on failed
OpenCode route results; unknown classes still fail closed.

### Deterministic fixture (`examples/model-routing-opencode-fixture.py`)

Stub modes: `sandbox-filesystem-denied` (observed signature, with the child's
real `XDG_DATA_HOME` interpolated); `sandbox-fs-collision` (signature + HTTP 500
and 401 on *other* lines ⇒ still the new class); `sandbox-fs-permdenied`
(signature with trailing `permission denied` ⇒ still the new class);
`sandbox-fs-sqlite-collision` (signature + `bun:sqlite` ⇒ `local-cli-error`);
`sandbox-fs-upstream-envelope` (an HTTP 400 JSON error body **on stderr** quoting
the signature ⇒ near miss); `sandbox-fs-other-file`; `sandbox-fs-bare-open`;
`sandbox-fs-notopencode`; `sandbox-fs-log-bak`; `sandbox-fs-cross-line`;
`sandbox-fs-stdout-prose`; `sandbox-fs-json-escaped` (⇒ still the new class);
`xdg-probe` (appends its XDG homes and invocation kind — `version` or `run` — to
a fixture-owned record outside the root, writes a stub file under each home,
emits a valid verdict); `xdg-probe-leak` (echoes its `XDG_DATA_HOME` in all five
spellings on both streams); `xdg-probe-hang` (records its XDG homes, creates its child files inside the
private per-attempt namespace, then **blocks indefinitely**, so the wrapper can be
signalled while an attempt is genuinely in flight and a post-signal write can be
attempted); `worker-file-leak` (writes a verdict-shaped artifact
**directly to the expected `--artifact-path`** whose body embeds the runtime root
in all five spellings, with unremarkable stdout/stderr — so only the
child-created-file scrub can catch it); `f38-source-leak` (writes a
verdict-shaped **sibling** file under the adopter root whose body embeds the same
five spellings, leaving the expected path empty, so F38 promotes it and preserves
the source).

`sandbox-filesystem-denied` is added to the three existing failure-class loops
(generic OpenCode, NeuralWatt GLM, NeuralWatt Qwen), each of which runs the
verifier — proving acceptance on all three shapes. The unknown-class fail-closed
case stays green. The fixture asserts directly that `OPENCODE_FAILURE_CLASSES`
contains the new member.

`run_opencode_xdg_isolation()` dispatches two captures and asserts: distinct
non-empty child roots, each differing from the caller's XDG values; **every**
record line for one capture (the `version` probe and every `run` attempt,
including retries/fallbacks) names the same root; caller env unchanged after the
wrapper exits; stub writes under both homes succeeded; both roots absent from
disk afterwards; both locks reacquirable; result + receipt YAML carrying the
fixed `<redacted>` markers; and a sentinel scan finding zero occurrences across
every persisted surface.

`run_opencode_runtime_root_alias_leak()` drives `xdg-probe-leak` and re-runs the
sentinel scan, proving the scrub catches the JSON-escaped, file-URI, and
basename-only spellings and that the fail-closed backstop holds.

`run_opencode_wrapper_signal_cleanup()` tests the **wrapper's** signal traps, not
the child's exit status, and is written to defeat the two bash traps CX-2 named: a
stub that kills *itself* would only prove the wrapper handles a dead child, and a
fixture that merely observes `143` proves nothing if bash simply waited for the
child to finish. For each of `HUP`, `INT`, `TERM`:

1. launch the wrapper as a subprocess in its own process group with the
   `xdg-probe-hang` stub, and capture the **wrapper's** PID;
2. poll the fixture-owned record file until the stub reports it is running and
   **blocked**; read the runtime root, sentinel, child PID and PGID from it;
   confirm the root and the child's files exist *while the attempt is in flight*;
3. send the signal **to the wrapper** (not the stub);
4. assert the wrapper terminates **within a bounded deadline** — this is the
   assertion that proves the trap ran promptly rather than after the child
   finished naturally, since the stub would otherwise block forever;
5. assert the exit status is exactly `129` / `130` / `143`;
6. **attempt a post-signal write**: verify the **direct child is reaped** and the
   **ordinary child process group is gone** (`kill(-pgid, 0)` → `ESRCH`), and that
   nothing recreated a file after cleanup. The fixture proves exactly this — it does
   **not** claim non-child descendants are `wait()`-reaped (POSIX forbids it), nor
   that a descendant which deliberately daemonized into a new session is covered;
7. assert the runtime root and its private artifact namespace are gone, both locks
   are released and reacquirable, no unsanitized bytes are stranded on any durable
   surface, and **no file in the adopter tree was deleted**.

`run_opencode_worker_file_leak()` drives `worker-file-leak` and asserts the
promoted artifact is verdict-shaped, its recorded hash is the hash of the
**sanitized quarantined bytes**, and the sentinel scan is clean — proving the
scrub ran before shape validation and hashing.

`run_opencode_f38_source_leak()` drives `f38-source-leak` and asserts F38 still
promotes, and that the sentinel is absent from **both** the promoted destination
**and** the preserved source, with F38 provenance hashing the sanitized source.

Four adversarial cases pin the race-safe contract (B.1 r2 CX-1):

- `run_opencode_reservation_refuses_competitor()` — a competing process attempts an
  `O_CREAT|O_EXCL` create at the canonical artifact path while the wrapper holds the
  reservation. Asserts the **competitor's create is refused by the reservation** —
  the proof is that the race is *lost by the competitor*, not that a successful
  third-party replacement is later "safely deletable" (it would not be). Also
  asserts a competing wrapper blocks on the lease rather than quarantining our
  reservation.
- `run_opencode_dangling_symlink()` — the canonical artifact path is a **dangling
  symlink** (which a follow-through `-e` test reports as absent). Asserts the
  wrapper's `lstat` sees it, `renameat`-quarantines it without following it, never
  writes through it, and **restores it byte-identically** on the failure path.
- `run_opencode_preexisting_restored()` — a real, pre-existing file with known bytes
  sits at the canonical artifact path. Asserts it is quarantined (not truncated,
  not followed, not deleted); that on a mid-attempt **signal** it is **atomically
  restored byte-identically**; and that on the success path it is superseded **only
  after validation**, by the atomic replace of fully sanitized bytes.
- `run_opencode_inode_swap_after_scrub()` — between the scrub and the promotion,
  the fixture replaces the child-created `.inflight` source with a different inode
  carrying unsanitized bytes. Asserts every consumer (hash, shape validation,
  promotion, F38 provenance, attestation) used the **quarantined bytes pinned by
  fstat**, so the swapped content never reaches any surface and the sentinel scan
  stays clean.
- `run_opencode_inflight_refusal()` — the `.inflight` leaf cannot be exclusively
  created, or fails its ownership check (pre-existing path, symlink, wrong mode).
  Asserts the wrapper **refuses the dispatch** without launching a child, releases
  the lease, cleans anything it created, and leaves the adopter tree untouched.
- `run_opencode_f38_announced_path_fails_closed()` — the stub announces a
  verdict-shaped file at a **dynamic path outside the closed pre-reserved set**.
  Asserts F38 **does not promote it** (fail-closed), consistent with the existing
  outside-root refusal, and that the announced file is neither consumed nor
  deleted.
- `run_opencode_inflight_teardown()` — on the success path, asserts the `.inflight`
  leaf is gone, no unsanitized private source persists anywhere, the canonical
  artifact holds sanitized bytes, and for F38 the promoted-path/hash fields bind to
  the **durable sanitized copy** under `.raw/`, which exists and is sentinel-clean.

### Fixture output contract (counts are pinned in the manifest)

The fixture emits exactly these `PASS` lines, under two **distinct** prefixes so
the manifest's two cardinality assertions cannot double-count each other:

`PASS xdg-isolation:` — **16 lines**
- runtime-root isolation (6): distinct roots per capture; one root shared by the
  `--version` probe and every attempt of a capture; caller XDG preserved; both
  homes writable; roots removed and both locks reacquirable; redaction markers plus
  sentinel scan clean.
- alias-leak scrub (1): JSON-escaped, file-URI, and basename spellings all caught,
  sentinel backstop holds.
- wrapper signal handling (6): for each of `HUP`/`INT`/`TERM`, one line for
  bounded termination with status `129`/`130`/`143`, and one line for direct child
  reaped + child process group gone + nothing stranded.
- child-written artifact scrubbing (3): `worker-file-leak` promoted artifact
  sanitized and hashed from sanitized bytes; `f38-source-leak` promoted destination
  sentinel-clean; its durable `.raw` provenance copy sentinel-clean.

`PASS artifact-lease:` — **7 lines**
- competing exclusive create refused by reservation (and a competing wrapper blocks
  on the lease);
- dangling symlink quarantined and restored;
- pre-existing artifact restored byte-identical on failure/signal;
- inode swap after scrub cannot reach any consumer;
- inflight creation failure refuses dispatch;
- F38 announced path outside the closed set fails closed;
- inflight leaf torn down with no unsanitized source, lease released.

**Deliberate compatibility hardening.** Two changes narrow existing behavior and
are intentional, not incidental:
1. **F38 discovery narrows** from arbitrary announced write-message paths to a
   **closed, pre-reserved bounded set** (the existing deterministic fallback
   names). An arbitrarily announced path cannot be owned before the child names it,
   so it now **fails closed** — the same posture the framework already takes for an
   outside-root write (`run_opencode_temp_escape`).
2. **A new per-artifact lease lock** is introduced. It reuses the wrapper's existing
   stale-owner semantics and is registered with the single cleanup owner, so it
   cannot leak a held lock across a crash.

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0.
- The observed signature, a collision carrying HTTP 500/401 markers elsewhere, a
  denial line with trailing `permission denied`, and a JSON-escaped denial path
  all resolve to `sandbox-filesystem-denied`.
- A capture carrying a strong `bun:sqlite` marker alongside the sandbox signature
  resolves to **`local-cli-error`**.
- An HTTP/JSON upstream envelope **on stderr** quoting the signature does **not**
  resolve to the new class, and neither do the other-file, bare-open,
  `notopencode/`, `.bak`, cross-line, or stdout-prose near misses.
- The verifier accepts the new class on failed generic-OpenCode, NeuralWatt-GLM,
  and NeuralWatt-Qwen rows and still fails closed on an unknown class;
  `OPENCODE_FAILURE_CLASSES` is asserted to contain it.
- Two captures receive different writable XDG homes; within one capture the
  `--version` probe and every primary/retry/fallback attempt observe the same
  root; caller XDG variables are preserved; stub writes succeed; both roots are
  removed; both locks remain reacquirable.
- Result and receipt YAML carry the fixed `<redacted>` markers, and a sentinel
  scan finds zero occurrences of either generated root on any persisted surface.
- The alias-leak case proves the scrub catches JSON-escaped, file-URI, and
  basename-only spellings, with the sentinel as a fail-closed backstop.
- Signalling the **wrapper process** (not the child) with `HUP`/`INT`/`TERM`
  while the child is **blocked** causes termination within a bounded deadline
  (proving the trap ran promptly, not after the child finished), yields exit
  `129`/`130`/`143`, reaps the child's whole process group so a post-signal write
  is impossible, and leaves no runtime root, no held lock, and no stranded
  unsanitized bytes — while deleting nothing in the adopter tree.
- **The executed prompt bytes are byte-identical to the canonical prompt**, and
  `result.prompt_sha256` still binds to `intent.prompt_path` (R-13 blind review is
  unaffected; no dispatcher prompt injection).
- A competing `O_CREAT|O_EXCL` create at the canonical path while the wrapper holds
  its reservation is **refused by the reservation**; a competing wrapper blocks on
  the per-artifact lease rather than quarantining our reservation.
- A dangling symlink at the canonical path is `lstat`-detected, quarantined without
  being followed, and restored byte-identically on failure.
- A pre-existing canonical artifact is quarantined, never truncated or followed,
  **atomically restored byte-identically on every failure and signal path**, and
  superseded **only after successful validation** by atomic replace with sanitized
  bytes.
- An inode swap between scrub and promotion cannot get unsanitized bytes into any
  consumer (all consume `fstat`-pinned fd-stable bytes).
- F38 promotes only from the **closed, pre-reserved bounded set**; a dynamically
  announced path outside it **fails closed** and is neither consumed nor deleted.
- A failed `.inflight` creation or ownership check **refuses the dispatch** with no
  child launched and the lease released.
- On success the leaf is torn down, no unsanitized source persists anywhere, and
  the F38 promoted-path/hash fields bind to the sanitized durable copy at
  `…/.raw/<capture-id>.opencode-written.md`.
- Cleanup deletes only the runtime root, the re-verified `.inflight` leaf, and the
  lease — nothing else in the adopter tree.
- The threat model is **framework-cooperating concurrency**; an actively malicious
  same-UID process can defeat pathname ownership without OS isolation, and the spec
  states this rather than implying a security boundary.
- A verdict the child writes **directly to the expected artifact path** is
  root-alias-scrubbed and sentinel-clean, and its recorded hash is the hash of
  the sanitized bytes — proving the scrub preceded shape validation and hashing.
- An **F38 sibling** the child writes is scrubbed and sentinel-clean on both the
  promoted destination and the **preserved source**, with F38 provenance hashing
  the sanitized source; a pre-existing file at a candidate path is never deleted.
- Existing classification fixtures (offset-500, `local-cli-error`, the three
  server-5xx negative controls) remain unchanged and green.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a
  sidecar.
- `bash scripts/verify-all.sh` exits 0.
