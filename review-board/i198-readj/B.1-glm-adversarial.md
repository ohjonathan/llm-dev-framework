---
id: i198-readj-B.1-glm-adversarial
deliverable_id: i198-readj
phase: B.1
role: adversarial
family: glm
evidence_labels_used:
  - direct-run
status: completed
---

# Adversarial Review — i198 / B.1 / GLM

## Verdict
Approve

## Seat and method

Direct-run attested GLM (`glm-5.2`, OpenCode, NeuralWatt, attested-third-
party) against target `75a37e3f`. Bounded reads only: the new charter
(`readj-charter`), manifest (`readj-manifest`), kickoff, the historical
issue-198 spec, tracker, and D.6, the fourteen governed current blobs,
the PR #200 diff `a2832fb3..ec6674b9`, and the maintenance delta
`ec6674b9..75a37e3f` on those paths only. No review verdicts or claims
packets were read. HEAD and index were not changed; only this file was
written. The full suite was not run; only focused syntax, compile,
fixture, and git-object commands were run.

Short labels (all paths and commits abbreviated): `agy-health.sh`,
`cli-probe.sh`, `dispatch.sh` (the dispatch-family-review script),
`substrate.py` (the v1_10_0 AGY substrate fixture), `google-spec`,
`fallback-spec`, `upgrade-guide`, `readj-manifest`, `readj-charter`,
`hist-manifest` (the issue-198 manifest), `hist-spec`, `hist-tracker`,
`hist-D.6`. Fixture modes are cited by short labels defined inline.

## Deterministic evidence (first-hand)

- `bash -n` on `agy-health.sh`, `cli-probe.sh`, `dispatch.sh`: exit 0.
- `py_compile` on all six governed fixtures: exit 0.
- `substrate.py`: exit 0, 35 PASS cases.
- The five compatibility fixtures (`f36.py`, `gem-maint.py`,
  `post-cutoff.py`, `redispatch.py`, `v1_7_1.py`): all exit 0.
- Product freeze `git diff --quiet 3868777b -- <14 paths>`: exit 0.
- History gate `git diff --quiet 3868777b -- <hist paths>`: exit 0.
- Changed-path scope `ac07e5d2..75a37e3f`: only the four new lifecycle
  files, 1114 insertions, zero deletions, no governed path touched.
- All fourteen current blob IDs at `75a37e3f` equal the charter table;
  the route-to-B.1 diff on the fourteen paths is empty.

No attack below reproduced a product or charter blocker.

## Invariant attacks

### 1. Exact long flags; `--print-timeout` cannot satisfy `--print`

Location: `agy-health.sh` flag helper; callers in `cli-probe.sh` and
`dispatch.sh` preflight.

Attack input: help advertising `--print-timeout` but not `--print`
(fixture mode `partial_drift`).

Bounded command/result: `substrate.py` case `partial-drift` PASS; the
wrapper stderr carries `does not advertise --print`.

Analysis: the boundary regex treats hyphen as a word char, so
`--print-timeout` cannot terminate a `--print` match. The `flag_drift`
mode (both absent) and the separate `--print-timeout` probe confirm both
flags are checked independently. No bypass found.

Action: none.

### 2. Advertised auth-status only; absent is unobservable, not broken

Location: `agy-health.sh` advertise check; `cli-probe.sh` and
`dispatch.sh` default the state to the no-status unobservable value.

Attack input: help that omits a stable `auth status` command (fixture
mode `no_auth_status_command`).

Bounded command/result: case `cli-probe no-auth-status` PASS; the
auth-status marker file is never created (probe did not call
`agy auth status`); output contains the unobservable state and no
 AUTH_UNAVAILABLE or "auth broken" text.

Attack input B: advertised status that errors with no classifiable shape
(the error-without-class path).

Analysis: the state defaults to unobservable-no-status and an
`agy auth status` call runs only when advertised; a non-classifiable
error halts fail-closed but emits no auth remediation and no fabricated
auth failure. No false broken-auth found.

Action: none.

### 3. Wrapper-owned `--log-file` when advertised

Location: `dispatch.sh` preflight and dispatch argv; `cli-probe.sh`
auth-status probe.

Attack input: advertised `--log-file` (mode `@file-required`) vs not
advertised (mode `no_log_file`).

Bounded command/result: case `prompt-file-reference` PASS asserts the
argv shape `agy --log-file <log> --sandbox --print-timeout 10m --print
@<prompt>` with log support true, a `sha256:` log hash, and the log
mitigation flag; case `prompt-file-no-log` PASS asserts support false
and no log path when unadvertised.

Analysis: `--log-file` is injected iff the advertise check passes, for
both the auth-status probe and the dispatch; the no-log branch omits it.
No conditional leak found.

Action: none.

### 4. Precedence: listener > sandbox > auth; unmatched yields no remediation

Location: `agy-health.sh` stream classifier (combined-text scan), the
log classifier, and `dispatch.sh` post-dispatch fatal class.

Attack inputs (all in `substrate.py`): auth on stdout and listener on
stderr; sandbox on stdout and listener on stderr; a recovered log with a
late failure.

Bounded command/result: `auth-vs-listener` PASS to `local-listener-
blocked`; `sandbox-vs-listener` PASS to the listener class; listener and
sandbox fatal cases assert no `agy auth login` in stderr.

Analysis: precedence is global (combined stdout, stderr, log), not
stream-ordered; listener and sandbox win over a concurrent auth line
regardless of source. Unmatched output returns no class (the empty branch
in the preflight case halts only on a non-classifiable error and
explicitly emits no auth-login guidance). The post-dispatch broad fatal
class is recorded as a non-auth class, never `auth-unavailable`. No
masking or false remediation found.

Action: none.

### 5. `agy auth login` only for auth-shaped output

Location: `dispatch.sh` preflight case statement; the `agy-health.sh`
helper returns true only for `auth-unavailable`.

Bounded command/result: `grep -n "agy auth login" dispatch.sh` returns
exactly one site (the `auth-unavailable` preflight branch). The listener
and sandbox cases assert `"agy auth login" not in stderr`.

Analysis: the login remediation string exists only in the auth-shaped
branch; the broad post-dispatch fatal class never reaches it; the helper
gates on `auth-unavailable` only. No mis-scoped remediation found.

Action: none.

### 6. Ordered log-only recovery; stream auth stays fatal

Location: `agy-health.sh` log-recovery awk; the stream classifier checks
stdout and stderr auth before log classification.

Attack inputs: log-only recovery after failure (mode `auth_noise_recovered`);
recovery markers before the final failure (label `fail-after-success`);
stream auth despite a recovered log (label `stderr-after-recovery`).

Bounded command/result: `auth-noise-recovered` PASS to status completed
and no fatal class; `failure-after-success` PASS to `auth-unavailable`;
`stderr-after-recovery` PASS to `auth-unavailable`.

Analysis: the awk tracks the last failure line and requires a keyring
marker then a silent-auth marker strictly after it; generic success or a
bare token-load line does not recover; a later log failure resets the
ordering. stdout and stderr auth is fatal and is checked before the log
recovery branch, so a recovered log cannot suppress a real stream auth
failure. Both ordered markers and the two-part sequence are required. No
disorder found.

Action: none.

### 7. Canonical `@file` prompt, detached stdin, version gate

Location: `dispatch.sh` dispatch argv and preflight; `agy-health.sh`
version gate with the `1.1.1` floor.

Attack inputs: `@file-required` (shape), `no_log_file`,
`prompt-file-mutates`; version modes `version_incompatible` (1.1.0),
`version_prerelease` (1.1.1-rc.1), plus the extra-component, leading-zero,
and dangling-build modes; the forged @file reference and bad-version
verifier rejections.

Bounded command/result: `prompt-file-reference` PASS asserts the @prompt
argv, null stdin provenance, a hash-bound log, and verifier rejection of
a foreign @file reference; all five bad-version preflight cases PASS (each
halts `version-incompatible`); `prompt-file-mutation` PASS asserts a
mutated prompt fails and withholds a receipt.

Analysis: the version regex refuses prereleases, extra components, leading
zeros, and dangling build metadata; only stable 1.1.1 or higher passes.
stdin is `</dev/null` on the probe, the auth-status probe, and the
dispatch. The prompt body never enters argv (only the @file reference). No
injection or under-gated version found.

Action: none.

### 8. Direct Gemini and AGY-to-Gemini fallback retired

Location: `dispatch.sh` expected-cli and policy checks; `cli-probe.sh`
gemini retired row.

Attack inputs: an `expected_cli=gemini` override; an active
`allowed=true` fallback policy; a scope-creep policy.

Bounded command/result: `gemini-override` PASS to exit 64,
`gemini-cli-retired`; `fallback-policy-retired` PASS to exit 64, the
`allowed=true` retired message; `invalid-policy` PASS to exit 64.

Analysis: direct Gemini is refused at routing; any active fallback policy
is rejected at argument time; the fallback chain is never entered for
AGY-substrate 429. `README.md`, `google-spec`, and `fallback-spec` state
the same retirement. No live fallback path found.

Action: none.

## Charter attacks

### A. Current blob freeze

Attack: recompute all fourteen governed blob IDs at the B.1 target and
diff the route target to the B.1 target.

Bounded command/result: `git rev-parse 75a37e3f:<path>` for all fourteen
paths matches the charter table byte-for-byte; `git diff --quiet
3868777b -- <14 paths>` exit 0.

Conclusion: freeze table is accurate and stable across the route-to-B.1
span. No drift.

### B. History immutability

Attack: diff the historical issue-198 surface from the route target
forward, and from the PR #200 merge forward.

Bounded command/result: `git diff --quiet 3868777b -- <hist paths>` exit
0 (clean since the route target). From the merge, `git diff ec6674b9
3868777b -- hist-manifest` shows exactly one line changed: a cardinality
assertion command string updated in lockstep with the `d7f3dbdc`
print-file refactor (the assertion greps for the new @file behavior
string).

Conclusion: the readj slice did not touch any historical byte; the gate
is correctly scoped to the route target. One non-blocking precision note
below; no blocker.

### C. Delta scoping

Attack: enumerate changed governed paths and the changed-path scope from
the control base.

Bounded command/result: `git diff --stat ac07e5d2 75a37e3f` shows only the
four new lifecycle files; maintenance commits `60551f4b`, `d7f3dbdc`,
`4b9aa421` map to invariants 6 and 7 and transcript adjacency; OpenCode
commits `88426b58`, `71f509d6`, `76a1951a`, `2d7442b5` are collateral
only per the charter.

Conclusion: the delta is correctly bounded; findings are scoped to the
eight invariants or to issue-198 doc and fixture accuracy. No scope
escape.

### D. Provider capability truth

Attack: compare the manifest capability matrix to the charter family
claims.

Bounded command/result: `readj-manifest` declares Gemini with shell
false, git false, test runner false, and the `static-inspection` cap; GLM
shell, git, and test runner true with an opencode execution CLI; Claude
shell, git, and test runner true. This matches the charter static-
inspection cap for Gemini and the attested direct-run seats for Claude
and GLM.

Conclusion: capability truth holds; no over-claim.

### E. Non-vacuity of tests

Attack: confirm the cardinality assertions and fixture cases assert
specific behavior-gated strings and values rather than always-true
predicates.

Bounded command/result: `substrate.py` contains 35 cases asserting exact
argv shapes, exit codes, `sha256:` prefixes, marker-file absence, and
negative rejections (forged @file, bad versions, mutated prompt, forged
snapshot, ambiguous terminals). The regression guards and cardinality
assertions run the fixture (exit 0) which itself only prints a PASS line
after its internal fail guards. `bash -n`, `py_compile`, and the fixture
runs all exit 0.

Conclusion: tests are non-vacuous; a behavioral regression fails the
fixture before any PASS line prints. No vacuous guard found.

## Positive observations

- The eight invariants are each defended by both a precise classifier in
  `agy-health.sh` and an independent test case in `substrate.py`, with
  explicit negative cases (partial drift, ordered recovery, forged @file,
  bad versions, retired fallback).
- Precedence is global across combined streams, which defeats the obvious
  stream-ordering bypass; the recovery rule is deliberately log-scoped
  while stream auth remains fatal, exactly matching invariant 6.
- The maintenance delta correctly refined invariants 6 and 7: the shared
  auth pattern constant, the version gate, the log-recovery awk, and the
  split between stream-fatal and log-only auth were all added in the
  governed commits and are covered by tests.
- The freeze table, immutability gate, scope gate, and capability matrix
  are internally consistent and all pass first-hand.

## Non-blocking observation (not a blocker)

The historical `hist-manifest` was edited once during the maintenance
delta (`d7f3dbdc`) to update a cardinality assertion command string to
the new @file behavior text. The charter "historical record is immutable"
section is therefore truthful from the route target forward (the gate
base), not from the PR #200 merge. The charter does define and
acknowledge the bounded maintenance delta, and the edit is a legitimate
lockstep change that keeps the historical assertion non-vacuous (it
greps for the new behavior string). The readj slice itself touched no
historical byte. This is a framing-clarity nit only; no action required
for B.1, but a future charter could state the immutability base
explicitly as the routed control commit to remove any ambiguity.

## Conclusion

Every attempted attack on the eight issue-198 invariants and on the
charter (blob freeze, history immutability, delta scoping, provider
capability truth, test non-vacuity) was checked first-hand and failed to
reproduce a blocker. No shipped-surface defect, no scope escape, no
immutability violation, and no capability over-claim was found. The
shipped surface re-adjudicated at `75a37e3f` satisfies the eight
issue-198 invariants on its current blobs. No required action; the seat
approves.
