---
id: eh9-eh12-lifecycle-review-held
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle review HELD; frozen external-transmission packet

## Outcome

**Lifecycle review HELD.** External transmission was authorized (2026-07-19) and
per-seat routes were probed (2026-07-19T07:31:08Z), but the board **cannot be
dispatched as composed** — the required non-author bench is not route-ready (the
Gemini seat is hard-blocked; see below). **0 review rounds consumed** — no
reviewer was dispatched and **no review material was transmitted** (the route
probe halted before any dispatch). Hard ceiling: 3 rounds; a Round 4 is never
created. Controlling tier = lifecycle board (driven by EH-12), NOT strict-P3
certification; no strict-P3 certification is claimed. This is truthful terminal
outcome #3: halt awaiting maintainer authority because the route / board
composition would need to change.

## Why held (post-probe; author-family exclusion is NOT the reason)

External transmission is now authorized, and routes were probed at
2026-07-19T07:31:08Z (`scripts/cli-probe.sh`; see `route-feasibility.md`). The
board is held because the required family/provider composition is not
route-ready:

1. **Gemini seat hard-blocked.** `agy 1.0.8` is version-incompatible (framework
   requires stable AGY ≥1.1.1 for the `--print @file` receipt contract); direct
   Gemini CLI is retired post the 2026-06-18 consumer cutoff with no fallback.
   cli-probe terminal: `HALT google-family-agy-unavailable
   (agy_status=version_incompatible)`; `LLM_DEV_AGY_DISABLE` unset.
2. **GLM seat route-credentialed (corrected).** OpenCode 1.18.3 substrate is
   healthy and NeuralWatt serving-provider creds ARE present in env
   (`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY`; my earlier file-based "not
   established" was a FALSE NEGATIVE — the framework reads env vars, not the
   gitignored per-repo file). A live verdict + route-attestation remain to
   confirm at dispatch, but the seat is credentialed.
3. **Floor unmeetable without a change.** The lifecycle-board floor needs ≥3
   non-author families on B.1/D.2/D.5; only Codex + GLM are route-ready (**2 of
   3**) — Gemini is down. Reaching the floor requires repairing the Gemini route
   (AGY ≥1.1.1) or an explicitly authorized composition change (substitution, or
   a provider-limited-fallback board with Gemini harness-blocked), both
   **default-deny** without explicit maintainer authorization.

Author-family exclusion is **satisfied**, not an infeasibility: author `claude`
holds only author/orchestrator seats (A/C/D.6); the counted seats are the
non-author bench. No reviewer was dispatched and no review material was
transmitted — D.5 cannot be reached without a route/composition change.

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

## Maintainer / operator action required to proceed

External transmission is authorized; the blocker is now route/composition
readiness, which requires an action this orchestrator will not take unilaterally
(upgrading substrate software or changing the board composition are both outside
the default-deny envelope):

- **Repair the Gemini route** — upgrade AGY to ≥1.1.1 on the review host (and
  establish + attest the GLM serving-provider route), then re-probe. When ≥3
  non-author families are route-ready, dispatch the board within the 3-round
  ceiling, recording each round against a new immutable target SHA with the prior
  finding's disposition; and/or
- **Authorize a composition change** — e.g., a declared provider-limited-fallback
  board with a `harness_blocked_families[]` entry for the blocked Gemini seat + a
  `re_adjudication_queue[]` item, or an explicit substitute family/provider. Any
  such change is default-deny until explicitly authorized.

Until one of the above, the review remains HELD, 0 rounds consumed, and this
evidence is preserved. No provider-wide availability boolean, silent
substitution, evidence upgrade, or capability-score evidence is used.
