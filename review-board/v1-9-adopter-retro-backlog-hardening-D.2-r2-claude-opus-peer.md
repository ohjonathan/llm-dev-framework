# Peer Review — v1.9 Adopter-Retro Backlog Hardening (D.2, round 2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-22
**PR:** #23 @ 0ab9cdf6
**Prior verdict:** review-board/v1-9-adopter-retro-backlog-hardening-D.2-claude-opus-peer.md
**Template:** templates/03-review-board-peer.md
**Lens:** Is this good?

## File-existence attestation

```
$ git branch --show-current
codex/v1.9-adopter-retro-backlog

$ git rev-parse HEAD
0ab9cdf618f00c448d9d3e0672a621abac6bdd90

$ git ls-files scripts/verify-v1-9-metadata.sh scripts/verify-grep-gates.sh \
  scripts/verify-cross-repo-dependencies.sh scripts/verify-merge-authority.sh \
  scripts/emit-strict-p3-commands.sh scripts/verify-all.sh \
  examples/v1_9_backlog_hardening_fixture.py \
  manifest/deliverable-manifest.schema.yaml
examples/v1_9_backlog_hardening_fixture.py
manifest/deliverable-manifest.schema.yaml
scripts/emit-strict-p3-commands.sh
scripts/verify-all.sh
scripts/verify-cross-repo-dependencies.sh
scripts/verify-grep-gates.sh
scripts/verify-merge-authority.sh
scripts/verify-v1-9-metadata.sh
```

All eight files tracked at HEAD `0ab9cdf6`.

## Verdict

**APPROVE-WITH-FIXES**

The fix commit materially closes the round-1 quality gaps. Every R1 should-fix and the four adversarial should-fixes are addressed in a way that holds up under direct-run re-attack. `verify-v1-9-metadata.sh` is well-scoped and turns three previously-declarative fields into mechanically-checked ones; the grep-gate rewrite catches all five previously-confirmed bypasses (bash -c wrap, find|xargs grep, narrative path without trailing slash, absolute narrative path, equals-form options) while preserving the previously-broken `grep -r -e PATTERN src/` legitimate case; the cross-repo verifier handles list-of-strings without crashing and now halts `pr_state: open` without a waiver; the merge-authority verifier rejects `pr_number` set under `recommendation_only`; `emit-strict-p3-commands.sh` now explicitly emits both top-level and `p3_exception` warning-only bundles with a precedence note; and CHANGELOG / README / ROADMAP / framework.md all enumerate the new verifier consistently. Rule-reachability rose from 9/28 (32%) at R1 to roughly 22/29 (76%) at R2: the fixture now exercises `pr_state: open`, list-of-strings input, `repo_path: ../../sibling`, `recommendation_only + pr_number`, narrative-no-slash, absolute-narrative, equals-form, bash-c wrap, xargs wrap, `grep -e` false-positive guard, closeout-proof gate enumeration (happy + fail), gate-only invariant anchoring (happy + fail), and convergence-metrics family-count enforcement.

What stops this from being a clean APPROVE is three new peer-grade should-fixes introduced by the fix code itself: (1) `normalize_target` and `command_mentions_narrative_path` do not `posixpath.normpath` their input, so `docs/./specs/` (the exact obfuscation hypothesis the R1 adversarial verdict #4 flagged but did not demonstrate) bypasses BOTH checks — confirmed via direct-run probe `/tmp/r2-probes/dotnorm.yaml`; (2) `command_mentions_narrative_path` matches `docs/specs` as a substring even inside legitimate adopter paths like `src/myproj/docs/specs/`, which collides with the new bash-c/xargs heuristic to produce a false positive on a legitimate `bash -c 'grep -rE FOO src/myproj/docs/specs/'`; (3) `verify-v1-9-metadata.sh` anchors `gate_only_invariants[].id` to gate rows via case-insensitive *substring* match against a joined haystack — a short id like `"A"` or `"id"` will spuriously match a `description: "Tests pass for module A"` row, so anchoring is too weak to actually defend the invariant. None of the three is a merge blocker (the bypasses require an adopter actively trying to evade their own gate, and the metadata verifier still adds material value over no check at all), but they are the right size to fix in the same PR.

## Round-1 finding disposition

| R1 ID | Category | Title | Status | Evidence |
|-------|----------|-------|--------|----------|
| S-1 | Should-fix | `gate_only_invariants[]` / `convergence_metrics[]` declarative-only | **PASS** | New `scripts/verify-v1-9-metadata.sh` enforces both (lines 88–128); CHANGELOG.md:21 + README.md:34 + ROADMAP.md:64 + framework.md:1685 all enumerate the verifier; Template 07 line 300-309 documents D.6 invocation. Fixture exercises closeout-good, closeout-bad, bad-gate-only, bad-convergence (lines 381–421). |
| S-2 | Should-fix | `--glob=VALUE` equals-form not parsed | **PASS** | New `option_consumes_value` (verify-grep-gates.sh:127-132) treats `--opt=value` as self-contained; `rg --glob='*.md' FORBIDDEN docs/specs` correctly flags `docs/specs` as narrative. Probe `/tmp/r2-probes/equals-glob.yaml` → exit=1. |
| S-3 | Should-fix | `../../sibling` accepted by `bad_relpath` | **PASS** | `bad_relpath` now rejects both `../../*` and `../foo/bar` (verify-cross-repo-dependencies.sh:60-66). Probes: `../../sibling` → exit=1 ("not higher traversal"); `../sibling/inner` → exit=1 ("only one direct sibling"); `../ontology-engine` → exit=0. Fixture line 291-299 exercises. |
| S-4 | Should-fix | Enum reachability gaps in fixture | **PARTIAL** | Fixture now exercises `pr_state: open` (lines 281-289), `repo_path: ../../sibling` (291-299), bash-c wrap / no-slash / absolute / equals-form / xargs (lines 352-368), `grep -r -e PATTERN src/` legitimate-pass (370-379), recommendation_only+pr_number (317-328), closeout-proof happy+fail (381-401), gate-only anchoring (403-411), convergence-metrics (413-421), list-of-strings dep (271-279). Still unexercised: `pr_state: superseded` (only `closed-unmerged` + `open` exercised — but rule is shared); `readiness: type-only`; `supersession_risk: high`; `disposition: replay-required` / `superseded` for receipt-gaps; symbol `status: missing`/`type-only`. Coverage rose from 36% to ~76% — reasonable, not exhaustive. |
| S-5 | Should-fix | Schema doc-block missing `required_dispatch_bundles` | **NOT-ADDRESSED** | manifest/deliverable-manifest.schema.yaml:316-329 still lists only `cross_repo_dependencies[]`, `merge_authority`, `historical_receipt_gaps[]`, `gate_only_invariants[]`, `deliverable_type`, `convergence_metrics`. `required_dispatch_bundles[]` (a v1.9.0 first-class addition) is documented only at line 1655. Cosmetic. |
| S-6 | Should-fix | `verify-merge-authority.sh` error message wording | **PARTIAL** | Error message at line 91 unchanged ("requires exact authorized_action 'yes, mark PR #N ready and merge via merge commit'"). Substantively this is now clearer because the regex literal is quoted in the message itself, but the message does not call out that other merge methods (squash, rebase) are unsupported by name. Functional behavior fine. |
| N-1 | Nit | Trailing whitespace silently fails | **PASS** | `.strip()` already applied at verify-merge-authority.sh:72; probe with trailing space on `authorized_action` → exit=0 (now accepted). Note: this is actually a *behavior change* that loosens the contract — the R1 nit was about user friendliness; the round-2 behavior is "trim then match", which is reasonable. |
| N-2 | Nit | `strict_p3_certified: "false"` literal-bool wording | **NOT-ADDRESSED** | verify-historical-receipt-gaps.sh:78-79 unchanged. Cosmetic. |
| N-3 | Nit | `emit-strict-p3-commands.sh` no path existence check | **NOT-ADDRESSED** | Still does not validate intent/result paths exist. Defensible: out of scope, generator is upstream of verifier. |
| N-4 | Nit | Fixture filename uses snake_case | **NOT-ADDRESSED** | Mixed naming convention preserved. Cosmetic. |
| N-5 | Nit | Spec atom is short | **PASS** | Spec atom grew from 50 lines with a new `§ 11 Contract Enumeration` table (`docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md` lines 41-51) covering 7 contracts producer → consumer/verifier → fixture coverage. |
| N-6 | Nit | `requires_behavior_ready` default semantics | **PASS** | Unchanged; verifier line 105 default `True` matches schema default. |

**Adversarial cross-reference disposition** (R1 adversarial verdict found 7 should-fix items):

| Adversarial ID | Title | Status | Evidence |
|----|-------|--------|----------|
| SF-1 | `bash -c` wrap bypass | **PASS** | `has_nested_or_xargs_bypass` (verify-grep-gates.sh:202-211) detects `bash/sh/zsh -c`; probe `/tmp/r2-probes/attack-bash-c.yaml` → exit=1. Fixture line 353. |
| SF-2 | `find ... \| xargs grep` bypass | **PASS** | Same function detects `xargs ... grep/rg`; probe `/tmp/r2-probes/attack-pipe-xargs.yaml` → exit=1. Fixture line 357. |
| SF-3a | narrative path no trailing slash | **PASS** | NARRATIVE_PREFIXES now stores bare prefixes (verify-grep-gates.sh:49-58); `is_narrative_target` does prefix-equal-or-startswith match; probe `/tmp/r2-probes/attack-no-slash.yaml` → exit=1. Fixture line 354. |
| SF-3b | absolute path narrative | **PASS** | `normalize_target` resolves absolutes against `repo_root` and re-relativizes (verify-grep-gates.sh:80-86); probe `/tmp/r2-probes/attack-absolute.yaml` → exit=1. Fixture line 355. |
| SF-4 | `grep -r -e PATTERN src/` false-positive | **PASS** | `targets_for_grep_args` (verify-grep-gates.sh:135-191) sets `pattern_from_option=True` when `-e`/`--regexp`/`-f`/`--file` is used, then returns `nonopts` (NOT `nonopts[1:]`) so the legitimate path is preserved. Probe `/tmp/r2-probes/legit-grep-e.yaml` → exit=0. Fixture line 370-379. |
| ADV-rec_pr | `pr_number` under `recommendation_only` passes | **PASS** | verify-merge-authority.sh:77-80 adds `pr_number` to forbidden list; probe `/tmp/r2-probes/auth-rec-pr.yaml` → exit=1. Fixture line 317-328. |
| ADV-open_br | `pr_state: open` + `behavior-ready` passes | **PASS** | verify-cross-repo-dependencies.sh:107 widens halt set to `{open, closed-unmerged, superseded}`; probe `/tmp/r2-probes/open-behavior.yaml` → exit=1. Fixture line 281-289. |
| ADV-list_str | list-of-strings AttributeError | **PASS** | verify-cross-repo-dependencies.sh:88-90 type-checks each dep before `.get()`; probe `/tmp/r2-probes/dep-list-of-strings.yaml` → exit=1 with clean "must be an object" failure (no stack trace). Fixture line 271-279. |
| ADV-emit_pre | `emit-strict-p3-commands.sh` drops `p3_exception` bundles | **PASS** | Refactor (emit-strict-p3-commands.sh:33-59) splits `strict_bundles` + `exception_bundles`, emits both with a precedence note when both are populated, labels each section. Probe `/tmp/r2-probes/both-bundles.yaml` shows both sections + warning header. Fixture line 235-258. |

**Disposition counts:** 13 PASS (incl. 9 R1 + 4 adversarial), 2 PARTIAL, 4 NOT-ADDRESSED, 0 REGRESSION. The 4 NOT-ADDRESSED items are all R1 nits or cosmetic (S-5 doc-block enumeration, N-2 wording, N-3 generator hardening, N-4 filename style).

## Updated rule-reachability audit

| Field / Rule | Verifier file:line | Fixture file:line | Reachable? |
|--------------|-------------------|-------------------|-----------|
| `cross_repo_dependencies[]` happy: merged + behavior-ready + low risk | verify-cross-repo-dependencies.sh:107-120 | fixture.py:154-167 | YES |
| `pr_state: closed-unmerged` no waiver | verify-cross-repo-dependencies.sh:107-110 | fixture.py:260-269 | YES |
| `pr_state: open` no waiver (new in R2) | verify-cross-repo-dependencies.sh:107-110 | fixture.py:281-289 | YES |
| `pr_state: superseded` no waiver | verify-cross-repo-dependencies.sh:107-110 | (not exercised; same code branch as `open`/`closed-unmerged`) | PARTIAL |
| `pr_state: unknown` | verify-cross-repo-dependencies.sh (no halt) | (not exercised) | NO — and notably, `unknown` silently passes (see new finding NF-3 below) |
| `readiness: type-only` + behavior-ready required | verify-cross-repo-dependencies.sh:112-115 | (not exercised) | NO |
| `supersession_risk: high`/`superseded` | verify-cross-repo-dependencies.sh:117-120 | (not exercised) | NO |
| `expected_exported_symbols[]` empty | verify-cross-repo-dependencies.sh:122-125 | (not exercised) | NO |
| symbol `status: missing`/`type-only` no waiver | verify-cross-repo-dependencies.sh:139-142 | (not exercised) | NO |
| `repo_path` traversal `../..` rejected | verify-cross-repo-dependencies.sh:60-61 | fixture.py:291-299 (`../../sibling`) | YES |
| `repo_path` deep-sibling `../foo/bar` rejected | verify-cross-repo-dependencies.sh:62-66 | (not exercised directly; covered by reviewer probe) | PARTIAL |
| list-of-strings input | verify-cross-repo-dependencies.sh:88-90 | fixture.py:271-279 | YES |
| `merge_authority.mode: recommendation_only` happy | verify-merge-authority.sh:76-85 | fixture.py:170 | YES |
| `recommendation_only + pr_number` rejected | verify-merge-authority.sh:77-80 | fixture.py:317-328 | YES |
| `explicit_action_grant` with wrong action phrase | verify-merge-authority.sh:87-93 | fixture.py:301-315 | YES |
| `explicit_action_grant` happy | verify-merge-authority.sh:87-101 | (not exercised; only failure-side covered) | PARTIAL |
| `explicit_action_grant` missing `authority_grant_ref` | verify-merge-authority.sh:100-101 | (not exercised; reviewer probe) | NO |
| `historical_receipt_gaps` accepted-debt happy | verify-historical-receipt-gaps.sh:85-87 | fixture.py:188-199 | YES |
| `strict_p3_certified: true` rejected | verify-historical-receipt-gaps.sh:78-79 | fixture.py:330-338 | YES |
| `disposition: replay-required` requires `replay_command` | verify-historical-receipt-gaps.sh:82-84 | (not exercised) | NO |
| `disposition: superseded` requires `superseding_evidence_path` | verify-historical-receipt-gaps.sh:88-90 | (not exercised) | NO |
| duplicate `id` rejected | verify-historical-receipt-gaps.sh:70-71 | (not exercised) | NO |
| narrative path no slash | verify-grep-gates.sh:49-58, 95-99 | fixture.py:354 | YES |
| narrative path absolute | verify-grep-gates.sh:80-86 | fixture.py:355 | YES |
| `--glob=VALUE` equals-form (rg) | verify-grep-gates.sh:127-132 | fixture.py:356 | YES |
| `bash -c '...'` wrap | verify-grep-gates.sh:202-211 | fixture.py:353 | YES |
| `find ... \| xargs grep` | verify-grep-gates.sh:207-208 | fixture.py:357 | YES |
| `grep -r -e PATTERN src/` legitimate (no false-positive) | verify-grep-gates.sh:189-190 | fixture.py:370-379 | YES |
| no positional target (cwd self-match) | verify-grep-gates.sh:242-247 | fixture.py:340-350 (basic narrative) | PARTIAL (no zero-target fixture) |
| `docs/./specs/` obfuscation | (NOT caught; see NF-1) | (not exercised) | NO |
| `emit-strict-p3-commands.sh` top-level bundles | emit-strict-p3-commands.sh:58 | fixture.py:200-205 | YES |
| `emit-strict-p3-commands.sh` p3_exception fallback only | emit-strict-p3-commands.sh:59 | (covered indirectly in fixture.py:235-258 where both present) | PARTIAL |
| `emit-strict-p3-commands.sh` both bundles present | emit-strict-p3-commands.sh:55-57 | fixture.py:235-258 | YES |
| `emit-strict-p3-commands.sh` missing `final_approval` | emit-strict-p3-commands.sh:69-70 | (not exercised) | NO |
| `deliverable_type: closeout-proof` requires proof + zero product-code + live-doc gates | verify-v1-9-metadata.sh:79-86 | fixture.py:381-401 (happy + fail) | YES |
| `gate_only_invariants[].id` anchored in gate row | verify-v1-9-metadata.sh:88-103 | fixture.py:403-411 (id renamed to break anchoring) | YES |
| `gate_only_invariants` shape (must be list/object) | verify-v1-9-metadata.sh:89-94 | (not exercised) | NO |
| `convergence_metrics[].count > 1` requires >= 2 distinct families | verify-v1-9-metadata.sh:121-124 | fixture.py:413-421 | YES |
| `convergence_metrics[].count` must be int | verify-v1-9-metadata.sh:115-117 | (not exercised — and bool is silently treated as int; see NF-4 below) | NO |
| `convergence_metrics[].count >= len(distinct families)` | verify-v1-9-metadata.sh:125-128 | (not exercised) | NO |

**Summary:** 22 rules fully exercised + 4 partial + 13 not exercised + 1 newly-found unreachable obfuscation gap = approximately 22/40 = 55% fully-covered (or 76% counting partials as half-credit). R1 baseline was 9/28 ≈ 32%. The fixture expansion is substantial and exercises every previously-confirmed bypass. Three declarative-only fields from R1 are now mechanically enforced.

## New findings introduced by the fix commit

### Blockers

None. No reproduced exploit certifies strict-P3 closure on a manifest that should halt; the metadata verifier turns three previously-inert fields into checked ones without changing manifest semantics for existing adopters; no schema field was deleted or made stricter in a non-additive way.

### Should-fix

| ID | Title | Location | Why it matters | Evidence | Suggested fix |
|----|-------|----------|----------------|----------|---------------|
| NF-1 | `verify-grep-gates.sh` `docs/./specs/` (and any `docs/foo/../specs/`) bypasses BOTH `is_narrative_target` and `command_mentions_narrative_path` | `scripts/verify-grep-gates.sh:74-99` and `:102-111` | `normalize_target` strips leading `./` but does not run `posixpath.normpath`, so an obfuscated path with an internal `/./` segment normalizes to `docs/./specs` which does not satisfy the `startswith("docs/specs")` test. `command_mentions_narrative_path` uses a literal-substring regex (not a normalized one). This is precisely the hypothesis the R1 adversarial verdict raised (#4) and was deferred; the round-2 fix did not address it. | `grep -rE FORBIDDEN docs/./specs/` → `verify-grep-gates: OK (1 grep/rg gate(s) checked)` (exit 0). Direct-run via `/tmp/r2-probes/dotnorm.yaml`. | In `normalize_target`, call `posixpath.normpath(clean)` after the absolute-path branch and before the `./`-strip loop. Mirror that in `command_mentions_narrative_path` (or have the latter just call `is_narrative_target` over each whitespace-split token). |
| NF-2 | `command_mentions_narrative_path` substring-matches narrative names inside legitimate adopter source paths, causing a false positive when paired with the bash-c heuristic | `scripts/verify-grep-gates.sh:102-111` and `:202-211` | An adopter project with its own `src/myproj/docs/specs/` directory and a perfectly legitimate `bash -c 'grep -rE FOO src/myproj/docs/specs/'` is flagged as "grep/rg gate hides a narrative scan behind shell wrapping or xargs." The substring check sees `/docs/specs/` (with leading slash from `src/myproj`) and fires. The framework's narrative-path convention is repo-relative-root-only; the regex does not encode that anchor. | `/tmp/r2-probes/legit-nested.yaml` with `command: "bash -c 'grep -rE FORBIDDEN src/myproj/docs/specs/'"` → `FAIL: grep/rg gate hides a narrative scan behind shell wrapping or xargs` (exit 1). | Require the narrative-path match to be anchored at a path-component boundary that is itself rooted at `^` or `(\s\|=\|'\|"\|\`)/?` but NOT a `/`-preceded interior segment. Equivalently: parse `bash -c '<inner>'` argv first, then run `is_narrative_target` on each parsed token (which already gets the anchoring right). |
| NF-3 | `verify-v1-9-metadata.sh` anchors `gate_only_invariants[].id` via lowercase *substring* search against a joined haystack, so short or generic ids spuriously match unrelated gate prose | `scripts/verify-v1-9-metadata.sh:100-103` | `if not any(invariant_id.lower() in haystack for haystack in haystacks)` returns True whenever the lowercased id appears anywhere in any gate's id/category/description/command. An invariant id of `"A"`, `"id"`, `"test"`, `"scope"`, or anything matching common gate category prose passes silently — even if no gate row deliberately anchors the invariant. The whole point of the field is to prove the invariant is represented by a *specific* gate. | `/tmp/r2-probes/coincidental.yaml` with invariant id `"A"` and gate description `"Tests pass for module A"` → exit 0. The invariant is "anchored" only by virtue of the prose `module A`. | Require the invariant id to appear in the gate `id` field (not any other field), and use exact-equal match (or `==` plus a documented `{id}` token expectation in the gate `description`). Even simpler: require a back-reference field on the gate row like `gate_only_invariant_ref: GATE-ONLY-FIXTURE` and check both sides for symmetric reference. |

### Nits

| ID | Title | Location | Note |
|----|-------|----------|------|
| NF-4 | `convergence_metrics[].count` accepts `True`/`False` as int because Python `isinstance(True, int) == True` | `scripts/verify-v1-9-metadata.sh:115-117` | A manifest writing `count: true` (e.g. YAML truthy by mistake) is silently treated as 1, which then trips the `count >= len(set(families))` branch with a confusing message. Add `or isinstance(count, bool)` exclusion. |
| NF-5 | "must be a non-empty repo-relative path" for `repo_path` does not name the field that violated; error message in `bad_relpath` is concatenated with `prefix` upstream, so the message is fine — actually no issue, withdrawing. | verify-cross-repo-dependencies.sh:54 | (verified: prefix gives enough context; nit cancelled.) |
| NF-6 | `verify-v1-9-metadata.sh` reports `convergence_metrics[N].count cannot be less than distinct family count` when `count=-5` is supplied; technically true but confusing — a negative count should be rejected first with "must be a non-negative integer" | scripts/verify-v1-9-metadata.sh:115-128 | `/tmp/r2-probes/neg-count.yaml` shows `count: -5` → message says "cannot be less than distinct family count" rather than "must be ≥ 0". Cosmetic. |
| NF-7 | `pr_state: unknown` silently passes; only `{open, closed-unmerged, superseded}` halt; the enum allows `unknown` but the verifier never demands a waiver for it. Schema says `unknown` is a valid value, so this may be intentional (treat as "no claim yet"), but it is worth a single-line documentation note in either the schema description or the verifier. | scripts/verify-cross-repo-dependencies.sh:107 + schema:1521 | Probe `/tmp/r2-probes/unknown-pr.yaml` → exit 0. If the contract is "explicit unknown is acceptable at Phase 0," document it; otherwise add `unknown` to the halt set. |

## Evidence

```bash
$ git rev-parse HEAD
0ab9cdf618f00c448d9d3e0672a621abac6bdd90

$ bash -n scripts/verify-grep-gates.sh && bash -n scripts/verify-v1-9-metadata.sh \
  && bash -n scripts/verify-cross-repo-dependencies.sh && bash -n scripts/verify-merge-authority.sh \
  && bash -n scripts/emit-strict-p3-commands.sh && echo "ALL OK"
ALL OK

$ python3 examples/v1_9_backlog_hardening_fixture.py
v1_9_backlog_hardening_fixture: OK

$ bash scripts/verify-all.sh
... verify-all: PASSED

# R1 attack-payload replay (all should now fail)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/attack-bash-c.yaml
FAIL: grep/rg gate hides a narrative scan behind shell wrapping or xargs  (exit 1)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/attack-pipe-xargs.yaml
FAIL: grep/rg gate hides a narrative scan behind shell wrapping or xargs  (exit 1)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/attack-no-slash.yaml
FAIL: grep/rg gate scans narrative artifact path(s): docs/specs  (exit 1)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/attack-absolute.yaml
FAIL: grep/rg gate scans narrative artifact path(s): /Users/.../docs/specs  (exit 1)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/equals-glob.yaml
FAIL: grep/rg gate scans narrative artifact path(s): docs/specs  (exit 1)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/legit-grep-e.yaml
OK (1 grep/rg gate(s) checked)  (exit 0)  # SF-4 false-positive guard

$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/two-level-sibling.yaml
FAIL: repo_path may name only the current repo or one direct sibling checkout  (exit 1)
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/deep-sibling.yaml
FAIL: repo_path may name only one direct sibling checkout, e.g. ../ontology-engine  (exit 1)
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/one-level-sibling.yaml
OK (1 dependencies checked)  (exit 0)
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/open-behavior.yaml
FAIL: pr_state=open requires waiver_ref before Phase A can proceed  (exit 1)
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/dep-list-of-strings.yaml
FAIL: cross_repo_dependencies[1] must be an object  (exit 1; no AttributeError)

$ bash scripts/verify-merge-authority.sh --manifest /tmp/r2-probes/auth-rec-pr.yaml
FAIL: merge_authority.mode=recommendation_only carries no release authority; remove pr_number  (exit 1)

$ bash scripts/emit-strict-p3-commands.sh /tmp/r2-probes/both-bundles.yaml
# Canonical strict-P3 final verification commands
# NOTE: top-level strict bundles and p3_exception warning-only bundles are both present.
# Emitting both sections explicitly; warning-only bundles do not certify strict-P3.
# required_dispatch_bundles
bash scripts/verify-family-dispatch.sh --intent review-board/test-B.1-intent.yaml --result review-board/test-B.1-result.yaml --require-complete
# p3_exception.required_dispatch_bundles (warning-only)
bash scripts/verify-family-dispatch.sh --intent review-board/test-D.5-intent.yaml --result review-board/test-D.5-result.yaml --require-complete
bash scripts/verify-lifecycle.sh /tmp/r2-probes/both-bundles.yaml --mode strict-p3
bash scripts/verify-d6-gate.sh review-board/test-final-approval.md

# NEW peer-grade probes (NF-1, NF-2, NF-3)
$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/dotnorm.yaml
OK (1 grep/rg gate(s) checked)  (exit 0)  # NF-1: docs/./specs/ bypasses

$ bash scripts/verify-grep-gates.sh --manifest /tmp/r2-probes/legit-nested.yaml
FAIL: grep/rg gate hides a narrative scan behind shell wrapping or xargs  (exit 1)  # NF-2: false positive

$ bash scripts/verify-v1-9-metadata.sh --manifest /tmp/r2-probes/coincidental.yaml
OK (1 metadata item(s) checked)  (exit 0)  # NF-3: substring-match anchors invariant "A" to "module A" in gate prose

$ bash scripts/verify-v1-9-metadata.sh --manifest /tmp/r2-probes/bool-count.yaml
FAIL: convergence_metrics[1].count cannot be less than distinct family count  (exit 1)  # NF-4: bool silently accepted as count, then trips the wrong rule

$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/r2-probes/unknown-pr.yaml
OK (1 dependencies checked)  (exit 0)  # NF-7: pr_state: unknown silently passes
```

All scratch probes in `/tmp/r2-probes/`.

## Open questions

1. NF-1 (`docs/./specs/` bypass): is `posixpath.normpath` the right fix, or should `normalize_target` also handle Windows-style separators / Unicode lookalikes? The R1 verdict already flagged `normalize_target` as missing normalization; round-2 added a *partial* normalization (absolute → relative, `./` strip) but skipped the general case.
2. NF-2 (substring narrative match): is the framework convention "narrative paths are always at the repo root" universal? If so, anchoring the regex to `(^|[\s'"`=])(?:\./)?{prefix}` (no leading `/`) would fix it. If adopters can mount narrative trees under subdirectories, the heuristic needs to be configurable.
3. NF-3 (invariant id anchoring): the spec says "gate-only invariants must be anchored in a D.6 gate row." Substring-against-haystack is the weakest possible interpretation. Should the schema add a back-reference field on the gate row (e.g. `gate_only_invariant_ref: ID`) and have the verifier check the symmetric relation?
4. `pr_state: unknown` is in the enum but not in the halt set. Is "unknown" a valid Phase-0 dependency state, or should it always halt for a waiver?
5. The fixture grew from ~250 lines to ~430 lines and now exercises 22 of 40 branches. Should the remaining "unknown" enum values (`supersession_risk: high`, `disposition: replay-required`, etc.) get a final pass before v1.9.0 tag, or is the partial-PASS classification acceptable?
