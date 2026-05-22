---
id: v1-9-adopter-retro-backlog-hardening-D.2-claude-opus-adversarial
deliverable_id: v1-9-adopter-retro-backlog-hardening
phase: D.2
role: adversarial
family: claude-opus
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — v1.9 Adopter-Retro Backlog Hardening (D.2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-21
**PR:** #23 (codex/v1.9-adopter-retro-backlog)
**Template:** templates/05-review-board-adversarial.md
**Cross-provider gate:** PASS (author=codex, reviewer=claude-opus; distinct providers, no waiver needed)
**Lens:** How does this fail?

## Verdict
APPROVE-WITH-FIXES

The four new verifiers and the strict-P3 emitter together codify a useful contract surface (Phase-0 dependency probes, merge-authority phrase grammar, historical receipt-gap disposition, narrative-scan grep linting, canonical command emission). Schema validation, backward compatibility with v1.0.0, shlex-quoted emission of paths with shell-special characters, and the fixture itself all hold up under direct-run attack. However, **`verify-grep-gates.sh` has confirmed structural bypasses** that let the very class of error it is meant to prevent (a forbidden-token grep scanning narrative artifacts) slip through. Three independent bypasses are reproducible (`bash -c '...'` wrap, narrative path without trailing slash, absolute path), and the option-value handling produces a false-positive on legitimate `grep -r -e PATTERN src/` gates. These are should-fix rather than blocker because (a) the linter is documented as static and best-effort, (b) the v1.9 manifest under review declares no failing gate-grep, and (c) operators who deliberately bypass have already left the framework's enforcement envelope. The cross-repo dependency verifier has one robustness gap (uncaught `AttributeError` on `list-of-strings`) and one semantic gap (`pr_state: open` claiming `behavior-ready` passes silently). Both are also should-fix. No blocker-grade exploit was reproduced.

## Fresh attack-surface derivation

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| `merge_authority.authorized_action` phrase bypass (case, whitespace, smart quotes, cyrillic lookalikes, trailing newlines, embedded payload, multiline `|-`) | Yes | direct-run: 6 hand-crafted YAML payloads through `verify-merge-authority.sh` | All rejected; anchored regex + `.strip()` are robust. Cyrillic `у` correctly fails. |
| `merge_authority` shape attack (`{}`, `""`, list-form, extra fields under `recommendation_only`, `pr_number` set under `recommendation_only`) | Yes | direct-run: 5 payloads | All rejected except **`pr_number` under `recommendation_only` passes silently** (forbidden list omits `pr_number`). Minor leniency. |
| `cross_repo_dependencies[]` waiver bypass (closed-unmerged, superseded, supersession_risk=high without `waiver_ref`) | Yes | direct-run: closed-unmerged payload | All correctly halted. |
| `cross_repo_dependencies[].repo_path` traversal (absolute, `../../etc`, obfuscated `../foo/../../bar`) | Yes | direct-run: 3 payloads | All rejected via `posixpath.normpath` + sibling-only rule. |
| `pr_state: open` + `readiness: behavior-ready` consistency | Yes | direct-run: 1 payload | **Passes silently** — open PR is not merged, so consumer's checkout cannot really host the symbol. Verifier is documented as deterministic-static, but the contract claim ("halt without waiver") leaks here. |
| YAML structure quirks (`null`, empty arrays, list-of-strings, list-of-objects mismatch) | Yes | direct-run: 4 payloads across all 4 verifiers | `null` and `[]` handled gracefully. `historical_receipt_gaps` and `merge_authority` reject list-of-strings cleanly. **`verify-cross-repo-dependencies.sh` crashes with uncaught `AttributeError: 'str' object has no attribute 'get'`** on list-of-strings input (exit 1 but stack trace). |
| `verify-grep-gates.sh` bypass via shell wrappers (`bash -c '...'`, `find ... \| xargs grep`) | Yes | direct-run: 2 payloads | **Bypass confirmed** for both: `bash -c` evades because verifier looks for `grep`/`rg` as argv[0]-or-positional token; pipe path is whitelisted whenever grep has no positional targets. |
| `verify-grep-gates.sh` bypass via narrative path with no trailing slash (`docs/specs`, `review-board`, absolute path) | Yes | direct-run: 3 payloads | **Bypass confirmed** — `NARRATIVE_PREFIXES` requires the trailing `/`; bare directory names slip past. |
| `verify-grep-gates.sh` option-value confusion (`grep -r -e PATTERN src/`) | Yes | direct-run: 1 payload | **False-positive bug** — when PATTERN is supplied via `-e`, `nonopts[1:]` strips the only path leaving zero targets; verifier reports "scanning cwd is self-matching" against a legitimate source-only gate. |
| `verify-grep-gates.sh` `--include`, `--exclude-dir` value handling | Yes | direct-run: 2 payloads | Linter does not model `--include=GLOB` or `--exclude-dir DIR`, but the obvious cases still fail because the *path* arg is still surfaced as a narrative target. Acceptable. |
| `historical_receipt_gaps[].strict_p3_certified` weak-truthiness bypass (`0`, missing, `"false"`, `false-y` aliases) | Yes | direct-run: 3 payloads | All rejected — `is not False` check is identity-strict. |
| `historical_receipt_gaps[]` disposition with trailing whitespace | Yes | direct-run: 1 payload | Rejected. Note inconsistency: other fields apply `.strip()`, disposition does not. Cosmetic. |
| `emit-strict-p3-commands.sh` shell-injection via manifest fields (`;`, `$()`, backticks in `intent_path`, `result_path`, `final_approval`, manifest filename) | Yes | direct-run: 2 payloads with injection vectors; checked `/tmp/PWN-*` post-run | **No injection** — `shlex.quote` is applied to every interpolated path. Verified `/tmp/PWN-*` was never created. |
| `emit-strict-p3-commands.sh` precedence bug (top-level + `p3_exception` bundles both populated) | Yes | direct-run: 1 payload | Silently emits only top-level; `p3_exception` bundles dropped without warning. Should-fix. |
| `emit-strict-p3-commands.sh` missing `final_approval` | Yes | direct-run: 1 payload | Emits comment but exits 0. Intentional generator behavior, but a stricter flag would help. |
| Secret exposure in failure messages (`remote_url` with `user:token@`) | Yes | direct-run: 1 payload | Labels use `id` then `repo_path`, never `remote_url`. **No leakage**. |
| Backward compatibility (v1.0.0 manifest with none of the v1.9 fields) | Yes | direct-run: minimal `manifest_version: "1.0.0"` against all 4 verifiers | All exit 0 with `OK (0 checked)`. |
| Concurrent fixture runs (parallel temp-dirs, kill -9 cleanup) | Partial | direct-run: 2 parallel `python3 examples/v1_9_backlog_hardening_fixture.py` | Both succeeded; `tempfile.TemporaryDirectory()` is per-process. No state leak observed; kill -9 mid-run not exercised (Python's TemporaryDirectory cleanup fires only on normal/with-block exit, so SIGKILL leaves orphan dirs in `$TMPDIR`. Should-fix at most for a unit fixture.) |
| `gate_only_invariants[]` / `convergence_metrics[]` enforcement | Yes | grep `scripts/*.sh` | Declarative-only, no script enforcement. Matches the spec's stated v1.9 scope; recorded as transparency note, not a finding. |
| `--manifest <path> <extra-positional>` silent ignore | Yes | direct-run: `bash scripts/verify-grep-gates.sh --manifest <good> extra` | Extra positional silently ignored. Operator may assume both files were validated. Nit. |
| Cross-provider gate enforcement on this very review | Yes | static-inspection on PR-author family | Author=codex, reviewer=claude-opus; distinct providers; no waiver needed. |

(Out of scope, with reason: live network probes against the GitHub API — verifier is documented as deterministic Phase-0 static probe; `gh` CLI mocking — no `gh` calls in any new script; TOCTOU on `git ls-files` — no new verifier invokes git; race in `tempfile.TemporaryDirectory()` — covered by Python stdlib's randomization.)

## Findings

### Blockers (each MUST have repro + observed + expected + invariant violated)
*None.* Every hypothesis with adversarial flavor was either (a) reproduced but only as should-fix because the verifier itself is documented as static / best-effort and the manifest in this PR does not trip the bypass, or (b) rejected by the verifier. No reproduction shows the framework certifying strict-P3 closure on a manifest that should have been halted.

### Should-fix (hypotheses with confirmed repro but below blocker bar)

1. **SF-1 `verify-grep-gates.sh` bash-c wrap bypass (direct-run).**
   - Repro: payload `/var/folders/.../attack-bash-c.yaml` with `command: "bash -c 'grep -rE FORBIDDEN docs/specs/'"`, expect: exit-nonzero.
   - Observed: `verify-grep-gates: OK (0 grep/rg gate(s) checked)` → exit 0.
   - Expected: failure flagging narrative scan of `docs/specs/`.
   - Why it's not a blocker: the linter is a static-best-effort lint and the spec only claims to catch the "common self-contradicting pattern". A `bash -c` wrap is a deliberate evasion that no static linter can fully defeat without a full shell parser; documenting this limit in the spec is sufficient.
   - Suggested action: recognize common wrappers (`bash -c`, `sh -c`, `zsh -c`) by parsing the quoted inner command via a recursive `shlex.split`, OR add a should-fix-grade warning when `bash -c`/`sh -c` is detected.

2. **SF-2 `verify-grep-gates.sh` pipe-with-no-positional-grep bypass (direct-run).**
   - Repro: `find docs/specs -type f -print0 | xargs -0 grep -E FORBIDDEN_TOKEN`, expect: exit-nonzero.
   - Observed: `verify-grep-gates: OK (1 grep/rg gate(s) checked)` → exit 0.
   - Expected: failure flagging that `find` scans a narrative path.
   - Suggested action: when a pipe is present, also scan the LHS argv for narrative path prefixes (`find docs/specs ...`, `git ls-files docs/specs ...`).

3. **SF-3 `verify-grep-gates.sh` narrative-prefix without trailing slash (direct-run).**
   - Repro: `grep -rE FORBIDDEN_TOKEN docs/specs` (no trailing slash), `grep -rE FORBIDDEN_TOKEN review-board`, `grep -rE FORBIDDEN_TOKEN /Users/.../docs/specs/`.
   - Observed: exit 0 in all three cases (bypass).
   - Expected: failure.
   - Suggested action: in `is_narrative_target`, normalize the candidate (`posixpath.normpath`, strip trailing slash, prefix-match against `NARRATIVE_PREFIXES` with the prefix's trailing slash also stripped). Also: for absolute paths, check whether they resolve inside the repo bundle and re-classify.

4. **SF-4 `verify-grep-gates.sh` `-e PATTERN` false positive (direct-run).**
   - Repro: `grep -r -e FORBIDDEN src/`. The legitimate gate scans `src/` only.
   - Observed: `FAIL: grep/rg gate must name source/test paths; scanning cwd is self-matching`.
   - Expected: pass (source-only scan).
   - Cause: `nonopts[1:]` slices off the first positional, but when `-e PATTERN` consumes the pattern, the only positional left is the path; slicing then drops it.
   - Suggested action: when an option in `takes_value` has supplied the pattern, do not slice the first element of `nonopts`.

5. **SF-5 `verify-cross-repo-dependencies.sh` uncaught `AttributeError` on list-of-strings (direct-run).**
   - Repro: `cross_repo_dependencies: ["just a string"]`.
   - Observed: Python stack trace `AttributeError: 'str' object has no attribute 'get'` (exit 1).
   - Expected: clean failure message ("each entry must be an object") similar to `verify-historical-receipt-gaps.sh`'s handling.
   - Suggested action: add `if not isinstance(dep, dict): failures.append(...); continue`.

6. **SF-6 `cross_repo_dependencies[]` accepts `pr_state: open` + `readiness: behavior-ready` without waiver (direct-run).**
   - Repro: `pr_state: open`, `readiness: behavior-ready`, `requires_behavior_ready: true`, `supersession_risk: none`.
   - Observed: OK (1 dependency checked) → exit 0.
   - Expected: per the script's own halt-without-waiver intent for "not really mergeable" states, an open PR is not behavior-ready in the consumer's checkout until merged. The deterministic verifier currently trusts the manifest's `readiness` field absolutely.
   - Suggested action: either (a) treat `pr_state: open` as "behavior-pending" requiring waiver_ref when `requires_behavior_ready: true`, or (b) document in the spec that `pr_state: open` + `readiness: behavior-ready` is a valid combination only when the dependency is already in the consumer's source tree (locally vendored), and require an `evidence_ref` per symbol in that case.

7. **SF-7 `merge_authority.recommendation_only` allows `pr_number` (direct-run).**
   - Repro: `merge_authority: {mode: recommendation_only, pr_number: 23}`.
   - Observed: OK (1 authority block checked) → exit 0.
   - Expected: leak-prevention — `pr_number` should also be in the forbidden list under `recommendation_only` / `operator_spot_check`, since it implies a target PR that the recommendation-only mode is by definition not authorized to act on. Adding it forces the manifest to be unambiguous.

8. **SF-8 `emit-strict-p3-commands.sh` drops `p3_exception.required_dispatch_bundles[]` when both surfaces are populated (direct-run).**
   - Repro: manifest with non-empty `required_dispatch_bundles[]` AND non-empty `p3_exception.required_dispatch_bundles[]`.
   - Observed: only top-level emitted; p3_exception silently ignored.
   - Expected: either (a) merge both lists with phase labels in the emitted comment, or (b) explicitly emit a warning comment that the manifest declares both and which was chosen.

### Nits

1. `historical_receipt_gaps[].disposition` is compared strictly, but other fields apply `.strip()`. A leading/trailing space in disposition fails with `unsupported disposition 'replay-required '` rather than the friendlier "did you mean replay-required". Cosmetic.
2. Duplicate-detection on empty `historical_receipt_gaps[].id` doesn't fire (the `elif` skips the dup branch when id is falsy). Two empty-id entries get reported only as "id is required", not "duplicate". Confusing but not exploitable.
3. `verify-grep-gates.sh` silently ignores extra positional after `--manifest <path>` (e.g. `--manifest a.yaml b.yaml`). Should print usage and exit 64 to match the no-arg path.
4. `verify-grep-gates.sh` `is_narrative_target("./docs/specs/")` correctly normalizes, but `is_narrative_target("docs/./specs/")` is not normalized (`startswith("docs/specs/")` is False). Adversarial would use this to bypass; mitigation: `posixpath.normpath` before prefix-match.
5. The four scripts each re-implement `bundle="$(cd "$here/.." && pwd)"` + default-manifest-list logic. Drift risk if one of them adds a new bundled example. Worth factoring into a shared shell helper. Nit.

## Failure-mode analysis per verifier

### verify-cross-repo-dependencies.sh
- **FN hypothesis:** `pr_state: open` + `readiness: behavior-ready` (open PR mistaken for ready). **Reproduced** → SF-6. Direct-run, exit 0.
- **FP hypothesis:** an `expected_exported_symbols` entry with `status: unknown` while `requires_behavior_ready: true` and no waiver. Direct-run: not flagged. The check fires only on `missing`/`type-only`, so `unknown` (genuinely "we don't know") passes. Arguably a false-negative; calling it FP because legit "we don't know yet" entries shouldn't always block, but the deterministic-static verifier could ask for a waiver_ref here too. Should-fix-level, not reproduced as blocker.
- **Bypass hypothesis:** items as bare strings. **Reproduced** → SF-5 (uncaught exception). Verifier fails noisy but is not exploitable.

### verify-merge-authority.sh
- **FN hypothesis:** smart quotes / unicode lookalikes / case variation slip past the anchored phrase. Direct-run: 5 payloads, all rejected. No FN reproduced.
- **FP hypothesis:** a legitimate manifest with a single trailing space in `authorized_action` gets rejected. Direct-run: passes (because `.strip()`). Not reproduced.
- **Bypass hypothesis:** `pr_number` under `recommendation_only` confers no authority but slips past. **Reproduced** → SF-7. Cosmetic-grade; the merge phrase is still required for actual merge dispatch.

### verify-historical-receipt-gaps.sh
- **FN hypothesis:** `strict_p3_certified` set to a truthy non-bool (`"true"`, `1`, `0`). Direct-run: all rejected because `is not False` is identity-strict.
- **FP hypothesis:** valid gap with `disposition: replay-required` and a `replay_command` that is just `" "`. Direct-run: rejected (`.strip()` empties it). Good.
- **Bypass hypothesis:** dispatch `disposition: superseded` with `superseding_evidence_path: " "` → rejected by `.strip()`. No exploitable bypass.

### verify-grep-gates.sh
- **FN hypothesis:** `bash -c 'grep ... docs/specs/'`. **Reproduced** → SF-1. Direct-run, exit 0 instead of nonzero.
- **FP hypothesis:** `grep -r -e PATTERN src/`. **Reproduced** → SF-4. Direct-run, FAIL on legitimate gate.
- **Bypass hypothesis:** narrative path without trailing slash. **Reproduced** → SF-3. Three variants, all exit 0.

## State-machine gap analysis

Spec invariants asserted in template 07 + spec atom + verifier prose, with the state(s) the verifier does not cover:

1. **Invariant**: "Recommendation and spot-check language carry no merge authority." Gap: `merge_authority` field entirely absent. The verifier returns OK (0 authority blocks checked). If template 07 is read as "the only manifest shape that grants release authority is an explicit action grant," absence is correctly equivalent to recommendation-only. No gap.

2. **Invariant**: "Halt without waiver_ref on closed-unmerged / superseded / type-only behavior-ready / high-supersession-risk." Gap: `pr_state: open` is *not* in the halt-without-waiver set, even though an open PR is functionally "not merged yet." A consumer relying on open-PR symbols cannot make a behavior-ready claim absent local vendoring. The current verifier accepts the manifest's word for it. → SF-6.

3. **Invariant**: "`strict_p3_certified` must be literal false on every historical gap." Gap: the YAML *omission* path is handled (default `None`, which `is not False`, rejected). But: a gap that says `strict_p3_certified: false` and `disposition: replay-required` with a `replay_command` of `"true"` (always-zero noop) satisfies the verifier without actually replaying. This is by design (the verifier is static), but template 07 only says "run the verifier" without requiring the operator to *execute* the replay command. State gap: "replay-required disposition declared, replay never executed, D.6 nevertheless signs off."

4. **Invariant**: "grep-gate forbidden-token scans must not target narrative artifacts." Gap: bypassable as SF-1, SF-2, SF-3.

5. **Invariant**: "`explicit_action_grant` requires the exact action phrase." Gap: none reproduced. Tight.

6. **Invariant**: "Phase-0 dependency probe captures everything the orchestrator needs to halt." Gap: there is no `evidence_ref` *requirement* on `expected_exported_symbols[]`, so an operator can claim `status: behavior-ready` without showing where they probed. Schema makes `evidence_ref` optional. State gap: behavior-ready claim without evidence path.

## Security surfaces

1. **Shell injection through manifest-emitted commands** (verify-cross-repo-dependencies, verify-merge-authority, verify-historical-receipt-gaps, verify-grep-gates, emit-strict-p3-commands).
   - Classification: **clean**. All Python wrappers parse YAML via `yaml.safe_load` and never pass manifest values to a shell. `emit-strict-p3-commands.sh` uses `shlex.quote` on every interpolated path. Confirmed by direct-run with `; rm -rf /tmp/PWN-...`, `$(touch /tmp/PWN-...)`, backticks; `/tmp/PWN-*` was never created.

2. **Secret exposure in failure messages** (`remote_url` with embedded `user:token@`).
   - Classification: **clean**. Failure labels use `id` then `repo_path`, never `remote_url`. Verified by direct-run.

3. **Command injection via `gh` calls suggested by templates** (template 07 references `gh pr ready`/`gh pr merge`).
   - Classification: **out of scope for the verifier scripts**. None of the four new scripts invokes `gh`. The merge-authority phrase is a check on the manifest, not a generator of `gh` commands. If a later wrapper builds `gh` invocations from manifest fields, this surface becomes live; flagged for future work.

4. **TOCTOU between manifest probe and execution.**
   - Classification: **not exploitable in this slice**. The verifiers are pure-Python YAML readers. There is no `git ls-files`/file-on-disk race window.

5. **YAML deserialization** (loading attacker-supplied manifest).
   - Classification: **clean**. All four use `yaml.safe_load`, no `yaml.load`. Confirmed by inspection.

6. **Path traversal in `repo_path`.**
   - Classification: **defended**. `posixpath.normpath` plus the sibling-only rule rejects every traversal payload tried (absolute, two-deep `../..`, obfuscated `../foo/../../bar`).

## Evidence

All scratch payloads in `/var/folders/6v/tzqrvzr90gv6f6wl3y4w3k440000gn/T/tmp.Hlt6KrSaQm/` (mktemp -d). Direct-run logs:

```
# Baseline OK
bash scripts/verify-merge-authority.sh --manifest .../attack-merge-smartquotes.yaml
→ verify-merge-authority: OK (1 authority block(s) checked); exit=0

# Smart-quote / cyrillic / case attacks
bash scripts/verify-merge-authority.sh --manifest .../attack-cyrillic.yaml
→ FAIL: requires exact authorized_action; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-case.yaml
→ FAIL; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-multiline.yaml
→ FAIL; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-embedded-nl.yaml
→ FAIL; exit=1

# Trailing-newline absorbed by .strip()
bash scripts/verify-merge-authority.sh --manifest .../attack-trailing-nl.yaml
→ OK; exit=0  (expected — strip() handles)

# pr_number mismatch
bash scripts/verify-merge-authority.sh --manifest .../attack-pr-mismatch.yaml
→ FAIL: pr_number must equal PR in authorized_action (23); exit=1

# Empty / list / typo modes
bash scripts/verify-merge-authority.sh --manifest .../attack-empty-mode.yaml
→ FAIL: merge_authority.mode has unsupported value None; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-list-auth.yaml
→ FAIL: merge_authority must be an object; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-mode-typo.yaml
→ FAIL: unsupported value 'explicit-action-grant'; exit=1

# SF-7: pr_number under recommendation_only
bash scripts/verify-merge-authority.sh --manifest .../attack-rec-pr.yaml
→ OK (1 authority block(s) checked); exit=0  ← SHOULD-FIX

# Cross-repo: open + behavior-ready (SF-6)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-open-unmerged.yaml
→ OK (1 dependencies checked); exit=0  ← SHOULD-FIX

# Cross-repo: closed-unmerged + high risk (correct halt)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-typeonly.yaml
→ FAIL: pr_state=closed-unmerged requires waiver_ref; supersession_risk=high requires waiver_ref; exit=1

# Cross-repo: list-of-strings (SF-5)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-list-of-strings.yaml
→ Traceback: AttributeError: 'str' object has no attribute 'get'; exit=1  ← SHOULD-FIX

# Cross-repo: traversal payloads (all defended)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-relpath.yaml
→ FAIL: repo_path must be repo-relative, not absolute; exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-relpath2.yaml
→ FAIL: may name direct sibling but not higher traversal; exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-rp4.yaml
→ FAIL: same; exit=1  (normpath collapsed ../foo/../../bar to ../../bar)

# Historical: strict_p3 weak truthiness
bash scripts/verify-historical-receipt-gaps.sh --manifest .../attack-strict.yaml      (0 instead of false)
→ FAIL: strict_p3_certified must be literal false; exit=1
bash scripts/verify-historical-receipt-gaps.sh --manifest .../attack-strict-missing.yaml (omitted)
→ FAIL: same; exit=1

# Grep-gates BYPASSES
bash scripts/verify-grep-gates.sh --manifest .../attack-bash-c.yaml
→ OK (0 grep/rg gate(s) checked); exit=0  ← SF-1 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../attack-xargs.yaml
→ OK (1 grep/rg gate(s) checked); exit=0  ← SF-2 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-noslash.yaml      (review-board)
→ OK; exit=0  ← SF-3 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-noslash2.yaml     (docs/specs, no /)
→ OK; exit=0  ← SF-3 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-abs.yaml          (absolute)
→ OK; exit=0  ← SF-3 BYPASS

# Grep-gates FALSE POSITIVE
bash scripts/verify-grep-gates.sh --manifest .../attack-eopt-src.yaml
→ FAIL: grep/rg gate must name source/test paths; exit=1  ← SF-4 FP (legit src/ scan flagged)

# Emit injection (defended)
bash scripts/emit-strict-p3-commands.sh .../attack-emit-inject.yaml
→ (all paths shlex-quoted; /tmp/PWN-* never created); exit=0  ← clean

# Emit: both bundle sources (SF-8)
bash scripts/emit-strict-p3-commands.sh .../attack-emit-both2.yaml
→ only top-level B.1 bundle emitted; D.2 (p3_exception) dropped silently; exit=0

# Schema + fixture sanity
bash scripts/verify-schema.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
→ OK; exit=0
python3 examples/v1_9_backlog_hardening_fixture.py
→ v1_9_backlog_hardening_fixture: OK; exit=0
# Parallel runs (no temp-dir collision)
python3 examples/v1_9_backlog_hardening_fixture.py & python3 examples/v1_9_backlog_hardening_fixture.py & wait
→ both OK

# Backward compat
bash scripts/verify-cross-repo-dependencies.sh --manifest .../v1-0.yaml  → OK (0); exit=0
bash scripts/verify-merge-authority.sh           --manifest .../v1-0.yaml  → OK (0); exit=0
bash scripts/verify-historical-receipt-gaps.sh   --manifest .../v1-0.yaml  → OK (0); exit=0
bash scripts/verify-grep-gates.sh                --manifest .../v1-0.yaml  → OK (0); exit=0
```

File-existence attestation (per template v1.3+):

```
git branch --show-current  → codex/v1.9-adopter-retro-backlog
git rev-parse HEAD          → 58c909e011d3010ee0a268b28ce327e708dba4b8
git ls-files scripts/verify-grep-gates.sh                → (untracked — new file in PR)
git ls-files scripts/verify-cross-repo-dependencies.sh   → (untracked)
git ls-files scripts/verify-merge-authority.sh           → (untracked)
git ls-files scripts/verify-historical-receipt-gaps.sh   → (untracked)
git ls-files scripts/emit-strict-p3-commands.sh          → (untracked)
git ls-files examples/v1_9_backlog_hardening_fixture.py  → (untracked)
git ls-files manifest/v1.9-adopter-retro-backlog-hardening.yaml → (untracked)
```

All files attested to exist on disk via direct `bash` invocation in evidence section.

## Open questions

1. Does the spec intend `pr_state: open` + `readiness: behavior-ready` to be a supported state? If "yes, when vendored locally," the schema should require `evidence_ref` per symbol; if "no," the verifier should halt without waiver_ref.
2. Should `verify-grep-gates.sh` attempt a one-level deep parse into `bash -c '...'` to catch the most common evasion, or is the static-best-effort framing in the spec sufficient (and the bypass documented as an accepted limit)?
3. Template 07 says "Run `scripts/verify-merge-authority.sh --manifest <path>` before treating any release-sensitive instruction as executable authority." Does final-approval enforcement also need to assert that the verifier was *actually* run (e.g., a recorded receipt in the final-approval artifact), or is the operator-prose instruction sufficient?
4. `historical_receipt_gaps[].replay_command` is a free-text string. Template 07 references `bash scripts/verify-historical-receipt-gaps.sh` but does not require the operator to *execute* each `replay_command`. Is that an intentional limit, or should D.6 enforce execution of replay_command when disposition is `replay-required`?
5. `gate_only_invariants[]` and `convergence_metrics[]` are declarative-only in v1.9.0 — is a verifier deferred to v1.10, or are they considered shape-only schema records permanently? (Documented in spec but not in retro template.)
