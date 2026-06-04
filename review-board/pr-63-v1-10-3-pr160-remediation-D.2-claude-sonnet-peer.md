---
id: pr-63-v1-10-3-pr160-remediation-D.2-claude-sonnet-peer
deliverable_id: pr-63-v1-10-3-pr160-remediation
phase: D.2
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — pr-63-v1-10-3-pr160-remediation / D.2 / claude-sonnet

## 1. Completeness check

The PR covers seven named problem classes from PR #160: Gemini H1 parity, verdict diagnostics, bounded preamble recovery, gated D.6, authoring scanners, handoff base verification, and adopter-mode verification. The CHANGELOG, README, templates, schema, log, and scripts are all updated. The following gaps were found:

**Gap 1 — `verify-post-d6-scope.sh` and `verify-handoff-base.sh` are neither exercised by the fixture nor invoked by `verify-all.sh`.** `verify-authoring-constraints.py` is exercised via the v1.10.3 fixture (indirect subprocess calls), but the other two new bash verifiers have zero automated test coverage in the self-conformance suite. A developer who introduces a regression in either script would not detect it from `verify-all.sh`. (Static inspection: `grep -n "verify-post-d6-scope\|verify-handoff-base" scripts/verify-all.sh` returns nothing; `grep -rn "verify-post-d6-scope\|verify-handoff-base" examples/` returns nothing.)

**Gap 2 — `concurrency_envelope` schema field has no runtime validator.** The field is added to `manifest/deliverable-manifest.schema.yaml` and documented in templates and CHANGELOG, but there is no verifier that reads it at any lifecycle gate. An adopter who fills `concurrency_envelope` incorrectly gets no feedback. (Static inspection: `grep -rn "concurrency_envelope" scripts/` returns no hits in verifier code.)

**Gap 3 — fixture does not exercise the `authorship.*` manifest field.** `verify-lifecycle.sh` was changed to honour `authorship.deliverable_author_families[]` when present. The v1.10.3 fixture does not call `verify-lifecycle.sh` with a manifest that exercises this path. The new code path has no automated coverage in `verify-all.sh`.

**Gap 4 — 429 semantics, tier-fallthrough, and the adopter-mode `--adopter-mode --manifest` path are not covered by either new fixture.** The briefing explicitly names these as scenarios the two new fixtures should exercise; they are addressed only in prose and CHANGELOG.

## 2. Diagram-prose cross-reference

This PR contains no diagrams; the section is not applicable.

| Diagram component | In prose? | Prose component | In diagrams? |
|-------------------|-----------|-----------------|--------------|
| (no diagrams added) | n/a | | n/a |

## 3. Quality assessment

**Verdict-shape library (`scripts/_lib/verdict_shape.py`):** The additions are clean and well-scoped. The `require_h1` parameter defaults to `False`, preserving backward compatibility. The `strip_bounded_leading_preamble` function is intentionally narrow (bounded by `max_lines=8`, `max_chars=500`, and a guard against markdown-starting preambles), which is the right design for a promotability helper. Error cases return structured dicts rather than raising, consistent with the library's existing contract.

**`verify-authoring-constraints.py`:** The three subcommands (`proximity`, `ac-impl-detail`, `token-scope`) are cleanly separated and have consistent CLI contracts: `--path`, `--expect`, and appropriate flags per subcommand. The `DEFAULT_IMPL_DETAIL_RE` regex covers SQL, `BEGIN EXCLUSIVE`, and snake\_case function names. However, the regex requires `\bFROM\b` after the DML keywords (SELECT/INSERT/UPDATE/DELETE), meaning a bare `SELECT col` without `FROM` is not caught — a minor false-negative edge case. The `accept_criteria_ranges` function correctly handles nested headings by tracking level.

**`verify-d6-gate.sh` gated/withheld path:** The new `--allow-gated` path depends on PyYAML for frontmatter parsing. When PyYAML is unavailable, `yaml = None`, `frontmatter` stays `{}`, `d6_status` is `""`, and the gated check is silently skipped — the artifact falls through to the gate-table parser and fails with a misleading error about missing PASSED rows rather than explaining that PyYAML is needed to detect the `status: gated` field. This is a silent degradation for a newly-advertised feature.

**`verify-post-d6-scope.sh`:** Uses `mapfile -t` (a bash 4.0+ builtin). The system default bash on macOS is 3.2.57, and `mapfile` fails immediately with `command not found`. Running `bash scripts/verify-post-d6-scope.sh --base main templates/` reproduces the failure. Other portability-aware scripts in this repository (e.g., `post-rebase-tracker-restamp.sh`) explicitly avoid `mapfile` with a comment: "Portable read-loop form (macOS default bash 3.2 lacks `mapfile`)". `shellcheck` at `--severity=warning` does not flag this because it does not enforce a minimum bash version. This makes the script silently broken on any developer or CI machine that uses the macOS system bash.

**`verify-handoff-base.sh`:** The network fetch (`git fetch --quiet "$remote" "$branch"`) is unconditional with no offline or dry-run mode. This correctly explains why it cannot be wired into `verify-all.sh`, but it should be documented (the script has no `--dry-run` flag and no comment explaining the network requirement). An adopter running the script in an offline/airgapped environment will get an opaque `git fetch` failure.

**`cmd_fw_script` wrapper in `scripts/llm-dev`:** The helper dispatches `.py` scripts via `python3` and everything else via `bash`. This works but is fragile: a `.sh` extension is not guaranteed for shell scripts (e.g., if a future verifier is named `verify-foo` without extension, it would get the `bash` path correctly, but the path is implicit). The current three scripts are correctly dispatched.

**`check-meta-orchestrator-handoff.sh --explain-regex`:** The change correctly moves the `content` grep from case-sensitive to case-insensitive (`grep -qiE` instead of `grep -qE`). This is an intentional fix for adopters using uppercase release-action terms; the test in the fixture validates it. The `--explain-regex` output is clean and actionable.

## 4. UX review

**`verify-all.sh --adopter-mode`:** The error message when `--manifest` is omitted ("verify-all: --adopter-mode requires --manifest <readable-path>") is clear. The pass-through to `verify-adopter.sh` with exit code propagation is correct. The adopter-mode disclaimer ("manifest-only — does NOT prove lifecycle execution") is accurate and helpful.

**`verify-authoring-constraints.py` help text:** `python3 verify-authoring-constraints.py -h` shows the three subcommands but does not show arguments for each (requires `python3 verify-authoring-constraints.py proximity -h`). This is standard `argparse` behaviour and is acceptable, but the `scripts/llm-dev` help block shows the full invocation form, which is the primary user-facing surface.

**`verify-handoff-base.sh` error messages:** The failure messages are specific: they name the stale SHA, the remote, and the detected HEAD. The usage error for missing `--handoff` is clear. The silent network dependency (no comment in the script, no `--dry-run`) is the main ergonomic gap.

**`verify-post-d6-scope.sh` on macOS:** A developer who runs this script on an unmodified macOS system will see `verify-post-d6-scope.sh: line 57: mapfile: command not found` with no guidance. No fallback, no soft-skip exit code (2), and no install hint.

**`verify-d6-gate.sh --allow-gated` when PyYAML absent:** Silent fall-through to gate-table check with a misleading error. The script already handles the `python3` absence case with a soft-skip; a similar guard for the PyYAML-absent case would be consistent.

## 5. Issues found

### Blocking (Critical)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | `verify-post-d6-scope.sh` uses `mapfile`, which is a bash 4.0+ builtin absent from macOS system bash (3.2). The script fails immediately with `mapfile: command not found`. No soft-skip exit code, no install hint. Other scripts in this repo explicitly document and avoid this compat issue. | `scripts/verify-post-d6-scope.sh:57` | direct-run: `bash scripts/verify-post-d6-scope.sh --base main templates/` → `line 57: mapfile: command not found`; confirmed bash is 3.2.57 on this machine | Run on any macOS with default `/bin/bash` | Replace `mapfile -t changed < <(...)` with a portable `while read -r` loop, or add a bash-version guard that exits 2 (soft-skip) with an install hint, consistent with the pattern used in `post-rebase-tracker-restamp.sh:66` |

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-2 | `verify-post-d6-scope.sh` and `verify-handoff-base.sh` have zero automated test coverage in `verify-all.sh`. Neither appears in `checks=()`, neither is invoked by the v1.10.3 fixture, and neither is called by `verify-adopter.sh`. A regression in either script would be undetected by the self-conformance suite. The PR document (log line 31) claims they are "wired into verify-all.sh" indirectly via the fixture — this claim is incorrect for both. | `scripts/verify-all.sh` (checks array at line 59–81); `examples/v1_10_3-pr160-hardening-fixture.py` | direct-run: `grep -n "verify-post-d6-scope\|verify-handoff-base" scripts/verify-all.sh` → no output; `grep -rn "verify-post-d6-scope\|verify-handoff-base" examples/` → no output | — | Add at least one fixture invocation for each script in `v1_10_3-pr160-hardening-fixture.py`; `verify-post-d6-scope.sh` can be tested against a temp git repo; `verify-handoff-base.sh` can be tested with a `--dry-run` flag or a local bare repo fixture |
| P-3 | `verify-d6-gate.sh --allow-gated` silently degrades when PyYAML is absent. `yaml = None` causes `frontmatter = {}`, `d6_status = ""`, the gated check is skipped, and the artifact falls through to the gate-table parser with a misleading "missing PASSED row" error. The feature was explicitly added for the `status: gated/withheld` contract. | `scripts/verify-d6-gate.sh:129–134` (Python inlined) | static-inspection: code path when `yaml is None` leaves `frontmatter = {}`, `d6_status = ""`, skips both `gated` and `withheld` guards | Run on a system with PyYAML removed; or inspect code path | Add a guard: if `yaml is None` and the raw text contains `^status:\s*(gated|withheld)`, emit an actionable error ("PyYAML required for gated/withheld D.6 detection") and exit 1 |
| P-4 | The `authorship.*` manifest field in `verify-lifecycle.sh` has no automated coverage in the v1.10.3 fixture or any other fixture added by this PR. The new code path (explicit author families override legacy model\_assignments derivation) is a behaviour change for any manifest with `authorship.deliverable_author_families[]`, but it is only validated by the schema. A unit-level fixture call to `verify-lifecycle.sh` with a manifest carrying `authorship.*` would close this gap. | `scripts/verify-lifecycle.sh:994–1056` | static-inspection: `grep -rn "authorship" examples/v1_10_3-pr160-hardening-fixture.py` → no output | — | Add a fixture case to `v1_10_3-pr160-hardening-fixture.py` that constructs a minimal manifest with `authorship.deliverable_author_families: [codex]`, writes it to a temp file, and runs `verify-lifecycle.sh` against it |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-5 | `verify-handoff-base.sh` performs an unconditional `git fetch` with no offline/dry-run mode and no comment explaining the network dependency. An adopter running in an airgapped environment gets an opaque `git fetch` failure. Compare with `verify-all.sh --adopter-mode` which has a clear skip/explain path. | `scripts/verify-handoff-base.sh:60` | static-inspection: `grep -n "dry.run\|offline\|no.fetch" scripts/verify-handoff-base.sh` → no output | — | Add a `--skip-fetch` flag that uses `git rev-parse "$remote/$branch"` on the cached FETCH\_HEAD; add a comment at the `git fetch` line noting the network requirement |
| P-6 | `concurrency_envelope` schema field is added to the manifest schema and templates but has no runtime verifier. The PR claims the field allows cleanup/locking claims to be "tested against the intended envelope", but no script reads or validates it. The field is currently documentation-only, and that expectation is nowhere stated. | `manifest/deliverable-manifest.schema.yaml:490–508`; `templates/12-spec-author.md` | static-inspection: `grep -rn "concurrency_envelope" scripts/` → no hits | — | Either (a) add a brief comment to the schema: "declarative only in v1.10.3; no runtime verifier yet"; or (b) add a minimal verifier that flags `cleanup_claims_require_executable_test: true` when no executable test is present in the cardinality assertions |
| P-7 | `DEFAULT_IMPL_DETAIL_RE` in `verify-authoring-constraints.py` matches DML keywords only when followed by content and `\bFROM\b`. A bare `INSERT INTO foo VALUES (1)` (no FROM) or `DELETE FROM foo` (no content between DELETE and FROM) is not caught. This may cause false negatives in edge-case SQL inside acceptance criteria. | `scripts/verify-authoring-constraints.py:26–30` | static-inspection | — | Simplify the DML pattern to `\b(?:SELECT|INSERT|UPDATE|DELETE)\b` (drop the `.+\bFROM\b` tail) or add `\bINTO\b` as an additional keyword |

### Reachability gaps

**`verify-post-d6-scope.sh`:** No input triggers this rule end-to-end from `verify-all.sh`. The script is callable via `scripts/llm-dev verify-post-d6-scope` but has no automated test case in the suite. A concrete triggering input would be: any markdown file with a modified line lacking `post_d6_change_disposition:` when `--base` predates D.6.

**`verify-handoff-base.sh`:** No input triggers this rule end-to-end from `verify-all.sh`. The network dependency (`git fetch`) and absence from the fixture mean this verifier is reachable only via direct invocation. A concrete triggering input: a handoff file containing `handoff_base_sha: <stale-sha>` where `<stale-sha>` differs from `origin/main`.

**`authorship.*` in `verify-lifecycle.sh`:** The new explicit-author code path in `verify-lifecycle.sh` is not triggered by any fixture call in the PR. A concrete triggering input: a manifest with `authorship.deliverable_author_families: [codex]` run through `verify-lifecycle.sh --mode strict-p3`.

## 6. Positive observations

The **`strip_bounded_leading_preamble` design** is careful and intentionally conservative. The four rejection guards (no frontmatter present, preamble too large, preamble contains markdown heading starters, no bounded fence found) prevent the function from silently promoting malformed artifacts. The `max_lines=8`, `max_chars=500` limits are sensible defaults.

The **verdict-shape named diagnostics** (`verdict-verified-rejected`, `verdict-line-labeled`) are a clear quality win. Previously, both invalid forms produced the same generic "not in vocabulary" message; the new messages directly name the failure mode and the correct canonical form. The fixture that validates both is thorough.

The **`verify-d6-gate.sh --allow-gated` design** correctly enforces the contract: `halt_reason` required, no PASSED rows allowed, and `--strict-p3` rejects gated artifacts. The three-path design (strict-P3 rejects, `--allow-gated` permits, default rejects with a helpful rerun suggestion) is clean and explicit.

The **`check-meta-orchestrator-handoff.sh --explain-regex`** addition is genuinely useful for adopter debugging. Emitting the regex contract alongside failures (in `--explain-regex` mode) makes it actionable without being noisy in normal operation.

The **`verify-all.sh --adopter-mode`** path is well-structured: the guard requires both flags together, the error message is specific, and the pass-through to `verify-adopter.sh` with correct exit-code propagation is correct. The adopter disclaimer in the output ("manifest-only — does NOT prove lifecycle execution") sets accurate expectations.

The **template updates** across `templates/02`, `07`, `12`, `13`, `15`, `24` are consistent and cross-referenced. The v1.10.3 authoring constraints section in `templates/12-spec-author.md` is concrete and actionable, with example commands.

## Verdict

Request changes

P-1 (`mapfile` portability failure on macOS system bash) is a blocking defect: the script was introduced by this PR and fails immediately on a standard developer machine; the rest of the framework explicitly avoids this compat issue. P-2, P-3, and P-4 are should-fix: two new verifiers have no automated coverage, and the gated D.6 PyYAML degradation is silent. The PR's core features (verdict-shape diagnostics, gated D.6 semantics, authoring scanners, adopter-mode) all work and are well-tested where covered; the blocking finding is narrow and mechanical to fix.

## 8. Notes

- Branch and commit confirmed: `codex/v1-10-3-pr160-remediation`, HEAD `e4791423f73c638744a4b82ce33dfa45c76f9c51`.
- `verify-all.sh` passes end-to-end: `verify-all: PASSED`.
- `verify-shellcheck.sh` passes: `verify-shellcheck: OK (47 scripts clean at severity=warning)`. Note that shellcheck does not flag the `mapfile` portability issue because it does not enforce a minimum bash version target.
- Test-blessed divergence audit (`git grep -nE "does NOT raise|..."`) returned no hits in `examples/` or `scripts/`.
- `verify-family-dispatch.sh`: `verify-family-dispatch: OK — 4 verified, 1 pending (allow-pending)`.
- Both new fixtures pass: `verdict-shape-predicate-fixture: OK`; all 10 cases in `v1_10_3-pr160-hardening-fixture.py` PASS.
- File-existence attestation: `git ls-files scripts/verify-authoring-constraints.py scripts/verify-post-d6-scope.sh scripts/verify-handoff-base.sh` confirms all three files are tracked on this branch.
