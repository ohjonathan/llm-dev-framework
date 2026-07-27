# Reviewer Failure-Mode Quick Reference

Use this page when a review artifact fails dispatch or lifecycle
verification. It is a diagnostic quick reference, not a substitute for
the templates or verifier output.

| Diagnostic | Meaning | Next action |
| --- | --- | --- |
| `zero-attempt-provider-limited-fallback` | A fallback receipt was recorded without any legitimate `external-cli`, `agy`, or `external-api` attempt first. | Re-run the dispatch through a real substrate, then claim fallback only if the substrate failure is recorded. |
| `orchestrator-self-grant` | Recovery class for zero-attempt fallback. | Do not self-author fallback closure; obtain wrapper/API attempt evidence. |
| `prompt-artifact-path-drift` | A round-2+ redispatch prompt still points at a stale artifact path. | Regenerate the prompt with the current `--artifact-path` before dispatch. |
| `result-supersession` | A dispatch-result file has duplicate active rows for one `dispatch_id`, a missing capture supersession target/back-link, or a capture supersession cycle. | Keep the later capture active, mark older rows superseded, or run `scripts/llm-dev repair-redispatch --issue-ref <ref> --freeze-new-captures` for pre-fix/shared-path histories. |
| `supersession-target-missing` | A receipt says it was superseded by a run_id that is not present in the inventory. | Add the superseding receipt or remove the supersession claim. |
| `supersession-field-mismatch` | A receipt was superseded by a run from another deliverable, phase, role, or family. | Redispatch the same tuple; cross-family fallback needs a separate dispatch/substitution path. |
| `supersession-self-cycle` / `supersession-cycle` | Receipt supersession points to itself or forms a loop. | Break the cycle; supersession must be a one-way chain toward a later active round. |
| `missing-stderr` / `hash-mismatch: ... stderr` | A receipt/result declares stderr evidence but the file is missing or its sha256 changed. | Re-run the dispatch, or freeze the correct new capture with `repair-redispatch --issue-ref <ref>`; do not invent hashes for old overwritten bytes. |
| `legacy-gemini-without-override` | A v1.10.1+ Gemini intent omitted `expected_cli: agy` or selected Gemini CLI without a reason. After June 18, 2026, even reasoned Gemini-direct paths should be treated as legacy/enterprise/paid/API-key contexts, not general consumer/free advice. | Use `expected_cli: agy` for new consumer/free Google-family work, or add `expected_cli: gemini` plus `legacy_execution_cli_override_reason` for an entitled legacy Gemini CLI context. |
| `post-cutoff-legacy-gemini-warning` | Advisory probe/doctor warning: the host or dispatch intent is likely to route Google-family work through legacy Gemini CLI after consumer/free serving ended. This warning is non-failing and does not prove the host lacks enterprise/paid/API-key entitlement. | For consumer/free work, install or repair AGY and use `expected_cli: agy`. Keep Gemini CLI only when the entitlement context is intentional and documented. |
| `credential-class-unobservable-under-restrictions` | AGY could not prove credential class while model restrictions were active. | Use an observable credential context or remove/relax the restriction with authority. |
| `family 'agy' is not a review family` | AGY was written as the reviewer family instead of execution CLI. | Use `family: gemini` and `execution_cli: agy`. |
| `gemini-bare-h1-stdout` | Wrapper error: "Gemini stdout was not verdict-shaped — completed Gemini dispatches must stream the FULL artifact to stdout: YAML frontmatter + H1 title (not a bare H1 alone, not a summary) + '## Verdict' with a bare verdict word". The prompt asked for a summary or a bare H1 instead of full artifact streaming. | Fix the prompt to instruct streaming frontmatter + H1 + body to stdout; prevent recurrence by piping candidate stdout through `scripts/llm-dev lint-artifact --family gemini -`. |
| `unpinned-verdict-line` | Wrapper `missing[]` diagnostics `verdict-line-labeled` / `verdict-verified-rejected`: the prompt did not pin the `## Verdict` heading's first non-blank line to a bare verdict word, so the worker wrote a labeled line (`Verdict: Approve`) or `Verified`. | Fix the prompt to pin the bare verdict word (`Approve`, `Request changes`, `Reject`, or `Concur` — no label prefix, no punctuation, no `Verified`); preflight with `scripts/llm-dev lint-artifact <artifact-path>` before re-dispatch. |
| `verdict-line-fenced` | The first non-blank line under `## Verdict` sits inside a ```` ``` ````/`~~~` code fence. F35 requirements 4, 5 and 6 (any heading, the H1, `## Verdict`, and the bare verdict word) are satisfiable only by TOP-LEVEL lines: content inside a fence is quoted material — tool output, another agent's artifact, a prior round's verdict — not this artifact's own shape. The same rule is why an H1 or a `## Verdict` heading that appears only inside a fence yields `missing H1 heading` / "missing `## Verdict` section" even though the text is visible in the file. | Move the verdict word — and any borrowed H1 or `## Verdict` heading — outside the fence; keep fenced blocks for evidence only. NOTE an unbalanced fence masks the body from the stray delimiter onward, so a single stray ```` ``` ```` before the verdict section triggers this too: check for an unclosed fence. Preflight with `scripts/llm-dev lint-artifact <artifact-path>`. |

Reviewer artifact shape reminders:

- After YAML frontmatter, Gemini-family adversarial and verifier artifacts
  start with an H1 (`# ...`).
- Every shape-bearing line — the H1, `## Verdict`, and the verdict word —
  must sit OUTSIDE every code fence. Fenced blocks are evidence, never
  shape.
- Under `## Verdict`, the first non-blank line is exactly one of
  `Approve`, `Request changes`, `Reject`, or `Concur`.
- Explanation, caveats, and tables come after the verdict line, not on it.
