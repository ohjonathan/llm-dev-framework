---
id: pr-63-v1-10-3-pr160-remediation-D.3-verdict
deliverable_id: pr-63-v1-10-3-pr160-remediation
phase: D.3
round: r1
role: meta-consolidator
family: claude-opus
families_consulted: [claude-opus, claude-sonnet, gemini]
verdicts_consulted:
  - path: review-board/pr-63-v1-10-3-pr160-remediation-D.2-claude-opus-alignment.md
    sha256: a3a0a67336261dd3c6c11de1ca27703814566bd1d6c945402ba6913c51cb317a
    role: alignment
    family: claude-opus
  - path: review-board/pr-63-v1-10-3-pr160-remediation-D.2-claude-sonnet-peer.md
    sha256: c21c127452cee8932cdd5edf691cbd14764d312b91ab129f42ef7a1db9b16002
    role: peer
    family: claude-sonnet
  - path: review-board/pr-63-v1-10-3-pr160-remediation-D.2-gemini-adversarial.md
    sha256: ad548789078681f3761c8c93fc5eabf1242ac8f0e34540ded72a44844cbdca17
    role: adversarial
    family: gemini
consolidation_mode: meta-consolidator
evidence_labels_used: [direct-run, static-inspection]
preserved_blocker_ids: ["B-1"]
status: completed
verify_family_dispatch_verified_by:
  family: claude-opus
  at: 2026-06-04T18:21:37Z
  command_output_path: review-board/.raw/pr-63-vfd-output.txt
  command_output_sha256: 193d810cfda3543864a7b0546854922c118e4bdbda302bdde663fce119f86906
  intent_file_used: review-board/pr-63-v1-10-3-pr160-remediation-dispatch-intent.yaml
  external_cli_dispatch_verified: [pr-63-v1-10-3-pr160-remediation-D.2-gemini-adversarial]
  agent_tool_verified:
    - artifact_path: review-board/pr-63-v1-10-3-pr160-remediation-D.2-claude-opus-alignment.md
      artifact_sha256: a3a0a67336261dd3c6c11de1ca27703814566bd1d6c945402ba6913c51cb317a
      frontmatter_family: claude-opus
      frontmatter_role: alignment
      frontmatter_status: completed
    - artifact_path: review-board/pr-63-v1-10-3-pr160-remediation-D.2-claude-sonnet-peer.md
      artifact_sha256: c21c127452cee8932cdd5edf691cbd14764d312b91ab129f42ef7a1db9b16002
      frontmatter_family: claude-sonnet
      frontmatter_role: peer
      frontmatter_status: completed
---

# Canonical Verdict — pr-63-v1-10-3-pr160-remediation / D.3

## Context header
- **Phase:** D.3 (Code Consolidation)
- **Date:** 2026-06-04
- **Spec / PR under review:** GitHub PR #63 "[codex] Implement v1.10.3 PR160 remediation" — branch `codex/v1-10-3-pr160-remediation`, head `e4791423f73c638744a4b82ce33dfa45c76f9c51` (the worktree IS the PR head). Change set: 27 files, +1323/−82.
- **Reviewers:**
  | Family | Posture | Lens |
  |--------|---------|------|
  | claude-sonnet | parallel | Peer |
  | claude-opus | parallel | Alignment |
  | gemini | parallel | Adversarial |
- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table
| Family | Role | Verdict | Blocker count (as filed) |
|--------|------|---------|--------------------------|
| claude-sonnet | Peer | Request changes (Needs Fixes) | 1 |
| claude-opus | Alignment | Approve | 0 |
| gemini | Adversarial | Request changes (Needs Fixes) | 3 |

**Dispatch integrity (pre-consolidation setup, v1.3+).** All three consumed
verdicts hash-match their frontmatter SHAs (re-computed at consolidation time,
direct-run): alignment `a3a0a673…`, peer `c21c1274…`, adversarial `ad548789…`.
Gemini's dispatch intent declares `evidence_cap: static-inspection`
(`dispatch-intent.yaml:51`) and `expected_provider: gemini` (provider distinct
from the codex author). The `verify-family-dispatch.sh --require-complete`
output at `review-board/.raw/pr-63-vfd-output.txt` re-hashes to
`193d810c…`, matching the attestation field. Verdict count (3 formal lenses)
matches intent. No quarantined / invalidated artifacts consumed. No halt
condition triggered.

## Verdict

Request changes

One preserved, direct-run-reproduced blocker (B-1: `verify-post-d6-scope.sh`
is non-functional on macOS bash 3.2). Template 06's `Overall Status` token for
this verdict is **Needs Fixes**; the orchestrator-canonical token is **Request
changes** (the two are synonymous here). Rationale in full at the Decision
summary; adjudication detail in the consolidated findings table, Preserved
blockers, and Contradictions sections below.

## Consolidated findings table (post-adjudication)
Severity, evidence class, and elevated/downgraded status are **after** my
direct-run spot-checks (not as filed by the raising lens).

| ID | Source lens | Severity (adjudicated) | Evidence class (after spot-check) | File:line | One-line action |
|----|-------------|------------------------|-----------------------------------|-----------|-----------------|
| **B-1** | peer P-1 (corrob. gemini X-3, peer P-2) | **Blocking** | **direct-run (reproduced)** | `scripts/verify-post-d6-scope.sh:57` | Replace `mapfile -t` with a portable `while read -r` loop (or bash-version soft-skip exit 2); the script is 100% non-functional on macOS bash 3.2. |
| S-1 | peer P-2 | should-fix | direct-run (reproduced) | `scripts/verify-all.sh` (checks 59–81); `examples/v1_10_3-pr160-hardening-fixture.py` | Add fixture coverage for `verify-post-d6-scope.sh` + `verify-handoff-base.sh`; correct the log's "wired into verify-all.sh" claim (only `verify-authoring-constraints.py` is wired). |
| S-2 | gemini X-2 | should-fix **(ELEVATED)** | direct-run (reproduced) | `scripts/verify-authoring-constraints.py:136-138` (`select_region`) | `token-scope` fails open: a missed `--start-regex` returns `""` so `--expect absent` silently passes. Exit non-zero when `start_regex` is supplied but unmatched. |
| S-3 | gemini X-5 | should-fix **(ELEVATED)** | direct-run (reproduced) | `scripts/verify-d6-gate.sh:165` | Gated-D.6 PASSED-row guard uses `re.search(r"\|\s*PASSED\s*\|", text)` without `re.IGNORECASE`; lowercase `\| passed \|` evades it. Add `re.IGNORECASE`. |
| S-4 | gemini X-4 | should-fix **(ELEVATED)** | direct-run (reproduced) | `scripts/verify-authoring-constraints.py:52` | `proximity` uses substring `token in norm`; `engine` falsely matches `engineering`. Use word-boundary / space-padded matching. (= peer P-7's class of false-match defect on the same scanner.) |
| S-5 | gemini X-3 | should-fix **(ELEVATED, conditional)** | direct-run (logic reproduced in isolation; end-to-end blocked by B-1) | `scripts/verify-post-d6-scope.sh:67` | Marker grep scans the whole file body; a disposition marker in an HTML comment or prose bypasses the gate. Parse the YAML frontmatter (or restrict to the first `---` block). Currently masked by B-1 (script never reaches line 67 on bash 3.2). |
| S-6 | peer P-3 | should-fix | direct-run (code-path reproduced) | `scripts/verify-d6-gate.sh:126-137` | When PyYAML is absent, `yaml=None` → `frontmatter={}` → `d6_status=""` → the gated/withheld branch is silently skipped and the artifact falls through to a misleading "missing PASSED row" error. Add a `yaml is None` + raw `^status:\s*(gated|withheld)` guard that emits "PyYAML required" and exits 1. |
| S-7 | gemini X-6 | should-fix | direct-run (reproduced) | `scripts/verify-authoring-constraints.py:75` (`acceptance_criteria_ranges`) | `ac-impl-detail` recognizes only ATX (`#`) headings; a Setext (`===`/`---`) "Acceptance Criteria" heading drops the whole section from the scan. Support Setext headings. |
| S-8 | alignment A-1 | should-fix | static-inspection + direct-run (git grep) | absent — `templates/* playbook.md framework.md docs/*` | Retro **A7** (post-revision re-review must run against the original/restored artifact) is neither implemented nor recorded as a documented deferral. Add a one-paragraph protocol, or an explicit "A7 deferred" line in the remediation log. |
| M-1 | gemini X-1 | minor **(DOWNGRADED from "Blocking")** | direct-run (did NOT reproduce as a spoof) | `scripts/verify-family-dispatch.sh:1510-1511` | The `family:gpt` + `gpt-*` → `gpt` inference is a **same-provider** self-attestation, not a cross-provider spoof; the actual cross-provider cases all FAIL (see Contradictions). Optional: a one-line comment noting the inference is intentionally same-provider-only. |
| M-2 | gemini X-8 | minor | static-inspection | `scripts/verify-family-dispatch.sh:1510` (`startswith("gpt-")`) | The GPT-inference prefix check misses `o1`/`o3` OpenAI variants. Add `o[0-9]` to the inference predicate (or rely on explicit attestation). Narrow residual of M-1. |
| M-3 | peer P-7 | minor | static-inspection | `scripts/verify-authoring-constraints.py:18-25` (`DEFAULT_IMPL_DETAIL_RE`) | The DML pattern requires `…\bFROM\b`, so `INSERT INTO foo VALUES(1)` / bare `DELETE FROM foo` are missed. False-negative edge case. (Same scanner as S-4.) |
| M-4 | peer P-5 | minor | static-inspection | `scripts/verify-handoff-base.sh:60` | Unconditional `git fetch` with no `--skip-fetch`/offline mode and no comment; airgapped adopters get an opaque failure. Add a `--skip-fetch` flag + a network-dependency comment. |
| M-5 | gemini X-7 | minor | static-inspection | `scripts/verify-lifecycle.sh:1672` | `actual_executed_family in author_families` is an exact-family match while `_validate_orchestrator_artifact` uses `same_provider`; align the two if provider-level exclusion is intended. |
| M-6 | alignment A-2 (= gemini's omission of B4) | minor | static-inspection + direct-run (git grep) | absent — `templates/07-final-approval-gate.md` | Retro **B4** (dispatched final-approval defers authoritative proof to post-commit `verify-d6-gate.sh`) is undocumented and not deferred. P2; add a one-line note or scope-out. |
| M-7 | alignment A-3 = peer P-6 | minor (transparency) | direct-run (grep) | `manifest/deliverable-manifest.schema.yaml` `concurrency_envelope` | `concurrency_envelope` is declaration-only with no consuming verifier; the parallel `post_d6_change_disposition` IS consumed. Add a "declaration-only; enforced by review discipline" schema comment. |

**Gemini elevation/downgrade summary (rule 1 + 2 disposition):**
- **Elevated to should-fix (corroborated by direct-run):** X-2 → S-2, X-3 → S-5 (conditional), X-4 → S-4, X-5 → S-3. Gemini filed X-1/X-2/X-3 as "Blocking"; under the evidence-cap rule none could stand as a blocker on gemini's `static-inspection` cap, so each was independently reproduced. X-2/X-3/X-5 reproduced; they land as should-fix (not blocker — see "Why none of gemini's findings become a *blocker*" below).
- **Downgraded / effectively dismissed:** X-1 → M-1 (the spoof does **not** reproduce; the inference is same-provider-self-attestation — see Contradictions C-1). X-1 is the single most consequential gemini claim and it is a **misread of the threat model**, not a real bypass.

## Preserved blockers (merge-blocking)

- **ID:** B-1
- **Raised by:** claude-sonnet / peer (P-1). Corroborated by gemini / adversarial (X-3, same file) and by claude-sonnet / peer (P-2, root-cause: the file is unexercised).
- **Description:** `scripts/verify-post-d6-scope.sh` uses `mapfile -t` (a bash 4.0+ builtin). macOS ships `/bin/bash` 3.2.57, where `mapfile` does not exist. The script aborts at line 57 with `mapfile: command not found` and exit code **127** — it never reaches any of its actual scope-gate logic. The repo elsewhere explicitly avoids `mapfile` for exactly this reason (`post-rebase-tracker-restamp.sh` carries the comment "Portable read-loop form (macOS default bash 3.2 lacks `mapfile`)").
- **Location:** `scripts/verify-post-d6-scope.sh:57`
- **Evidence:** **direct-run** — `bash --version` → `GNU bash, version 3.2.57(1)-release (arm64-apple-darwin25)`; `/bin/bash --version` → same. `bash scripts/verify-post-d6-scope.sh --base main templates/` → `scripts/verify-post-d6-scope.sh: line 57: mapfile: command not found`, `EXIT=127`. No bash 4+/5 interpreter is present on this machine (`for b in /opt/homebrew/bin/bash /usr/local/bin/bash …` enumerates only 3.2.57), so the default-interpreter failure is total.
- **Reproduction:** On any stock macOS, `bash scripts/verify-post-d6-scope.sh --base main templates/`.
- **Why this is blocker-grade (not a downgraded should-fix):** It is a NEW file introduced by this PR; it is the post-D.6 normative-scope gate (a strict-P3-adjacent control surface, retro B3); and it is *categorically* non-functional on the framework's own documented primary developer platform. This is direct-run evidence from a formal lens with a clean reproduction — preserved under template 06 P5 rule 1. (Note: this also silently disables S-5's bypass on bash 3.2 — but the correct read is "the gate does not run at all," which is strictly worse than "the gate has a bypass.")
- **Required action:** Replace `mapfile -t changed < <(git diff --name-only "$base" -- "${paths[@]}")` with a portable read loop, e.g. `changed=(); while IFS= read -r line; do changed+=("$line"); done < <(git diff --name-only "$base" -- "${paths[@]}")`. While here, also close S-5 (frontmatter-scoped marker parse) since the script must be rewritten anyway.

## Downgraded blockers (now should-fix or minor)

- **gemini X-1 → M-1 (minor).** **Downgrade reason:** judgment/threat-model misread, contradicted by direct inspection (does not reproduce as a spoof). Filed by gemini as "Blocking"; gemini's evidence cap is `static-inspection`, so it could not stand as a blocker regardless. My direct-run reproduction (4 scenarios, real `verify-family-dispatch.sh`) shows the inference at `:1510-1511` fires **only** when the dispatch entry is itself `family: gpt` with a `gpt-*` literal — a same-provider self-attestation, not a cross-provider selection. The cross-provider attack gemini describes (a non-gpt orchestrator pinning a GPT model) is blocked: a `family: gemini` entry pinning `gpt-4` FAILs `p14-model-pin`; a mixed bundle FAILs `p14-model-pin-mixed-bundle`; an explicit `authoring_session_family: gemini` FAILs the provider-mismatch check. See Contradictions C-1 for the full evidence. The only residual (M-2/X-8: `o1`/`o3` not inferred) is a narrow ergonomic gap, not a bypass.
- **gemini X-2 → S-2, X-3 → S-5, X-5 → S-3 (should-fix, ELEVATED not downgraded).** Filed as "Blocking" but reproduced as real defects; per "Why none become a *blocker*" below, they hold at should-fix.

## Should-fix findings
S-1 (peer P-2), S-2 (gemini X-2, elevated), S-3 (gemini X-5, elevated), S-4
(gemini X-4, elevated), S-5 (gemini X-3, elevated/conditional), S-6 (peer
P-3), S-7 (gemini X-6), S-8 (alignment A-1 / retro A7). See the consolidated
table for evidence class, file:line, and action on each.

**Why none of gemini's reproduced findings become a *blocker* (only B-1 is):**
S-2/S-3/S-4/S-5/S-7 are all silent-bypass vectors in the *new authoring/D.6
scanners*. They are genuine and reproduced, but each is a fail-**open** on an
**advisory adopter-authoring aid**, not a strict-P3 lifecycle gate, and none is
wired into `verify-all.sh` or any lifecycle receipt path (so none can produce a
false strict-P3 PASS today). They harden a defense-in-depth surface and should
be fixed in D.4, but they do not block merge by themselves (template 06 P5
rule 4). B-1 is categorically different: it is a total non-function of a new
gate on the primary platform, with a clean direct-run repro.

## Minor findings
M-1 (gemini X-1, downgraded), M-2 (gemini X-8), M-3 (peer P-7), M-4 (peer
P-5), M-5 (gemini X-7), M-6 (alignment A-2 / retro B4), M-7 (alignment A-3 =
peer P-6 / `concurrency_envelope`). See table.

## Contradictions
A genuine fact-level contradiction between the alignment lens and the
adversarial lens, resolved by direct inspection + reproduction.

- **Contradiction C-1 — Does the `family:gpt`/`gpt-*` inference in
  `verify-family-dispatch.sh:1510-1511` break P14 by enabling cross-provider
  orchestrator spoofing?**
  - **Gemini (adversarial) says:** YES — "A Gemini orchestrator can spoof GPT
    authorship to illegally draft a GPT literal model pin, completely
    bypassing the P14 explicit-attestation check" (X-1, filed Blocking).
    Evidence class: `static-inspection`.
  - **Alignment (claude-opus) says:** NO — the inference fires only when "the
    dispatch entry is itself `family: gpt` with a `gpt-*` literal — self-evident
    same-provider attestation, not cross-provider selection," and the
    cross-provider FAIL branch is preserved verbatim (§1, §4). Evidence class:
    `static-inspection`.
  - **Resolution: ALIGNMENT IS CORRECT (direct-run reproduction).** I built
    four real intents and ran `verify-family-dispatch.sh --allow-pending`:
    - **(A)** `family: gpt`, `expected_model: gpt-4`, no `authoring_session_family`
      → `OK` (this is the inference path; it is a GPT entry selecting a GPT
      model — same provider, no escalation).
    - **(B)** `family: gemini`, `expected_model: gpt-4`, no
      `authoring_session_family` → `FAIL p14-model-pin … intent lacks
      top-level authoring_session_family` (the inference does NOT fire because
      `fam != "gpt"`; the spoof gemini describes is blocked).
    - **(C)** mixed bundle `{gpt:gpt-4, gemini:gemini-1.5-pro}` → `FAIL
      p14-model-pin-mixed-bundle: literal expected_model pins span multiple
      providers` (caught at `:1440`, before the per-entry inference).
    - **(D)** `family: gpt`, `gpt-4`, explicit `authoring_session_family: gemini`
      → `FAIL p14-model-pin … provider 'gpt' … but authoring_session_family
      'gemini' (provider 'gemini')` (explicit cross-provider attestation still
      rejected).
    There is no input by which a non-GPT orchestrator pins a GPT model and
    passes. Gemini's X-1 is a misread of which session the inference attests
    for. Recorded as **M-1 (minor)**, downgraded. (Not a halt: resolvable by
    direct inspection.)

No other fact-level contradiction. The alignment-vs-peer/adversarial verdict
split is a **judgment** split (doctrine-clean vs. implementation-hardening),
not a fact contradiction — reconciled in the Decision summary.

## Agreement analysis
- **Issues raised by ≥2 families (high-confidence):**
  - `verify-post-d6-scope.sh` is defective: **peer P-1** (`mapfile`) + **peer
    P-2** (unexercised) + **gemini X-3** (marker bypass). Three independent
    signals on one new file → B-1 + S-1 + S-5. This convergence is the
    strongest signal in the round.
  - `verify-d6-gate.sh` gated path is fragile: **peer P-3** (PyYAML silent
    degradation, S-6) + **gemini X-5** (lowercase `passed` bypass, S-3). Two
    independent defects on the same new code path.
  - `concurrency_envelope` is declaration-only with no verifier: **alignment
    A-3** + **peer P-6** (M-7). Both lenses agree it is acceptable (matches
    retro C5's "field + rule, not gate" ask) but worth a clarifying comment.
  - `verify-authoring-constraints.py` proximity/AC false-match class: **gemini
    X-4** (substring, S-4) + **peer P-7** (DML-FROM false-negative, M-3) —
    same scanner, complementary edge cases.
- **Issues raised by 1 family with reproduction (evidence-preserved):**
  - B-1 (peer P-1, direct-run, blocker). S-2 (gemini X-2, elevated via my
    direct-run). S-7 (gemini X-6, elevated via my direct-run). S-8 (alignment
    A-1, direct-run git-grep absence). M-4/M-5 (single-lens minors).
- **Issues raised by 1 family without reproduction (downgraded):**
  - gemini X-1 → M-1 (downgraded; my direct-run reproduction actively
    *refuted* it). gemini X-8 → M-2 (static-inspection minor, accepted as a
    narrow residual of M-1).

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed (all families, as filed)      | 4 (peer 1 + gemini 3; alignment 0) |
| Blockers preserved                              | 1 (B-1) |
| Blockers downgraded to should-fix               | 3 (gemini X-2/X-3/X-5 → S-2/S-5/S-3; elevated to should-fix from "Blocking", not preserved as blockers) |
| Blockers downgraded to minor                    | 1 (gemini X-1 → M-1; refuted by direct-run) |
| Should-fix findings (total)                     | 8 (S-1…S-8) |
| Minor findings (total)                          | 7 (M-1…M-7) |

| Family | Claimed (blockers) | Preserved (as blocker) | Downgraded | Evidence cap |
|--------|--------------------|------------------------|------------|--------------|
| claude-sonnet (peer) | 1 | 1 (B-1) | 0 | direct-run (uncapped) |
| claude-opus (alignment) | 0 | 0 | 0 | direct-run (uncapped) |
| gemini (adversarial) | 3 | 0 | 3 → should-fix (X-2/X-3/X-5), 1 of which (X-1) was filed Blocking and went to minor | static-inspection |

`Evidence cap` reflects each family's declared
`cli_capability_matrix[<family>].evidence_cap`. Gemini's `static-inspection`
cap is why all three of its "Blocking" filings were subject to the rule-1
evidence-cap downgrade and required independent reproduction; three of the four
flagged behaviors reproduced (elevated to should-fix), one (X-1) was refuted.

## Required actions for author (D.4 fix phase)
Each action cites the finding ID(s) it closes. Order by severity.

1. **[closes B-1, S-5]** Rewrite `scripts/verify-post-d6-scope.sh` to be
   bash-3.2-portable: replace the `mapfile -t` at line 57 with a `while IFS=
   read -r` loop. In the same rewrite, scope the disposition-marker grep to the
   YAML frontmatter (first `---` block) instead of the whole file body, so a
   marker in an HTML comment / prose can no longer bypass the gate.
2. **[closes S-1]** Add fixture coverage for both new bash verifiers
   (`verify-post-d6-scope.sh` against a temp git repo; `verify-handoff-base.sh`
   via a `--skip-fetch`/local-bare-repo path) in
   `examples/v1_10_3-pr160-hardening-fixture.py`, and correct the remediation
   log (`docs/logs/2026-06-04_v1-10-3-pr160-remediation.md:30-31`): only
   `verify-authoring-constraints.py` is wired into `verify-all.sh`, not the two
   bash verifiers. (This coverage gap is *why* B-1 shipped.)
3. **[closes S-2]** In `verify-authoring-constraints.py` `select_region`
   (`:136-138`): when `--start-regex` is supplied but does not match, fail with
   a non-zero exit instead of returning `""` (which currently makes
   `--expect absent` pass vacuously).
4. **[closes S-3]** In `verify-d6-gate.sh:165`, add `re.IGNORECASE` to the
   gated/withheld PASSED-row search so lowercase `| passed |` is caught.
5. **[closes S-6]** In `verify-d6-gate.sh:126-137`, add a `yaml is None` guard:
   if the raw text matches `^status:\s*(gated|withheld)`, emit "PyYAML required
   for gated/withheld D.6 detection" and exit 1 (mirror the existing python3
   soft-skip pattern) instead of silently falling through to the gate-table
   parser.
6. **[closes S-4, M-3]** In `verify-authoring-constraints.py`: make
   `proximity` (`:52`) use word-boundary / space-padded matching so `engine`
   no longer matches `engineering`; and simplify `DEFAULT_IMPL_DETAIL_RE`
   (`:18-25`) so bare `INSERT INTO … VALUES` / `DELETE FROM` DML is caught.
7. **[closes S-7]** In `verify-authoring-constraints.py`
   `acceptance_criteria_ranges` (`:73-94`), recognize Setext (`===`/`---`)
   headings in addition to ATX, so a Setext "Acceptance Criteria" section is
   still scanned.
8. **[closes S-8]** Either add a one-paragraph re-review protocol (retro A7:
   after a revision, re-run the lens against the original/restored artifact and
   reconcile renumbered findings) to `playbook.md`/`templates/16`, OR record an
   explicit "A7 deferred to a follow-up slice" line in the remediation log.
9. **[optional — closes M-1, M-2, M-5, M-7]** Low-priority polish: comment the
   GPT inference as intentionally same-provider-only and extend it to `o1`/`o3`
   (or drop the inference and require explicit attestation); align the
   `actual_executed_family` exact-match vs `same_provider` check in
   `verify-lifecycle.sh:1672`; add a "declaration-only" comment to the
   `concurrency_envelope` schema field. M-4 (`verify-handoff-base.sh
   --skip-fetch`) and M-6 (retro B4 note) may be batched here or deferred.

## Smoke-check re-baseline implications

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| B-1 | no | n/a | none — B-1 fixes script-internal array population (`mapfile` → read loop) and frontmatter-scoped grep; the script's stdout success/fail lines and exit codes are unchanged. No manifest `smoke_checks[*].command` regex consumes `verify-post-d6-scope.sh` output (it is not wired into `verify-all.sh`). |

Every row is "no" → the D.4 fix-author confirms no smoke re-baseline is needed
for the preserved blocker. (D.4 should still add the new fixture cases per S-1,
which is additive and does not alter existing smoke regexes.)

## Decision summary
**Needs Fixes (Request changes).** The alignment lens correctly Approves on
doctrine: every new contract maps onto an existing framework principle (P3
author-family exclusion via `authorship.*`/`actual_executed_family`; P14
same-provider carve-out; P9 honest D.6 terminal states), the patch-version bump
is honest under `framework.md:1081-1105` and the v1.10.x precedent, the schema
changes are additive and backward-compatible (direct-run: existing manifests
validate), and the three new CLIs satisfy contract-enumeration discipline. A
doctrine-clean change can nonetheless fail D.2 on implementation defects, and
this one does. There is one preserved, direct-run-reproduced **blocker**: the
new post-D.6 scope gate `verify-post-d6-scope.sh` is categorically
non-functional on macOS bash 3.2 (`mapfile: command not found`, exit 127) — it
never executes its gate logic. The reason it shipped is itself a finding:
neither of the two new bash verifiers is exercised by `verify-all.sh` or any
fixture (S-1), so `verify-all: PASSED` is green *despite* the broken gate and
the scanner bypass vectors. Of gemini's three "Blocking" filings, the
evidence-cap rule (gemini is capped at `static-inspection`) required
independent reproduction: X-2/X-3/X-5 reproduced and are elevated to should-fix
(real fail-open bypasses in advisory authoring/D.6 scanners — defense-in-depth,
not strict-P3 gates), while X-1 — the most consequential, a claimed P14
cross-provider spoof — was **refuted** by direct-run reproduction (the
inference is a same-provider self-attestation; every genuine cross-provider
case FAILs) and downgraded to minor. The fix set is mechanical and well-bounded
(one portability rewrite + one regex flag + a handful of scanner-hardening
edits + fixture coverage); nothing requires a doctrine or schema change.

## Round history
- **D.2 / round r1 (this round):** `preserved_blocker_ids: ["B-1"]`. First
  review round for this deliverable at D.2/D.3; no prior round to compare. No
  circuit-breaker concern (single round). After the D.4 fix lands, the next
  consolidation round should show B-1 closed and a fresh (non-overlapping)
  preserved list, or Approve.
