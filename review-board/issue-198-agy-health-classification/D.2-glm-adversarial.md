---
deliverable_id: issue-198-agy-health-classification
phase: D.2
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.2 GLM Adversarial Review

Falsify PR #200 (commit 6e97f56f) for issue #198. Invariants re-derived
from the issue classification spec, the AGY google-dispatch spec, the
fallback contract spec, the deliverable manifest, and the diff. Author
success claims were not relied upon; every load-bearing claim was
re-run directly.

## Attack Surface

Surfaces derived from the spec requirements and exercised directly,
not from the fixture pass alone:

1. Help parsing must distinguish the bare print flag from its timeout
   sibling. The shared health helper uses a standalone-boundary regex,
   not a substring grep. Verified directly: a help output advertising
   only the timeout sibling is rejected for the print flag; help
   output advertising both flags matches the print flag; and adjacent
   flag tokens such as a printer-mode variant are correctly rejected.
   The partial-drift preflight case breaks if this boundary regresses.

2. Auth status invocation must be gated on help advertising the stable
   command. Both the probe and the dispatch wrapper call the auth
   status subcommand only after the advertised-status helper returns.
   When help omits it, the probe records the unobservable-no-status-
   command state and does NOT call auth; the dispatch wrapper skips
   the auth preflight entirely. A marker-style stub confirmed no auth
   call when the command is unadvertised.

3. Log-file support varies. The helper detects the log-file flag via
   the same boundary regex. When advertised, dispatch threads a
   wrapper-owned log path through the auth preflight and the dispatch
   argv, and records log path, hash, and support metadata. When
   unsupported the log path stays empty and the log-file argument is
   omitted. The sandbox-filesystem classifier still matches when the
   wrapper log path fails to mitigate, because it also keys on
   failed-redirect and crash-reporter initialization text.

4. Listener bind denial and filesystem denial must never recommend
   auth login. The preflight case statement emits auth-login guidance
   only for the auth-unavailable class; the listener and sandbox
   branches print non-auth diagnostics. Auth-login guidance is
   structurally absent from the post-dispatch fatal-class path
   entirely. Verified the fixture asserts no auth-login text appears
   for the listener and sandbox fatal classes.

5. True auth-shaped output must recommend login. Both the exit-nonzero
   and exit-zero-with-auth-text stubs produce the auth-unavailable
   class and emit the auth-login retry guidance. Verified by the
   auth-broken and auth-stdout-unauth preflight cases.

6. Legacy Gemini direct and fallback paths must stay closed. Direct
   override and a declared-cli-equal-to-gemini intent are refused
   before any dispatch or result write. An active fallback policy set
   to true is refused at argument-validation time. A v1.10.1+ manifest
   for the gemini family must declare the agy expected cli. The probe
   emits a retired row for the gemini family and no fallback machinery
   is wired.

7. Fixtures must break when the shared health helper drifts. The
   wrapper sources the shared helper and the substrate fixture stubs
   it behind the same boundary logic, so a boundary regression trips
   the partial-drift preflight case and the listener-sandbox fatal
   cases.

Classifier precedence re-derived and verified end to end: listener
bind denial takes priority over sandbox filesystem denial, which takes
priority over auth unavailable. Unmatched startup output returns no
class and no remediation text, confirmed by direct call.

## Issues Found

No reproduced blocker. All required runtime checks passed on direct
run: shell syntax clean for the three changed scripts; the AGY
substrate fixture passed all seventeen cases; the deliverable manifest
schema validated; the changed path scope gate stayed clean across the
touched files; the manifest's forbidden symbol was not introduced by
this diff (pre-existing prose mentions remain outside the changed
scope).

Minor non-blocking observations, neither altering behavior:

- The fallback-policy validator contains unreachable code after the
  retire-with-exit guard. The active policy is refused before the dead
  branch, so the behavior is correct; the dead lines are a cleanup nit
  only.

- The post-dispatch lenient fatal classifier is not directly
  fixture-tested for absence of auth-login guidance. It is structurally
  safe because auth-login guidance is emitted only on the preflight
  auth-status path, but a regression test pinning the no-guidance
  invariant on the post-dispatch path would harden the contract.

No surface-level or behavioral invariant from the spec was falsified.
The flag boundary regex, classifier precedence, auth-call gating,
login-guidance scoping, and retired-Gemini closure all held under
direct reproduction.

## Verdict

Approve
