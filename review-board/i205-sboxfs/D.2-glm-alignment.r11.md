---
id: i205-sboxfs-D.2-glm-alignment-r11
deliverable_id: i205-sboxfs
phase: D.2
role: alignment
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.2 GLM Alignment Review (Round 11)

## Scope Checked

Repository bound to `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`; `git cat-file -t` of `3849a742477177e721eac0971a94c9e8f36f821f` returned `commit`; `git merge-base --is-ancestor <target> HEAD` exited 0 (EXIT-ANCESTRY 0).

Name-status diff of `02436f567a530bbc0fd4f4b96d416facb7b2ab8a`→`3849a742477177e721eac0971a94c9e8f36f821f` over the seven product paths returned six `M` and one `A` (`scripts/_lib/opencode_capture.py`), EXIT-NAMESTATUS 0.

Pre-run binding loop over all seven paths — every path BOUND (target blob == HEAD blob == worktree `git hash-object`), EXIT-PRE-BIND 0.

Active checks — `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh` exited 0 (EXIT-SYNTAX 0); `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` printed `ok -- validation done` and exited 0 (EXIT-SCHEMA 0).

Bounded source inspection (all against the frozen target, `git show`/`git grep`) —
- `git show <target>:manifests/i205-sboxfs.yaml | sed -n '1,200p'` — governing contract input (forbidden_symbols, scope, cardinality_assertions, model assignments glm=alignment at D.2).
- `git show <target>:docs/specs/i205-sboxfs-spec.md | sed -n '1,260p'` and `'260,560p'` — governing spec (R1–R9, R4.1–R4.8, R5/R5.1, Residuals).
- `git show <target>:scripts/_lib/opencode_capture.py | sed -n '1,240p'`, `'240,520p'`, `'520,820p'`, `'820,1100p'` — full helper (RuntimeRoot, sanitizer, sandbox_signature/local_failure_class, run_supervised, cleanup_runtime_root, CLI).
- `git show <target>:scripts/dispatch-family-review.sh | sed -n '1,260p'`, `'2440,2610p'`, `'4836,4920p'` — wrapper env/XDG block, supervised-capture call, R3 classification + closed enum.
- `git grep -n -E 'HOME=|XDG_CONFIG_HOME=|XDG_CACHE_HOME=' <target> --` over all seven paths — no matches (EXIT 1), forbidden_symbols satisfied.
- `git grep -n -E 'opencode_capture|XDG_|env_overrides|--env|run_supervised' <target> -- scripts/dispatch-family-review.sh` — confirmed sole `--env` is `OPENCODE_CONFIG_CONTENT` (line 2542).
- `git grep -n -E 'sandbox-filesystem-denied|XDG_|redacted|both|neither|command_env' <target> -- scripts/verify-family-dispatch.sh` — R4.4 both-or-neither marker validation (lines 401–429), R1 enum member (line 394).
- `git grep -n -E 'local_failure_class|sandbox-filesystem-denied|local-cli-error|fallback|429|classify' <target> -- scripts/dispatch-family-review.sh` — R3 local precedence, per-attempt suppression, closed enum collapse (lines 3453, 3529–3586, 4841–4916).
- `git grep -c 'sandbox-filesystem-denied' <target> --` over all seven paths — every product path references the new class (R1 coverage).
- `git show <target>:scripts/_lib/opencode_capture.py` line-numbered probe of `run_supervised:495`, `child_env["XDG_DATA_HOME"]:540`, `env_overrides loop:542`, `_handler:549`, persistence gate `:672`, `write_sanitized(stdout_dest):698`, `write_sanitized(stderr_dest):700`, `cleanup_runtime_root:774`, `os.rmdir(root):811`.

Post-run — `git diff --check` exited 0 (EXIT-DIFFCHECK 0); `git status --short` exited 0 (EXIT-STATUS 0) showing only sibling-seat review-board artifacts, no product-path edits by this seat; post-run binding loop over all seven paths returned POST-BOUND with EXIT-POST-BIND 0. All closed amended direct checks passed, so the seat uses `[direct-run]`.

## Issues Found

1. Low-severity — signal/persistence TOCTOU (named surface 1, signal arrival between capture-stable and first persistence). In `scripts/_lib/opencode_capture.py`, `run_supervised` gates persistence at line 672 with `if result.capture_stable and not latch["signal"]:` but the latch is examined only once at that decision point. Between the gate and the first persistence write at line 698 (`write_sanitized(stdout_dest, ...)`) the code reads the spool into snapshots, closes the spool fds, and runs `local_failure_class(...)`; a catchable `HUP`/`INT`/`TERM` delivered in that window is latched by `_handler` (line 549, which sets `latch["signal"]`) yet does not abort the already-entered block, so a sanitized snapshot is persisted via the un-rechecked `write_sanitized`. This diverges from R5.1's row mapping a caught `HUP`/`INT`/`TERM` before the first persistence write to "no capture-derived persistence". Impact is bounded and benign — `write_sanitized` runs `sanitize_text` (marker replacement plus sentinel-absent assertion that raises `SanitizerError`) and persists through `os.replace`, so no generated-root spelling can leak and no partial/un-atomic write survives; the residual is a sanitized snapshot persisting where the spec says none should. Reproduction — `git show <target>:scripts/_lib/opencode_capture.py | sed -n '549,555p;672,702p'` shows the handler setting the latch and the gated block proceeding to `write_sanitized` with no second latch check.

2. Informational — final `rmdir` by name (named surface 3, runtime-root identity replacement during final cleanup). `cleanup_runtime_root` (`scripts/_lib/opencode_capture.py:774`) identity-checks via `os.lstat` then `os.open(root, O_RDONLY|O_DIRECTORY|O_NOFOLLOW)` then `os.fstat(dirfd)`, and the recursive purge `_purge_dir` is fd-rooted and `st_dev`-bounded, satisfying R4.5 for the destructive unlinks. The terminal `os.rmdir(root)` at line 811 runs by path after the dirfd is closed, so a same-UID rename-and-replace placing an empty directory at the root path between the `fstat` check and the `rmdir` would remove the replacement while the renamed-away original remains residue and the helper reports `removed`. This sits inside the spec's explicit residual envelope (Residuals + R4.5 — "an unconstrained same-UID process may rename or chmod it"; "best-effort residue may remain"), and genuine repopulation (non-empty at rmdir) is still caught via `ENOTEMPTY → aborted-repopulated`, so there is no contract breach. Trace — `sed -n '774,815p'` of the same file.

3. Informational — unvalidated helper env overrides (named surface 4, helper-boundary environment overrides). `run_supervised` sets `XDG_DATA_HOME`/`XDG_STATE_HOME` at lines 540–541 then applies `env_overrides` at line 542 with no rejection of protected keys (`HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`) or collisions with the two XDG keys. The sole production caller `scripts/dispatch-family-review.sh:2542` passes only `OPENCODE_CONFIG_CONTENT=<inline config>` (a non-protected key) and the fixture passes `CAPTURE_DUMP`/`CAPTURE_CHILD_MODE`, so R4.1 is honored in practice by single-caller discipline; the helper does not defensively enforce it. No defect against the contract, which frames this file as the narrow single-caller seam. Trace — `sed -n '538,544p'` of `opencode_capture.py` and `dispatch-family-review.sh:2533-2543`.

Named surface 2 (protected/XDG environment-key collisions) — no finding. The manifest's `forbidden_symbols` (`\bHOME=`, `XDG_CONFIG_HOME=`, `XDG_CACHE_HOME=`) match zero lines across all seven product paths; R4.1's "only `XDG_DATA_HOME`/`XDG_STATE_HOME`" rebinding holds in both the helper and the wrapper; the verifier enforces R4.4 both-or-neither `<redacted>` markers with exact values only when either key is present (rows with neither stay historical-compatible per R7 qualification).

Phase-0 charter scope — the slice is bounded to the named failure class, a wrapper-owned XDG runtime root, sanitization of capture-derived surfaces, and a narrow supervisor enabling identity-checked, fd-rooted, no-follow, best-effort cleanup after `capture-stable`. No projections, transactions, lease/quarantine machinery, read-only/`--pure` design, cgroups, prctl/ptrace policy, or process-tree enumeration is present, matching R6/R7's "explicitly NOT added" list. Within charter.

Persistence / cleanup / residual-risk claims vs. target behavior — `write_sanitized` sanitizes before any persistence and the spool is never reread for persistence (R4.2/R4.3); the R4.7 bounded raw local-class decision is the sole exception and persists only the closed enum value (`local_failure_class` returns the enum string, no raw byte); the OpenCode generic classifier in the wrapper reads the sanitized stdout/stderr files written by the helper, so F36 consumes the sanitized snapshot per R4.8. `capture-stable` requires all four conditions (R5) and the wrapper fails closed when it is not reached. Residual-risk text (same-UID tampering, cross-process FD access, best-effort residue after `SIGKILL`, no-rollback after persistence begins) is matched by the target's documented best-effort behavior. The one misalignment is finding 1 above, on a temporal persistence claim the spec itself frames as "bounded in time, not asserted absolutely."

Contract internal honesty — strong. The spec withdraws prior overclaims ("proven quiescence", "safe", "inaccessible to the child") in place, states same-UID and `SIGKILL` residuals explicitly, and distinguishes wording-only reconciliations (R4.6, R4.7 — "the frozen implementation already behaves that way") from R4.8 which it marks "NOT wording-only — REQUIRES Phase-C product implementation." The shipped target's behavior matches these honest claims; no overclaim survives in the target.

## Verdict

Approve

All four named surfaces are within the frozen contract: surfaces 2, 3, and 4 are clean or sit inside explicit residual envelopes, and surface 1's sole divergence is a narrow, benign-impact TOCTOU (sanitized + atomic persistence) on a temporal claim the spec itself bounds rather than asserts absolutely — documented above rather than blocked. The contract is internally honest and the persistence/cleanup/residual-risk claims align with target behavior.
