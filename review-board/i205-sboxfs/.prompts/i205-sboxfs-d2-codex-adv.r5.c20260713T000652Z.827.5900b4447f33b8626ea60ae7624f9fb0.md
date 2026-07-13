You are the Codex adversarial implementation reviewer for `i205-sboxfs`, D.2 Round 5. This is one
counted seat in a fresh strict three-family board. The Claude author is excluded. Rounds 1, 2, 3, and
4 failed and are excluded; do not read, cite, reuse, or infer any of their evidence, artifacts,
captures, results, receipts, findings, verdicts, adjudications, or host records. No prior finding is
supplied to you, and none is seeded: derive everything yourself from the frozen target.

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
`review-board/i205-sboxfs/D.2-codex-adversarial.r5.md`.

Required frontmatter:

---
id: i205-sboxfs-D.2-codex-adversarial-r5
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 5 / codex

Under exact heading `## Verdict`, the first nonblank line must be exactly `Approve`,
`Request changes`, `Reject`, or `Concur`.

## Operator-owned route precondition (not your task)

This seat runs under a process-local route the **operator** owns and pins. The route requirement is:
the signed ChatGPT.app Codex CLI with its **adjacent** code-mode host, `CODEX_CODE_MODE_HOST_PATH`
**unset**, and the CLI and host content hashes, strict code signatures, and same signing-team
identity **independently verified as unchanged both before and after this dispatch**.

That verification is the operator's, performed outside your session and recorded outside your
artifact. **It is stated here only so you know the seat's provenance conditions — it is not a task,
not evidence you may cite, and not something you may check.** Do not inspect, probe, hash, sign-check,
enumerate, relocate, or alter the Codex installation, its host, or its environment, and do not report
on them.

**If the operator's pre/post pins do not match, this seat is non-countable regardless of what you
produce.** Your obligation is only to review the frozen repository target within the boundaries below.

## Input boundary and target binding

This prompt supplies operational pins, governing references, and authorized check entrypoints. It
does not supply a suite outcome, coverage claim, approval, guard discharge, or correctness
conclusion. Re-derive the invariants; no prior finding carries forward.

Before executing checked-out product code, prove target existence/base ancestry, inspect the
base-to-target name-status diff, and prove both target-to-HEAD and target-to-working-tree quiet
equality over exactly these seven paths:

- `CHANGELOG.md`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixture.py`
- `scripts/_lib/opencode_capture.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`

Use commit-scoped `git show`/`git grep` to inspect the target's i205 spec, manifest, kickoff, B.3
canonical contract verdict, seven product paths, and only bounded F36/F38 promotion/hashing code.
State commands actually run and files actually read. Do not read any D.2 Round-1, Round-2, Round-3,
or Round-4 artifact, capture, prompt snapshot, result, receipt, gate adjudication, host-pin record, or
another reviewer's output, in `review-board/` or `docs/reviews/`.

## Authorized execution boundary

This is a direct repository review, not authorization to design new active experiments.

After target binding, you may use read-only Git/text commands and these exact checked-in checks,
unchanged:

- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
- the frozen B.1 R8 `verify-family-dispatch.sh --require-complete` command
- `git diff --check`

Do not run `verify-all`, Python compilation, a live probe, provider, nested dispatch, network call,
or any other check. Do not use a heredoc or inline program; import/monkeypatch product modules;
alter fixture constants or stubs; create executables; launch bespoke children, process groups, or
background jobs; send/catch signals; change permissions/ownership; inspect other processes or file
descriptors; create custom temporary state; sleep; build race/timeout harnesses; or run cleanup.
Do not inspect or alter the Codex installation. The checked-in fixture is the only authorized active
coverage and must be run, if used, only as its unchanged entrypoint.

A blocker needs an observed failure from an authorized checked-in check or commit-scoped proof of an
unconditional reachable defect. If proving a concern would require a bespoke active reproduction,
report it as should-fix/minor with precise proof context; do not build the reproducer.

## Fresh attack surface

First independently derive attack surfaces from the spec, diff, touched paths, and trust boundaries;
do not treat the following contract domains as an orchestrator-supplied risk ranking. Explicitly
hunt the four generic classes before applying the deliverable-specific domains: empty/null/falsy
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

Do not emit credentials, environment values, URLs, absolute paths, generated root/log spellings,
full hashes, or long capture IDs. Use relative citations and short commit prefixes. If binding or
repository execution fails, set frontmatter `evidence_labels_used: []` and return a non-approving
verdict. After frontmatter, do not spell the strongest label as a bare body token when downgrading;
call it repository-execution evidence or place the literal only inside inline code.

## Required Template 05 sections

## 1. Input boundary attestation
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
commit-scoped proof of an unconditional reachable defect may be Blocking.
## Verdict
## Notes
