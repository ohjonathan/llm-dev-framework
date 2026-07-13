---
id: i198-readj-B.1-claude-peer
deliverable_id: i198-readj
phase: B.1
role: peer
family: claude
evidence_labels_used:
  - direct-run
status: completed
---

# Peer Review — i198-readj / B.1 / Claude

## Source binding

I bound to Git objects only. I did not reuse any historical or sibling review
conclusion, and I read no claims packet.

The frozen target as cited in my dispatch prompt,
`75a37e3fa5c3e73168758bc3a9e0901c82df6d84`, **does not exist in this
repository** (`git cat-file -t` → `fatal: could not get object info`). The
abbreviation `75a37e3f` is unique and resolves to
`75a37e3f891e1595b8f86714754a14b291d7e06a` ("docs(i198): freeze
re-adjudication charter"), which is the Phase-A charter commit the prompt
describes. I therefore bound to `75a37e3f891e1595b8f86714754a14b291d7e06a` and
raise the bad citation as Finding 1.

| Binding | Value | Verified |
|---|---|---|
| B.1 target (actual) | `75a37e3f891e1595b8f86714754a14b291d7e06a` | `git rev-parse` |
| Routed control commit | `3868777b069d2a2dbe78329a7c9438c21bedab20` | exists |
| Changed-path base | `ac07e5d2eb61f284fbfebb032881e9d94ae252e9` | exists |
| PR #200 first parent | `a2832fb347626ca7124e728908f7cf9bafb283ab` | `= ec6674b9^1` |
| PR #200 merge | `ec6674b906e56a68b55d476ca1632a01a2fa92f2` | exists |
| PR #200 branch head | `c3e9fe081e0963ccd068bdb1353f5250ed7bf096` | `= ec6674b9^2` |
| Merge / branch-head tree | `28340cbb6801043b94d428e1ed0a4d6edd00bd4b` | identical for both |

Sources read at the target: `docs/specs/i198-readj-spec.md`,
`manifests/i198-readj.yaml`,
`docs/v2/handoffs/2026-07-13_i198-readj-kickoff.md`,
`docs/specs/issue-198-agy-health-classification-spec.md`,
`docs/trackers/issue-198-agy-health-classification.md`,
`docs/reviews/issue-198-agy-health-classification-D.6-final-approval.md`,
`review-board/issue-198-agy-health-classification/lifecycle-receipts.yaml`,
and all fourteen governed paths.

All fourteen governed blob IDs in the charter's Phase-A table match the routed
target byte for byte, and every one is unchanged at the B.1 target — the
behavior freeze the charter asserts is real (evidence row E2).

## Eight-invariant audit

I did not accept the fixtures' green exits as proof of coverage. For the
guards that could plausibly be vacuous I exercised the shipped classifier
directly against adversarial inputs, and for invariant 1 I mutated a **temp
copy** of `scripts/_lib/agy-health.sh` (no repo file was touched) to confirm
the guard is load-bearing rather than incidentally satisfied.

| # | Invariant | Shipped mechanism | Non-vacuous detection | Result |
|---|---|---|---|---|
| 1 | Exact long flags | `agy_help_has_flag` boundary regex, `agy-health.sh:42-47` | Stub mode `partial_drift` (`v1_10_0-agy-substrate-fixture.py:140-148`) advertises `--print-timeout` but **not** `--print`; asserted to halt preflight | PASS — real fn rejects; naive-substring mutant accepts (violation reproduced), so the regex is load-bearing (E5) |
| 2 | Advertised auth-status only | `agy_help_advertises_auth_status` (`:49`); `UNOBSERVABLE_NO_STATUS_COMMAND` in `cli-probe.sh` | Stub `no_auth_status_command` exits 77 if `agy auth status` is ever called; `AGY_AUTH_STATUS_CALLED_MARKER` records invocation | PASS — absence yields the literal, never a fabricated auth failure |
| 3 | Wrapper-owned logs | `agy_help_advertises_log_file` (`:54`); argv at `dispatch-family-review.sh:3277` passes `--log-file` | Stub `no_log_file` mode + `case_prompt_file_reference_without_log` prove the `@file` contract holds *without* the flag, and the flag is used when advertised | PASS |
| 4 | Startup-class precedence | `agy_classify_streams` (`:137-177`) classifies a **combined** stream, listener → sandbox → auth | Direct probe: listener+sandbox+auth → `local-listener-blocked`; sandbox+auth → `sandbox-filesystem-denied`; unmatched → no class. Fixture cases `auth_stdout_listener_stderr` / `sandbox_stdout_listener_stderr` assert precedence is global, not stream-ordered | PASS (E6) |
| 5 | Remediation precision | `agy_status_requires_auth_login` (`:179`) | Direct probe over all four classes: only `auth-unavailable` returns 0; listener, sandbox, and empty return 1 | PASS (E5) |
| 6 | Ordered log-only recovery | `agy_log_auth_recovered_after_failure` awk rule (`:79-100`) | Direct probe: ordered failure→keyring→silent-auth = recovered; the same markers with the failure **after** them = `auth-unavailable` (fatal); the identical recovered text on **stderr** = `auth-unavailable` (fatal) | PASS — recovery is genuinely order-sensitive and log-only (E5) |
| 7 | Canonical prompt delivery | `agy --log-file … --sandbox --print-timeout … --print "@$canonical_prompt_abs" … </dev/null` (`dispatch-family-review.sh:3277`); `agy_version_supports_print_file_reference` (`:19`) | Five version stub modes (incompatible, prerelease, extra-component, leading-zero, dangling-build) + `case_prompt_file_mutation_rejected`; stdin detached in the shipped argv | PASS — fail-closed floor `1.1.1`, prereleases refused |
| 8 | Retirement remains closed | `execution_cli_fallback.allowed:true` refused at arg-time; no direct-Gemini route | `git grep 'command -v gemini\|expected_cli: gemini'` in the dispatcher → **no hits**; fixture cases `fallback_policy_allowed_rejected` and `expected_cli_gemini_override_for_agy_intent` | PASS |

All six governed fixtures pass at the target (`rc=0`, E3), and the three shell
scripts parse (`bash -n`, `rc=0`). Every invariant has an operator-visible
failure mode: preflight halt, a fatal class string, or a refused dispatch.
None is detectable only by reading the source.

## Maintenance-delta audit

The charter claims "Eleven governed paths changed" in
`ec6674b9..3868777b`. **Confirmed exactly:** eleven of the fourteen changed;
`v1.10.0-agy-fallback-contract-spec.md`, `f36-wrapper-integration-fixture.py`,
and `gemini-wrapper-maintenance-fixture.py` are byte-identical (E4).

The delta's substantive AGY effects are mapped truthfully: `60551f4b` →
invariant 6 (the awk ordering rule), `d7f3dbdc` → invariant 7 (`@file` +
version floor). Both refine, and neither weakens, the invariant they touch.
The OpenCode/i205 rows (`88426b58`, `71f509d6`, `76a1951a`, `2d7442b5`) are
correctly held outside certification: I confirmed they do not alter the AGY
classifier or the AGY dispatch argv.

**The boundary does not sweep in unrelated OpenCode/release behavior, and it
does not miss a relevant AGY change — but the delta table is not exhaustive.**
Two commits in the delta touch governed, invariant-bearing files and have no
row: `20270846` ("Gate GPT host flag by Codex capability") and `7525c6cd`
("Harden GPT Codex dispatch artifact writes"), both touching
`scripts/dispatch-family-review.sh` and `scripts/cli-probe.sh`. I inspected
both rather than assume: every hunk is confined to the `gpt)` case arm of
`invoke_cli_attempt`, the `gpt)` arm of `argv_redacted`, and a
`[[ "$family" == "gpt" ]]`-guarded feature probe; the `cli-probe.sh` edits are
one emitted table string inside `if [[ "$family" == "gpt" ]]`. No AGY code
path is reached. They are genuinely orthogonal to the eight invariants, so the
charter's substantive scope holds — but a reviewer who trusted the table as a
complete enumeration would not have known to check them. See Finding 2.

## History, scope, and authority audit

**The historical record is described truthfully.** I verified each claim
against the objects rather than the charter's prose:

- Historical receipts show B.1 = Claude (peer) + GLM (adversarial); D.2 = GLM;
  D.5 = GLM. No Gemini receipt anywhere; no Claude at D.2/D.5. This matches the
  charter's "B.1 had completed Claude and GLM evidence; D.2 and D.5 had
  completed GLM evidence" exactly.
- Historical D.6 frontmatter is `status: gated`, `strict_p3_certified: false`.
- `provider_limited_fallback_complete` appears **nowhere** in the historical
  D.6 or tracker, so "the maintainer merged without claiming
  `provider_limited_fallback_complete`" is accurate. (The D.6 field
  `provider_limited_fallback: true` is a different, weaker assertion and does
  not contradict the charter.)

**The historical record is protected from mutation.**
`scripts/verify-changed-path-scope.sh` is a strict **allowlist**: every changed
path must match `scope.allowed_paths ∪ scope.allowed_path_patterns`, and
`forbidden_paths` hard-wins over an allowed match. The manifest's allowed set
is exactly the `i198-readj` namespace, so no governed product path and no
historical issue-198 path can change without failing `G-scope-1`. Gates
`G-target-1` and `G-history-1` add independent byte-equality checks, and
`G-history-1`'s globs cover all four 2026-07-09 logs, the historical prompts,
raw captures, and the sidecars (which live under
`review-board/issue-198-agy-health-classification/.route-attestation/`). The
immutability boundary is real and enforced mechanically, not merely asserted.

**Charter fidelity.** The charter's eight invariants faithfully cover the
historical spec's seven numbered requirements (exact-flag detection splits into
charter 1 and 3), plus invariant 7, which is *current* behavior introduced by
`d7f3dbdc` after PR #200. That is coherent and correct: the decision is about
what is shipped now, and the charter maps invariant 7 to its delta commit
rather than backdating it to PR #200.

**Roster, exception, dispositions, authority.** `model_assignments` seat Codex
only at A/B.3/C/D.3/D.4/D.6 and give B.1/D.2/D.5 to exactly Claude (peer),
Gemini (alignment), and GLM (adversarial); `authorship.deliverable_author_family:
codex` keeps the author family off every counted receipt. Gemini's
`evidence_cap: static-inspection` with `shell: false` is declared in the
`cli_capability_matrix` and matches the charter's truthful cap — countable
without claiming execution. The stop dispositions are coherent and
non-overlapping (`re_adjudication_blocked` for a reproduced product blocker,
`provider_limited_authorization_required` for an incomplete counted provider,
stop-only for prerequisite/scope/verifier defects), no fallback or
two-of-three cardinality is authorized, and merge/closure stay
maintainer-deferred. The charter is implementable as an evidence-only
lifecycle and is sufficient to decide current issue closure.

## Findings

### Finding 1 — Frozen B.1 target SHA does not exist (blocker; new lifecycle artifacts, not product)

- **Citations:** `docs/trackers/i198-readj.md:28` and `:29` (committed in
  `0d58dd8c`); `review-board/.prompts/i198-readj-B.1-claude-peer.prompt.md:5`
  and `:24`; `review-board/.prompts/i198-readj-B.1-gemini-alignment.prompt.md`.
- **Proof:** `git cat-file -t 75a37e3fa5c3e73168758bc3a9e0901c82df6d84` →
  `fatal: git cat-file: could not get object info` (exit 128). The actual
  Phase-A charter commit is `75a37e3f891e1595b8f86714754a14b291d7e06a`
  (`git rev-parse 75a37e3f`, exit 0). The two SHAs share only the 8-char
  prefix; the remaining 32 characters differ.
- **Observed result:** The tracker's "Frozen B.1 target" and at least two of
  the three counted B.1 seat prompts bind the wave to a non-existent Git
  object. Any seat or D.5 verifier that runs `git show <cited-sha>` verbatim
  gets `fatal: bad object`, so the target binding is not reproducible as
  written. This defeats the charter's own requirement of a "target-bound
  verdict" for every seat.
- **Impact:** Not a product blocker and not a scope escape. It is a defect in
  *new* lifecycle artifacts, which the charter explicitly makes D.4-correctable
  ("D.4 may correct only malformed new lifecycle artifacts; any affected board
  reruns freshly").
- **Suggested action:** Correct the SHA to
  `75a37e3f891e1595b8f86714754a14b291d7e06a` in the tracker and in all three
  B.1 prompts, then rerun the full fresh B.1 wave against the corrected
  target. My substantive conclusions below are unaffected — I bound to the
  correct object — but the wave's evidence should not stand on a citation that
  does not resolve.

### Finding 2 — Maintenance-delta table is under-inclusive (non-blocking; charter accuracy)

- **Citation:** `docs/specs/i198-readj-spec.md`, "Maintenance delta since
  PR #200" table.
- **Proof:** `git log --oneline --no-merges ec6674b9..3868777b -- scripts/_lib/agy-health.sh scripts/cli-probe.sh scripts/dispatch-family-review.sh examples/v1_10_0-agy-substrate-fixture.py`
  (exit 0) lists eight commits; `20270846` and `7525c6cd` have no row in the
  charter's table.
- **Observed result:** Both are confined to the `gpt)` arm of
  `invoke_cli_attempt` / `argv_redacted` and a `family == "gpt"` guard, so they
  do not affect the eight AGY invariants (verified hunk by hunk, E7). The
  charter's substantive boundary therefore holds; the table simply does not
  enumerate every governed-path commit while reading as though it does
  ("Eleven governed paths changed. Reviewers must evaluate these effects").
- **Suggested action:** Add a row for the GPT `code_mode_host` commits marked
  "shared dispatcher, GPT-branch only; no AGY invariant effect", or add a
  closing sentence stating that no other governed-path commit in the delta
  touches an AGY code path. Either makes the enumeration honest about its own
  completeness.

### Finding 3 — `forbidden_paths` covers only part of the governed surface (nit; defense-in-depth)

- **Citation:** `manifests/i198-readj.yaml`, `scope.forbidden_paths`.
- **Proof/observed result:** The list omits `README.md`, all six
  `examples/*.py` fixtures, both `docs/specs/v1.10.0-*` specs, and
  `docs/adopter-v1-10-0-upgrade-guide.md`, though all fourteen are governed and
  read-only. This is **not** a hole: `verify-changed-path-scope.sh` enforces an
  allowlist (§4-9 of that script), and `G-target-1` independently asserts
  byte-equality for all fourteen, so a write to any of them fails two gates.
- **Suggested action:** Optional. Listing the remaining ten governed paths under
  `forbidden_paths` would make the no-touch intent explicit at the manifest
  layer instead of relying on the allowlist's complement.

## Positive observations

- The charter's factual claims survived first-hand checking: all fourteen blob
  IDs, the merge/branch-head tree identity, the first/second parents, the
  eleven-path delta count, and the per-family historical receipt pattern were
  each reproduced from Git objects.
- Invariant 4's classifier deliberately concatenates stdout, stderr, and log
  into one `combined_text` before ranking, so precedence is global rather than
  source-ordered — a subtle correctness property, and the fixture asserts it
  explicitly with the `auth_stdout_listener_stderr` case.
- Invariant 6 is the sharpest piece of the design: the awk rule requires
  `last_keyring_auth > last_failure` **and** `last_silent_auth >
  last_keyring_auth`, and the recovery exception is unavailable to
  stdout/stderr. I confirmed both halves fail closed.
- The `partial_drift` stub is a genuine adversarial control, not a no-op: it
  encodes the exact naive-substring bug that would violate invariant 1, and my
  mutant reproduced that bug when the boundary regex was removed.
- Evidence-only discipline is enforced by construction (allowlist scope gate +
  two byte-equality gates), not by reviewer good behavior.

## No product blocker

**I reproduced no blocker in the shipped issue-198 surface.** All eight
invariants hold on the current governed blobs, every governed fixture passes,
and the delta's AGY-relevant commits refine rather than weaken invariants 6
and 7. Findings 1–3 are defects in the new lifecycle artifacts and the charter
text; none requires a product-code change, and none should trigger
`re_adjudication_blocked`.

## Command evidence

All commands were read-only. I changed no file other than this artifact, and
ran no `checkout`, `switch`, `reset`, `clean`, `add`, `commit`, `rebase`, or
`merge`. `verify-all.sh` was not run. The invariant-1 mutant was written to a
`mktemp -d` directory and deleted; no repository file was modified.

| # | Command | Exit | Observed |
|---|---|---|---|
| E1 | `git cat-file -t 75a37e3fa5c3e73168758bc3a9e0901c82df6d84` | 128 | `fatal: could not get object info` — prompt/tracker SHA is not an object |
| E1b | `git rev-parse 75a37e3f` | 0 | `75a37e3f891e1595b8f86714754a14b291d7e06a` (actual charter commit) |
| E2 | `git rev-parse <target>:<path>` ×14, vs charter table and vs `3868777b` | 0 | All fourteen blob IDs match the table; all unchanged at the B.1 target |
| E2b | `git rev-parse ec6674b9^{tree} c3e9fe08^{tree}`; `git rev-parse ec6674b9^1 ec6674b9^2` | 0 | Both trees `28340cbb…`; parents `a2832fb3…` / `c3e9fe08…` — lineage claims exact |
| E3 | `bash -n` (3 scripts); `python3 -m py_compile` (6 fixtures); `python3 examples/<each>.py` ×6 | 0 | All parse, compile, and pass (substrate, f36, gemini-maintenance, post-cutoff, redispatch, v1_7_1) |
| E4 | `git diff --numstat ec6674b9..3868777b -- <14 governed paths>` | 0 | Exactly 11 changed; fallback-contract spec, f36 and gemini-maintenance fixtures unchanged |
| E5 | Sourced target copy of `agy-health.sh` in `mktemp -d`; probed `agy_help_has_flag`, `agy_status_requires_auth_login`, `agy_classify_log_text`, `agy_classify_streams`; re-probed a naive-substring mutant | 0 | inv1 real=reject / mutant=accept (violation reproduced); inv5 only `auth-unavailable` → login; inv6 ordered=recovered, failure-after=fatal, stderr=fatal |
| E6 | Same harness, `agy_classify_streams` over combined listener+sandbox+auth, sandbox+auth, unmatched | 0 | `local-listener-blocked`, `sandbox-filesystem-denied`, no class — precedence and no-remediation hold |
| E7 | `git show --format= -U4 {20270846,7525c6cd} -- scripts/dispatch-family-review.sh scripts/cli-probe.sh` | 0 | Every hunk inside `gpt)` arm / `family == "gpt"` guard; no AGY path touched |
| E8 | `git grep -nE 'command -v gemini\|expected_cli: gemini' <target> -- scripts/dispatch-family-review.sh` | 1 | No hits — direct-Gemini route absent (invariant 8) |
| E9 | `git show <target>:review-board/issue-198-agy-health-classification/lifecycle-receipts.yaml`; `git grep provider_limited_fallback_complete` over historical D.6/tracker | 0 / 1 | B.1 = claude+glm, D.2 = glm, D.5 = glm, no gemini; `provider_limited_fallback_complete` absent — charter's history description truthful |
| E10 | `grep -nE 'allowed_path\|forbidden_path' scripts/verify-changed-path-scope.sh` | 0 | Allowlist semantics confirmed; `forbidden_paths` hard-wins over allowed match |

## Verdict

Request changes

The charter is substantively sound: it is complete, internally coherent,
implementable as an evidence-only lifecycle, and sufficient to decide #198
closure. All eight invariants hold on the current shipped blobs with
non-vacuous detection, the maintenance-delta boundary is correct in substance,
the historical gated record is described truthfully and protected
mechanically, and the roster, Gemini static-inspection exception, stop
dispositions, and maintainer authority are coherent. **There is no product
blocker.**

I request changes solely on Finding 1: the frozen B.1 target SHA committed in
the tracker and issued in the B.1 seat prompts is not a Git object, so this
wave's target binding does not reproduce as cited. Correct the SHA to
`75a37e3f891e1595b8f86714754a14b291d7e06a`, fold in Finding 2's delta-table
row, and rerun a fresh B.1 wave; on that corrected target my substantive
assessment is Approve.
