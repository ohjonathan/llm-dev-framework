# Peer Review — v1.9 Adopter-Retro Backlog Hardening (D.2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-21
**PR:** #23 (codex/v1.9-adopter-retro-backlog)
**Template:** templates/03-review-board-peer.md
**Lens:** Is this good?

## File-existence attestation

```
$ git branch --show-current
codex/v1.9-adopter-retro-backlog

$ git rev-parse HEAD
58c909e011d3010ee0a268b28ce327e708dba4b8

$ git ls-files manifest/deliverable-manifest.schema.yaml scripts/verify-cross-repo-dependencies.sh \
  scripts/verify-merge-authority.sh scripts/verify-historical-receipt-gaps.sh \
  scripts/verify-grep-gates.sh scripts/emit-strict-p3-commands.sh scripts/llm-dev \
  scripts/verify-all.sh examples/v1_9_backlog_hardening_fixture.py \
  docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md \
  manifest/v1.9-adopter-retro-backlog-hardening.yaml \
  templates/05-review-board-adversarial.md templates/07-final-approval-gate.md \
  templates/08-retrospective.md CHANGELOG.md README.md ROADMAP.md framework.md
CHANGELOG.md
README.md
ROADMAP.md
docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md
examples/v1_9_backlog_hardening_fixture.py
framework.md
manifest/deliverable-manifest.schema.yaml
manifest/v1.9-adopter-retro-backlog-hardening.yaml
scripts/emit-strict-p3-commands.sh
scripts/llm-dev
scripts/verify-all.sh
scripts/verify-cross-repo-dependencies.sh
scripts/verify-grep-gates.sh
scripts/verify-historical-receipt-gaps.sh
scripts/verify-merge-authority.sh
templates/05-review-board-adversarial.md
templates/07-final-approval-gate.md
templates/08-retrospective.md
```

All 17 paths cited below are tracked at this commit.

## Verdict

**APPROVE-WITH-FIXES**

The slice is well-structured: each new schema field maps to one new verifier; the fixture exercises both happy paths and failure paths for every verifier; the four shell scripts share a consistent shape (Python heredoc with PyYAML, deterministic exits, no network); and the template + framework.md updates are concise. However, the rule-reachability audit has three gaps: (1) the `gate_only_invariants[]` and `convergence_metrics[]` schema fields ship with *no* verifier, *no* fixture coverage, and only Template 08 prose — they are inert metadata fields at v1.9.0, which is a quality issue worth disclosing; (2) several enum values in the new schema have no fixture-triggering input (e.g. `pr_state: superseded`, `readiness: type-only`, `supersession_risk: high`, `disposition: superseded`); (3) `verify-grep-gates.sh`'s argv parser does not recognize `--glob=VALUE` and `--regexp=VALUE` equals-form options, which could let a self-matching narrative glob pass uncaught. The other items below are should-fix or nits.

## Findings

### Blockers

None. No spec-vs-code divergence, no test-blessed gap, no unreachable rule that would gate merge. The reachability gaps and parser weakness are quality issues, not correctness blockers.

### Should-fix

| ID | Title | Location | Why it matters | Evidence | Suggested fix |
|----|-------|----------|----------------|----------|---------------|
| S-1 | `gate_only_invariants[]` and `convergence_metrics[]` are declarative-only with no verifier | `manifest/deliverable-manifest.schema.yaml:1676-1733`, no script | Schema accepts arbitrary content; nothing enforces that adopters actually reconcile gate-only claims at D.6 or record convergence in retros. Adopters can ship the fields, fail to populate them in retro, and no gate catches it. | `grep -RnE "gate_only_invariants\|convergence_metrics" scripts/ | wc -l` → 0 | Either (a) add a minimal `verify-gate-only-invariants.sh` + retro presence check, or (b) document explicitly in CHANGELOG / framework.md that these are advisory-only and add a TODO to wire enforcement in v1.10. The CHANGELOG currently does not call this out. |
| S-2 | `verify-grep-gates.sh` does not parse `--glob=VALUE` equals-form options | `scripts/verify-grep-gates.sh:86-101` (rg branch) and `scripts/verify-grep-gates.sh:103-120` (grep branch) | A manifest with `rg --glob='docs/specs/*.md' 'FOO' src/` will skip the `--glob=...` token as a generic option, then treat `'FOO'` as the pattern and `src/` as the only target. Result: gate passes even though glob restricts scope to a narrative tree. The takes_value set only catches the space-separated form. | `cat > /tmp/g.yaml <<'YAML'…; rg --glob='docs/specs/*.md' 'FOO' src/` → `verify-grep-gates: OK` (confirmed direct-run). | Either (a) normalize `--opt=value` to `--opt value` before the parser, or (b) extend `is_narrative_target` to also inspect option values where `--glob`/`--include`/`-g` is present. |
| S-3 | `bad_relpath` accepts `../../sibling` but rejects `../../../etc` | `scripts/verify-cross-repo-dependencies.sh:60-62` | The check says `may name a direct sibling checkout, but not higher traversal`, yet only forbids `..` and `../../`-prefixed paths. `../../sibling` passes (two-level traversal). The intent reads "direct sibling" — a single `..` ascent. | `python3 -c "import posixpath; print(posixpath.normpath('../../sibling'))"` → `../../sibling`; verifier accepts it (confirmed direct-run with synthetic manifest). | Tighten the rule to allow only one leading `../`, e.g. `if normalized.startswith("../") and posixpath.normpath(normalized).count("../") > 1: return "..."`. Or document the two-level allowance explicitly in the field description. |
| S-4 | Reachability gap: several schema enum values have no fixture coverage | `examples/v1_9_backlog_hardening_fixture.py` | The fixture only exercises `pr_state: merged` happy and `pr_state: closed-unmerged` failure. `pr_state: superseded`, `pr_state: open`, `pr_state: unknown`; `readiness: type-only`, `readiness: unknown`; `supersession_risk: high`, `supersession_risk: superseded`; `disposition: replay-required`, `disposition: superseded`; symbol `status: missing`, `status: type-only`, `status: unknown` are all reachable in the verifier but not exercised by any fixture. | See rule-reachability table below. | Add one parametrized loop to the fixture that walks each terminal-failure branch in each verifier. ~30 lines. |
| S-5 | Schema additive-version comment partially misleading | `manifest/deliverable-manifest.schema.yaml:312-326` | The descriptive block lists `gate_only_invariants[]`, `deliverable_type`, and `convergence_metrics` as first-class additions, but `required_dispatch_bundles[]` (also a v1.9.0 first-class addition) is not mentioned in the doc block; readers learn about it only at line 1657. | Search "v1.9.0 widens the enum additively" in schema description vs. actual fields. | Add a single bullet listing `required_dispatch_bundles[]` in the description block. |
| S-6 | `verify-merge-authority.sh` regex hardcodes `merge commit` token but error message does not match the schema enum literal | `scripts/verify-merge-authority.sh:49`, `:95-96` | Regex says `^yes, mark PR #([1-9][0-9]*) ready and merge via merge commit$` (must end with `merge commit`, no period). If an operator writes `merge via squash and merge` or `merge via rebase and merge`, the error is just "exact authorized_action" without naming which merge methods are accepted. Schema enum only allows `merge commit`, so the script's narrowness is consistent — but the error message could be clearer. | `scripts/verify-merge-authority.sh:88` error string. | Reword the error to include "merge_method must be 'merge commit' and the action phrase must end with that literal token." |

### Nits

| ID | Title | Location | Note |
|----|-------|----------|------|
| N-1 | Action phrase regex anchors but trailing whitespace would fail silently from a user perspective | `scripts/verify-merge-authority.sh:49` | The `$`-anchored regex is correct; an adopter who pastes a phrase with a trailing space will get a generic "exact authorized_action" error. Trim before match would be friendlier. |
| N-2 | `verify-historical-receipt-gaps.sh:78` checks `gap.get("strict_p3_certified") is not False` | `scripts/verify-historical-receipt-gaps.sh:78` | This correctly forces literal Python `False`, but the error message says "must be literal false". For YAML parsers that coerce strings like `"false"` to Python `"false"` (not the bool), the message could clarify the YAML scalar must be the boolean. |
| N-3 | `emit-strict-p3-commands.sh` does not validate the bundle's intent/result paths exist on disk | `scripts/emit-strict-p3-commands.sh:39-49` | The script emits commands referencing paths from the manifest without confirming they exist. Adopters will discover the typo at gate execution; an optional `[ -r "$intent" ] || ...` warning would shorten the loop. Out of scope for v1.9.0 since the consumer is expected to be the verifier itself. |
| N-4 | Fixture filename uses snake_case `v1_9_backlog_hardening_fixture.py` while sibling fixtures use hyphen-case (`r24-unicode-label-fixture.py`, `v1_7_1-…`-style mixed) | `examples/v1_9_backlog_hardening_fixture.py` | Naming convention in `examples/` is mixed; underscore variant is acceptable. Not a blocker — `verify-all.sh:819` references the correct name. |
| N-5 | Spec atom is very short (50 lines) for a 7-field schema addition | `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md` | Spec atom is concise — it points at framework.md F39 + manifest references. Defensible since each field is documented in the schema with description + example via the schema yaml itself. |
| N-6 | The `requires_behavior_ready` field default is `true` in schema, used as `dep.get("requires_behavior_ready", True)` in verifier | `scripts/verify-cross-repo-dependencies.sh:98` | Default semantics match (both true by default). Minor: explicit `False` in YAML would set the variable to Python `False` via PyYAML — correct. |

## Rule-reachability audit

| Field / Rule | Verifier file:line | Fixture file:line | Reachable? |
|--------------|-------------------|-------------------|-----------|
| `cross_repo_dependencies[]` happy: `pr_state: merged`, `readiness: behavior-ready`, `supersession_risk: low` | `verify-cross-repo-dependencies.sh:96-117` | `v1_9_backlog_hardening_fixture.py:153-167` | YES |
| `cross_repo_dependencies[].pr_state = closed-unmerged` without waiver_ref | `verify-cross-repo-dependencies.sh:100-103` | `v1_9_backlog_hardening_fixture.py:217-218` | YES |
| `cross_repo_dependencies[].pr_state = superseded` without waiver_ref | `verify-cross-repo-dependencies.sh:100-103` | (none) | NO — fixture only exercises closed-unmerged |
| `readiness: type-only` AND `requires_behavior_ready: true` without waiver_ref | `verify-cross-repo-dependencies.sh:105-108` | (none) | NO |
| `supersession_risk: high` (or `superseded`) without waiver_ref | `verify-cross-repo-dependencies.sh:110-113` | (none) | NO |
| `expected_exported_symbols[]` empty | `verify-cross-repo-dependencies.sh:116-118` | (none) | NO — happy fixture has 1 symbol; failure fixture inherits |
| Symbol `status: missing` or `type-only` without waiver_ref | `verify-cross-repo-dependencies.sh:132-135` | (none) | NO |
| `repo_path` traversal `../../../...` rejected | `verify-cross-repo-dependencies.sh:60-62` | (none) | NO (covered by ad-hoc reviewer probe; not committed in fixture) |
| `merge_authority.mode: recommendation_only` happy | `verify-merge-authority.sh:76-82` | `v1_9_backlog_hardening_fixture.py:169` | YES |
| `merge_authority.mode: explicit_action_grant` with wrong action phrase | `verify-merge-authority.sh:84-89` | `v1_9_backlog_hardening_fixture.py:228-241` | YES |
| `merge_authority.mode: explicit_action_grant` correct action phrase happy | `verify-merge-authority.sh:84-98` | (none — every fixture is failure-side) | PARTIAL — regex correctness only proven via line 49 |
| `merge_authority.mode: operator_spot_check` with forbidden authorized_action | `verify-merge-authority.sh:76-82` | (none) | NO |
| `merge_authority.mode: explicit_action_grant` missing `authority_grant_ref` | `verify-merge-authority.sh:97-98` | (none) | NO (covered by ad-hoc reviewer probe) |
| `historical_receipt_gaps[].disposition: accepted-non-blocking-debt` happy | `verify-historical-receipt-gaps.sh:86-87` | `v1_9_backlog_hardening_fixture.py:170-181` | YES |
| `historical_receipt_gaps[].strict_p3_certified: true` rejected | `verify-historical-receipt-gaps.sh:78` | `v1_9_backlog_hardening_fixture.py:243-251` | YES |
| `historical_receipt_gaps[].disposition: replay-required` requires `replay_command` | `verify-historical-receipt-gaps.sh:82-84` | (none — only "accepted-non-blocking-debt" exercised) | NO |
| `historical_receipt_gaps[].disposition: superseded` requires `superseding_evidence_path` | `verify-historical-receipt-gaps.sh:88-90` | (none) | NO |
| `historical_receipt_gaps[]` duplicate id | `verify-historical-receipt-gaps.sh:70-71` | (none) | NO |
| `verify-grep-gates.sh` narrative path rejected | `verify-grep-gates.sh:158-162` | `v1_9_backlog_hardening_fixture.py:253-263` | YES |
| `verify-grep-gates.sh` no positional target (cwd self-match) | `verify-grep-gates.sh:151-156` | (none) | NO |
| `verify-grep-gates.sh` rg --glob=VALUE equals-form | `verify-grep-gates.sh:86-101` | (none — and parser misses this case) | NO + see S-2 |
| `emit-strict-p3-commands.sh` reads `required_dispatch_bundles` (top-level) | `emit-strict-p3-commands.sh:33-37` | `v1_9_backlog_hardening_fixture.py:182-188, 203-213` | YES |
| `emit-strict-p3-commands.sh` falls back to `p3_exception.required_dispatch_bundles` | `emit-strict-p3-commands.sh:35-37` | (none) | NO |
| `emit-strict-p3-commands.sh` missing `final_approval` warning branch | `emit-strict-p3-commands.sh:59-60` | (none) | NO |
| `deliverable_type: closeout-proof` enforcement | (no verifier) | (none) | UNREACHABLE — declarative-only at v1.9.0 |
| `gate_only_invariants[]` enforcement | (no verifier) | (none) | UNREACHABLE — declarative-only at v1.9.0 |
| `convergence_metrics[]` enforcement | (no verifier) | (none) | UNREACHABLE — declarative-only at v1.9.0 |

**Summary:** 9 rules / branches fully exercised by fixture; 16 reachable but not exercised; 3 declarative-only with no enforcement. The declarative-only entries are documented in framework.md F39 as advisory but the CHANGELOG does not call this out — see S-1.

## Test-blessed-divergence audit

```bash
$ grep -nE "FIXME|XXX|TODO|expected to fail|known divergence|xfail|known issue|HACK" \
  examples/v1_9_backlog_hardening_fixture.py \
  scripts/verify-cross-repo-dependencies.sh \
  scripts/verify-merge-authority.sh \
  scripts/verify-historical-receipt-gaps.sh \
  scripts/verify-grep-gates.sh \
  scripts/emit-strict-p3-commands.sh
(no matches)
```

Clean. No spec-vs-code blessing-test patterns. No `pytest.xfail`, no `# TODO`, no `# expected to fail`. Fixture asserts strict expected exit codes (0 / 1) via `want=` parameter; mismatches escalate to `sys.exit(1)`.

## Gate-by-gate results

| # | Gate | Result | One-line evidence |
|---|------|--------|-------------------|
| 1 | Rule-reachability audit | PARTIAL | 9 reachable + exercised, 16 reachable not exercised, 3 declarative-only (see S-1, S-4) |
| 2 | Test-blessed-divergence audit | PASS | grep for `FIXME\|XXX\|TODO\|xfail\|HACK\|expected to fail` returns no matches |
| 3 | Shell-script quality (set -euo pipefail, quoting, exit codes) | PASS | All four new verifiers + emit script set `-euo pipefail` (lines 11 / 11 / 11 / 11 / 8); Python heredoc isolates jq-like work; no unquoted `$var` in shell-level critical paths; exit codes are 0 = pass, 1 = fail, 64 = usage |
| 4 | `verify-grep-gates.sh` self-coverage and argv parser | PARTIAL | Distinguishes `-e PATTERN` correctly via takes_value set; `--include=VALUE` and `--glob=VALUE` equals-form NOT caught (see S-2); does not false-positive on its own grep usage (script does not invoke grep recursively against narrative paths) |
| 5 | Schema completeness (type, description, example, enum exhaustive) | PASS | All new fields have descriptions and minLength/type/enum constraints; enums for `pr_state`, `disposition`, `merge_authority.mode`, `readiness`, `supersession_risk`, `status` are exhaustive; required-vs-optional is explicit via `required:` list per object; no `# TODO`/`# XXX` in schema |
| 6 | File-existence attestation | PASS | `git ls-files` returns all 17 paths at HEAD `58c909e`; see top of doc |
| 7 | Fixture isolation (tempfile, cleanup) | PASS | `v1_9_backlog_hardening_fixture.py:193` uses `tempfile.TemporaryDirectory()` as a context manager → automatic cleanup on exception; no in-repo writes; `subprocess.run` invokes scripts with `cwd=ROOT` so artifacts under temp dir, not repo |
| 8 | Documentation cross-refs / spec-vs-code drift | PASS | CHANGELOG / README / ROADMAP / framework.md F39 list the same five verifiers + manifest fields that ship; no broken refs; `manifest/v1.9-adopter-retro-backlog-hardening.yaml` allowed_paths matches the actual touched files |
| 9 | `emit-strict-p3-commands.sh` correctness (shell quote, enumerate bundles, runnable output) | PASS | Uses `shlex.quote()` for every interpolated path (lines 47, 48, 54, 58); enumerates `required_dispatch_bundles[]` with proper fallback to `p3_exception.required_dispatch_bundles[]`; prints runnable command sequence; bash -n confirms syntax |

## Evidence

```bash
$ git branch --show-current
codex/v1.9-adopter-retro-backlog
$ git rev-parse HEAD
58c909e011d3010ee0a268b28ce327e708dba4b8

$ bash -n scripts/verify-cross-repo-dependencies.sh && echo OK
OK
$ bash -n scripts/verify-merge-authority.sh && echo OK
OK
$ bash -n scripts/verify-historical-receipt-gaps.sh && echo OK
OK
$ bash -n scripts/verify-grep-gates.sh && echo OK
OK
$ bash -n scripts/emit-strict-p3-commands.sh && echo OK
OK

$ python3 examples/v1_9_backlog_hardening_fixture.py
v1_9_backlog_hardening_fixture: OK

$ bash scripts/verify-cross-repo-dependencies.sh
verify-cross-repo-dependencies: OK (0 dependencies checked)
$ bash scripts/verify-merge-authority.sh
verify-merge-authority: OK (0 authority block(s) checked)
$ bash scripts/verify-historical-receipt-gaps.sh
verify-historical-receipt-gaps: OK (0 gap disposition(s) checked)
$ bash scripts/verify-grep-gates.sh
verify-grep-gates: OK (9 grep/rg gate(s) checked)

$ bash scripts/verify-schema.sh
verify-schema: OK (2 manifests validated)

# Probe S-2 (rg --glob=VALUE equals form):
$ cat > /tmp/grep_test4.yaml <<...
$ bash scripts/verify-grep-gates.sh --manifest /tmp/grep_test4.yaml
verify-grep-gates: OK (1 grep/rg gate(s) checked)   # ← FALSE NEGATIVE: scope narrowed to docs/specs/*.md, not flagged

# Probe S-3 (../../sibling accepted):
$ cat > /tmp/dep_test_sibling.yaml <<...   # repo_path: ../../sibling
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/dep_test_sibling.yaml
verify-cross-repo-dependencies: OK (1 dependencies checked)   # ← two-level traversal allowed

# Probe S-3 (../../../etc properly rejected):
$ cat > /tmp/dep_test.yaml <<...   # repo_path: ../../../etc/passwd
$ bash scripts/verify-cross-repo-dependencies.sh --manifest /tmp/dep_test.yaml
verify-cross-repo-dependencies: FAIL: .../etc/passwd: repo_path may name a direct sibling checkout, but not higher traversal

# Defensive paths confirmed:
# - recommendation_only with sneaky authorized_action → FAIL (verify-merge-authority.sh:76-82)
# - explicit_action_grant missing authority_grant_ref → FAIL (line 97-98)
# - replay-required missing replay_command → FAIL (verify-historical-receipt-gaps.sh:82-84)
```

## Open questions

1. Should v1.9.0 ship with `gate_only_invariants[]` / `convergence_metrics[]` enforcement deferred to v1.10, or are they intentionally declarative-only as documentation surface? The CHANGELOG and framework.md F39 read as if all v1.9.0 fields are "first-class", but two of them have no verifier. (See S-1.)
2. Is `../../sibling` (two-level traversal) intentional for `cross_repo_dependencies[].repo_path`? The field description in the schema (`# Path to the dependency checkout, often a direct sibling path`) and verifier error message both say "direct sibling," suggesting one `../` ascent only. (See S-3.)
3. Should `--glob=VALUE` / `--include=VALUE` / `--regexp=VALUE` equals-form options be parsed by `verify-grep-gates.sh`? (See S-2.) Otherwise an adopter can write `rg --glob='docs/**' pattern src/` and dodge the linter.
4. The fixture exercises 9 of 25 reachable branches across the five new scripts (36% coverage). Is this intentional minimal coverage, or should one more iteration extend the fixture before tagging v1.9.0?
5. `verify-merge-authority.sh` requires `merge_method` field even though the schema only allows enum `["merge commit"]`. Is the redundancy intentional (defense in depth) or should the field default in?
