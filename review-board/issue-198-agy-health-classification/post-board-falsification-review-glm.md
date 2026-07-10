---
artifact_kind: post-board-falsification-review
stage: post_board
manifest_path: manifests/issue-198-agy-health-classification.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
family: glm
route: neuralwatt-opencode
status: completed
---
# Post Board Advisory Falsification Review

## Attack

Re-derived the core invariant for PR #200 issue #198: precise AGY startup
classification with precedence listener before sandbox before auth; `agy auth
login` guidance only for auth-unavailable; wrapper-owned `--log-file` when AGY
advertises it; and retired Gemini CLI/fallback paths remaining closed.

The review ran syntax checks, manifest schema validation, the AGY substrate
fixture, all six manifest cardinality assertions, the post-board falsification
loop verifier, and the changed-path scope gate. The review also sourced the
shared health helper and attacked pure and mixed listener/auth, sandbox/auth,
and listener/sandbox inputs; unmatched startup output; `--print` boundary
matching against timeout/printf lookalikes; and auth-status help false positives
such as oauth/authority wording.

## Verdict

No reproduced blocker. The classifier, auth-login guidance gate, log-file
wiring, and retired Gemini fallback closure held under the attempted attacks.

## Observation

A single fixture run left a temporary `.agy-substrate-fixture-*` directory while
the scope gate was run, causing a transient changed-path scope failure. Three
clean reruns removed the temporary directory every time, and the fixture
root-temp behavior pre-existed on `main`, so this did not meet the reproducible
blocker bar for PR #200. A future `.gitignore` hardening entry for the fixture
temp prefix would make that transient harmless, but it is not an issue #198
blocker.
