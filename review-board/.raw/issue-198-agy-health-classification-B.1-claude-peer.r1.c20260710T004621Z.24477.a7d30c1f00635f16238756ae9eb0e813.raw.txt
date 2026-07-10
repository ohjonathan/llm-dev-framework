---
id: issue-198-agy-health-classification-B.1-claude-peer
deliverable_id: issue-198-agy-health-classification
phase: B.1
role: peer
family: claude
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Claude Peer Review

## Scope Checked

Read: `manifests/issue-198-agy-health-classification.yaml`, `docs/specs/issue-198-agy-health-classification-spec.md`, `docs/trackers/issue-198-agy-health-classification.md`, both `review-board/.../post-board-falsification-*.md`, `review-board/.../lifecycle-receipts.yaml`, `docs/reviews/...-D.6-final-approval.md`. Cross-read the implementation the plan governs: `scripts/_lib/agy-health.sh`, AGY paths in `scripts/cli-probe.sh` and `scripts/dispatch-family-review.sh`, `examples/v1_10_0-agy-substrate-fixture.py`, and the enforcement sites in `scripts/verify-d6-gate.sh`.

Direct runs (all in this worktree, branch `codex/issue-198-agy-health-classification`):

| Command | Result |
| --- | --- |
| `git status --short --branch` | on `codex/issue-198-agy-health-classification`; manifest + lifecycle-receipts modified, board dispatch-intent/prompt files untracked |
| `git diff --name-only main` | 36 paths, all inside the manifest scope lock |
| `bash scripts/verify-schema.sh --manifest manifests/issue-198-agy-health-classification.yaml` | exit 0 — `OK (1 manifests validated)` |
| `python3 examples/v1_10_0-agy-substrate-fixture.py` | exit 0 |
| all 6 `scope.cardinality_assertions` fixture greps | each `eq:1` satisfied |
| all 4 `regression_guards` commands | each exit 0 |
| `bash scripts/verify-changed-path-scope.sh --manifest ... --base main` | `OK (50 changed path(s) within scope)` |
| `bash scripts/verify-falsification-loop.sh --manifest ... --stage post_board` | exit 0 |

Answers to the five directed questions:

1. **Absent `agy auth status` treated as unobservable.** Yes. Spec req 3 states it; `agy_help_advertises_auth_status()` gates the call; `cli-probe.sh` emits `UNOBSERVABLE_NO_STATUS_COMMAND`; two manifest guards and one cardinality assertion pin it; the fixture prints `cli-probe: absent auth status command is unobservable, not broken` exactly once.
2. **`--log-file` detection and wrapper-owned logs.** Specified (spec reqs 1–2, Design ¶2–3) and implemented: `agy_help_advertises_log_file()` → `agy_log_file_supported`, `--log-file <capture-id>.agy.log` in both auth preflight and dispatch argv, with `agy_log_file_supported` / path / hash / `agy_log_file_mitigated_normal_log_path` written into the result entry.
3. **Four separate classes.** Three of the four are genuinely separate *stream* classes (`local-listener-blocked`, `sandbox-filesystem-denied`, `auth-unavailable`), each with its own matcher and its own fixture case. `flag-drift` is **not** in that taxonomy — see Issue 1.
4. **Legacy Gemini paths stay retired.** Yes. `forbidden_symbols: [switch_to_gemini_fallback]` is non-vacuous (the symbol was removed in `6e97f56f`, per `git log -S`), and it is now absent from `scripts/`. Two cardinality assertions pin the retired direct override and the rejected active fallback policy; spec req 6 states both.
5. **Does `manifest_version: "2.1.0"` + `post_board.required: true` make PR #199's loop mandatory before D.6?** Only on the strict-P3 closure path — see Issue 3.

## Issues Found

**1. (should-fix, spec accuracy) Spec requirement 4 puts `flag-drift` in the stream-classification taxonomy, where it can never be produced.**
`docs/specs/issue-198-agy-health-classification-spec.md:29-31` reads "Classify captured AGY streams and AGY log files into: `local-listener-blocked`, `sandbox-filesystem-denied`, `auth-unavailable`, and `flag-drift`." No stream classifier emits `flag-drift`: `agy_classify_text()` (`scripts/_lib/agy-health.sh:35-50`) has exactly three branches and returns 1 otherwise. Flag drift is derived from `agy --help` at preflight and surfaces as a probe status (`agy_status=flag_drift`) and a halt reason code (`agy-flag-drift`) — a different taxonomy, reached before any stream is captured. The fixture agrees: flag drift is exercised via `case_preflight_halt(..., "flag_drift", ...)`, not via `case_dispatch_fatal_class`. As written, requirement 4 invites a future implementer or D.5 verifier to demand a stream-derived `flag-drift` branch that must not exist. Fix: split req 4 into (a) stream/log classes — the three above; (b) preflight class `flag-drift`, derived only from `agy --help` flag detection.

**2. (should-fix, spec completeness) Classifier precedence and the no-match outcome are unstated, yet precedence is load-bearing.**
`agy_classify_text()` is first-match-wins: listener → sandbox → auth. A sandboxed AGY startup can plausibly emit both a log-redirect denial and an auth-shaped line in the same capture; the spec's acceptance criterion "auth-unavailable ... is the only class that recommends `agy auth login`" is safe *only* because listener and sandbox win those ties. That ordering appears nowhere in the spec, so it is not protected against reordering. Separately, the spec never says what happens when nothing matches: `agy_classify_text` returns 1, and the two call sites diverge (`cli-probe.sh` can land on `auth_unobservable_status_error`; the dispatch path records no `agy_dispatch_fatal_class`). Fix: state the precedence order and the unclassified-startup-failure outcome as explicit requirements.

**3. (note, answers Q5) `post_board.required: true` binds a strict-P3 D.6, not a gated D.6.**
`scripts/verify-d6-gate.sh` reaches its `FALSIFICATION_ROW` validation (which is what enforces the Gate-table row and re-runs `verify-falsification-loop.sh`) only inside `if [[ "$strict_p3" == "1" ]]` at `scripts/verify-d6-gate.sh:1137`; the surrounding echo at line 1391 is literally `--strict-p3 verifying ...`. The tracker records D.6 passing `verify-d6-gate.sh --allow-gated`, which never evaluates that row. The manifest's own `gate_prerequisites: G-falsification-1` and D.6 `smoke_checks` entry are shape-validated by `verify-gate-commands.sh` but are not executed by any verifier. So on the current gated path the loop is enforced by convention, not mechanically. This is not a defect in the plan — the artifacts exist, `docs/reviews/...-D.6-final-approval.md:21` already carries the `command-exit-0` falsification row, and I ran the verifier to exit 0 — but the manifest should not be read as forcing the loop before a gated D.6.

**4. (note, bookkeeping consistency) The tracker still asserts a completed lifecycle under the retired roster.**
The working-tree manifest edit repoints B.1/D.2/D.5 to `claude`/`gemini`/`glm` and rewrites `G-cardinality-1` to require nine artifacts, of which six do not yet exist (only the three `gemini` files do). `lifecycle-receipts.yaml` was correctly reset to `receipts: []`, but `docs/trackers/issue-198-agy-health-classification.md:7-22` still shows B.1/D.2/D.5 complete for `codex:adversarial` + `claude-sonnet:*`, and D.5/D.6/E marked complete. Mid-board that mismatch is expected for the six missing files; the risk is the tracker's *completion claims* for a roster the manifest no longer declares. Reset the tracker's B.1/D.2/D.5/D.6 rows alongside the receipts so no phase reads as closed on evidence the manifest has retired.

**5. (nit, manifest) A regression guard's name does not describe its command.**
`regression_guards[2]` is named "Do not recommend `agy auth login` unless captured output is auth-shaped." but runs the same grep as `cardinality_assertions[2]` (`listener-bind-denial: dispatch records local-listener-blocked`). It happens to be sound only transitively: the fixture's `fail()` raises `SystemExit(1)`, and `case_dispatch_fatal_class` asserts `"agy auth login" not in stderr` *before* printing that PASS line. Prefer a guard token the fixture prints only for the negative assertion itself, so the guard survives a fixture reordering.

Non-findings I checked and cleared: `forbidden_symbols` is not a no-op'd control; the six cardinality assertions each match exactly once (not merely ≥1); the `auth-unavailable` and `flag-drift` classes are covered by fixture cases even though no manifest assertion pins them; scope lock admits every changed path including the new `review-board/.prompts|.raw|.route-attestation` patterns.

## Verdict

Request changes

Issues 1 and 2 are spec-text corrections and should land before D.5 relies on this spec as the verification contract: requirement 4 misstates the classification model it governs, and the precedence that makes the `agy auth login` acceptance criterion true is unwritten. No code blocker found — every runnable gate I executed passes, the shared-helper design is sound, `--log-file` capture and the retired-Gemini closures are correctly specified and pinned, and absent `agy auth status` is treated as unobservable rather than broken auth. Issues 3–5 are informational and need no change to merge, though 4 should be reconciled before any phase is claimed closed.
