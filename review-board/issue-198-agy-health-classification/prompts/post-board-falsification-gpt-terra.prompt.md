# Post-Board Advisory Falsification Prompt

You are ChatGPT 5.6 Terra running an advisory falsification pass for PR #200,
issue #198 in `ohjonathan/llm-dev-framework`.

Do not run shell/tool commands in this nested session. The first Terra attempt
proved command execution is unavailable here because the local Codex install is
missing `codex-code-mode-host`; use only the static evidence packet below.
Your final response must be the complete markdown artifact only. Do not wrap it
in a code fence. Do not include conversational preface.

Expected artifact path:
`review-board/issue-198-agy-health-classification/post-board-falsification-review-gpt-terra.md`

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
phase: post_board
role: adversarial
deliverable_id: issue-198-agy-health-classification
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

Attack surface to re-derive independently from the packet:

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

Fresh local command output from the outer orchestrator:

```text
$ bash -n scripts/cli-probe.sh scripts/dispatch-family-review.sh scripts/_lib/agy-health.sh
exit 0

$ python3 examples/v1_10_0-agy-substrate-fixture.py
::: v1.10.0 AGY substrate behavior fixture :::
  PASS cli-probe: absent auth status command is unobservable, not broken
  PASS stdout-429: refuses M5 fallback + records 429 evidence from stdout
  PASS stdin-prompt: AGY prompt is delivered through stdin and log-file is recorded
  PASS round2 prompt preflight: stale artifact paths fail before dispatch
  PASS auth-broken preflight: preflight halts before AGY invocation
  PASS auth-stdout-unauth preflight: preflight halts before AGY invocation
  PASS flag-drift preflight: preflight halts before AGY invocation
  PASS partial-drift preflight: preflight halts before AGY invocation
  PASS help-broken preflight: preflight halts before AGY invocation
  PASS no-env-bypass: LLM_DEV_AGY_SKIP_PREFLIGHT ignored: preflight halts before AGY invocation
  PASS listener-bind-denial: dispatch records local-listener-blocked
  PASS sandbox-filesystem-denial: dispatch records sandbox-filesystem-denied
  PASS literal-model: refuses non-auto --model before AGY interaction
  PASS forged-snapshot: verifier rejects denied_models mismatch
::: Issue #198 retired Gemini fallback cases :::
  PASS expected-cli-gemini-override: direct Gemini override is retired
  PASS fallback-policy-retired: active AGY fallback policy is rejected
  PASS invalid-policy: active fallback policy rejected at arg-time
exit 0

$ bash scripts/verify-schema.sh --manifest manifests/issue-198-agy-health-classification.yaml
verify-schema: OK (1 manifests validated)
exit 0

$ bash scripts/verify-falsification-loop.sh --manifest manifests/issue-198-agy-health-classification.yaml --stage post_board
verify-falsification-loop: OK (manifests/issue-198-agy-health-classification.yaml, stage=post_board)
exit 0

$ bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-198-agy-health-classification.yaml --base main
verify-changed-path-scope: FAILED - changed paths outside declared scope:
  - docs/logs/2026-07-09_run-issue-198-external-review-retry.md (matches no scope.allowed_paths / scope.allowed_path_patterns)
exit 1
```

Relevant implementation excerpts:

```bash
# scripts/_lib/agy-health.sh
agy_help_has_flag() {
  local help_text="$1" flag="$2"
  printf '%s' "$help_text" | grep -qE "(^|[^A-Za-z0-9_-])${flag}($|[^A-Za-z0-9_-])"
}
agy_help_advertises_auth_status() {
  local help_text="$1"
  printf '%s' "$help_text" | grep -iqE '(^|[[:space:]])auth[[:space:]-]+status($|[[:space:]])'
}
agy_help_advertises_log_file() {
  agy_help_has_flag "$1" "--log-file"
}
agy_classify_text() {
  local text="$1"
  if agy_text_matches_local_listener_blocked "$text"; then
    printf 'local-listener-blocked'
    return 0
  fi
  if agy_text_matches_sandbox_filesystem_denied "$text"; then
    printf 'sandbox-filesystem-denied'
    return 0
  fi
  if agy_text_matches_auth_unavailable "$text"; then
    printf 'auth-unavailable'
    return 0
  fi
  return 1
}
agy_status_requires_auth_login() {
  [[ "${1:-}" == "auth-unavailable" ]]
}

# scripts/cli-probe.sh AGY auth behavior
agy_auth_state="UNOBSERVABLE_NO_STATUS_COMMAND"
agy_auth_detail="AGY help does not advertise a stable \`auth status\` command; probe does not invoke it and does not classify auth as unavailable."
if [[ -n "${agy_help:-}" ]] && agy_help_advertises_auth_status "$agy_help"; then
  mkdir -p review-board/.raw
  agy_auth_stdout="review-board/.raw/cli-probe-agy-auth-status-$$.stdout"
  agy_auth_stderr="review-board/.raw/cli-probe-agy-auth-status-$$.stderr"
  agy_probe_log_path=""
  if [[ "$agy_log_file_ok" == "OK" ]]; then
    agy_probe_log_path="review-board/.raw/cli-probe-agy-auth-status-$$.agy.log"
    run_with_timeout "$PROBE_TIMEOUT_SECS" "$agy_bin" --log-file "$agy_probe_log_path" auth status >"$agy_auth_stdout" 2>"$agy_auth_stderr"
  else
    run_with_timeout "$PROBE_TIMEOUT_SECS" "$agy_bin" auth status >"$agy_auth_stdout" 2>"$agy_auth_stderr"
  fi
fi

# scripts/dispatch-family-review.sh retired fallback policy
if policy.get("allowed"):
    print("execution_cli_fallback.allowed=true is retired; Gemini-family dispatch must use expected_cli: agy and halt with an AGY health class when AGY is unavailable")

# scripts/dispatch-family-review.sh direct Gemini retirement
dispatch-family-review: refusing - gemini-cli-retired
    Direct Gemini CLI dispatch is retired. Use expected_cli: agy for
    Google-family work; when AGY is unavailable the wrapper halts with
    an AGY health class instead of falling back.

# scripts/dispatch-family-review.sh AGY dispatch argv
if [[ "$agy_log_file_supported" == "1" ]]; then
  (cd "$repo_root" && "$resolved_realpath" --log-file "$agy_dispatch_log_path_abs" --sandbox --print --print-timeout "$agy_print_timeout" <"$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path")
else
  (cd "$repo_root" && "$resolved_realpath" --sandbox --print --print-timeout "$agy_print_timeout" <"$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path")
fi
```

Relevant spec excerpt:

```text
Requirements:
3. Invoke `agy auth status` only when `agy --help` advertises a stable
   `auth status` command. If absent, record `UNOBSERVABLE_NO_STATUS_COMMAND`
   and do not classify auth as failed.
4. Classify captured AGY streams and AGY log files into fatal startup classes
   `local-listener-blocked`, `sandbox-filesystem-denied`, and `auth-unavailable`.
   `flag-drift` is a preflight capability class derived from exact help-text
   flag detection, not a stream/log fatal class.
5. Apply classifier precedence in this order: listener bind denial, sandbox
   filesystem denial, then auth unavailable.
6. Recommend `agy auth login` only for auth-shaped output.
7. Preserve retired Gemini behavior: no direct Gemini CLI dispatch, no
   AGY-to-Gemini fallback, and no accepted `execution_cli_fallback.allowed: true`
   dispatch policy.
```

Relevant manifest scope excerpt:

```yaml
scope:
  allowed_paths:
    - docs/logs/2026-07-09_issue-198-agy-health-classification.md
    - manifests/issue-198-agy-health-classification.yaml
    - review-board/issue-198-agy-health-classification/
  allowed_path_patterns:
    - review-board/issue-198-agy-health-classification/**
    - review-board/.prompts/issue-198-agy-health-classification-*
    - review-board/.raw/issue-198-agy-health-classification-*
```

Output requirement:

- Include sections `## Attack`, `## Verdict`, and `## Repro`.
- Under `## Verdict`, the first non-blank line must be exactly one bare word or
  phrase from this vocabulary: `Concur`, `Request changes`, or `Reject`.
  Use `Concur` only if there is no reproduced blocker. Use `Request changes`
  if a narrow fix is required. Use `Reject` only if the slice is not salvageable
  without redesign.
- If you find a blocker, include the exact runnable repro command and observed
  vs expected behavior.
- If you do not reproduce a blocker, say `No reproduced blocker.`
- Do not claim approval, concurrence, certification, D.6 approval, merge
  readiness, or release authority.
