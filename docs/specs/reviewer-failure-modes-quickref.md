# Reviewer Failure-Mode Quick Reference

Use this page when a review artifact fails dispatch or lifecycle
verification. It is a diagnostic quick reference, not a substitute for
the templates or verifier output.

| Diagnostic | Meaning | Next action |
| --- | --- | --- |
| `zero-attempt-provider-limited-fallback` | A fallback receipt was recorded without any legitimate `external-cli`, `agy`, or `external-api` attempt first. | Re-run the dispatch through a real substrate, then claim fallback only if the substrate failure is recorded. |
| `orchestrator-self-grant` | Recovery class for zero-attempt fallback. | Do not self-author fallback closure; obtain wrapper/API attempt evidence. |
| `prompt-artifact-path-drift` | A round-2+ redispatch prompt still points at a stale artifact path. | Regenerate the prompt with the current `--artifact-path` before dispatch. |
| `legacy-gemini-without-override` | A v1.10.1+ Gemini intent omitted `expected_cli: agy` or selected Gemini CLI without a reason. | Use `expected_cli: agy`, or add `expected_cli: gemini` plus `legacy_execution_cli_override_reason`. |
| `credential-class-unobservable-under-restrictions` | AGY could not prove credential class while model restrictions were active. | Use an observable credential context or remove/relax the restriction with authority. |
| `family 'agy' is not a review family` | AGY was written as the reviewer family instead of execution CLI. | Use `family: gemini` and `execution_cli: agy`. |

Reviewer artifact shape reminders:

- After YAML frontmatter, Gemini-family adversarial and verifier artifacts
  start with an H1 (`# ...`).
- Under `## Verdict`, the first non-blank line is exactly one of
  `Approve`, `Request changes`, `Reject`, or `Concur`.
- Explanation, caveats, and tables come after the verdict line, not on it.
