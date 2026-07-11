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

**Condition 2 — precedence.** A strong Bun/SQLite migration marker anywhere in
the capture still wins first (R3).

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
  but the leading prose breaks the `^` anchor, so it is a near miss.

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

**Signal handlers exit through EXIT cleanup with the correct status.** A handler
that merely cleans up and returns would swallow the signal and report success.
Each signal handler instead exits with the conventional `128+N` status, which
runs the single `EXIT` cleanup on the way out:

```
trap 'dispatch_cleanup_all' EXIT
trap 'exit 130' INT      # 128 + SIGINT(2)
trap 'exit 129' HUP      # 128 + SIGHUP(1)
trap 'exit 143' TERM     # 128 + SIGTERM(15)
```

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

Therefore:

- **Freshness is recorded before the first attempt.** The wrapper snapshots the
  pre-dispatch existence of the expected artifact path and of the bounded F38
  sibling-candidate set. A path is *fresh-owned* only if the snapshot proves it
  did **not** exist before this dispatch.
- **Registration happens BEFORE the child is launched, not after it returns.**
  Post-attempt registration cannot clean up a `SIGTERM` that arrives *mid*-attempt
  — by then the child has already created the file and the wrapper is dead before
  it could register anything. So every path the pre-snapshot proves absent is
  registered with the cleanup owner **before** the child starts, as a
  *provisional* owned path. Cleanup deletes a provisional path only if it exists
  at cleanup time.
- **Provisional ownership is released on the success path.** Once the attempt has
  returned and the file has been scrubbed, sentinel-asserted, and consumed, the
  path is **de-registered**, so a normal completion never deletes the very
  artifact it just produced. Ownership therefore covers exactly the abnormal-exit
  window.
- **A pre-existing path is never registered and never deleted** — the wrapper
  only removes files the pre-snapshot proves this dispatch created.
- **They are root-alias-scrubbed and sentinel-scanned before they are consumed.**
  The scrub and the sentinel assertion run on the fresh expected artifact and on
  every fresh bounded F38 candidate — including the F38 **source sibling that is
  preserved**, not merely the promoted destination — **before** verdict-shape
  validation, hashing, promotion, F36/F38 provenance recording, evidence-cap
  post-scan, or route-attestation evidence. No consumer sees pre-scrub bytes from
  any surface.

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
   variables to the existing `OPENCODE_CONFIG_CONTENT` prefix, redirects to
   ephemeral files, captures status, classifies raw stderr into a bound
   per-attempt class, sanitizes and atomically moves both streams onto the
   caller's `stdout_path`/`stderr_path`, and re-raises the child's status.
5. **Scrub** — `scrub_runtime_root_paths()` applies the five-needle set
   longest-first and asserts the sentinel is gone.
5a. **Child-created artifact surfaces — two stages, matching R6.**

   *Stage 1, BEFORE any child is launched* (before the `--version` probe and
   before the first attempt): snapshot whether the expected artifact path and
   each bounded F38 sibling candidate already exists. Every path the snapshot
   proves **absent** is registered with the cleanup owner right then, as a
   *provisional owned* path. This must precede child launch — registering after
   the attempt loop could not clean up a `SIGTERM` that arrives *mid*-attempt,
   because the child has already created the file and the wrapper dies before
   reaching any post-loop registration. Paths the snapshot shows already exist
   are **never** registered.

   *Stage 2, after the attempt returns and before the artifact-handling block*
   (`bash:3457`): each provisional owned path that now exists is scrubbed and
   sentinel-asserted, then **de-registered** once consumed — so verdict-shape
   validation, hashing, F36/F38 promotion and provenance (including the
   **preserved F38 source sibling**), the evidence-cap post-scan, and
   route-attestation evidence all read sanitized bytes, while a normal
   completion never deletes the artifact it just produced.

   Provisional ownership therefore spans exactly the abnormal-exit window:
   from before the child creates the file until after the wrapper has cleaned and
   consumed it. Pre-existing paths are neither registered nor removed at any
   point.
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
spellings on both streams); `xdg-probe-hang` (records its XDG homes and creates the fresh owned child files,
then blocks, so the **wrapper** can be signalled while an attempt is genuinely in
flight); `worker-file-leak` (writes a verdict-shaped artifact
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
the child's exit status. A stub that kills *itself* would only prove the wrapper
handles a dead child — it would never enter a wrapper trap at all. Instead, for
each of `HUP`, `INT`, and `TERM`:

1. launch `scripts/dispatch-family-review.sh` as a subprocess in its own process
   group, with the `xdg-probe-hang` stub, and capture the **wrapper's** PID;
2. poll the fixture-owned record file until the stub reports it is running, and
   read the capture's runtime root and sentinel from it (root discovery); confirm
   the root and the fresh owned child files exist *while the attempt is in
   flight*;
3. send the signal **to the wrapper process** (not the stub);
4. assert the wrapper exits with exactly `129` / `130` / `143` respectively — a
   handler that cleaned up and returned would exit `0` and fail this assertion;
5. assert the runtime root is gone, every fresh owned child file (expected
   artifact and F38 candidates) is gone, no pre-existing file was deleted, both
   the result-file and receipt-inventory locks are released and reacquirable, and
   a sentinel scan over every durable surface finds nothing stranded.

This is the assertion that proves register-**before**-launch is load-bearing:
with post-attempt registration, step 5 would find the child's file stranded.

`run_opencode_worker_file_leak()` drives `worker-file-leak` and asserts the
promoted `worker_file` artifact is verdict-shaped, its recorded hash is the hash
of the **sanitized** bytes, and the sentinel scan is clean — proving the scrub ran
before shape validation and hashing, not after.

`run_opencode_f38_source_leak()` drives `f38-source-leak` and asserts F38 still
promotes, and that the sentinel is absent from **both** the promoted destination
**and** the preserved source sibling, with the recorded F38 provenance hash
matching the sanitized source. It also asserts that a **pre-existing** file at a
candidate path is never deleted by the cleanup owner.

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
  mid-attempt yields exit `129`/`130`/`143` respectively, and leaves no runtime
  root, no fresh owned child file, no held lock, and no stranded unsanitized
  bytes — while never deleting a pre-existing file.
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
