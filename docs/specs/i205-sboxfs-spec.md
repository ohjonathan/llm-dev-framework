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

> **ACTIVE REVISION: rev11.5.1** (supersedes rev11.5, which superseded rev11.4). **rev11.5.1 is a
> precision correction**: it scopes the sanitizer promise to **downstream CONTENT use** (the R4.7
> local-class DECISION is the sole bounded exception), and — critically — it states plainly that
> **R4.8 is NOT wording-only: it REQUIRES Phase-C product implementation**, because the frozen code
> feeds F36 **raw** stdout and must be changed to feed it the **sanitized** snapshot. B.1 **Round 7** was **mechanically valid but
> NON-CERTIFYING** — all three seats landed and `require-complete` exited 0, but the board was **2
> Approve (Gemini, attested GLM) / 1 Request changes (Codex, direct-run)**. **Both Codex findings are
> ACCEPTED as real** and are corrected here: **R4.7** carves the **bounded raw local-class DECISION
> provenance** exception (the persisted failure-class enum's VALUE necessarily derives from the raw
> pre-sanitization decision — only the **closed enum value** may persist, **never a raw byte**), and
> **R4.8** withdraws the false "no F36 product behavior changes" promise (F36 **mechanics** are
> unchanged while consuming the **sanitized** snapshot, but for **root-bearing** captures its
> **observable bytes and hashes INTENTIONALLY change**). **Mechanical completeness is not
> certification.**
>
> **LIFECYCLE STATUS (contract semantics unchanged).** **B.1 Round 8 EXECUTED and was UNANIMOUS —
> 3 Approve / 0 dissent.** **B.1 CERTIFIES, and PHASE C IS OPEN**, authorized to a **FRESH Claude
> implementation-author session**. **No spec requirement changes.** **OVERALL STRICT-P3 AND FINAL
> CERTIFICATION REMAIN PENDING D.2, D.5, the post-board falsification adjudication, and D.6** — B.1
> certifying is **not** the deliverable certifying. The immutable R8 intent's
> `strict_p3_certified: false` is **unchanged**. See
> `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md`.

> **rev11.4 (SUPERSEDED by rev11.5).** B.1 **Round 6** was a **failed / incomplete
> gate**: the Codex peer seat completed with **genuine direct-run evidence** and returned **Request
> changes** on one real contract defect; the Gemini/AGY alignment seat completed a valid static
> review and returned **Approve**; and the **GLM adversarial seat was never dispatched**. **Round 6
> was never a completed three-seat board and never two approvals.** Rev11.4 applies the **single
> narrow correction** the Codex blocker requires — scoping the sanitized-snapshot and hash
> guarantees to **capture-derived** surfaces, and stating that **model-written `worker_file` / F38
> artifact bytes lie outside the capture sanitizer boundary while their exact integrity bindings
> still bind the final ACCEPTED on-disk artifact bytes** (**R4.6**). **ALL EXISTING artifact
> acceptance/rejection gates remain unchanged** — i205 adds **no new** generated-root-specific
> sanitizer or rejection predicate. **F36 is capture-derived and stays INSIDE the sanitizer
> boundary.** *(rev11.4 also claimed "no schema, verifier, F36/F38, route-attestation, or product
> behavior changes" — **that F36 clause was TOO BROAD and is WITHDRAWN by rev11.5 R4.8**: F36's
> mechanics are unchanged, but for **root-bearing** captures its persisted bytes and hashes
> **intentionally differ**.)* Phase C remained **LOCKED**; the gate named at that revision was a
> **full fresh Round 7** of all three seats. **This block is HISTORICAL — see the rev11.5 header
> above for the current contract.**

> **Rev 10 — return to Move-1 scope.** Revisions 3–7 expanded this slice far beyond the
> Phase 0 charter (projections, artifact leases/quarantines/transactions, an R30-B
> discriminator, a linearization refactor). Rev 9 then added an **unauthorized read-only
> OpenCode design** whose premise official OpenCode v1.17.18 source **falsified**: custom
> tool modules execute **before** permission filtering, `debug agent` exposes **no origins**,
> `--pure` does **not** disable tools/MCP/skills/global config, and there is **no built-in
> `list` tool. A read-only guarantee is **not enforceable** with a real `XDG_CONFIG_HOME`.
> **All of that is deleted — not patched.** This spec is bounded by the user's exact Move-1
> scope: the failure class, a wrapper-owned XDG runtime root, sanitization of the generated
> root, and a narrow supervisor that enables identity-checked, fd-rooted, no-follow, best-effort capture/runtime cleanup after `capture-stable`.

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

### R3 — Local precedence, per capture-stable attempt, BEFORE M5

For each attempt, **after `capture-stable`** (R5), in this order:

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
scrub, and they run **before M5** (the 429/capacity retry decision). **This raw inspection is the
SOLE i205-authorized DECISION-PROVENANCE exception to snapshot-only derivation (R4.7): the raw bytes
may be read ONLY long enough to CHOOSE a member of the CLOSED enum, and ONLY that fixed enum value
may persist. NO raw capture byte, generated-root spelling, path, excerpt, diagnostic, or
pre-sanitization hash may persist.** After the class is bound, the one snapshot is **sanitized**, and
**every downstream CONTENT use consumes only the sanitized snapshot**.

**Either local class suppresses wrapper fallback.** Otherwise the existing fallback
behavior is **unchanged** — this slice does not redesign it.

The resulting order is the charter's:
`local-cli-error` → `sandbox-filesystem-denied` → `rate-limit-429` → `auth-401-403` →
`not-found-404` → `server-5xx` → `timeout` → `missing-auth` → `malformed-output`.
The #211 offset-500 behavior is unchanged.

### R4 — Wrapper-owned per-capture XDG runtime root

Created with Python `tempfile.mkdtemp` under a **validated absolute temp parent**, mode `0700`
at creation, identity recorded. It holds **XDG data/state** for the capture.

#### R4.1 Environment (exact statement)

> The only child-environment rebinding is `XDG_DATA_HOME` and `XDG_STATE_HOME`, as chartered.
> The wrapper does not set, clear, or rebind `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`;
> existing argv and configuration-discovery inputs remain unchanged.

**Scope:** the OpenCode `--version` probe and every **existing** primary/fallback model attempt
of that capture. One capture owns one runtime root, reused across its existing bounded attempts,
never shared across captures.

#### R4.2 Capture spool handling — defense in depth, NOT a same-UID boundary

**The child is given no capture pathname.** The supervisor's spool descriptors are **either never
linked, or unlinked before the child is spawned** (`st_nlink == 0` at spawn time) — the spec does
**not** assert that a pathname always first existed. They are **mode `0600`**, carry **`FD_CLOEXEC`**,
and are **non-inheritable** (`os.get_inheritable(fd) is False`). **No spool descriptor is inherited.** Among capture-storage descriptors, only the **stdout/stderr pipe write ends** are passed; **existing stdin handling remains unchanged**. **No spool
pathname enters argv or the environment.**

**Spool descriptors are closed promptly after their final processing read.** This is hygiene; it is
**not** claimed to defeat `ptrace` or a **prior hostile duplicate** already obtained.

**This removes ordinary pathname-based reopen and accidental descriptor inheritance. It is defense
in depth, NOT a same-UID security boundary.**

**Overclaim withdrawn.** An earlier revision asserted the capture was "inaccessible to the child"
and that an escaped same-UID descendant "cannot reopen or modify the capture after EOF". That is
**false and is withdrawn**: immediate unlinking is **not a portable same-UID isolation
mechanism**. On hosts that permit cross-process descriptor discovery or duplication — on Linux,
subject to ptrace/LSM policy, via mechanisms such as `/proc/<pid>/fd`, `pidfd_getfd`, or `ptrace` — a
**hostile same-UID escaped descendant may still reach an open spool descriptor**. No portable
in-scope mechanism can make a categorical same-UID isolation claim, and this slice adds **no**
cgroups, `prctl`/ptrace policy, process-tree enumeration, privilege separation, sandboxing, or
platform-specific containment.

**Explicit residual risks, outside Move-1:** cross-process-FD access, and hostile same-UID
tampering with supervisor memory or process state. **`capture-stable` does not attest spool
integrity against them.**

**No gating on `/proc` denial.** The wrapper does **not** condition behavior on whether a host
restricts `/proc/<pid>/fd`. An **optional** Linux probe **may report** host policy for diagnostics;
**either outcome is portable and acceptable**, and neither changes the contract.

**What still holds (unchanged and valid):**

- an **escaped descendant retaining a capture pipe prevents EOF**, so `capture-stable` is **not
  reached** and the wrapper **fails closed**;
- a **detached descendant that closes the pipes but retains an XDG path** remains an explicit
  residual.

**Post-capture processing.** After `capture-stable`, classification and sanitization operate on
**one wrapper-owned post-capture snapshot**. **Every capture-derived persisted surface — and every
hash, metadata field, and diagnostic derived from those surfaces — derives only from the sanitized
snapshot, and the spool is not reread for persistence** — **with exactly ONE bounded exception: the
R3 local-class DECISION provenance (R4.7).** That exception permits a **decision** to be *made* from
raw bytes; it permits **no raw byte to persist**. This is **ordinary deterministic
processing** for reproducibility — it is **not** described as, and does **not** provide, integrity
against a hostile same-UID actor.

**Scope of that guarantee (rev11.4).** It governs the **enumerated wrapper-owned / capture-derived
surfaces of R4.3**. It does **not** govern **model-written artifact bytes**: the verdict artifact
produced by the external CLI is **outside the capture sanitizer boundary**, exactly as
**`worker_file` / F38** exact-byte semantics have always been preserved (R6, R7). **F36 is
capture-derived — it promotes raw stdout — so F36's input stays INSIDE this boundary.** **All
existing artifact acceptance/rejection gates still apply.** See **R4.6**.

#### R4.3 Sanitizer boundary

Before persistence, every spelling of the generated root — lexical, realpath, JSON-escaped,
`file://`, and finally the bare **sentinel** (the root basename) as a fail-closed backstop — is
replaced with `<redacted:runtime-root>`, longest-first; the wrapper then **asserts the sentinel
is absent** and fails closed if it is not.

The boundary covers **all** of:

- the wrapper-owned stdout/stderr captures;
- the **OpenCode `--version` probe output**;
- the **supervisor diagnostics**;
- raw sidecars and stderr tails;
- result/receipt metadata and wrapper logs;
- **route-attestation evidence — sanitized *before* persistence**.

**Every hash derived from a surface in this boundary is computed over sanitized bytes.** No
**capture-derived** hash is computed over pre-sanitization bytes. **Model-written `worker_file` / F38 artifact bytes are
NOT in this boundary** and are **not** run through the capture-runtime-root sanitizer — their
integrity bindings, and the **unchanged existing acceptance/rejection gates**, are stated in
**R4.6**. **F36 is capture-derived and IS in this boundary** — its precise compatibility bound is
**R4.8** (mechanics unchanged; **root-bearing bytes and hashes intentionally differ**). The **only**
permitted departure from snapshot-only derivation is the **bounded R3 local-class DECISION
provenance** of **R4.7**, which persists **only the closed enum value and no raw byte**.

#### R4.4 Producer / verifier markers (exact statement)

> Producer MUST emit both exact redacted markers on every newly produced OpenCode result and
> appended receipt. Verifier enforces only pair atomicity/exact values when either key is
> present; rows with neither remain historical-compatible because no age discriminator. No
> discriminator added.

`command_env_redacted` carries `XDG_DATA_HOME: "<redacted>"` and
`XDG_STATE_HOME: "<redacted>"`. **No `artifact_source` predicate. No discriminator is invented.**

#### R4.5 Cleanup is BEST-EFFORT, not "safe"

Runtime cleanup is **identity-checked, fd-rooted, no-follow, best-effort** — the word "safe" is
withdrawn. It runs only after `capture-stable` (R5).

**Abort cleanup and leave residue** on: identity or boundary ambiguity, **repopulation**, or a
**non-empty directory** at removal time. No projection, transaction, or rollback subsystem is
added.

#### R4.6 Model-written artifact bytes vs capture-derived surfaces (rev11.4)

Rev11.3 stated the sanitized-snapshot and hash guarantees **absolutely** ("all persisted bytes",
"all hashes"), while the **same** contract preserved **exact-byte** model-written artifact
semantics (**`worker_file`** and **F38** — R6, R7). The frozen implementation copies and hashes the
**exact validated model artifact bytes**, and the final artifact hash, the F38 promoted hash, the
receipt output-artifact hash, and the `live_probe` artifact hash all **bind those final accepted
on-disk model-written bytes**, which the verifier **rehashes**. A generated-runtime-root string can
legally occur inside a model verdict and **change the artifact SHA if sanitized**. **The two
promises could not both be true as written.** This section resolves it, and resolves **only** it.

1. **The sanitized-snapshot guarantee is scoped**, not absolute. It applies to the **enumerated
   wrapper-owned / capture-derived surfaces** of R4.3, and to the **hashes, metadata, and
   diagnostics derived from those surfaces**.
2. **ONLY model-written `worker_file` / F38 artifact bytes are OUTSIDE the capture sanitizer
   boundary.** They are **not run through the capture-runtime-root sanitizer**. (**F36 is
   capture-derived and stays INSIDE** — see item 6.)
3. **Exact artifact integrity bindings bind the FINAL ACCEPTED on-disk artifact bytes**,
   byte-for-byte and unchanged: **`artifact_sha256`**, the **F38 promoted hash**, the **receipt
   output-artifact hash**, and the **`live_probe` artifact hash**. Running the capture sanitizer
   over the artifact would **break** these bindings and the exact-byte promotion R7 preserves;
   therefore it is **not done**.
4. **The serialized result, receipt, and route-attestation documents are themselves sanitized
   surfaces.** A generated root must never appear in **their** own bytes. An artifact **hash** may
   be recorded in them; the artifact's **content** is not inlined into them.
5. **ALL EXISTING artifact acceptance and rejection gates REMAIN UNCHANGED and still apply.** This
   slice **does not disable, weaken, or bypass any of them**. They include, at minimum: **F35 /
   frontmatter-first shape validation**; **schema / shape / family / role** checks; the **existing
   secret scans**; the **F36 and F38 rules**; and the **verifier re-scan of committed artifacts**.
   An F38 candidate still passes every existing gate before promotion.

   **What i205 adds is nothing.** Precisely: **no NEW generated-runtime-root-specific sanitizer and
   no NEW generated-runtime-root-specific rejection predicate is added by this slice.** A
   root-shaped literal is **not, by itself, a new i205 rejection predicate** — but **the existing
   gates may independently reject an artifact for their own reasons**, including a secret scan, and
   **nothing here promises otherwise**.

6. **F36 is CAPTURE-DERIVED, not part of this carve-out.** Frozen F36 promotes **raw stdout**, which
   is a **capture** — so **F36's input stays INSIDE the sanitizer boundary**. The carve-out names
   **only model-written `worker_file` / F38 bytes** and nothing else. **The precise F36 compatibility
   bound is R4.8** — rev11.4's claim of "no F36 product behavior changes" was **too broad and is
   withdrawn**.
7. **This is NOT a broad exception.** **Capture-derived and F36 inputs must still be sanitized
   before downstream CONTENT use — with the SOLE bounded exception of the R4.7 local-class DECISION**
   (which reads raw bytes only to choose a closed-enum member and persists **only** that value).

**No schema, verifier, F38, or route-attestation ALGORITHM redesign, and no unrelated product
behavior change.**

**What is wording-only, and what is NOT.** **R4.6 and R4.7 are wording reconciliations** — the
frozen implementation already behaves that way (it already leaves model-written bytes unsanitized,
already keeps every existing artifact gate, and already makes the local-class decision before the
sanitizer runs).

**R4.8 is NOT wording-only. It REQUIRES Phase-C product implementation:** **F36 must be fed the
sanitized stdout snapshot** (or an equivalent single-snapshot upstream replacement). The frozen
implementation does **not** do this today — it feeds F36 the **raw** stdout. Consequently **F36's
observable bytes and hashes for root-bearing captures INTENTIONALLY CHANGE (R4.8)**, and Phase C
**must build that change**.

#### R4.7 Bounded raw local-class DECISION provenance (rev11.5, finding 1)

**The contradiction.** R2/R3 **require** the two raw local passes to consume **raw** captures and
**bind the local class before sanitization**. R4.2/R4.6 said **every** capture-derived **metadata
field** derives **only** from the sanitized snapshot. But the persisted
**`opencode_dispatch_failure_class`** is capture-derived metadata **whose VALUE necessarily depends
on the pre-sanitization generated-root literal** — it **cannot** be derived only from the sanitized
snapshot. **Both statements could not be true.** This section resolves it, and resolves **only** it.

**The rule, exactly:**

1. **The R3 local-class binding is the SOLE i205-authorized DECISION-PROVENANCE exception** to
   snapshot-only derivation. There is **no other**.
2. **Only after `capture-stable`**, the **two raw local passes** (Bun/SQLite markers, then the
   capture-bound filesystem signature) may inspect the **unsanitized single snapshot** — and **only
   long enough to CHOOSE a member of the CLOSED `opencode_dispatch_failure_class` enum**.
3. **ONLY the fixed enum value may persist.**
4. **This is NOT a third byte-surface carve-out.** **No raw capture byte, no generated-root spelling,
   no path, no excerpt, no diagnostic, and no pre-sanitization hash may persist** — ever, anywhere.
5. **After the local class is bound, the one snapshot is sanitized.** **All generic classification and
   every downstream CONTENT use consume ONLY the sanitized snapshot.**
6. **Serialized result, receipt, and route-attestation documents remain sanitized surfaces.**
7. **Existing raw-local precedence, retry/fallback suppression, and closed-enum behavior are
   unchanged.**

**This is a WORDING RECONCILIATION ONLY.** The frozen product **already** makes the local decision
before the sanitizer runs; **no product behavior changes for this finding.**

#### R4.8 F36 compatibility bound — mechanics unchanged, root-bearing bytes intentionally differ (rev11.5, finding 2)

**The contradiction.** rev11.4 classified **F36 as capture-derived** and required its input to be
**sanitized before downstream use**, while **also** promising **"no F36 product behavior changes"**.
Frozen F36 **hashes stdout**, **writes accepted raw/normalized stdout bytes**, and **hashes the
promoted artifact** — so sanitizing a **root-bearing** stdout capture before F36 **necessarily
changes** the promoted bytes and hashes. **Both could not be true. The "no F36 product behavior
changes" promise is WITHDRAWN.**

**The rule, exactly:**

1. **In Phase C, F36 MUST consume the sanitized post-capture stdout snapshot** (or an equivalent
   single-snapshot upstream replacement).
2. **PRESERVED, unchanged:** F36 **eligibility**, **precedence**, the **F35 shape checks**,
   **fence/preamble normalization**, the **promotion algorithm**, **artifact-source semantics**,
   **schemas**, and **verifier algorithms**.
3. **For ROOT-BEARING captures, the following INTENTIONALLY MAY CHANGE**, because the gates now
   inspect **sanitized** bytes: the persisted **raw-output bytes and hash**, **`raw_transcript_sha256`**,
   the **promoted bytes and hash**, the **final `artifact_sha256`**, the **receipt output hash**, the
   **S6a `live_probe` artifact hash and sidecar hash**, and **possibly the outcomes of otherwise
   unchanged gates**. **This is expected and authorized, not a regression.**
4. **The exact artifact integrity bindings bind the FINAL ACCEPTED SANITIZED F36 artifact bytes.**
5. **Model-written `worker_file` / F38 bytes remain OUTSIDE the capture sanitizer** (R4.6).
6. **No schema, verifier, F38, or route-attestation ALGORITHM redesign, and no unrelated product
   behavior change.**

### R5 — Two precisely defined states (replacing "proven quiescence")

The phrase **"proven quiescence" is withdrawn everywhere**. It over-claimed. Two states are
defined instead, and **neither proves tree-wide descendant termination**.

**`managed-group-drained`** — the **original process group** returns `ESRCH`.

**`capture-stable`** — all four hold:

1. the supervisor's **stdout/stderr pipes have reached EOF**;
2. the **direct child has been reaped**;
3. the **nonce acknowledgement matched**;
4. the **original process group returns `ESRCH`** (i.e. `managed-group-drained`).

**What these do and do not prove.**

- An **escaped descendant retaining a capture pipe prevents EOF**, so `capture-stable` is never
  reached and the wrapper **fails closed**. This is the mechanism that makes the pipe-EOF
  condition load-bearing rather than cosmetic.
- A **detached descendant that closes the capture pipes but retains an XDG path** is an
  **explicit residual risk**, **not a solved condition**. The spec says so plainly.

**Supervisor shape.** Each OpenCode `--version` probe and each existing primary/fallback attempt
is supervised in a **fresh process group / session**. The Bash-visible supervisor is
**backgrounded with an interruptible wait** — a foreground child would make Bash **defer its
traps**. The first catchable `HUP`/`INT`/`TERM` is **latched and forwarded**; the supervisor
sends `TERM`, then a bounded `KILL`, to the **child process group**.

**Artifact / result / receipt transaction semantics are NOT modified**; the existing locks are
untouched.

### R5.1 — Temporal and failure semantics

Interruption claims are bounded **in time**, not asserted absolutely.

- A **caught signal**, or **failure to reach `capture-stable`**, **before the first persistence
  write** ⇒ **no capture-derived persistence**.
- **`SIGKILL` to the wrapper is uncatchable.** If it arrives **after persistence begins**, **no
  rollback is promised** and a **sanitized prefix may remain**.
- A **supervisor-issued `SIGKILL` to the child process group** is a **distinct** event:
  processing **may continue** after `capture-stable`.
- The wrapper-created root **starts at mode `0700`**, but **residue is left as-is** and **may
  subsequently be renamed or chmodded** by an unconstrained same-UID process. The spec says
  **"best-effort residue may remain"** — **never** "private mode-0700 residue preserved".

| Event | Timing | Capture-derived persistence | Runtime root |
|---|---|---|---|
| Caught `HUP`/`INT`/`TERM` | before first persistence write | **none** | best-effort cleanup; residue may remain |
| `capture-stable` not reached (e.g. pipe EOF blocked by an escaped descendant) | any | **none** — fail closed | **no cleanup**; residue may remain |
| `SIGKILL` to the **wrapper** | before persistence begins | none | residue may remain |
| `SIGKILL` to the **wrapper** | after persistence begins | **no rollback promised; a sanitized prefix may remain** | residue may remain |
| Supervisor `SIGKILL` to the **child group** | any | processing **may continue** after `capture-stable` | normal path |
| Cleanup ambiguity / repopulation / non-empty dir | at removal | unaffected | **abort; residue left as-is** |

"Residue may remain" means **best-effort residue**: created `0700`, but its mode and name are
**not guaranteed** afterwards.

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

**Rev11.4 consistency note.** This exclusion is exactly why the R4.2/R4.3 sanitized-snapshot and
hash guarantees are **scoped to capture-derived surfaces** and do **not** reach **model-written
`worker_file` / F38 artifact bytes** (**R4.6**). Reading those guarantees as absolute contradicted
this section and the exact-byte bindings R7 preserves. **F36 remains capture-derived** (it promotes
raw stdout) and its input is **sanitized before downstream use**; **all existing artifact
acceptance/rejection gates remain unchanged**.

### R7 — Preserved, unchanged, and explicitly NOT added

**Preserved unchanged:** the existing OpenCode **argv**, **config discovery**, **prompt**,
and **model fallback**; **`worker_file`** and **F38** promotion semantics, and **F36's promotion
ALGORITHM** (eligibility, precedence, F35 shape checks, fence/preamble normalization,
artifact-source semantics — **but its root-bearing bytes/hashes intentionally differ**, R4.8);
**artifact/result/receipt locks**; **schemas**; **route attestation**; and **verifier
behavior**.

**Exact-byte artifact integrity bindings are preserved (rev11.4).** **`artifact_sha256`**, the
**F38 promoted hash**, the **receipt output-artifact hash**, and the **`live_probe` artifact hash**
continue to bind the **final ACCEPTED on-disk model-written artifact bytes**, and the verifier
continues to **rehash** them. The wrapper does **not run the capture-runtime-root sanitizer over the
artifact** — doing so would change its SHA and break exactly these bindings. **ALL EXISTING artifact
acceptance/rejection gates remain unchanged and still apply** (F35/frontmatter, schema/shape/family/
role, existing secret scans, F36/F38 rules, verifier re-scan); i205 adds **no new**
generated-root-specific sanitizer or rejection predicate, and a root-shaped literal is **not by
itself** a new i205 rejection predicate — though **existing gates may independently reject it**
(**R4.6**).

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

`scripts/_lib/opencode_capture.py` is kept **only** as the narrow process-supervisor helper that
**enables identity-checked, fd-rooted, no-follow, best-effort runtime-root and capture cleanup
after `capture-stable`**. It is **not** a projection,
transaction, result, receipt, lock, or policy coordinator. It joins the Phase C allowlist and
the compile checks (smoke **and** G-test), and is **not implemented now**.

### R9 — Live probe

The live probe accepts the new class and distinguishes it from `local-cli-error`, runs with no
externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME`, and still succeeds with a completed GLM
receipt, no failure class, and a valid S6a sidecar.

## Residuals (explicit)

This is **not an OS sandbox** and makes **no read-only guarantee**. The external CLI retains
whatever filesystem access its own configuration grants it.

Explicit residual risks — **stated, not solved**:

- **A detached descendant that closes the capture pipes but retains an XDG path.** `capture-stable`
  and `managed-group-drained` do **not** prove tree-wide descendant termination. (An escaped
  descendant that *retains a capture pipe* is different: it blocks EOF, so the wrapper fails
  closed.)
- **Cross-process descriptor access.** On hosts permitting cross-process FD discovery or
  duplication (`/proc/<pid>/fd`, `pidfd_getfd`, `ptrace` — subject to host ptrace/LSM policy), a hostile
  same-UID escaped descendant **may still reach an open spool descriptor**. Immediate unlinking is
  **not** a portable same-UID isolation mechanism; the spool measures are **defense in depth, not a
  security boundary**.
- **Hostile same-UID tampering with supervisor memory or process state.** `capture-stable` does
  **not** attest spool integrity against this.
- Hostile **same-UID** processes; direct **runtime compromise**.
- **Best-effort residue may remain** after a wrapper `SIGKILL`, a failure to reach
  `capture-stable`, or an aborted cleanup. The root is created `0700`, but its **mode and name are
  not guaranteed** afterwards — an unconstrained same-UID process may rename or `chmod` it.
- After a wrapper `SIGKILL` **during persistence**, **no rollback is promised** and a **sanitized
  prefix may remain**.

None of these is claimed to be covered.

## Fixture output contract — enumerated; these ARE the manifest counts

Classifier (existing `PASS wrapper …` prefix): **1** observed capture-bound positive, **3**
further positives, **1** `bun:sqlite` collision remaining `local-cli-error`, and **9** near
misses (other file, bare open, adjacent directory name, `.bak`, cross-line, stdout prose,
stderr upstream envelope, plain stderr prose, foreign root).

`PASS xdg-isolation:` — **17**
1. the runtime root is created via `tempfile.mkdtemp` under a validated absolute temp parent, mode
   `0700` at creation, with its identity recorded
2. **the only child-environment rebinding is `XDG_DATA_HOME` and `XDG_STATE_HOME`**; the wrapper
   does not set, clear, or rebind `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`, and existing argv
   and configuration-discovery inputs are unchanged
3. two captures receive distinct roots, and one capture owns one root reused across its `--version`
   probe and every existing primary/fallback attempt
4. **no capture pathname is supplied to the child**, and **no spool pathname appears in argv or the
   environment**
5. spool descriptors are **either never linked or unlinked before child spawn**: the fixture asserts
   **`st_nlink == 0` before spawn**
6. spool fds are **mode `0600`**, carry **`FD_CLOEXEC`**, and are **non-inheritable**
   (`os.get_inheritable(fd) is False`)
7. **no spool descriptor is inherited**; among capture-storage descriptors, only the
   **stdout/stderr pipe write ends** are passed, and **existing stdin handling is unchanged**
8. an **exec'd child scans its descriptors** and **no fd matches the spool** by `(st_dev, st_ino)`
9. **where a creation pathname existed, it is absent before spawn and reopening it fails**; a
   **never-linked spool has no creation pathname**
10. spool fds are **closed promptly after their final processing read** — hygiene only, **not**
    claimed to defeat `ptrace` or a **prior hostile duplicate**
11. the contract **does not claim same-UID FD isolation**; **cross-process-FD access**
    (`/proc/<pid>/fd`, `pidfd_getfd`, `ptrace`, subject to host policy) and **hostile same-UID
    supervisor-memory/process tampering** are recorded as **explicit residuals**, and
    `capture-stable` does **not** attest spool integrity against them
12. behavior is **not gated on `/proc` denial**: an optional Linux probe may report host policy, and
    **either outcome is acceptable**
13. after `capture-stable`, every **capture-derived** persisted surface — and every hash, metadata
    field, and diagnostic derived from it — derives from the **sanitized post-capture snapshot**, and
    **the spool is not reread for persistence** (deterministic reproducibility, **not**
    hostile-same-UID integrity); **ONLY model-written `worker_file`/F38 bytes are outside this
    boundary, while F36 stays inside it and all existing artifact acceptance/rejection gates remain
    unchanged** (R4.6); and the **SOLE bounded exception is the R4.7 local-class DECISION** — the raw
    snapshot may be read **only** to choose a member of the **CLOSED** enum, **only that enum value
    persists**, and the fixture asserts **no raw capture byte, generated-root spelling, path,
    excerpt, diagnostic, or pre-sanitization hash is ever persisted**
14. the sanitizer boundary covers the captures, **the `--version` probe output**, **the supervisor
    diagnostics**, raw sidecars, stderr tails, result/receipt metadata, logs, and
    **route-attestation evidence sanitized before persistence**, with a fail-closed sentinel
    assertion
15. **every hash of a capture-derived surface is computed over sanitized bytes**, and the **exact
    artifact integrity bindings** (`artifact_sha256`, F38 promoted hash, receipt output-artifact
    hash, `live_probe` artifact hash) bind the **FINAL ACCEPTED on-disk bytes** — which are the
    **final model-written `worker_file`/F38 EXACT bytes** (outside the capture sanitizer, R4.6)
    **and, distinctly, the final accepted SANITIZED F36 bytes** (F36 consumes the sanitized snapshot,
    so for a **root-bearing** capture its persisted raw-output bytes/hash, `raw_transcript_sha256`,
    promoted bytes/hash, and the resulting `artifact_sha256` / receipt output hash / S6a
    `live_probe` hashes **INTENTIONALLY DIFFER** from the unsanitized values — **R4.8**, which
    **Phase C must implement**);
    **the producer emits BOTH exact redacted markers on a newly produced result AND on the appended
    receipt** (the fixture generates both and asserts both)
16. the verifier enforces **pair atomicity and exact values when either key is present**
    (partial-marker and wrong-value rows fail), while a **historical row with neither key remains
    compatible** — **no age discriminator exists and none is added**
17. cleanup is identity-checked, fd-rooted, no-follow, and **best-effort**: it aborts and leaves
    residue on ambiguity, **repopulation**, or a **non-empty directory**, and adds no projection,
    transaction, or rollback subsystem

`PASS supervisor:` — **10**
1. each `--version` probe and each existing primary/fallback attempt is supervised in a fresh
   process group/session
2. the Bash-visible supervisor is backgrounded with an interruptible wait (a foreground child
   would defer Bash traps)
3. the first catchable `HUP`/`INT`/`TERM` is latched and forwarded; `TERM`, then a bounded
   `KILL`, is sent to the child process group
4. **`managed-group-drained`** is defined as the original process group returning `ESRCH`
5. **`capture-stable`** requires **all four**: pipe EOF, direct-child reap, matched nonce
   acknowledgement, and `ESRCH` on the original process group
6. **neither state proves tree-wide descendant termination** — the fixture asserts the spec says
   so rather than claiming otherwise
7. **an escaped descendant retaining a capture pipe prevents EOF**, so `capture-stable` is never
   reached and the wrapper **fails closed** (no classification, no sanitization, no persistence,
   no cleanup)
8. **a detached descendant that closes the capture pipes but retains an XDG path is an explicit
   residual risk**, recorded as such and **not** treated as solved
9. temporal semantics hold: a caught signal or a failure to reach `capture-stable` **before the
   first persistence write** ⇒ **no capture-derived persistence**; a wrapper `SIGKILL` **after
   persistence begins** ⇒ **no rollback promised and a sanitized prefix may remain**; a
   supervisor-issued `SIGKILL` to the **child group** is distinct and processing may continue
   after `capture-stable`
10. residue is described as **best-effort residue may remain** — created `0700`, but its mode and
    name are **not guaranteed** afterwards; **no result/artifact transaction semantics change**

`PASS local-class:` — **6**
1. per attempt, **before M5**, the raw Bun/SQLite pass runs first
2. then the raw capture-bound signature matching this capture's exact generated
   `XDG_DATA_HOME/opencode/log/opencode.log` spelling, on stderr
3. the **CLOSED-enum value** is bound — and **ONLY that fixed enum value may persist**: the fixture
   asserts that **no raw capture byte, generated-root spelling, path, excerpt, diagnostic, or
   pre-sanitization hash** reaches any persisted surface (R4.7)
4. the streams are **then sanitized**, before generic classification and before **every downstream
   CONTENT use**
5. the **unchanged** generic classes run only afterwards, only if no local class matched
6. **either local class suppresses wrapper fallback**; otherwise existing fallback behavior is
   **unchanged**

`PASS historical-compat:` — **4**
1. the existing OpenCode argv, config discovery, prompt, and model fallback are unchanged — no
   `--pure`, no `--agent`, no preflights, no permission policy, no
   `OPENCODE_DISABLE_PROJECT_CONFIG`, no tool/MCP/skill checks
2. `worker_file` and F38 promotion semantics are unchanged, and **F36's ALGORITHM** (eligibility,
   precedence, F35 shape checks, fence/preamble normalization, promotion, artifact-source semantics,
   schemas, verifier algorithms) is unchanged **while consuming the sanitized snapshot** — but for
   **root-bearing captures F36's persisted bytes and hashes INTENTIONALLY differ** (R4.8). Only
   model-written `worker_file`/F38 bytes are outside the capture sanitizer boundary (R4.6). There is
   **no `artifact_source` predicate** and **no F38 key rejection**
3. artifact/result/receipt locks, schemas, and route attestation are unchanged, and verifier
   behavior is unchanged for all **unrelated/historical** behavior — the only declared
   additions are the new enum member and the both-or-neither XDG marker validation
4. historical rows with **neither** XDG key are byte-for-byte unchanged in verifier behavior

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly
  17 `PASS xdg-isolation:`, 10 `PASS supervisor:`, 6 `PASS local-class:`, and
  4 `PASS historical-compat:` lines, plus the classifier lines above.
- No affirmative claim of "proven quiescence", "safe cleanup", or "private mode-0700 residue
  preserved" appears in the **active rev11.5.1 contract** (spec, kickoff, manifest);
  `capture-stable` and `managed-group-drained` are the only defined states, and neither is claimed
  to prove tree-wide descendant termination. **Historical snapshots, the verbatim Round-3 B.3
  body, and prior tracker rows intentionally retain those terms as evidence** — they are not
  active claims and are not rewritten.
- The fixture **generates a new result and a new appended receipt** and asserts **both exact
  redacted markers** on each, while retaining partial-marker, wrong-value, and
  historical-neither cases. **No discriminator is added.**
- **(rev11.5.1, R4.7)** No **absolute** snapshot-only claim over persisted **metadata** remains on any
  active surface. The **bounded R3 local-class DECISION provenance** is the **SOLE** authorized
  exception, and the fixture asserts that **only the closed-enum value persists** — **no raw capture
  byte, generated-root spelling, path, excerpt, diagnostic, or pre-sanitization hash** reaches any
  persisted surface.
- **(rev11.5.1, R4.8)** No active surface claims **"no F36 product behavior changes"**, an
  unqualified **"F36 semantics unchanged"**, or an unqualified **"worker_file/F36/F38 unchanged"**.
  **R4.8 REQUIRES Phase-C product implementation** — the frozen code feeds F36 **raw** stdout and
  Phase C **must** feed it the **sanitized** snapshot. F36's **mechanics** are unchanged while it consumes the
  **sanitized** snapshot; for **root-bearing** captures its persisted **bytes and hashes
  INTENTIONALLY differ**, and the fixture asserts that difference rather than byte-equality.
- **No active claim of same-UID FD isolation exists.** The contract asserts only that: no capture
  pathname is supplied and none enters argv or the environment; spool fds are `0600`, carry
  `FD_CLOEXEC`, and are non-inheritable, with `st_nlink == 0` before spawn; **no spool descriptor is
  inherited** — among capture-storage descriptors only the **stdout/stderr pipe write ends** are
  passed, and **existing stdin handling remains unchanged**; and **where a creation pathname existed,
  it is absent before spawn and reopening it fails, while a never-linked spool has no creation
  pathname**. This is **defense in depth, not a boundary**, and the cross-process-FD residual
  (`/proc/<pid>/fd`, `pidfd_getfd`, `ptrace`) is recorded explicitly.
- The verifier accepts `sandbox-filesystem-denied` on failed generic-OpenCode,
  NeuralWatt-GLM, and NeuralWatt-Qwen rows, and still fails closed on an unknown class.
- No read-only, stdout-only, cutover, or F38-rejection behavior exists **in the active
  rev11.5.1 contract**. (The living B.3 and tracker intentionally **retain rejected design history**
  as audit evidence; that history is not active contract.)
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exits 0.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0.
- `python3 -m py_compile scripts/_lib/opencode_capture.py` exits 0 once implemented in Phase C
  (it is **not** implemented in Phase A) — in smoke checks **and** G-test-2.
- `env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  completes with a completed GLM receipt, no failure class, and a valid S6a sidecar.
- `bash scripts/verify-all.sh` exits 0.
