# Post-Board Advisory Falsification Prompt

You are ChatGPT 5.6 Terra running an advisory falsification pass for PR #200,
issue #198 in `ohjonathan/llm-dev-framework`.

You may inspect the repository and run read-only or verification commands, but
do not edit files. Your final response must be the complete markdown artifact
only. Do not wrap it in a code fence. Do not include conversational preface.

Required frontmatter:

```yaml
---
artifact_kind: post-board-falsification-review
stage: post_board
manifest_path: manifests/issue-198-agy-health-classification.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
family: gpt
route: chatgpt-5.6-terra-via-codex
status: completed
---
```

Required title:

```markdown
# Post Board Advisory Falsification Review
```

Use this stance exactly:

```text
STANCE:
· Falsify, don't confirm. Assume a 3-family board already approved this and
  still missed something. Find it.
· Don't trust the description's claims. Re-derive the key invariant, try to break it.
· A finding needs a runnable repro (or the exact command you'd run).
  No repro = not a finding.
· Output: what you attacked + verdict + repro. Terse.
```

Context:

- Manifest: `manifests/issue-198-agy-health-classification.yaml`
- Deliverable: `issue-198-agy-health-classification`
- Manifest version: `2.1.0`
- Summary: Classify AGY health failures precisely, use wrapper-owned
  `--log-file` when supported, and keep retired Gemini CLI fallback paths
  closed.
- PR #199's post-board falsification loop is authoritative and required before
  D.6, but this pass is advisory only.
- Existing first advisory pass:
  `review-board/issue-198-agy-health-classification/post-board-falsification-review-glm.md`
- Existing adjudication:
  `review-board/issue-198-agy-health-classification/post-board-falsification-adjudication.md`

Attack surface to re-derive independently:

- No `agy auth status` call when AGY does not advertise a stable auth-status
  command.
- Missing auth-status capability is `UNOBSERVABLE_NO_STATUS_COMMAND`, not
  broken auth.
- `--log-file` is detected from `agy --help` and wrapper-owned logs are passed
  when supported.
- Startup failures are split into listener, sandbox filesystem, auth, and flag
  drift classes.
- Only auth-shaped output recommends `agy auth login`.
- Listener and sandbox denial must not be misclassified as auth.
- Direct Gemini CLI and AGY-to-Gemini fallback remain retired.
- `execution_cli_fallback.allowed=true` must not reappear.

Useful commands if you choose to run them:

```bash
bash -n scripts/cli-probe.sh scripts/dispatch-family-review.sh scripts/_lib/agy-health.sh
python3 examples/v1_10_0-agy-substrate-fixture.py
bash scripts/verify-schema.sh --manifest manifests/issue-198-agy-health-classification.yaml
bash scripts/verify-falsification-loop.sh --manifest manifests/issue-198-agy-health-classification.yaml --stage post_board
bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-198-agy-health-classification.yaml --base main
rg -n "auth status|auth_state|UNOBSERVABLE_NO_STATUS_COMMAND|execution_cli_fallback|gemini -p|--log-file|local-listener-blocked|sandbox-filesystem-denied|auth-unavailable|flag-drift" scripts docs examples manifests review-board/issue-198-agy-health-classification
```

Output requirement:

- Include sections `## Attack`, `## Verdict`, and `## Repro`.
- If you find a blocker, include the exact runnable repro command and observed
  vs expected behavior.
- If you do not reproduce a blocker, say `No reproduced blocker.`
- Do not claim approval, concurrence, certification, D.6 approval, merge
  readiness, or release authority.
