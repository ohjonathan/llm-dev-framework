---
id: i198-readj-spec
type: spec
status: completed
deliverable_id: i198-readj
phase: A
role: spec-author
family: codex
depends_on:
  - issue-198-agy-health-classification-spec
---

# i198-readj Re-Adjudication Charter

## Decision to make

Determine whether the issue-198 AGY health-classification behavior merged by
PR #200 still satisfies its eight bounded invariants on the exact behavior now
shipped. This is evidence-only. It creates fresh lifecycle evidence and makes
no product, fixture, schema, verifier, wrapper, historical-evidence, release,
or global-tracker change.

Strict success permits only a proposal to close #198. A reproduced product
blocker stops with `re_adjudication_blocked`. A mechanically incomplete counted
provider stops with `provider_limited_authorization_required`; no fallback,
substitution, or two-of-three cardinality is authorized.

## Dual target binding

Both views below are mandatory and non-interchangeable.

### Historical PR #200 lineage

- First parent: `a2832fb347626ca7124e728908f7cf9bafb283ab`.
- Merge commit: `ec6674b906e56a68b55d476ca1632a01a2fa92f2`.
- Branch head: `c3e9fe081e0963ccd068bdb1353f5250ed7bf096`.
- Merge and branch-head tree: `28340cbb6801043b94d428e1ed0a4d6edd00bd4b`.
- Historical review diff: `a2832fb347626ca7124e728908f7cf9bafb283ab..ec6674b906e56a68b55d476ca1632a01a2fa92f2`.

Every counted seat must inspect that diff for the origin and intended behavior
of the issue-198 invariants. A review of the old claims packet is not evidence.

### Current shipped target

- Routed control commit: `3868777b069d2a2dbe78329a7c9438c21bedab20`.
- Changed-path base: `ac07e5d2eb61f284fbfebb032881e9d94ae252e9`.
- Phase-A commit: recorded after this charter is committed. It adds lifecycle
  documents only; the governed product blob IDs below remain the current
  behavior freeze.

| Governed path | Git blob at routed target |
|---|---|
| `CHANGELOG.md` | `ad1d60cda02d0d72e637f92e759c003808dfb592` |
| `README.md` | `342a580b4c6e7e62b9aba4faf42657892e41c7df` |
| `docs/adopter-v1-10-0-upgrade-guide.md` | `aedc9801c40c0cdecd3567ae620b5f2a161ace6f` |
| `docs/specs/v1.10.0-agy-fallback-contract-spec.md` | `f1c436dce8d2c5ed851e75b856431802d3f44dba` |
| `docs/specs/v1.10.0-agy-google-dispatch-spec.md` | `a639124d2d453a29c31dd3547990efa15609fbba` |
| `examples/f36-wrapper-integration-fixture.py` | `ae757eb14d6283dbad1dbc22a249986d9f9d2569` |
| `examples/gemini-wrapper-maintenance-fixture.py` | `a3e9a09c42b581f3159b22c3e9003cdbc5df0b7e` |
| `examples/post-cutoff-legacy-gemini-warning-fixture.py` | `2a0597b70e70622a179dc43da9d8c7fe47b87979` |
| `examples/redispatch-evidence-repair-fixture.py` | `699c1d54d6f559aad8664e0ebe5c394611d9f456` |
| `examples/v1_10_0-agy-substrate-fixture.py` | `03e63a640b46c9a62a39610e67c862fc7b03e5dd` |
| `examples/v1_7_1-gemini-workspace-fixture.py` | `c71f1007788bb96b8fbb581022e6a30264654ab5` |
| `scripts/_lib/agy-health.sh` | `3a854e352d0445f42514d730e44baf2b9789a978` |
| `scripts/cli-probe.sh` | `2a91e58b88732556ec9532536e56b84acf80e846` |
| `scripts/dispatch-family-review.sh` | `d40ae22667e11584a4d965e8d1e44f1058ec5cd1` |

Every counted seat must inspect these current blobs. Findings about later
shared-file changes count only when they map to one of the eight invariants or
to the accuracy of the issue-198 documentation/fixtures.

## Maintenance delta since PR #200

The bounded delta is
`ec6674b906e56a68b55d476ca1632a01a2fa92f2..3868777b069d2a2dbe78329a7c9438c21bedab20`.
Eleven governed paths changed. Reviewers must evaluate these effects, without
certifying unrelated changes:

| Delta area | Issue-198 relevance |
|---|---|
| `60551f4b` transient AGY auth-log recovery | Directly refines invariant 6: log-only recovery is accepted only when ordered recovery markers follow the final failure; stdout/stderr auth remains fatal. |
| `d7f3dbdc` AGY print-file compatibility | Directly refines invariant 7: canonical `@file` prompt delivery with detached stdin and fail-closed version gating. |
| `4b9aa421` AGY transcript-final binding | May affect proof of AGY terminal output, but counts here only if it changes an invariant or makes an issue-198 fixture/doc inaccurate. |
| `20270846`, `7525c6cd` GPT Codex-host hardening | These commits touch the shared dispatcher/probe, but every behavior hunk is confined to the `gpt` family branch or a `family == "gpt"` capability guard. They have no effect on the AGY invariants; reviewers must still inspect that isolation rather than infer it from the commit subjects. |
| `88426b58` OpenCode offset-500 classification | Unrelated provider path; explicitly outside this board unless it changes one of the eight AGY invariants through shared code. |
| `71f509d6`, `76a1951a`, `2d7442b5` i205 OpenCode/XDG work | Shared-wrapper maintenance, but OpenCode sandbox/runtime-root behavior is not certified here. Inspect only for collateral effect on the eight AGY invariants. |
| Release/readme/upgrade-guide maintenance | Check that current operator-facing statements still truthfully describe issue-198 behavior and retired Gemini/fallback posture. Do not certify unrelated release content. |

This table now names every behavior-bearing governed-path commit in the bounded
delta that is relevant or adjacent to the shared dispatcher/probe. Pure
release-document reconciliation is grouped in the final row. No omitted
governed-path commit may be assumed irrelevant without inspecting its bounded
diff.

## Eight issue-198 invariants

1. **Exact long flags.** Capability detection matches exact long options;
   `--print-timeout` cannot satisfy `--print`.
2. **Advertised auth-status only.** Run `agy auth status` only when help
   advertises it. Missing support is `UNOBSERVABLE_NO_STATUS_COMMAND`, never a
   fabricated auth failure.
3. **Wrapper-owned logs.** Use wrapper-owned `--log-file` capture whenever AGY
   advertises the flag.
4. **Startup-class precedence.** Listener denial outranks sandbox-filesystem
   denial, which outranks auth unavailable. Unmatched output produces no auth
   remediation.
5. **Remediation precision.** Recommend `agy auth login` only for auth-shaped
   output.
6. **Ordered log-only recovery.** A log-only recovered auth sequence requires
   recovery markers after the final failure; auth-shaped stdout/stderr remains
   fatal.
7. **Canonical prompt delivery.** Use supported `@file` form, detached stdin,
   and fail-closed version gating.
8. **Retirement remains closed.** No direct Gemini CLI and no AGY-to-Gemini
   fallback.

## Historical record is immutable

The PR #200 record remains a truthful provider/tool-limited judgment:

- B.1 had completed Claude and GLM evidence; Gemini/AGY failed.
- D.2 and D.5 had completed GLM evidence while Claude and Gemini failed.
- Post-board falsification found and closed one changed-path scope blocker.
- D.6 remained `status: gated`, `strict_p3_certified: false`.
- The maintainer merged without claiming
  `provider_limited_fallback_complete`.

From routed control commit
`3868777b069d2a2dbe78329a7c9438c21bedab20` forward, no new artifact may edit,
restamp, append to, rename, overwrite, or reuse the
historical manifest, spec, tracker, reviews, retro, receipts, prompts, raw
captures, sidecars, board directory, or four 2026-07-09 logs. Fresh evidence
uses only the `i198-readj` namespace.

## Review and evidence contract

- Historical author and lifecycle-operator family: Codex, excluded.
- Counted B.1, D.2, and D.5 families: exactly Claude, Gemini through AGY, and
  attested GLM through OpenCode/NeuralWatt.
- Claude and GLM may bind direct-run evidence. Gemini is truthfully capped at
  static inspection and may count under this re-adjudication authority.
- Every seat gets a separate intent/result, fresh prompt/capture, target-bound
  verdict, and hash-bound receipt.
- GLM uses literal `glm-5.2`, `expected_cli: opencode`, trust tier
  `attested-third-party`, profile `neuralwatt-opencode-glm-5-2-v1`, fresh
  wrapper-owned XDG state/data, mutex serialization, and same-capture S6a
  sidecar.
- Every verdict begins with F35 frontmatter at byte zero and contains an H1
  plus literal `## Verdict` with one canonical verdict line.
- Wrapper completion never overrides contradictory output. Every claimed
  blocker is reproduced first-hand before adjudication.
- No fallback, family substitution, direct Gemini, stale evidence reuse, or
  two-of-three completion is authorized.

## Phase behavior

- B.1 reviews this charter, the historical diff, current blobs, and maintenance
  delta. A charter-only ambiguity may be fixed with a full fresh B.1 rerun.
- Phase C is a no-op on product code. It runs deterministic checks, re-hashes
  governed and historical surfaces, and freezes the D.2/D.5 target.
- D.2 reviews the unchanged frozen target. A shipped blocker stops the slice.
- D.4 may correct only malformed new lifecycle artifacts; any affected board
  reruns freshly. It cannot alter product or historical bytes.
- D.5 verifies unchanged behavior and committed command evidence.
- A fresh Claude post-board falsifier is advisory, direct, non-receipted, and
  declares `lifecycle_effect: none`, `evidence_effect: none`, and
  `strict_p3_evidence: false`.
- D.6 is mechanical only and succeeds only when both strict command sets pass
  and lifecycle emits exactly `strict_p3_review_complete`.

## Deterministic test contract

Run at Phase C and again after final evidence:

```bash
bash -n scripts/cli-probe.sh scripts/dispatch-family-review.sh scripts/_lib/agy-health.sh
python3 -m py_compile examples/v1_10_0-agy-substrate-fixture.py examples/f36-wrapper-integration-fixture.py examples/gemini-wrapper-maintenance-fixture.py examples/post-cutoff-legacy-gemini-warning-fixture.py examples/redispatch-evidence-repair-fixture.py examples/v1_7_1-gemini-workspace-fixture.py
python3 examples/v1_10_0-agy-substrate-fixture.py
python3 examples/f36-wrapper-integration-fixture.py
python3 examples/gemini-wrapper-maintenance-fixture.py
python3 examples/post-cutoff-legacy-gemini-warning-fixture.py
python3 examples/redispatch-evidence-repair-fixture.py
python3 examples/v1_7_1-gemini-workspace-fixture.py
bash scripts/verify-schema.sh --manifest manifests/i198-readj.yaml
bash scripts/verify-changed-path-scope.sh --manifest manifests/i198-readj.yaml --base ac07e5d2eb61f284fbfebb032881e9d94ae252e9
git diff --check ac07e5d2eb61f284fbfebb032881e9d94ae252e9...HEAD
bash scripts/verify-all.sh
```

The exact immutable-surface commands in the kickoff are also mandatory. Any
fixture failure or hash drift stops; this slice does not repair product code.

## Acceptance

Acceptance requires nine mechanically complete fresh receipts, three-family
concurrence at B.1/D.2/D.5, no reproduced post-board blocker, strict D.6, and
literal `strict_p3_review_complete`. Only then may the Meta Orchestrator
propose #198 closure. Merge and closure remain maintainer-deferred.
