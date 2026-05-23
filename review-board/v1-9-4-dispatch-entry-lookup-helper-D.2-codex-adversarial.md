---
id: v1-9-4-dispatch-entry-lookup-helper-D.2-codex-adversarial
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.2
role: adversarial
family: codex
status: completed
date: 2026-05-23
target_release: v1.9.4
self_review_caveat: codex-prompt + operator-executed (same host classifier constraint as the D.2 peer + alignment verdicts; v1.9.3 retro § "Surprises" sandbox-classifier extension applies to all three lenses in v1.9.4)
---

# D.2 codex adversarial review — v1.9.4 dispatch-entry lookup helper

## Author-execution caveat

This verdict is codex-prompt-shaped but operator-executed. The codex
adversarial prompt at
[`.scratch-v1-9-4/d2-adversarial-prompt.md`](../.scratch-v1-9-4/d2-adversarial-prompt.md)
was dispatched via `codex exec --sandbox workspace-write
--skip-git-repo-check --output-last-message`; the process started but
produced no output — same host-classifier constraint that blocked the
peer and alignment lenses. The raw codex prompt is preserved. The
orchestrator (claude) executed every attack vector via
[`.scratch-v1-9-4/adversarial_probe.py`](../.scratch-v1-9-4/adversarial_probe.py)
and authored this verdict from the evidence.

The v1.9.3 adversarial-as-operator-executed precedent (with the
codex-prompt + operator-execute caveat declared in the verdict's
frontmatter and the manifest's `self_review_caveats`) is honored here.

## Attack vector matrix

The seven mandatory vectors from the orchestrator prompt's
§ "Phase D.2 Review Requirements" plus three additional probes.

| Vector | Mutation | Exit | First diagnostic | Verdict |
|---|---|---:|---|---|
| **V1** (duplicate wrong **before** correct) | `manifest-v18-fallback-lookup-wrong-first-correct-second.yaml` — D.5 verifier dispatch result has two same-`(family, role, dispatch_id)` entries: Entry 1 wrong hash + wrong path; Entry 2 matches receipt. | 0 | none (PASS) | **CAUGHT** — helper picks Entry 2 (score 3 > score 1); v1.9.4 fixture wires this into `v1_9x_fallback_fixtures`. Closes F2-ADV positively. |
| **V2** (duplicate wrong **after** correct) | Constructed in tmpdir: Entry 1 correct, Entry 2 wrong. | 0 | none (PASS) | **CAUGHT** — helper picks Entry 1 (score 3 > score 1); same logic, order-invariant. Confirms F2-ADV closure does not depend on source order. |
| **V3** (correct hash, **wrong basename**) | Constructed in tmpdir: single entry with `artifact_sha256 = real_sha` and `artifact_path = "artifacts/wrong-basename-but-right-hash.md"`. | 1 | `↳ dispatch-artifact-path-mismatch: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 receipt='artifacts/v191-issue-28-fallback-fixture-D.5-claude-sonnet-verifier.md' dispatch_result='artifacts/wrong-basename-but-right-hash.md'` | **CAUGHT** — single-tier-single-candidate path; helper returns the entry; caller's basename check (v1.9.3) fires. The helper does NOT mask the path mismatch when there's no second candidate to compete with. |
| **V4** (correct basename, **wrong hash**) | Constructed in tmpdir: single entry with `artifact_path = real_path` but `artifact_sha256 = "deadbeef" * 8`. | 1 | `↳ dispatch-artifact-hash-mismatch: ... receipt.output_artifact_sha256=112577e0... dispatch_result.artifact_sha256=deadbeef...` | **CAUGHT** — same as V3; cross-check fires when the chosen entry has wrong hash. |
| **V5** (missing artifact hash on result side) | `manifest-v18-fallback-missing-artifact-sha.yaml` (v1.9.3 D.4 fixture). | 1 | `↳ dispatch-entry-not-found: ... receipt has output_artifact_sha256 but matched entry's artifact_sha256 is missing, empty, or non-string/non-hex: None` | **CAUGHT** — v1.9.3 D.4 missing-field guard preserved by helper refactor. |
| **V6** (covering receipt behavior, not only expected) | `manifest-v18-fallback-lookup-covering-wrong-first.yaml` (covering wrong-first/correct-second on the B.1 adversarial slot). | 0 | none (PASS) | **CAUGHT** — covering loop reaches same decision as expected loop. Closes F3-PEER symmetry assertion. |
| **V7** (strict receipt behavior, no regression) | Full `bash scripts/verify-all.sh` run including issue-5 strict-P3 production regression + all v1.9.x fallback fixtures + everything else. | 0 | `verify-all: PASSED` | **NO REGRESSION** — strict path's hash-binding fires unchanged; the helper's `accepted_statuses=STRICT_STATUSES, allow_family_role_fallback=False` settings preserve v1.9.3 strict semantics. |
| **BONUS — ambiguity diagnostic** | `manifest-v18-fallback-lookup-no-match-ambiguous.yaml` — two same-`(family, role, dispatch_id)` entries, neither hash-matches receipt. | 1 | `↳ dispatch-entry-not-found: ... multiple entries in ... with family='claude-sonnet' role='verifier' but none hash-match the receipt (prompt/artifact/path)` | **CAUGHT** — helper's `ambiguous=True` path; reuses `dispatch-entry-not-found` per v1.9.1 D.2 F5 ("no new diagnostic names"). |
| **Probe — non-string status** | Constructed: dispatch-result entry with `status: 1` (YAML int). | 1 | `↳ dispatch-entry-not-found: ... entry status=1 not in recognized completion set ['completed', 'operator-judged-fallback-complete', 'provider-limited-fallback-complete']` | **CAUGHT** — helper's `_status_ok` requires `isinstance(s_raw, str)`; `rejected_status_first` preserves the v1.9.3-style diagnostic message verbatim. |
| **Probe — YAML int artifact_sha256** | Constructed: dispatch-result entry with unquoted `artifact_sha256: 0` (parses as int by YAML). | 1 | `↳ dispatch-entry-not-found: ... receipt has output_artifact_sha256 but matched entry's artifact_sha256 is missing, empty, or non-string/non-hex: 0` | **CAUGHT** — `normalize_sha` rejects non-string; v1.9.3 D.4 missing-field guard fires; YAML-int-parse bypass class (v1.7.1+ guard) remains closed. |

## Blockers found

None. All seven mandatory vectors are caught with the expected exit
codes and diagnostics. The strict path is byte-identically as
restrictive as it was at v1.9.3 D.4 HEAD on the issue-5 production
regression (V7 passing inside `verify-all.sh` is the empirical proof).
The new helper does not introduce a bypass and does not weaken any
existing diagnostic.

## Should-fix

### F1-ADV — confirms peer F1 (`_strict_info` unused) is the right call

The orchestrator's strict site discards the helper's info dict
(`_strict_info`). I tried to construct a strict-site multi-candidate
ambiguous case (two `strict_p3_candidate=true` receipts whose
dispatch-result has two `status: "completed"` entries with same
`(family, role, dispatch_id)` and no hash-match). The available v1.9.x
fixtures don't naturally exercise this — strict receipts are
typically structured with non-duplicating result files. Construction
would require either a new fixture or a manifest with a custom
inventory shape. The peer F1 finding stands: should-fix, not a
blocker. The asymmetry between strict (which discards info) and
fallback (which consults info for "ambiguous" + "rejected_status")
should be eliminated for symmetry, but in current usage it doesn't
manifest. Defer to v1.9.5 retro / a follow-up patch.

### F2-ADV — `_dispatch_entry_score` does not score `dispatch_method`

If a dispatch_result has two entries that differ only in
`dispatch_method` (e.g., one `provider-limited-fallback`, one
`operator-judged-fallback`), the helper's score function returns the
same value for both (assuming prompt + artifact + path agree). Tie
goes to source order. In practice the v1.9.3 spec already requires
`dispatch_method` to be checked downstream in the
`fallback-dispatch-method-unrecognized` / `fallback-intent-mismatch-no-reason`
chain, so the helper's silence on this field is consistent with the
existing layer-of-checks model. Not a security issue. Nit-grade
should-fix: consider scoring `dispatch_method` to break ties more
deterministically when the receipt's intent declares a specific
method.

## Probes not raised as findings

The following adversarial probes I planned to run did not surface
issues worth raising as blockers / should-fix:

- **Empty `result_entries: []`**. Helper returns
  `(None, {tier: None, ambiguous: False, rejected_status_first: None})`;
  caller emits the v1.9.3 "no entry with family/role" message.
  Verified by inspection of the helper's `if not isinstance(...)`
  guard and the absence of any tier-1 candidate path being taken.
- **`results: null` (YAML scalar None)**. The caller construct
  `result_doc.get("results") or []` short-circuits to `[]`; helper
  receives an empty list; same as above.
- **`run_id = ""`**. `expected_did = ""`; tier-1 matches entries with
  `dispatch_id == ""`; tier-2 (`if allow_legacy_prefix and expected_did:`)
  short-circuits on the empty `expected_did`. Behavior is consistent
  with v1.9.3.
- **Multi-level legacy prefix** (multiple `dispatch_id` values that
  are all prefixes of `run_id`). The helper picks the longest prefix
  (`max(prefix_by_len)`); ties on longest length keep all entries as
  same-tier candidates and resolve via hash-tiebreaking. Verified by
  inspection of the algorithm.
- **Same-score tie**. When two candidates have the same `_dispatch_entry_score`
  result and both > 0, source-order tiebreak resolves to the first.
  Deterministic.

## Verdict

approve-with-fixes — no blockers; F1-ADV and F2-ADV are should-fixes
that can be carried to v1.9.5 retro or addressed during D.4. All
seven mandatory attack vectors are caught with the expected exit
codes and diagnostics; the strict path's invariants are preserved
empirically (V7); the helper's `ambiguous=True` path emits the
existing `dispatch-entry-not-found` diagnostic with a "multiple
entries... none hash-match" suffix (no new diagnostic name).
