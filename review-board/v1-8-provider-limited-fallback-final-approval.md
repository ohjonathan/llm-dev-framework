---
id: v1-8-provider-limited-fallback-final-approval
deliverable_id: v1-8-provider-limited-fallback
phase: D.6
role: final-approval
family: claude-opus
status: approved
signed_by: Jonathan Oh
signed_at: 2026-05-21
deliverable_manifest_path: manifest/v1.8-provider-limited-fallback.yaml
---

# D.6 Final Approval — v1.8.0 Provider-Limited Fallback (APPROVED)

**Certification statement (v1.8.0 one-of, per template 07):**

> **provider-limited fallback complete (v1.8.0); strict-P3 NOT certified**

> ⚠️ Provider-limited fallback gate. strict_p3_gap: codex CLI
> harness-blocked (FW-DEFICIENCY-001); Gemini not invoked.
> fallback_authorization_ref: docs/handoffs/2026-05-21-v1.8-provider-limited-fallback-orchestrator-prompt.md
> This gate does NOT certify strict-P3. The v1.8.0 implementation
> ships under the v1.5.1 warning-only `p3_exception` form per
> the bootstrap path documented in PROVENANCE.md.

## Gate table

| Prerequisite                                            | Result | Evidence class    | Reproduction                                         |
|---------------------------------------------------------|--------|-------------------|------------------------------------------------------|
| Bundle conformance suite passes                         | PASSED | command-exit-0    | `bash scripts/verify-all.sh`                         |
| shellcheck clean at severity=warning                    | PASSED | command-exit-0    | `bash scripts/verify-shellcheck.sh`                  |
| Version bump valid (CHANGELOG latest ∈ enum; history preserved) | PASSED | command-exit-0 | `bash scripts/verify-version-bump.sh`                |
| git diff clean (no trailing whitespace / conflict markers) | PASSED | command-exit-0 | `git diff --check`                                   |
| v1.8.0 valid-fallback fixture passes --mode provider-limited-fallback | PASSED | command-exit-0 | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-valid-fallback.yaml --mode provider-limited-fallback --skip-dispatch-verification` |
| v1.8.0 valid-fallback fixture FAILS --mode strict-p3    | PASSED | command-exit-0    | `! LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-valid-fallback.yaml --mode strict-p3 --skip-dispatch-verification` |
| re-adjudication valid-pending fixture passes            | PASSED | command-exit-0    | `bash scripts/verify-re-adjudication.sh examples/re-adjudication-fixtures/manifest-re-adj-valid-pending.yaml` |
| 8 v1.8.0 fallback fixture manifests present             | PASSED | command-exit-0    | `ls examples/v1_8-fallback-fixtures/manifest-v18-*.yaml \| wc -l` returns 8 |
| 5 re-adjudication fixture manifests present             | PASSED | command-exit-0    | `ls examples/re-adjudication-fixtures/manifest-re-adj-*.yaml \| wc -l` returns 5 |
| framework.md ships F38 section                          | PASSED | command-exit-0    | `grep -c '### F38' framework.md` returns 1           |
| Template 07 mandates one-of certification statement     | PASSED | command-exit-0    | `grep -c 'one-of certification statement' templates/07-final-approval-gate.md` returns ≥1 |

## Release actions (maintainer-deferred)

- [ ] Push branch `codex/v1.8-provider-limited-fallback` to origin.
- [ ] Open PR against `main`.
- [ ] Reference issue #10 (first P0 bullet closed; remaining bullets deferred).
- [ ] Tag `v1.8.0` after merge.

## Why fallback complete instead of strict-P3 certified

The v1.8.0 schema fields formalized by THIS deliverable
(harness_blocked_families[], provider_limited_review_exception,
re_adjudication_queue[], schema_version 2 receipts, --mode
provider-limited-fallback, verify-re-adjudication.sh) are what is
being added. The v1.8 lifecycle itself stamps `manifest_version:
"1.7.1"` and discloses its own state via the legacy v1.5.1
`p3_exception` block (warning-only fallback). Codex was harness-
blocked (FW-DEFICIENCY-001); Gemini was not invoked. The canonical
B.1 / D.2 / D.5 multi-family review board did not run; the
implementation is single-session (claude-opus).

The contract v1.8.0 enforces (provider-limited fallback as
first-class non-certified outcome, hash-bound blockage evidence,
honest receipt categorization, re-adjudication queue) IS strict-P3
adjacent hardening for adopters; the implementation OF that contract
is single-session fallback. Future releases that touch the v1.8.0
fields can dogfood them once a real multi-family board is reachable.

## Maintainer signature

> Maintainer: **Jonathan Oh**   Date: **2026-05-21**
>
> By signing, the maintainer acknowledges:
> 1. provider-limited fallback complete (v1.8.0); strict-P3 NOT certified.
> 2. The v1.8.0 surface is functionally complete per the spec atom
>    (`docs/specs/v1.8-provider-limited-fallback-spec.md`).
> 3. The remaining #10 backlog (cross-repo dependency probes,
>    merge-authority action grammar, review-family chain-depth
>    reporting, Phase E live-doc hygiene, adversarial fresh-surface,
>    closeout-proof deliverable, gate-only invariant metadata,
>    convergence metrics) and all of #11 remain deferred.
> 4. FW-DEFICIENCY-001 is unchanged by this slice; v1.8.0 formalizes
>    the honest handling of it but does not restore codex CLI access.
> 5. Mechanical verification reproduced locally before signature:
>    `verify-shellcheck.sh` OK, `verify-version-bump.sh` OK,
>    `git diff --check` clean, `verify-all.sh` PASSED.
> 6. Post-PR adopter adversarial review (2026-05-21) on PR #22 found
>    three soundness gaps that the same-session self-verifier did not
>    catch — exactly the failure mode the honest-provenance note
>    warned about. Remediated in a follow-up commit on the same PR:
>    - P1.1 covering receipts now must name the missing family in
>      `fallback_disclosure.blocked_family_ref`;
>    - P1.2 `harness_blocked_providers[]` hashes are validated;
>    - P2 `verify-re-adjudication.sh` jails paths to the repo root.
>    Three new regression fixtures pin the behaviors. Mechanical
>    verification re-confirmed PASSED after the fix.
> 7. Post-PR adopter adversarial review **round 2** (2026-05-21) on
>    PR #22 found that two of the round-1 fixes had latent gaps:
>    - The blockage-SHA guard `(value or "").strip()` bypassed
>      validation when YAML parsed an unquoted all-numeric digest as
>      `int 0`. Remediated by a new strict-string
>      `validate_declared_sha()` helper applied to all four blockage
>      / disclosure SHA sites.
>    - The `harness_blocked_providers[]` discharge lookup keyed by
>      `provider_of(fam)` returned the literal family stem, not the
>      vendor equivalence class, so the documented `provider: openai`
>      + `affected_families: [codex]` shape never discharged missing
>      codex slots. Remediated by indexing provider entries under
>      literal stem, equivalence class, AND every
>      `affected_families[]` entry, with matching reads in the
>      receipt-side `blocked_family_ref` resolution.
>    Two further regression fixtures pin the round-2 behaviors
>    (`manifest-v18-yaml-int-sha-bypass.yaml`,
>    `manifest-v18-provider-scoped-happy.yaml`). Mechanical
>    verification re-confirmed PASSED after the round-2 fix.
> 8. Post-PR adopter adversarial review **round 3** (2026-05-21) on
>    PR #22 found that the round-2 provider-equivalence broadening
>    covered the BLOCKAGE side but not the COVERING-RECEIPT side: a
>    receipt whose `fallback_disclosure.blocked_family_ref` named
>    the provider entry's key (`openai`) resolved as known but did
>    not discharge a missing `codex` slot. Remediated by introducing
>    `_valid_refs_for_missing(fam, ph)` which computes the full set
>    of refs that are "valid for fam" (literal family, provider
>    stem, vendor equivalence class, provider key of any covering
>    `harness_blocked_providers[]` entry, every
>    `affected_families[]` member of such an entry). One further
>    regression fixture pins the round-3 behavior
>    (`manifest-v18-provider-ref-discharge.yaml`). Mechanical
>    verification re-confirmed PASSED after the round-3 fix.
> 9. Post-PR adopter adversarial review **round 4** (2026-05-21) on
>    PR #22 found that `_valid_refs_for_missing()` trusted
>    `affected_families[]` entries without checking they belong to
>    the declared provider. A malformed `provider: openai,
>    affected_families: [codex, gemini]` entry would let a receipt
>    with `blocked_family_ref: gemini` discharge a missing codex
>    slot. Two-layer fix: (a) the manifest-validation block now
>    rejects `affected_families[]` entries whose vendor equivalence
>    class does not match the declared provider's, with a precise
>    diagnostic; (b) `_valid_refs_for_missing()` and
>    `blocked_lookup_by_provider_phase` skip sibling families of a
>    different equivalence class as defense-in-depth. One further
>    regression fixture pins both layers
>    (`manifest-v18-cross-pollination.yaml`). Mechanical
>    verification re-confirmed PASSED after the round-4 fix.
