---
id: issue-5-lifecycle-receipts-D.2-claude-sonnet-peer-r4
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: peer
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 4) — issue-5-lifecycle-receipts D.2 (claude-sonnet)

## Summary

**Approve.** The `--family-as` implementation in `scripts/dispatch-family-review.sh` is correct and well-guarded: provider-match enforcement, model-literal requirement (no `--model auto`), and per-variant suffix validation (`claude-sonnet` → `--model sonnet|claude-sonnet*`) together close the bypass path that allowed a claude-opus default invocation to be labelled `claude-sonnet` in the receipt. The manifest's deliberate use of `claude:` in `model_assignments` (matching the wrapper's binary allowlist stem) is architecturally consistent with the round-3 strict-P3 closure: `verify-lifecycle.sh` resolves the latest `(D.2, peer, claude)` entry to round-3 (family: claude, artifact frontmatter: family=claude), and that round satisfies the strict-P3 invariants. The round-4 receipt (family: claude-sonnet) is a supplemental model-identity proof that `verify-lifecycle.sh` does not consume for the manifest's `claude:` expected tuple — this is a design gap worth tracking (see should-fix R4-SF-1 below) but does not break the existing closure. One hygiene gap exists in the committed HEAD: `family_as=""` is referenced in the flag loop before it is declared; the working tree (unstaged) already carries the fix. No items rise to blocker level.

## Findings

### F-R4-1 — `--family-as` validation logic is correct and complete

`dispatch-family-review.sh:329–365` (working tree): `canonical_family="${family_as:-$family}"` is the sole compute site. The validation enforces three independent constraints before reaching the CLI dispatch:

1. **Provider match** (`variant_provider != family` → exit 64): prevents `--family claude --family-as gemini-pro` style cross-provider relabeling.
2. **Model-literal requirement** (`model == auto` → exit 64): prevents `--family-as claude-sonnet --model auto`, which would let the CLI default (opus, the author variant) run while the receipt claims sonnet.
3. **Variant-to-model suffix** (`sonnet` required for `claude-sonnet`, etc.): ties the declared variant to the actual `--model` flag passed on the CLI invocation.

All three constraints are tested at parse time (before any dispatch); no "already running" escape path exists.

### F-R4-2 — Intent cross-check and result write correctly thread `canonical_family`

`dispatch-family-review.sh:656`: intent cross-check uses `canonical_family` (not `family`), so the dispatch intent entry for r4 must declare `family: claude-sonnet`. The unstaged D.2 dispatch intent adds exactly that entry (`dispatch_id: issue-5-lifecycle-receipts-D.2-claude-sonnet-peer-r4`, `family: claude-sonnet`, `expected_model: sonnet`). Similarly, `dispatch-family-review.sh:1712` passes `canonical_family` as the result's `family` field, so the dispatch-result will record `claude-sonnet` — consistent with the receipt and this artifact's frontmatter.

### F-R4-3 — `family_as=""` undeclared in committed HEAD

`dispatch-family-review.sh:185` (HEAD): `--family-as) shift; family_as="${1:-}"` references `family_as` in the flag loop without a prior `family_as=""` declaration. Bash evaluates the variable as empty when `set -u` is absent (which it currently is — r2 PEER-R2-2 carry-forward), so the script operates correctly. The unstaged working tree changes add `family_as=""` with an explanatory comment between `receipt_round=""` and `usage()`. This declaration should be folded into the commit to avoid silent failure if `set -u` is ever added.

### F-R4-4 (design gap) — round-4 receipt (`family: claude-sonnet`) is orphaned from `verify-lifecycle.sh`'s strict-P3 pass

`verify-lifecycle.sh:554–562`: receipts are indexed by `(phase, role, family)` using the exact `family` string. `verify-lifecycle.sh:476–489`: expected tuples are built from `model_assignments`, where `D.2` phase uses `claude: peer` → expected tuple `(D.2, peer, claude)`. The round-4 receipt (family: claude-sonnet) is indexed at key `(D.2, peer, claude-sonnet)`, which is not in the expected set and is silently ignored. `verify-lifecycle.sh` resolves the latest entry for `(D.2, peer, claude)` to round-3 (family: claude), which still holds and satisfies the strict-P3 invariants.

Consequence: the `--family-as` feature's model-selection guarantee (actual model IS sonnet) is not surfaced in the strict-P3 closure path — it is a supplemental proof artifact only. To have round-4 supplant round-3 in strict-P3 verification, the manifest would need to declare `claude-sonnet: peer` (not `claude: peer`) and `verify-lifecycle.sh` would need to recognize `claude-sonnet` as distinct from `claude` for expected-tuple matching. As long as the manifest deliberately uses the wrapper's canonical `claude:` stem, `--family-as` receipts are bonus evidence, not counted receipts. This should be documented in the spec's "Round handling" section and the wrapper's `--family-as` help text.

### F-R4-5 — Usage string (`sed -n '2,60p'`) still misses `--family-as`

Carry-forward from r3 PEER-R3-3 and r2 PEER-R2-3. `dispatch-family-review.sh:162`: `usage()` prints lines 2–60 of the script. Lines 141–163 (which add `--append-receipt`, `--phase`, `--template-id`, `--template-version`, `--round`) and the new `--family-as` documentation are all beyond the `60` ceiling. `dispatch-family-review.sh --help | grep -E 'family-as|append|round|template-id'` returns no output. No regression from b2eb783, but `--family-as` is new and undocumented in `--help`.

### Carry-forward from r3 (all should-fix, no change since r3)

PEER-R3-1 through PEER-R3-5 and the underlying PEER-R2-1..7 remain unaddressed in HEAD. Specifically:
- **PEER-R2-1** (`p3_exc_problems` silently dropped when `problems` is non-empty, `verify-lifecycle.sh:968-980`)
- **PEER-R2-2** (`set -uo pipefail` missing inline rationale comment)
- **PEER-R2-4** (`detect_repo_root` heuristic instead of `git rev-parse --show-toplevel`)
- **PEER-R2-6** (adversarial waiver substring match, `verify-lifecycle.sh:445`)
- **PEER-R2-7** (schema `additionalProperties: false` not enforced at runtime)
- **PEER-R3-5** (`verify-d6-gate.sh:288` inline comment strip missing)

## Verdict

Approve

## Blockers

None.

## Should-fix

- **R4-SF-1** — F-R4-4: document in the spec's "Round handling" section and in `--family-as` help text that receipts written with `--family-as <variant>` are indexed at `(phase, role, <variant>)` and will be ignored by `verify-lifecycle.sh` when the manifest's `model_assignments` uses the stem family (`claude`). Adopters who want the variant receipt to count for strict-P3 must use the variant (`claude-sonnet`) in `model_assignments` and ensure artifacts declare the same variant in frontmatter.
- **R4-SF-2** — F-R4-3: add `family_as=""` declaration to the committed HEAD (the working tree already has it; just needs to be staged and committed alongside the `--family-as` feature). Guards against `set -u` regression.
- **R4-SF-3** — F-R4-5: extend `usage()` ceiling from `60` to at least `90` (or convert to a heredoc) to cover `--append-receipt`, `--phase`, `--template-id`, `--template-version`, `--round`, and `--family-as` in `--help` output.
- **PEER-R3-1..5 / PEER-R2-1..7** — all prior should-fix items remain open; see r3 review for descriptions.
