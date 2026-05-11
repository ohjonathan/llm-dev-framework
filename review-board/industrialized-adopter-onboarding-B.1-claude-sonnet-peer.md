---
id: industrialized-adopter-onboarding-B.1-claude-sonnet-peer
deliverable_id: industrialized-adopter-onboarding
phase: B.1
round: r1
role: peer
family: claude-sonnet
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. Peer lens claimed as claude-sonnet but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. Same provider as author (claude); no cross-provider Peer dispatch."
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Peer Review — industrialized-adopter-onboarding / r1 / claude-sonnet (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> artifact was authored inside the claude-opus orchestrator session as a
> separate-lens analytical pass against the spec. It is NOT a true P3
> external-family verdict because (a) the claimed reviewer family
> `claude-sonnet` shares its provider with the author family
> `claude-opus`, and (b) the review was not dispatched through
> `scripts/dispatch-family-review.sh`. The user's session-level fallback
> policy authorizes this artifact and requires the strict-P3 gap be
> stated explicitly; that gap is also recorded in the retrospective
> `p3_exception` block.

## File-existence attestation

- Branch: `main`
- Working-tree HEAD: `4887435` (Merge pull request #2 from ohjonathan/codex/bootstrap-development)
- Spec under review: [docs/specs/industrialized-adopter-onboarding-spec.md](docs/specs/industrialized-adopter-onboarding-spec.md) (435 lines, untracked).
- Manifest under review: [manifest/industrialized-adopter-onboarding.yaml](manifest/industrialized-adopter-onboarding.yaml) (283 lines, untracked).
- Tracker: [docs/trackers/industrialized-adopter-onboarding.md](docs/trackers/industrialized-adopter-onboarding.md) (untracked).
- Status log: [docs/logs/2026-05-10-industrialized-adopter-onboarding-status.md](docs/logs/2026-05-10-industrialized-adopter-onboarding-status.md) (untracked).

## Lens orientation

"Find problems. If you find none, look harder." The Peer lens focuses on **spec quality and completeness**: are the requirements expressed precisely, are acceptance criteria coverage-complete, is the contract enumeration (§11) exhaustive against §4, are the anti-goals enumerated, and is the watch-item invariant phrased so a downstream verifier could mechanically test it?

## Findings

### Blocking (Peer)

None. The spec is structurally complete and the implementation surface is mechanically clean (verify-all, fixture, shellcheck, portability, version-bump all green per the status log).

### Should-fix (Peer)

| ID | Description | Location | Suggested action |
|----|-------------|----------|------------------|
| P-1 | The spec §4.2 wrapper table lists `agents install` as a single command but the wrapper's `cmd_agents_install` parses `${1}` and dies unless the first arg literally equals `install` — so `scripts/llm-dev agents` (no sub-arg) is a usage error, not a help message. Acceptable behavior, but the spec could state explicitly that `agents` is a namespace command requiring `install`. | [scripts/llm-dev:321-323](scripts/llm-dev) ; [docs/specs/industrialized-adopter-onboarding-spec.md:143](docs/specs/industrialized-adopter-onboarding-spec.md) | Add a parenthetical to the §4.2 row clarifying that `agents` without `install` is a usage error, not a no-op. Deferred. |
| P-2 | §4.1 step 1 says "ref = latest semver tag at repo-url … else remote default branch", but §4.2 `update --to latest` calls out "if `latest`, resolve highest semver tag" with no fallback. The asymmetry (installer falls back, wrapper does not) is intentional per R-4 but is documented only in the risk row, not in §4.2 itself. | [docs/specs/industrialized-adopter-onboarding-spec.md:142](docs/specs/industrialized-adopter-onboarding-spec.md) ; [docs/specs/industrialized-adopter-onboarding-spec.md:282-291](docs/specs/industrialized-adopter-onboarding-spec.md) | Cross-reference R-4 from §4.2's `update` row, or state the asymmetry inline. Deferred. |

### Minor (Peer)

| ID | Description | Location |
|----|-------------|----------|
| P-m1 | §4.3 "The wrapper's `config_get` strips inline comments and surrounding quotes." The trim regex also strips leading/trailing whitespace, which is worth mentioning explicitly so adopters who write `framework_path:   .llm-dev/framework  ` understand the normalization. | [docs/specs/industrialized-adopter-onboarding-spec.md:147-154](docs/specs/industrialized-adopter-onboarding-spec.md) |
| P-m2 | §11 contract-enumeration table is exhaustive against §4 sub-components but does not anchor §4.5 portability to a specific test. It points at "fixture assertions on /Users/ + /home/; G-scope-1 gate" — true, but the assertion lives at [examples/install-adopter-fixture.sh:293-298](examples/install-adopter-fixture.sh) (assertion group 15). A line citation tightens the contract. | [docs/specs/industrialized-adopter-onboarding-spec.md:405](docs/specs/industrialized-adopter-onboarding-spec.md) |

## Watch-item re-attestation

- **Watch item:** "Adopter-facing surfaces (installer, wrapper, config example, AGENTS managed block, README one-prompt section) must contain no maintainer-machine absolute paths and no hard-wired framework path."
- **Status:** CLEAN. The spec §4.5 makes the invariant normative; §11 anchors the assertion to fixture group 15 + gate G-scope-1; §10.1 diagram only shows repo-relative paths. Spec text contains the phrase "no maintainer-machine absolute paths" verbatim at §4.5 (required by `G-cardinality-2`).

## Verdict

**Approve.** No blockers. P-1 and P-2 are documentation tightening that can be deferred to a v1.5.x doc-only follow-up without affecting the v1.5.0 contract surface.

## Notes on fallback authorship

The Peer lens questions I asked (consciously different from the Adversarial pass): does §4 say enough that an independent implementer could rebuild the surface? Is every contract enumerated in §11? Are anti-goals (§9) crisp enough to refuse scope creep? The answers are yes / yes / yes — hence Approve. The Adversarial fallback artifact intentionally probes the opposite questions (what breaks under hostile input) and is the lens that surfaces CODE-1 / CODE-2 at D.2.
