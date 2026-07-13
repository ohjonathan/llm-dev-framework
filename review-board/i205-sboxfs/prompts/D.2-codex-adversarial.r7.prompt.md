You are the Codex adversarial implementation reviewer for `i205-sboxfs`, D.2 Round 7. This is one
counted seat in a fresh strict three-family board. The Claude author is excluded. Rounds 1, 2, 3, 4,
5, and 6 failed and are excluded; do not read, cite, reuse, or infer any of their evidence, artifacts,
captures, prompts, results, receipts, findings, verdicts, adjudications, residue records, or host
records. No prior finding is supplied to you, and none is seeded: derive everything yourself from the
frozen target.

## Frozen target and output

Review target:

```
2d7442b572525dc001542482ef4d0658b5480a2e
```

Control base:

```
02436f567a530bbc0fd4f4b96d416facb7b2ab8a
```

Your entire stdout is the verdict artifact. The first byte must be `-` and the first line exactly
`---`. Emit no preamble, plan, narration, tool chatter, code fence, or trailing commentary. Do not
write the artifact or edit a repository file; the wrapper persists the exact stdout bytes at
`review-board/i205-sboxfs/D.2-codex-adversarial.r7.md`.

Required frontmatter:

---
id: i205-sboxfs-D.2-codex-adversarial-r7
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 7 / codex

Under exact heading `## Verdict`, the first nonblank line must be exactly `Approve`,
`Request changes`, `Reject`, or `Concur`.

## THE EVIDENCE-LABEL RULE — READ THIS BEFORE YOU RUN ANYTHING

Your initial label is `direct-run`. **You keep it only if you actually earn it.**

**You MUST set `evidence_labels_used: []` and return a NON-APPROVING verdict if ANY of the following
is unavailable:**

- **target binding** — any binding command below fails, or cannot be run exactly as specified;
- **any required terminal execution** — in particular, the fixture does not reach a **normal terminal
  exit code** (a job that is **killed, cancelled, signal-terminated, killed by a process-killing
  timeout, or has disappeared** is **terminal failure**, not completion; a job that is merely **pending
  or still running** is **live** and must be **polled**, not abandoned — see the wait semantics below);
- **post-run cleanliness** — the post-fixture read-only hygiene checks cannot be run, or their results
  cannot be honestly reported.

**Self-downgrading is the correct and expected behavior in those cases. There is no fallback, no
retry, and no same-round second attempt.** A downgraded, honest seat is worth more than an approval
you did not earn.

## Operator-owned route precondition (not your task)

This seat runs under a process-local route the **operator** owns and pins. The **pre-wave**
verification is already recorded durably **outside your session**; the **post-wave** verification is
**required**, and **any pin mismatch makes this seat non-countable regardless of what you produce**.

**This is not your task and not evidence you may cite.** Do not inspect, probe, hash, sign-check,
enumerate, relocate, or alter the Codex installation, its host, or its environment. Do not read or
report environment values. **Do not cite, restate, or reason about the route pins.** They are the
operator's alone.

## Input boundary and target binding

This prompt supplies operational pins, governing references, and authorized check entrypoints. It
does not supply a suite outcome, coverage claim, approval, guard discharge, or correctness
conclusion. Re-derive the invariants; no prior finding carries forward.

Before executing checked-out product code, bind the target.

**Each binding command is ONE tool call. NEVER chain them** — no `&&`, no `;`, no compound invocation
joining two of them. Run exactly these five, in this order, one call each:

1. **Target existence** — prove the target commit exists.
2. **Base ancestry** — prove the control base is an ancestor of the target.
3. **Base-to-target name-status** — the name-status diff, restricted to exactly the seven paths below.
4. **Target-to-HEAD equality** — quiet equality over exactly the seven paths below.
5. **Target-to-worktree equality** — quiet equality over exactly the seven paths below.

**NO CONTENT DIFF.** Beyond the name-status listing in step 3, you may not diff file contents at any
point — not against the base, not against HEAD, not against the worktree.

The seven product paths:

- `CHANGELOG.md`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixture.py`
- `scripts/_lib/opencode_capture.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`

## READ SCOPE — FIXED EXPLICIT RANGES ONLY

**Every source read must be target-commit scoped and take exactly this form**, with **one** explicitly
listed range from the table below:

```
git show <target>:<path> | nl -ba | sed -n '<START>,<END>p'
```

**PROHIBITED, without exception:**

- **plain `git show`** with no `nl`/`sed` range pipeline;
- **`wc`**, or any command whose purpose is to size a file or discover its extent;
- **any range you chose yourself** — only the exact ranges listed below are permitted;
- **compound or multi-file reads** — one path, one range, one command;
- **whole-file reads** of any kind;
- **discovery of any kind** — `git ls-tree`, `git grep`, `grep -r`, `rg`, `ag`, `find`, `ls`, `ls -R`,
  any glob or wildcard scan, or any listing, over any directory or repository root.

**The ONLY permitted path/range pairs.** Read a subset if you wish; read nothing outside this table:

| Path | Permitted ranges |
|---|---|
| `CHANGELOG.md` | `1-60` |
| `examples/model-routing-neuralwatt-opencode-live-probe.py` | `1-110`, `260-430` |
| `examples/model-routing-opencode-fixture.py` | `1-100`, `300-420`, `470-720`, `1450-2750`, `3770-3940` |
| `scripts/_lib/opencode_capture.py` | `1-300`, `301-600`, `601-897` |
| `scripts/dispatch-family-review.sh` | `2380-2650`, `2800-2890`, `3290-3610`, `4780-4990`, `5510-5620`, `5820-5913` |
| `scripts/verify-family-dispatch.sh` | `340-450`, `3360-3800`, `4840-5016` |
| `templates/02-phase-dispatch-handoff.md` | `1320-1480` |
| `docs/specs/i205-sboxfs-spec.md` | `1-250`, `251-500`, `501-723` |
| `manifests/i205-sboxfs.yaml` | `1-276` |
| `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md` | `1-300`, `301-600`, `601-900`, `901-1088` |
| `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md` | `1-250`, `251-500`, `501-702` |

**Do not read any D.2 Round-1 through Round-6 artifact, capture, prompt snapshot, result, receipt,
gate adjudication, residue record, host record, or another reviewer's output.**

## READ ATTESTATION — PATH/RANGE PAIRS, NOT FULL COMMANDS

The exact-command rule above is **operational**: it governs **how you must run** each read. Your
**output attestation is different, and is path/range-based.**

**In your artifact, list every path/range pair you actually read**, and state that each one was read
**through the mandated `git show` / `nl -ba` / `sed -n` pipeline, scoped to the short target
`2d7442b5`**.

**Do NOT reproduce the full command, and do NOT write the full target hash.** The short prefix
`2d7442b5` is the only form of the target you may write.

The attestation must be **honest and complete**: a pair you did not read must not be listed, and a pair
you did read must not be omitted.

## Authorized execution boundary

This is a direct repository review, not authorization to design new active experiments.

### Lightweight checks — all of them, in exactly this order, BEFORE the fixture

1. `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh`
2. `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
3. `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
4. `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml`
5. `git diff --check`

### The fixture — EXACTLY ONCE, FOREGROUND, LAST

Then, and only after all five lightweight checks have completed, run:

```
python3 examples/model-routing-opencode-fixture.py
```

**EXACTLY ONCE. In the FOREGROUND. As the FINAL product-active check.**

- **No parallel tool call** alongside it. **No duplicate launch. No second attempt. No backgrounding.
  No later product-active check of any kind.**
- **Allow at least 20 minutes.** It is a long check. Waiting is expected and correct.

**WAIT SEMANTICS — distinguish a LIVE job from a DEAD one. They have opposite correct responses.**

**CASE A — the job is LIVE. KEEP POLLING.** If the call is **pending or running**, or your execution
tool **yields a session, cell, or job identifier while the job is still alive**, then you **MUST poll
THAT SAME identifier** until it reports a **normal terminal exit code**.

- **A yield timeout while the job is still live is NOT a failure — it means KEEP POLLING that same
  identifier.** It is the tool handing control back, not the job ending.
- Do not reason, do not issue any other command, and do not write any part of your verdict while the
  job is still live. **Issuing another tool call instead of polling is a violation.**
- **Never relaunch a live job.** Poll the identifier you already have.

**CASE B — the job is DEAD without a normal terminal exit code. STOP. This is TERMINAL FAILURE.** If
the job was **killed, cancelled, signal-terminated, terminated by a process-killing timeout, or has
disappeared** — and therefore yields **no normal terminal exit code** — then:

- **Do NOT poll it.** It is dead; polling a dead job is a violation.
- **Do NOT retry it. Do NOT relaunch it. Do NOT start a second fixture run.**
- **Self-downgrade immediately**: `evidence_labels_used: []`, a **non-approving verdict**, and an
  honest statement of exactly what happened. **No fallback. No same-round second attempt.**

**Your artifact must state the fixture's terminal exit code**, or — if none was obtained — state
exactly which of the two cases above occurred and that the seat was self-downgraded.

### After the fixture's terminal exit — read-only hygiene ONLY

Once, and only once, the fixture has reached a terminal exit, you may run **only** these read-only
checks:

- the exact seven-path target-to-HEAD and target-to-worktree equality checks (as in binding);
- `git diff --check`;
- `git status --short --untracked-files=normal`.

**No cleanup of any kind.** Do not delete, move, or modify anything.

**Distinguish reviewer-created residue from product defects.** Any unfinished state your own review
created is **operational**, about your session — it is **NOT a product finding** and must not be
reported as one.

### Standing prohibitions

Do not run `verify-all`, Python compilation, a live probe, provider, nested dispatch, network call,
or any other check. Do not use a heredoc or inline program; import/monkeypatch product modules; alter
fixture constants or stubs; create executables; launch bespoke children, process groups, or
background jobs; send/catch signals; change permissions/ownership; inspect other processes or file
descriptors; create custom temporary state; sleep; build race/timeout harnesses; or run cleanup. Do
not inspect or alter the Codex installation. The checked-in fixture is the only authorized active
coverage and must be run, if used, only as its unchanged entrypoint.

A blocker needs an observed failure from an authorized checked-in check or commit-scoped proof of an
unconditional reachable defect. If proving a concern would require a bespoke active reproduction,
report it as should-fix/minor with precise proof context; **do not build the reproducer.**

## Fresh attack surface

First independently derive attack surfaces from the spec, diff, touched paths, and trust boundaries;
do not treat the following contract domains as an orchestrator-supplied risk ranking. Explicitly hunt
the four generic classes before applying the deliverable-specific domains: empty/null/falsy
fail-closed guards; vacuous negative controls; boundary inputs; and ordering/normalization defects.

Then derive and test, without assuming correct:

1. Classifier grammar: exact case-sensitive lexical/resolved capture log literal; valid bare
   `FileSystem.open(path)` form; optional recognized label (unknown/error/fatal/POSIX errno) that is
   colon-delimited when present; optional trailer requiring whitespace-or-colon plus exactly one of
   five phrases; limited normalization; foreign/suffixed/enveloped/prose/cross-line rejection; and
   Bun/SQLite precedence.
2. Per-attempt order: stability, raw strong/local selection, closed-enum bind, single sanitation,
   generic classification only without a local class, and suppression of fallback acceptance/later
   attempts while reason/count consistency remains closed.
3. One root per capture, version-probe/attempt reuse only within it, bounded data/state rebinding,
   process-group-only supervision, spool/EOF/reap/nonce/drain states, signals/timeouts, same-user and
   detached-descendant residuals, identity-checked best-effort cleanup, and honest residue claims.
4. Raw influence stops at the fixed enum. Persisted capture-derived content, diagnostics, hashes,
   route evidence, and F36 use sanitized bytes; worker-file/F38 exact-byte behavior and existing
   artifact gates stay bounded.
5. Paired result/receipt markers, exact-value parity, fail-closed declared inventory resolution,
   current-bundle scoping, historical neither-marker compatibility, and no invented discriminator.
6. Fixture production reachability and pinned 17 isolation, 10 supervisor, 6 local-class, and
   4 historical-compat groups plus grammar, inventory, fallback sentinel, sanitizer, and cleanup
   cases. Search for tests that merely bless a spec/code mismatch.
7. Exact seven-path scope and additive compatibility: no schema, route-attestation, strict-P3 core,
   global verifier, fallback-reason, argv/config, lock, or historical-evidence drift.

## Evidence honesty and route safety

Do not emit credentials, environment values, URLs, absolute paths, generated root/log spellings, full
hashes, or long capture IDs. Use relative citations and short commit prefixes. If binding or
repository execution fails, set frontmatter `evidence_labels_used: []` and return a non-approving
verdict. After frontmatter, do not spell the strongest label as a bare body token when downgrading;
call it repository-execution evidence or place the literal only inside inline code.

## Required Template 05 sections

## 1. Input boundary attestation
List every **path/range pair** you actually read, and state that each was read through the mandated
`git show` / `nl -ba` / `sed -n` pipeline scoped to the short target `2d7442b5`. **Do not reproduce
full commands and do not write the full target hash.** State the fixture's terminal exit code — or, if
none was obtained, state exactly what happened and that the seat was self-downgraded.
## 2. Invariant re-derivation
Include a fresh attack-surface table.
## 3. Assumption attack
## 4. Failure mode analysis
## 5. Diagram completeness attack
## 6. Edge case inventory
## 7. Security surface
## 8. Issues found
Use Blocking, Should-fix, and Minor subsections. Every finding at every severity must include either
an authorized checked-in reproduction command, commit-scoped proof, or an explicit statement that no
authorized runnable reproduction exists and why. Only an observed authorized-check failure or
commit-scoped proof of an unconditional reachable defect may be Blocking. Reviewer-created operational
residue is not a product finding.
## Verdict
## Notes
