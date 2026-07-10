---
deliverable_id: issue-198-agy-health-classification
phase: D.5
role: verifier
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.5 GLM Verifier

## Checks Run

- Branch line matches the manifest branch gate under a direct run. Working-tree edits exist but every changed path is in scope (scope verifier reported 118 paths within scope, exit 0).
- Syntax `bash -n` on the probe, the dispatch wrapper, and the shared health helper: clean.
- AGY substrate fixture via direct run: 17/17 cases pass. Covers absent auth-status command as unobservable, listener bind denial, sandbox filesystem denial, auth-shaped output, flag drift, partial drift, help-broken, no-env-bypass, stdin delivery with log-file, 429-no-fallback, forged snapshot rejected, literal-model refused, direct Gemini override retired, and active fallback policy retired.
- Schema verifier on the v2.1.0 manifest: exit 0.
- Changed-path scope verifier against base: exit 0, no escape.
- Post-board falsification loop verifier (stage post-board): exit 0.

## Blocker Closure

- D.3 preserved no blockers. D.4 completed docs/spec cleanup, separating preflight flag drift from AGY startup fatal classes and recording classifier precedence as listener bind before sandbox filesystem before auth unavailable. That precedence is implemented in order in the shared helper.
- The shared helper centralizes exact flag detection (print, print-timeout, log-file), advertised-auth-status detection, and stream classifiers. Both the probe and the dispatch source it and call the same classifier, so classification behavior cannot drift apart.
- AGY dispatch passes a wrapper-owned log-file path only when help advertises log-file support; support, path, and mitigation fields are recorded in result entries. Fixture argv shape confirms the log flag is wrapper-owned and prompt rides stdin.
- Direct Gemini CLI override is refused before dispatch with a gemini-cli-retired diagnostic and no result appended. Active fallback policy is refused at arg-time before any dispatch. Retired paths stay closed.
- Auth remediation text recommends login only for the auth-shape class; the listener and sandbox classes and unclassified startup output emit no login guidance. Fixtures confirm each.

## Regression Risk

- Low. The shared classifier is the single source for both probe and dispatch, and fixtures pin the precedence and the auth-only remediation invariant. Forged-snapshot rejection of a denied-models mismatch survives.
- Out of scope, one line: a separate model binary liveness probe still cites a legacy gemini print invocation. It is unchanged by PR head 6e97f56, not a dispatch fallback, and outside this issue scope; flagging only for maintainer awareness.
- Post-board advisory falsification remains mandatory before D.6. This verdict covers D.5 only and does not approve or update D.6.

## Verdict

Approve

PR head 6e97f56: all required runs and gates green, helper shares classification between probe and dispatch, wrapper-owned log-file used when supported, and retired Gemini fallback paths remain closed.
