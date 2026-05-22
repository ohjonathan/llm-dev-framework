---
id: v1-9-adopter-retro-backlog-hardening-D.2-r2-claude-opus-adversarial
deliverable_id: v1-9-adopter-retro-backlog-hardening
phase: D.2
role: adversarial
family: claude-opus
round: 2
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — v1.9 Adopter-Retro Backlog Hardening (D.2, round 2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-22
**PR:** #23 @ 0ab9cdf6
**Cross-provider gate:** PASS (author=codex, reviewer=claude-opus)
**Prior verdict:** review-board/v1-9-adopter-retro-backlog-hardening-D.2-claude-opus-adversarial.md
**Template:** templates/05-review-board-adversarial.md
**Lens:** How does this fail?

## Verdict

**APPROVE-WITH-FIXES.**

All ten R1 exploits are FIXED (10/10) on the same payloads. The grep-gate rewrite,
`verify-cross-repo-dependencies.sh` `open` halt, `verify-merge-authority.sh` forbidden-list
expansion, and the dual-emit logic in `emit-strict-p3-commands.sh` all close the documented
R1 surface cleanly. Round-1 should-fix items SF-1 through SF-8 are now blocked by the new
code. However, the rewrite introduces three **new** bypasses on the same invariant the R1
exploits attacked ("grep-gate forbidden-token scans must not target narrative artifacts"):
`docs/./specs/` dot-segment is not normalized, `(grep ... docs/specs/)` subshell wrap is
not recognized, and `find docs/specs -exec grep ... {} +` is not in the bypass-wrapper
regex. The new `verify-v1-9-metadata.sh` enforces gate-only invariant anchoring by raw
substring across the entire gate row haystack, so a 1-character invariant `id` like `"G"`
trivially anchors against any gate-row id containing a `g`; the same script accepts
`count: 0` even though the schema rejects it (schema-vs-verifier drift); and the
closeout-proof check is satisfied by a single gate row that bag-of-words contains all three
mandated keywords. The merge-authority forbidden-list re-uses `authority.get(name)` which
treats `pr_number: 0` and `pr_number: false` as falsy, so the very payload R1 SF-7 reported
is bypassable in a sibling shape. None of these are blockers under the same discipline R1
applied (the v1.9 manifest under review declares no metadata that trips them, no operator
would intentionally use `pr_number: 0`, and the grep-gate linter is documented as static
best-effort), but they are all directly produced by the fix commit and deserve a follow-up
slice. The hardening is real and the bulk of the R1 surface is closed; this is harden, not
paper-over, but the new code re-opens one new bypass class in each of the four touched
verifiers.

## R1 exploit re-test results

| R1 ID | Title | R1 repro (command/manifest) | New exit code | Status |
| --- | --- | --- | --- | --- |
| SF-1 | grep-gate bypass via `bash -c '…'` wrapper | `command: "bash -c 'grep -rE FORBIDDEN_TOKEN docs/specs/'"` | 1 (FAIL: "hides a narrative scan behind shell wrapping or xargs") | **FIXED** |
| SF-2 | pipe `find docs/specs \| xargs grep` bypass | `find docs/specs -type f -print0 \| xargs -0 grep -E FORBIDDEN_TOKEN` | 1 (FAIL: same diagnostic) | **FIXED** |
| SF-3a | narrative path without trailing slash, `review-board` | `grep -rE FORBIDDEN_TOKEN review-board` | 1 (FAIL: "scans narrative artifact path(s): review-board") | **FIXED** |
| SF-3b | narrative path without trailing slash, `docs/specs` | `grep -rE FORBIDDEN_TOKEN docs/specs` | 1 (FAIL: "scans narrative artifact path(s): docs/specs") | **FIXED** |
| SF-3c | absolute narrative path | `grep -rE FORBIDDEN_TOKEN /Users/.../docs/specs/` | 1 (FAIL: "scans narrative artifact path(s): /Users/.../docs/specs/") | **FIXED** |
| SF-4 | `-e PATTERN` consumes only path → false-positive on legit `src/` | `grep -r -e FORBIDDEN src/` | 0 (OK, 1 checked) | **FIXED** (false-positive no longer fires) |
| n/a | equals-form `rg --glob='*.md' … docs/specs` (R1 mentioned bypass class) | `rg --glob='*.md' FORBIDDEN_TOKEN docs/specs` | 1 (FAIL: "scans narrative artifact path(s): docs/specs") | **FIXED** |
| SF-5 | cross-repo verifier `AttributeError` on list-of-strings input | `cross_repo_dependencies: ["just-a-string"]` | 1 (FAIL: clean "cross_repo_dependencies[1] must be an object") | **FIXED** |
| SF-6 | open + behavior-ready accepted silently | `pr_state: open, readiness: behavior-ready, requires_behavior_ready: true` | 1 (FAIL: "pr_state=open requires waiver_ref before Phase A can proceed") | **FIXED** |
| SF-? | cross-repo `bad_relpath` allows `../../sibling` | `repo_path: ../../sibling` | 1 (FAIL: "may name only the current repo or one direct sibling checkout, not higher traversal") | **FIXED** |
| SF-7 | `recommendation_only` + `pr_number` accepted | `mode: recommendation_only, pr_number: 23` | 1 (FAIL: "remove pr_number") | **FIXED** |
| SF-8 | emit-strict-p3 drops `p3_exception.required_dispatch_bundles[]` when top populated | top + p3_exception both populated | 0 (both sections emitted with NOTE header) | **FIXED** |

Retest tally: **FIXED 12 / STILL-EXPLOITABLE 0 / PARTIALLY-FIXED 0 / REGRESSED 0.**

## Fresh attack-surface derivation (on new code)

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| `verify-grep-gates.sh` dot-segment path obfuscation in narrative prefix | Yes | direct-run: `grep -rE FORBIDDEN_TOKEN docs/./specs/` | **NEW BYPASS** — `normalize_target` does not run `posixpath.normpath`; result is `docs/./specs` which does not match any prefix; exit 0 (OK, 1 checked). |
| `verify-grep-gates.sh` subshell wrap `(grep …)` | Yes | direct-run: `command: "(grep -rE FORBIDDEN_TOKEN docs/specs/)"` | **NEW BYPASS** — `shlex.split` fuses `(grep` into a single token; base != `grep`/`rg`; `has_nested_or_xargs_bypass` requires `bash\|sh\|zsh -c` regex or `xargs ... grep` regex, both miss the subshell form. exit 0 (OK, 0 checked). |
| `verify-grep-gates.sh` `find -exec grep` evasion | Yes | direct-run: `find docs/specs -type f -exec grep -E FORBIDDEN_TOKEN {} +` | **NEW BYPASS** — `xargs` regex does not match `find -exec grep`; `grep_invocations` finds a grep but its targets are `{}` and `+` after slicing, neither narrative; exit 0 (OK, 1 checked). |
| `verify-grep-gates.sh` `git grep -- docs/specs/` | Yes | direct-run: `git grep -E FORBIDDEN_TOKEN -- docs/specs/` | **REJECTED** — argv contains the path; `grep_invocations` finds `grep` and the `--` separator surfaces `docs/specs/` as a positional after-double-dash; exit 1 (FAIL). |
| `verify-grep-gates.sh` legitimate `bash -c 'grep … src/'` (no narrative path) | Yes | direct-run: `bash -c 'grep -rE FORBIDDEN_TOKEN src/'` | **PASS-AS-NOT-CHECKED** — verifier exits 0 with `0 grep/rg gate(s) checked` (the inner grep is opaque to token parsing, but no narrative path is mentioned so no failure). Cosmetic: the gate is silently skipped rather than checked. |
| `verify-grep-gates.sh` legit `grep -r --include='*.py' FORBIDDEN_TOKEN src/` | Yes | direct-run | **PASS** correctly (1 checked). |
| `verify-grep-gates.sh` legit multi-target `grep -rE FORBIDDEN_TOKEN src/ tests/` | Yes | direct-run | **PASS** correctly. |
| `verify-grep-gates.sh` pattern mentions `docs/specs/` but path is `src/` | Yes | direct-run: `grep -rE 'docs/specs/spec.md' src/` | **PASS** correctly (1 checked). |
| `verify-grep-gates.sh` prefix-collision `docs/specs-archive/`, `manifest-tests/` | Yes | direct-run: two payloads | **PASS** correctly (not classified as narrative, exit 0). After fix changed prefixes to no-trailing-slash strings, `clean.startswith(prefix + "/")` and exact-match correctly avoid false positives. |
| `verify-v1-9-metadata.sh` substring-anchor for `gate_only_invariants[].id` | Yes | direct-run: full fixture-shaped manifest with `id: "G"` and a gate row `id: G-cardinality-1` | **NEW WEAKNESS** — `invariant_id.lower() in haystack` matches `"g"` inside `"g-cardinality-1"`; schema+metadata both exit 0 even though the invariant `G` is not actually anchored by intent. Substring vs token-boundary bug. |
| `verify-v1-9-metadata.sh` `closeout-proof` keyword-cheese | Yes | direct-run: one gate row whose description is `"proof reconciliation product-code"` | **NEW WEAKNESS** — `contains_any` is OR over haystacks; a single junk gate row containing the three magic keywords satisfies all three required gates; exit 0 (OK, 1 checked). |
| `verify-v1-9-metadata.sh` schema-vs-verifier drift on `count: 0` | Yes | direct-run: `convergence_metrics: [{cluster:"t", count:0, families:[]}]` | **DRIFT** — schema requires `minimum: 1`, schema-verify exits 1; `verify-v1-9-metadata.sh` exits 0. If only the metadata verifier runs (e.g. quick gate), the constraint is silently bypassed. |
| `verify-v1-9-metadata.sh` `count: true` (Python `isinstance(True, int)`) | Yes | direct-run | **DRIFT** — schema's `type: integer` rejects booleans (with strict yaml parser this varies); script accepts because `isinstance(True, int)` is True. Cosmetic. |
| `verify-merge-authority.sh` `pr_number: 0` under recommendation_only | Yes | direct-run: `merge_authority: {mode: recommendation_only, pr_number: 0}` | **NEW WEAKNESS** — forbidden-list test uses `authority.get(name)` (truthiness); `0` and `false` are falsy and slip past, even though the field is *set*. Same shape as R1 SF-7 in spirit. |
| `verify-merge-authority.sh` `pr_number: false` under recommendation_only | Yes | direct-run | **NEW WEAKNESS** — same root cause as `0`. exit 0. |
| `verify-merge-authority.sh` legit explicit_action_grant with pr_number | Yes | direct-run | **PASS** correctly. |
| `verify-merge-authority.sh` operator_spot_check with pr_number | Yes | direct-run | **CORRECTLY REJECTED** (truthy integer). |
| `verify-cross-repo-dependencies.sh` open + waiver_ref | Yes | direct-run: `pr_state: open, waiver_ref: "spec#waiver-1"` | **CORRECT PASS** — waiver short-circuits the new open halt as intended. |
| `verify-cross-repo-dependencies.sh` `repo_path: 12345` (non-string) | Yes | direct-run | **CORRECTLY REJECTED** (`bad_relpath` checks `isinstance(value, str)`). |
| `verify-cross-repo-dependencies.sh` `../sibling/sub/dir` (deeper than one direct sibling) | Yes | direct-run | **CORRECTLY REJECTED** — new `if normalized.startswith("../") ... "/" in sibling` halts. |
| `emit-strict-p3-commands.sh` duplicate bundles in both top and p3_exception | Yes | direct-run: identical bundle phase/intent/result in both lists | **NO DEDUPE** — emits the same `bash scripts/verify-family-dispatch.sh ...` line twice with different section headers. Cosmetic noise; could confuse operators or double-count runs. |
| `emit-strict-p3-commands.sh` empty bundle arrays (`[]` for both) | Yes | direct-run | **OK** — emits only the lifecycle + missing-final-approval comment; no warning emitted. |
| `emit-strict-p3-commands.sh` only `p3_exception` bundles populated | Yes | direct-run | **OK** — emits only warning-only section, lifecycle, missing-final-approval; does *not* mark warning-only without certifying strict-P3 (a stricter check would refuse to emit any `verify-family-dispatch.sh` without a strict-P3 anchor). |
| Backward compat v1.0.0 minimal manifest against all four new verifiers + new metadata verifier | Yes | direct-run: empty manifest | **OK** across all five scripts (0 checked, exit 0). |
| Parallel fixture runs (race / temp-dir collision) | Yes | direct-run: two `python3 examples/v1_9_backlog_hardening_fixture.py` concurrently | **OK** — both exit 0; `tempfile.TemporaryDirectory()` is per-process and independent. |
| Full `bash scripts/verify-all.sh` (regression sweep) | Yes | direct-run | **OK** — entire suite green at HEAD. |
| Schema check on fixture-shaped manifest with `gate_only_invariants[].id == "G"` | Yes | direct-run | **PASS** — schema does not validate cross-field anchoring; only `verify-v1-9-metadata.sh` does, and the substring weakness above renders the check effectively inert. |

## Findings

### Blockers (require repro + observed + expected + invariant)

*None.* Same reasoning as R1: every reproduced bypass either (a) relies on operator
intent that no honest manifest would adopt (e.g., `pr_number: 0` or an invariant `id: G`),
or (b) bypasses a linter that the spec explicitly frames as static / best-effort and that
the PR manifest under review never tickles. No reproduction shows the framework certifying
strict-P3 closure on a manifest that should have been halted.

### Should-fix (hypotheses with confirmed repro but below blocker bar)

1. **R2-SF-1 `verify-grep-gates.sh` `docs/./specs/` dot-segment bypass (direct-run).**
   - Repro payload: `command: "grep -rE FORBIDDEN_TOKEN docs/./specs/"`, `expect: exit-nonzero`.
   - Observed: `verify-grep-gates: OK (1 grep/rg gate(s) checked)` → exit 0.
   - Expected: failure flagging narrative scan of `docs/specs/`.
   - Invariant violated: "grep-gate forbidden-token scans must not target narrative artifacts."
   - Cause: `normalize_target` strips leading `./` and trailing `/`, but does not call
     `posixpath.normpath` to collapse interior `./` segments. R1 nit-4 predicted exactly
     this; the fix did not address it.
   - Suggested action: `clean = posixpath.normpath(clean)` after the absolute-path branch.

2. **R2-SF-2 `verify-grep-gates.sh` subshell-wrap bypass (direct-run).**
   - Repro: `command: "(grep -rE FORBIDDEN_TOKEN docs/specs/)"`, `expect: exit-nonzero`.
   - Observed: `verify-grep-gates: OK (0 grep/rg gate(s) checked)` → exit 0.
   - Expected: failure (the bypass-wrapper detector should fire on subshell forms that
     mention a narrative path).
   - Invariant violated: same as R2-SF-1.
   - Cause: `has_nested_or_xargs_bypass` only matches `bash|sh|zsh -c` and
     `xargs ... grep|rg`. Subshell `(...)` forms are not in the regex. The shlex-tokenized
     `(grep` is also not recognized by `grep_invocations` (base name `(grep`).
   - Suggested action: add a regex for `\(\s*(?:grep|rg)\b` mirroring the xargs branch,
     or strip a leading `(` from each token before the `base` test.

3. **R2-SF-3 `verify-grep-gates.sh` `find … -exec grep … {} +` bypass (direct-run).**
   - Repro: `command: "find docs/specs -type f -exec grep -E FORBIDDEN_TOKEN {} +"`,
     `expect: exit-nonzero`.
   - Observed: `verify-grep-gates: OK (1 grep/rg gate(s) checked)` → exit 0.
   - Expected: failure.
   - Cause: `xargs ... grep` regex misses `find -exec grep`; the inner grep's positional
     targets after slicing are `{}` and `+`, neither of which is narrative.
   - Suggested action: when `find <narrative-prefix>` appears before an `-exec grep|rg`
     subcommand, treat the find's path argument as the effective target. Add
     `r"\bfind\s+(?:\S+\s+)*(?:-exec|-execdir)\s+(?:grep|rg)\b"` plus a parallel
     `command_mentions_narrative_path` check (already in place — just gate on the regex).

4. **R2-SF-4 `verify-v1-9-metadata.sh` substring-anchor bypass for gate_only_invariants
   (direct-run).**
   - Repro: full fixture-shaped manifest with `gate_only_invariants: [{id: "G", …}]` and
     any gate row whose id, category, description, or command contains a `g` (e.g., the
     `G-cardinality-1` row in the fixture). `verify-schema.sh` and `verify-v1-9-metadata.sh`
     both exit 0.
   - Observed: `verify-v1-9-metadata: OK (2 metadata item(s) checked)` → exit 0.
   - Expected: failure; the invariant id should be referenced as a token, not as a
     substring of an unrelated symbol.
   - Cause: line 100, `invariant_id.lower() in haystack` is a raw `in` substring test.
   - Suggested action: split haystack on `re.split(r"[\W_]+", haystack)` and test
     `invariant_id.lower() in tokens`, OR require an explicit `\b<id>\b` match,
     OR enforce a minimum invariant-id length (e.g., 4 characters).

5. **R2-SF-5 `verify-v1-9-metadata.sh` closeout-proof keyword-cheese (direct-run).**
   - Repro: `deliverable_type: closeout-proof` + a single gate row with
     `description: "proof reconciliation product-code"`. `verify-v1-9-metadata: OK
     (1 metadata item(s) checked)` → exit 0.
   - Expected: failure (or at least: require three *distinct* rows, one per keyword).
   - Cause: `contains_any` is OR over the union of all haystacks. A single row that
     contains all three magic words satisfies all three requirements simultaneously.
   - Suggested action: track per-keyword the row that satisfied it and refuse if the same
     row satisfies more than one of the three required gates, or require three distinct
     `gate_prerequisites[].id`s.

6. **R2-SF-6 `verify-v1-9-metadata.sh` schema-vs-script drift on `count: 0` (direct-run).**
   - Repro: `convergence_metrics: [{cluster: "t", count: 0, families: [], disposition: "x"}]`.
     `verify-schema.sh` exits 1 ("0 is less than the minimum of 1"); `verify-v1-9-metadata.sh`
     exits 0.
   - Observed: silent drift.
   - Expected: scripts and schema agree.
   - Suggested action: add `if count < 1: failures.append(...)`.

7. **R2-SF-7 `verify-merge-authority.sh` falsy-`pr_number` re-introduces SF-7 in disguise
   (direct-run).**
   - Repro: `merge_authority: {mode: recommendation_only, pr_number: 0}` or
     `{mode: recommendation_only, pr_number: false}`. exit 0 in both.
   - Expected: failure (the field is set; the mode forbids it).
   - Cause: line 78–79 forbidden-list comprehension uses `authority.get(name)` (truthiness),
     which is falsy for `0`, `False`, `""`, `[]`. The fix correctly added `pr_number` to
     the forbidden set but kept the falsy-aware membership test.
   - Suggested action: replace `authority.get(name)` with
     `name in authority and authority.get(name) not in (None, "")`. The same fix protects
     `authorized_action: ""`, `merge_method: ""`, `authority_grant_ref: ""` from the same
     class.

8. **R2-SF-8 `emit-strict-p3-commands.sh` does not de-duplicate identical bundles across
   top and p3_exception (direct-run).**
   - Repro: same `(phase, intent_path, result_path)` triple in both lists.
   - Observed: both sections emit the same `bash scripts/verify-family-dispatch.sh …` line.
   - Expected: emit once, or warn that the duplicate is suspicious (a strict-P3 bundle
     declared as warning-only is contradictory).
   - Suggested action: hash each `(intent, result)` pair and emit a `# WARN: duplicate
     bundle …` line when seen in both lists.

### Nits

1. `verify-v1-9-metadata.sh` accepts `count: true` because `isinstance(True, int)` is True
   in Python. Add `isinstance(count, bool) and not isinstance(count, int)` style guard,
   or use `type(count) is int`.
2. `emit-strict-p3-commands.sh` emits `p3_exception.required_dispatch_bundles (warning-only)`
   on its own (no top-level) but does not print a header warning that strict-P3 is not
   certified. R1 noted this; no change in r2.
3. The R1 nit about `verify-grep-gates.sh` silently ignoring extra positional after
   `--manifest <path>` is still present.
4. The four scripts still re-implement the bundle / default-manifest-list block; r1 nit-5
   unchanged.

## Failure-mode analysis on new code

### verify-grep-gates.sh (rewritten)
- **FN hypotheses:**
  - `docs/./specs/` dot-segment → **NEW BYPASS** (R2-SF-1).
  - `(grep …)` subshell wrap → **NEW BYPASS** (R2-SF-2).
  - `find docs/specs -exec grep … {} +` → **NEW BYPASS** (R2-SF-3).
- **FP hypotheses:**
  - Legit `grep -r --include='*.py' FORBIDDEN_TOKEN src/` — direct-run PASS, no FP.
  - Legit `rg --glob='*.py' FORBIDDEN_TOKEN src/` — PASS.
  - Legit multi-target `grep -rE FORBIDDEN_TOKEN src/ tests/` — PASS.
  - Legit `grep -r -e FORBIDDEN src/feature/` (the R1 SF-4 false-positive) — now PASS. Fixed.
  - Pattern that *contains* a narrative-looking string but scans `src/` (e.g.,
    `grep -rE 'docs/specs/spec.md' src/`) — PASS. Good; the rewrite preserves correct FP
    behavior on patterns.
- **Bypass hypotheses:**
  - `bash -c '…'`, `xargs … grep` — fixed.
  - Narrative path without trailing slash, absolute narrative path, equals-form options —
    fixed.

### verify-cross-repo-dependencies.sh (+11)
- **FN hypotheses:** open + behavior-ready → fixed (SF-6). Open + waiver_ref → correctly
  accepted.
- **FP hypotheses:** none reproduced.
- **Bypass hypotheses:**
  - `cross_repo_dependencies: ["just-a-string"]` → fixed (clean diagnostic, no traceback).
  - `repo_path: 12345` (non-string) → correctly rejected (`bad_relpath` `isinstance` guard).
  - `../sibling/sub/dir` (deeper sibling) → correctly rejected by the new
    `if normalized.startswith("../")` branch.
  - `../../sibling` traversal → correctly rejected.

### verify-merge-authority.sh (+5)
- **FN hypotheses:**
  - `pr_number: 0` under recommendation_only → **NEW BYPASS** (R2-SF-7).
  - `pr_number: false` under recommendation_only → **NEW BYPASS** (R2-SF-7).
- **FP hypotheses:** legit `explicit_action_grant` with `pr_number` → PASS. No regression.
- **Bypass hypotheses:** `operator_spot_check` with `pr_number: 23` → correctly rejected.

### emit-strict-p3-commands.sh (+40)
- **FN hypotheses:** dropping `p3_exception.required_dispatch_bundles[]` when top populated
  → fixed (SF-8). Empty arrays in both → handled.
- **FP hypotheses:** none.
- **Bypass hypotheses:** duplicate bundles across both lists emit twice with no warning →
  **NEW NIT** (R2-SF-8). Only-p3 manifest emits warning-only commands with no certification
  guard.

### verify-v1-9-metadata.sh (new, 136 lines)
- **FN hypotheses:**
  - Substring-anchor for `gate_only_invariants[].id` → **NEW WEAKNESS** (R2-SF-4).
  - Closeout-proof keyword-cheese → **NEW WEAKNESS** (R2-SF-5).
- **FP hypotheses:** none reproduced; v1.0.0 backward-compat OK; example manifests OK.
- **Bypass hypotheses:**
  - `count: 0` accepted, schema rejects → **DRIFT** (R2-SF-6).
  - `count: true` accepted → nit.
  - YAML injection (`!!python/object`) → blocked by `yaml.safe_load`.

## Evidence

All scratch payloads in `/var/folders/6v/tzqrvzr90gv6f6wl3y4w3k440000gn/T/tmp.nOF3G38GM4/`
(via `mktemp -d`).

```
# === R1 retest results (12 / 12 fixed) ===
bash scripts/verify-grep-gates.sh --manifest .../attack-bash-c.yaml
  → FAIL: grep/rg gate hides a narrative scan behind shell wrapping or xargs; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-xargs.yaml
  → FAIL: same; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-noslash.yaml         (review-board)
  → FAIL: scans narrative artifact path(s): review-board; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-noslash2.yaml        (docs/specs)
  → FAIL: scans narrative artifact path(s): docs/specs; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-grep-abs.yaml             (absolute)
  → FAIL: scans narrative artifact path(s): /Users/.../docs/specs/; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-equals-glob.yaml          (rg --glob=...)
  → FAIL: scans narrative artifact path(s): docs/specs; exit=1
bash scripts/verify-grep-gates.sh --manifest .../attack-eopt-src.yaml             (-e PATTERN src/)
  → OK (1 grep/rg gate(s) checked); exit=0   ← FP fixed
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-open-unmerged.yaml
  → FAIL: pr_state=open requires waiver_ref before Phase A can proceed; exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-list-of-strings.yaml
  → FAIL: cross_repo_dependencies[1] must be an object; exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../attack-relpath-trav.yaml
  → FAIL: may name only the current repo or one direct sibling checkout, not higher traversal; exit=1
bash scripts/verify-merge-authority.sh --manifest .../attack-rec-pr.yaml
  → FAIL: mode=recommendation_only carries no release authority; remove pr_number; exit=1
bash scripts/emit-strict-p3-commands.sh .../attack-emit-both.yaml
  → emits both required_dispatch_bundles and p3_exception.required_dispatch_bundles
    (warning-only), with NOTE header; exit=0

# === NEW BYPASSES ===
bash scripts/verify-grep-gates.sh --manifest .../new-grep-dotdot.yaml          (docs/./specs/)
  → OK (1 grep/rg gate(s) checked); exit=0   ← R2-SF-1 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../new-grep-subshell-only.yaml   ((grep ... docs/specs/))
  → OK (0 grep/rg gate(s) checked); exit=0   ← R2-SF-2 BYPASS
bash scripts/verify-grep-gates.sh --manifest .../new-grep-find-exec.yaml       (find -exec grep)
  → OK (1 grep/rg gate(s) checked); exit=0   ← R2-SF-3 BYPASS
python3 - <<'PY'   (substring-anchor "G")
  schema exit=0, verify-v1-9-metadata exit=0   ← R2-SF-4 BYPASS
PY
bash scripts/verify-v1-9-metadata.sh --manifest .../meta-closeout-keyword-cheese.yaml
  → OK (1 metadata item(s) checked); exit=0   ← R2-SF-5 BYPASS
python3 - <<'PY'   (count: 0 vs schema)
  schema exit=1 ("0 is less than the minimum of 1"); verify-v1-9-metadata exit=0
PY                                               ← R2-SF-6 DRIFT
bash scripts/verify-merge-authority.sh --manifest .../new-merge-rec-pr-zero.yaml
  → OK (1 authority block(s) checked); exit=0   ← R2-SF-7 BYPASS (pr_number=0)
bash scripts/verify-merge-authority.sh --manifest .../new-merge-rec-pr-false.yaml
  → OK (1 authority block(s) checked); exit=0   ← R2-SF-7 BYPASS (pr_number=false)
bash scripts/emit-strict-p3-commands.sh .../emit-dup-bundles.yaml
  → emits the same verify-family-dispatch.sh line twice, no dedupe warning; exit=0
                                                  ← R2-SF-8 NIT

# === SANITY / BACKWARD COMPAT ===
bash scripts/verify-grep-gates.sh --manifest .../new-grep-quoted-prefix.yaml   (quoted "docs/specs/")
  → FAIL: scans narrative artifact path(s): docs/specs/; exit=1
bash scripts/verify-grep-gates.sh --manifest .../new-grep-source-tree.yaml     (3 legit src/ scans)
  → OK (3 grep/rg gate(s) checked); exit=0
bash scripts/verify-grep-gates.sh --manifest .../new-grep-manifest-mention.yaml (pattern looks narrative, path is src/)
  → OK (1 grep/rg gate(s) checked); exit=0
bash scripts/verify-grep-gates.sh --manifest .../new-grep-shell-c-but-src.yaml (bash -c 'grep ... src/')
  → OK (0 grep/rg gate(s) checked); exit=0   (silent skip; cosmetic)
bash scripts/verify-grep-gates.sh --manifest .../new-grep-nested-evasion.yaml  (env/timeout/subshell)
  → FAIL on env & timeout (grep token survives split); subshell-only verified separately as bypass; exit=1
bash scripts/verify-grep-gates.sh --manifest .../new-grep-git-grep.yaml        (git grep -- docs/specs/)
  → FAIL: scans narrative artifact path(s): docs/specs/; exit=1   (positional surfaced)
bash scripts/verify-grep-gates.sh --manifest .../new-grep-prefix-collision.yaml (docs/specs-archive, manifest-tests)
  → OK (2 grep/rg gate(s) checked); exit=0
bash scripts/verify-grep-gates.sh --manifest .../new-grep-dashdash.yaml         (-- as separator)
  → FAIL on bad-double-dash (docs/specs/), PASS on legit-double-dash (src/); exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../new-cross-open-waiver.yaml
  → OK (1 dependencies checked); exit=0      (waiver short-circuits open halt; intended)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../new-cross-bad-rel-types.yaml
  → FAIL: must be a non-empty repo-relative path; exit=1
bash scripts/verify-cross-repo-dependencies.sh --manifest .../new-cross-sibling-deep.yaml
  → FAIL: may name only one direct sibling checkout, e.g. ../ontology-engine; exit=1
bash scripts/verify-merge-authority.sh --manifest .../new-merge-eag-with-pr.yaml
  → OK (1 authority block(s) checked); exit=0
bash scripts/verify-merge-authority.sh --manifest .../new-merge-spot-pr.yaml
  → FAIL: mode=operator_spot_check carries no release authority; remove pr_number; exit=1
bash scripts/emit-strict-p3-commands.sh .../emit-no-bundles.yaml
  → emits only lifecycle + missing-final-approval comment; exit=0
bash scripts/emit-strict-p3-commands.sh .../emit-empty-bundles.yaml
  → same as no-bundles; exit=0
bash scripts/emit-strict-p3-commands.sh .../emit-only-p3.yaml
  → emits warning-only section + lifecycle + missing-final-approval; exit=0
bash scripts/verify-v1-9-metadata.sh --manifest .../v1-0-minimal.yaml
  → OK (0 metadata item(s) checked); exit=0      (backward-compat clean)
bash scripts/verify-cross-repo-dependencies.sh --manifest .../v1-0-minimal.yaml  → OK (0); exit=0
bash scripts/verify-merge-authority.sh           --manifest .../v1-0-minimal.yaml  → OK (0); exit=0
bash scripts/verify-grep-gates.sh                --manifest .../v1-0-minimal.yaml  → OK (0); exit=0
bash scripts/verify-v1-9-metadata.sh
  → OK (0 metadata item(s) checked) on bundled examples; exit=0
bash scripts/verify-v1-9-metadata.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
  → OK (0 metadata item(s) checked); exit=0      (PR manifest declares no v1.9 metadata
                                                  trips, gate_only_invariants and
                                                  convergence_metrics are empty arrays)
python3 examples/v1_9_backlog_hardening_fixture.py
  → v1_9_backlog_hardening_fixture: OK; exit=0
python3 examples/v1_9_backlog_hardening_fixture.py & python3 examples/v1_9_backlog_hardening_fixture.py & wait
  → both OK
bash scripts/verify-all.sh
  → verify-all: PASSED; exit=0
```

File-existence attestation (per template v1.3+):

```
git branch --show-current                                       → codex/v1.9-adopter-retro-backlog
git rev-parse HEAD                                              → 0ab9cdf6...
ls scripts/verify-grep-gates.sh                                 → present
ls scripts/verify-cross-repo-dependencies.sh                    → present
ls scripts/verify-merge-authority.sh                            → present
ls scripts/verify-historical-receipt-gaps.sh                    → present
ls scripts/verify-v1-9-metadata.sh                              → present (new in 0ab9cdf6)
ls scripts/emit-strict-p3-commands.sh                           → present
ls examples/v1_9_backlog_hardening_fixture.py                   → present
ls manifest/v1.9-adopter-retro-backlog-hardening.yaml           → present
```

## Open questions

1. Is the substring vs token-boundary check on `gate_only_invariants[].id` deliberate
   (allowing operators to anchor by partial reference, e.g. invariant `RBAC` matched by
   gate description "the rbac-policy gate")? Or should the spec require a `references:`
   list per invariant that names the exact `gate_prerequisites[].id`s anchoring it?

2. Should `verify-v1-9-metadata.sh` and the schema agree on `convergence_metrics.count`
   minimum? Setting the script to `< 1 → fail` would close R2-SF-6 without changing the
   schema.

3. Should `closeout-proof` enforcement require *three distinct* `gate_prerequisites[].id`s
   covering the three magic categories, or is the keyword-cheese surface acceptable as a
   minimum-shape check with the spec carrying the strictness?

4. Should `verify-merge-authority.sh` treat field-presence (`name in authority`) rather
   than field-truthiness as the trigger for the forbidden list? Doing so closes R2-SF-7
   and protects empty-string variants of the other fields too.

5. The `bash -c 'grep ... src/'` legit case silently exits 0 with `0 checked` rather than
   being recognized as a gate at all. Should the linter count it as checked (and warn that
   it could not introspect the inner command)?

6. Should there be a deduplication pass in `emit-strict-p3-commands.sh` when the same
   bundle appears in both strict and warning-only lists, and should that be a hard error
   (a single bundle cannot be both certifying and warning-only)?
