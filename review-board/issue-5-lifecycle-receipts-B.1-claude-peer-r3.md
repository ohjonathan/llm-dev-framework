---
id: issue-5-lifecycle-receipts-B.1-claude-peer-r3
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: peer
family: claude
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 3) — issue-5-lifecycle-receipts B.1 (claude-sonnet)

## Summary

**Approve.** Round 3 peer pass on the post-D.4 (commit 97fb6f8) plus
artifact-landing (5cd5746) tree. All seven solution components from the
spec are present, structurally faithful, and consistent with each other.
The D.4 fix pass converted prior-round symptomatic patches into real
soundness tightening: per-receipt dispatch-entry hash binding, env-guarded
`--skip-dispatch-verification`, multi-author exclusion across A/C/D.4,
XOR closure on `strict_p3_candidate`/`provider_limited_fallback`, required
frontmatter match (no silent skip), strict-mode model_assignments
precondition, path-jail, sha256 regex validation, canonical-phrase regex
that rejects forged suffixes, and the "no manifest → hard-fail" tightening
of `verify-d6-gate.sh --strict-p3`. `verify-all.sh` passes end-to-end on
this tree (direct-run, just executed). Findings below are minor
craft-polish observations and one design-quirk worth flagging for adopter
UX; none are blockers.

## Findings

### Component-by-component (craft + structural fidelity)

**1. `scripts/verify-lifecycle.sh` — strict-P3 verifier (spec §1).**
Faithful. Emits exactly the five named statuses with documented exit-code
semantics (file header lines 23–32). Path-jail via `detect_repo_root`
walking up to a repo marker (`.git`/`manifest`/`scripts`), then
`is_under()` containment, is applied at every `resolve_relative()` call
site — absolute escape paths return None and surface as deterministic
missing-path diagnostics rather than silent reads. The XOR check on
strict-candidate/fallback (`verify-lifecycle.sh:673–685`) is explicit
about both `(true, true)` and `(false, false)` being illegal; the diag
text directly cites the closure rule. The new per-receipt entry-binding
block (`verify-lifecycle.sh:782–837`) closes the soundness gap codex
CODE-ALIGN-1/ALIGN-BLOCKER-1/2 + gemini SPEC-ADV-3 raised — every
non-fallback receipt is now cross-checked against its named dispatch-
result entry on (prompt_sha256, artifact_sha256, artifact_path).
The skip-dispatch env-guard refuses without `LLM_DEV_TEST_FIXTURE=1` and
warns even when set (`verify-lifecycle.sh:74–80`) — defensive against
silent CI leakage. Required-frontmatter check enforces non-empty AND
matching values for phase/role/family/deliverable_id plus a
completed/approved status; the prior "if-and-equal" loophole is closed
(`verify-lifecycle.sh:716–739`). Multi-author exclusion (`AUTHOR_ROLES`
× phases {A, C, D.4}) is a reasonable defense-in-depth extension over the
spec's narrower "phase A only" wording.

**2. `scripts/verify-d6-gate.sh --strict-p3 --manifest` (spec §2).**
Faithful. The canonical-phrase regex `^{STRICT_ROW_TEXT}(\s*[—\-:.]\s+.+)?$`
correctly rejects forged suffixes ("verified by gemini" → reject) while
permitting descriptive trailers ("verified — every required tuple…" →
accept). Reproduction-column non-execution is enforced by construction:
the bash wrapper computes the manifest path from `--manifest` or a
constrained frontmatter regex (`verify-d6-gate.sh:282–292`), never from
the table cell. The hard-fail-without-manifest path (`verify-d6-gate.sh:
330–332`) closes codex ALIGN-BLOCKER-4 + claude-sonnet F-3/F-4 cleanly
— an adopter can no longer run `--strict-p3` against an unauthenticated
gate and read the advisory as PASSED.

**3. `scripts/dispatch-family-review.sh --append-receipt` (spec §3).**
Faithful. The three required provenance flags (`--phase`, `--template-id`,
`--template-version`) are enforced before any receipt write; there is no
"unknown" loophole. Receipt is appended only on
`artifact_status=completed AND exit_code=0` — failed dispatches never
mint a receipt. `mkdir -p $(dirname $append_receipt)` precedes the lock
acquisition (claude-sonnet F-2 fix), avoiding the silent set-C spin-out
on a not-yet-created inventory directory. The uniqueness key
`(phase, role, family, round)` rejects double-write at the same round
with a clear "pass --round <n>" hint. `input_artifact_sha256` is set to
`prompt_sha256` with an inline comment explaining the CLI-dispatch
convention (the bytes under review are the prompt body) — honest and
documented rather than silently hand-waved.

**4. Adopter wrapper `scripts/llm-dev verify-lifecycle` (spec §4).**
Faithful. Delegates with `--mode strict-p3` and supports `--allow-warn`
passthrough. The doctor / usage prose explicitly distinguishes
manifest-conformance (`verify`) from lifecycle-execution
(`verify-lifecycle`) — the distinction the whole deliverable is built
around.

**5. Manifest schema additive field (spec §5).** `lifecycle_receipt_
inventory_path` is optional with `minLength: 1` and v1.6.0 stamps opt
in; v1.0.0–v1.5.0 manifests validate unchanged. The schema docstring
reiterates the "consistency-bound but unsigned" honest-provenance note,
preserving the discipline at the field level.

**6. Inventory schema (spec §6).** Field list matches the spec verbatim
(20 fields including `round`). Pattern constraints on the three sha256
fields are correctly `^(sha256:)?[0-9a-f]{64}$`. `additionalProperties:
false` keeps the receipt shape closed against accidental field drift.
The schema's preface enumerates the rejection criteria the verifier
mechanizes — clear contract.

**7. Forbiddance (spec §7).** Template 07, README, framework.md, and
playbook.md all carry the strict-P3 row + p3_exception language and the
"verify-adopter is conformance-only" caveat. The Template 07 skeleton
itself embeds the row as a literal example (line 188) so any newly
generated gate table starts with the row present. `verify-adopter.sh`
prints the manifest-only caveat on its success line (acceptance
criterion #2). Honest-provenance language ("consistency-bound, locally
generated; HMAC + GitHub attestation is the CI hardening path") is
rendered consistently across all four surfaces.

### Cross-cutting craft observations

- **Comment provenance.** Inline comments in `verify-lifecycle.sh` and
  `verify-d6-gate.sh` consistently cite the originating finding ID
  (codex CODE-ALIGN-X, gemini SPEC-ADV-X, claude-sonnet F-X) for each
  defensive addition. This is unusual quality of provenance and makes
  the post-fix code auditable against the prior-round verdicts.

- **Fixture coverage.** The `examples/lifecycle-receipt-fixtures/` set
  exercises one defect per fixture: hash-mismatch, frontmatter-mismatch,
  self-authored, missing-family, no-receipts, fallback-as-strict,
  fallback-warning-only, same-provider-adversarial. The `verify-all.sh`
  loop also pins the negative case for the env-guard (skip-flag without
  `LLM_DEV_TEST_FIXTURE=1` → exit 64) — fixture-as-regression for the
  D.4 hardening itself.

- **Honest-disposition coherence.** The spec's §"Honest disposition
  note" (lines 155–164) is enacted faithfully: the deliverable's own
  manifest carries a documented `p3_exception` with verbatim caveat
  text, and `verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml
  --mode strict-p3` does NOT pass strict — it emits
  `review_pending` (exit 1) on the current tree because the round-3
  reviews (this very pass + siblings) are still landing. Closure is
  intentionally warning-only, not strict.

## Verdict

Approve

## Blockers

(none)

## Should-fix

- **PEER-R3-1: Wrapper-canonical vs frontmatter-full family mismatch
  is an adopter sharp edge.** `scripts/dispatch-family-review.sh`
  constrains `--family` to `{codex|gemini|claude}` (binary allowlist) and
  writes that wrapper-canonical name into the receipt's `family` field.
  Worker-authored review artifacts conventionally carry the full family
  name in frontmatter (e.g., `family: claude-sonnet`). `verify-lifecycle.
  sh`'s `frontmatter-mismatch` check requires the receipt's `family` and
  the artifact frontmatter's `family` to be byte-equal, which means an
  adopter who naively writes `claude: peer` in their manifest, dispatches
  via the wrapper, and lets the worker write the artifact with
  `family: claude-sonnet` will get a `frontmatter-mismatch` diagnostic
  even though the dispatch is honest end-to-end. The deliverable's own
  manifest documents the convention in a long comment (lines 56–64) and
  routes its own gap through the named `p3_exception`, but the framework-
  level guidance is silent about it. Recommend either (a) a short
  paragraph in `playbook.md` § "Strict-P3 lifecycle receipts" naming the
  convention adopters should pick (recommend full-family names —
  `claude-sonnet: peer` — in `model_assignments` to align with worker-
  authored frontmatter), or (b) a `verify-lifecycle.sh` normalization
  step that accepts `provider_of(receipt.family) == provider_of(fm.family)
  AND fm.family startswith receipt.family + "-"` when receipt.family is
  the wrapper-canonical short form. Option (a) is the cheaper and more
  honest fix — it doesn't relax the verifier and keeps strict
  byte-equality as the contract.

- **PEER-R3-2: Strict-P3 row regex duplicated across two scripts.**
  The canonical-phrase regex and `STRICT_ROW_TEXT` constant appear
  independently in `scripts/verify-d6-gate.sh:239–241` and `scripts/
  verify-lifecycle.sh:200, 905`. They are byte-identical today, but
  there is no shared source. A future tweak to the row text or the
  delimiter character class will need to land in both places; nothing
  fails CI if only one is updated. Low priority — both scripts have
  their own fixture row that would catch a divergence in practice — but
  worth a one-line "// keep in sync with verify-lifecycle.sh" comment in
  each.

- **PEER-R3-3: Gate-table parser duplicated between the two scripts.**
  `verify-d6-gate.sh` (lines 117–187) and the new `gate_table_rows`
  function inside `verify-lifecycle.sh` (lines 874–901) each walk the
  Markdown gate table independently with similar but not identical
  logic. Functionally fine today; non-trivial to extract because they
  live in different Python heredocs in different bash scripts. Calling
  this out as low-priority technical debt rather than a fix request.

- **PEER-R3-4: `round` field type fallback is silently permissive.**
  `verify-lifecycle.sh:563` reads `rnd = int(rnd) if isinstance(rnd,
  int) else 1`. If a hand-edited inventory carries `round: "2"` (string)
  the verifier silently demotes to round 1 rather than diagnosing the
  type error. The wrapper itself writes integers, so production
  inventories are safe; this is a defense-in-depth gap for hand-edits.
  Recommend either coercing strings that match `^[1-9][0-9]*$` or
  emitting an `invalid-round` diagnostic when the type is unexpected.

- **PEER-R3-5: Adversarial waiver verdict-presence cite is substring
  match.** `adversarial_waiver_satisfied` (lines 436–445) checks
  `artifact in cmd` for any verdict-presence gate's `verification.
  command`. A gate command that merely `echo`s the artifact path would
  satisfy this even though it doesn't actually verify anything. The
  manifest schema requirement that the entry exists is the real
  enforcement; the substring match is just the wiring. Acceptable
  today, but worth tightening to something like
  `re.search(rf"\\b{re.escape(artifact)}\\b", cmd)` plus a doc note
  that the cited gate must actually exercise the file (e.g., `test -f`
  or `grep`).

- **PEER-R3-6: `input_artifact_sha256 = prompt_sha256` convention is
  load-bearing but documented only in a wrapper comment.** Receipt
  consumers who want to distinguish "bytes the reviewer was asked about"
  from "bytes the reviewer received" will find these conflated for any
  wrapper-minted receipt. The spec §6 (line 83) names the field
  `input_artifact_sha256` and the verifier doesn't enforce
  equality-with-prompt, so a hand-authored receipt could distinguish.
  Recommend a one-line note in the inventory schema's
  `input_artifact_sha256` description explaining the wrapper sets it
  equal to `prompt_sha256` by convention and that hand-edited receipts
  may distinguish.
