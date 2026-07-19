---
id: eh9-eh12-lifecycle-review-held
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle review HELD; frozen external-transmission packet

## Outcome

**Lifecycle review HELD** (truthful terminal outcome: implementation verified;
the lifecycle board is not yet run). **0 review rounds consumed.** Hard ceiling:
3 rounds; a Round 4 is never created. Controlling tier = lifecycle board (driven
by EH-12), NOT strict-P3 certification; no strict-P3 certification is claimed.

## Why held (neither reason is author-family exclusion)

1. **External review transmission is NOT authorized** by the kickoff. Preparing
   this packet is not itself authorization; explicit maintainer authorization is
   requested once (below) before any first transmission.
2. **Exact per-seat route readiness has not yet been evaluated.** Route probing
   is not authorized/performed (no credentialed live probe is required for the
   implementation itself). Every seat is `unresolved — not probed` — see
   `route-feasibility.md`.

Author-family exclusion is **satisfied**, not an infeasibility: the planned
non-author Codex/Gemini/GLM seats cover every counted B.1/D.2/D.5 role, while
author `claude` holds only author/orchestrator seats (A/C/D.6). A Claude
self-review, if produced, is advisory-only and never counted. The board is not
asserted infeasible; it is held pending authorization + route evaluation.

## Frozen external-transmission packet (prepared, not transmitted)

**Reviewed target — content-addressed.** A commit cannot embed its own resulting
SHA and the PR branch tip is mutable, so the reviewed implementation target is
pinned here by content hashes, not by a literal head SHA. The exact reviewed
commit is the PR [#241](https://github.com/ohjonathan/llm-dev-framework/pull/241)
branch tip whose reviewed paths hash to the values below (reported live in the
handoff); later docs/review bookkeeping commits are explicitly NOT the reviewed
implementation target.

- **Base (immutable):** `d0119453c30a8a395d7ea26e89d8e6581c2f2165`.
- **Reviewed paths (9) + blob object IDs (git content-addresses):**
  - `examples/eh9-first-party-round-trip-fixture.py` — `8a38ecbb456cc0514d556e324ecb8ca7f5d52a7c`
  - `examples/eh12-runner-order-fixture.sh` — `ce3711eaa86f93b70bb06a1a00bb9c34f46fb8c1`
  - `scripts/verify-all.sh` — `46203a77ccdc5b8e69a4dea98d74d5647164c2b4`
  - `manifests/eh9-eh12.yaml` — `73ab70ef2cf4db037429b5c54b4c24b400f95f4c`  ← re-frozen after schema repair
  - `docs/specs/eh9-eh12-spec.md` — `1ce055c1a5949cb1e6925915d475f31e526d4731`
  - `docs/trackers/eh9-eh12.md` — `9cf08983c7e3eb6c9784814291260d5852b7490d`
  - `docs/trackers/engineering-health.md` — `6678eec4941aa3f4f9971cd8d662bbcfab7cf3da`
  - `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — `a263ba9265f874a4f17becee344b90852cb640f1`
  - `docs/logs/2026-07-18_eh9-eh12.md` — `36100c0455c90c948c8368d9a731e29611475b3a`
- **Reviewed-content fingerprints (deterministic / environment-independent).**
  The earlier plain `git diff <base> -- <9 paths>` fingerprint was NOT
  reproducible across clones: `git diff` prints ABBREVIATED blob SHAs in its
  `index abc..def` lines, and the abbreviation length depends on the clone's
  object count — so the diff *text* (and its sha256) differs between
  environments even though every full blob ID is identical (author host:
  `608e85d7…`; maintainer fresh clone: `881915…`; both superseding the
  pre-repair `87feee61…`). Two reproducible fingerprints replace it:
    - **Canonical diff (abbreviation-independent):** sha256 of
      `git --no-pager diff --no-color --full-index d0119453c30a8a395d7ea26e89d8e6581c2f2165 -- <the 9 reviewed paths, in the order listed above>`
      = `fb6661a047fd24924fb22ab6445c4928969739347116b6d61824345cc63e64ad`.
      `--full-index` emits full 40-hex blob SHAs (removing the abbreviation
      divergence); `--no-color`/`--no-pager` remove tty-dependent bytes.
    - **Content-only (fully portable):** sha256 of the newline-terminated,
      `LC_ALL=C`-sorted `"<blob-object-id>  <path>"` lines for the 9 reviewed
      paths = `f1a83909ff70de705be252764d510a186508dbd6cdafd702611eea0c7c53ace7`.
      This depends only on the nine content-addressed blob IDs listed above
      (independently confirmed), not on any git diff / git-version formatting,
      and is the primary integrity anchor.
  The review-board records themselves (`route-feasibility.md`, this file) are
  review scaffolding, not the reviewed deliverable, and are excluded from the
  reviewed-path set.
- **Data transmitted (if authorized):** the `main..<reviewed-tip>` diff of the 9
  reviewed paths above. No credentials, secrets, provider keys, or run-state
  stores are included.
- **Proposed family/provider/model/connector routes:** see the per-seat table in
  `route-feasibility.md` — all currently `unresolved — not probed` with an
  account column; each must be filled with an exact
  account/provider/family/model/connector + observation time + retry/expiry
  before any transmission.
- **Prompt/packet hashes:** no review prompt has been generated (no round
  dispatched). Review prompts would be generated from the governed review
  templates at dispatch time, under maintainer authorization, and hashed then.

## Maintainer authorization requested (once)

To proceed past this checkpoint, the maintainer must explicitly authorize
external review transmission for the packet above. On authorization, drive
continuously through the normal lifecycle checkpoints: (a) evaluate exact
per-seat route readiness at dispatch time and fill every `unresolved — not
probed` field; (b) run the lifecycle board within the 3-round ceiling; (c)
record each round against a new immutable target SHA with the prior finding's
disposition. Absent that authorization, the review remains HELD and this evidence
is preserved. No provider-wide availability boolean, silent substitution,
evidence upgrade, or capability-score evidence is used.
