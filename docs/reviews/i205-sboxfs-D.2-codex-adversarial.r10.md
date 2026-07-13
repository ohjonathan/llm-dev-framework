---
id: i205-sboxfs-D.2-codex-adversarial-r10
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (Round 10)

## Scope Checked

The frozen target was reviewed directly. The repository proof printed `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`; the target resolved as a commit and printed `ANCESTOR-OK`. The bounded base-to-target comparison exited 0 and reported exactly:

- Modified `CHANGELOG.md`
- Modified `examples/model-routing-neuralwatt-opencode-live-probe.py`
- Modified `examples/model-routing-opencode-fixture.py`
- Added `scripts/_lib/opencode_capture.py`
- Modified `scripts/dispatch-family-review.sh`
- Modified `scripts/verify-family-dispatch.sh`
- Modified `templates/02-phase-dispatch-handoff.md`

Before active checks, all seven paths printed `BOUND`, proving target-to-HEAD-to-worktree blob equality. The required protocol commands and observed exits were:

- `cd /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs && git rev-parse --show-toplevel` exited 0.
- `git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f` exited 0.
- `git merge-base --is-ancestor 3849a742477177e721eac0971a94c9e8f36f821f HEAD && echo ANCESTOR-OK || echo ANCESTOR-FAIL` exited 0 and printed `ANCESTOR-OK`.
- `git diff --name-status 02436f567a530bbc0fd4f4b96d416facb7b2ab8a 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md` exited 0.
- The required seven-path `t=$(git rev-parse …); h=$(git rev-parse HEAD:…); w=$(git hash-object …)` binding loop exited 0 and printed seven `BOUND` lines.
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh; echo "EXIT-SYNTAX $?"` exited 0 and printed `EXIT-SYNTAX 0`.
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml; echo "EXIT-SCHEMA $?"` exited 0 and printed `EXIT-SCHEMA 0`.
- `python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"` ran exactly once in the foreground, was polled to terminal completion, exited 0, and printed `EXIT-FIXTURE 0`.
- `git diff --check; echo "EXIT-DIFFCHECK $?"` exited 0 and printed `EXIT-DIFFCHECK 0`.
- `git status --short` exited 0.
- `git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py` exited 0 and printed `c4034f57b192c44c1e080a138e99c32fddbc0e87`.
- `git hash-object scripts/_lib/opencode_capture.py` exited 0 and printed the same blob ID.

The fixture output itself contained exactly 17 `PASS xdg-isolation:` lines, 10 `PASS supervisor:` lines, 6 `PASS local-class:` lines, and 4 `PASS historical-compat:` lines, matching the manifest’s declared expectations. Its classifier output also matched the manifest’s 1 observed positive, 3 further positives, 1 SQLite-precedence collision, and 9 named near misses.

Post-run status was not globally clean: it showed two modified and thirteen untracked round-10 files under `review-board/i205-sboxfs/`. No reviewed product path or fixture temporary directory appeared in that status. Because no pre-run status snapshot was authorized, attribution of those concurrent review-board entries cannot be proven. The seven-path pre-run binding, absence of product paths in post-run status, and matching post-run helper blob establish that the reviewed implementation remained the frozen target.

Source evidence was read commit-scoped at `3849a742477177e721eac0971a94c9e8f36f821f`. For each range below, the command form was exactly `git show 3849a742477177e721eac0971a94c9e8f36f821f:<path> | sed -n '<range>p'`; every invocation exited 0:

- `CHANGELOG.md` at 1–48.
- `examples/model-routing-neuralwatt-opencode-live-probe.py` at 1–120, 40–75, 180–440, and 300–435.
- `examples/model-routing-opencode-fixture.py` at 70–125, 300–360, 350–460, 460–700, 800–935, 1480–1775, 1660–1785, 1776–2110, 1800–1920, 2095–2135, 2111–2475, 2160–2200, 2160–2375, 2350–2370, 2370–2635, 2380–2480, 2476–2860, 2638–2720, 3480–3580, 3780–3865, 3850–3925, 3926–3990, and 4190–4230.
- `scripts/_lib/opencode_capture.py` at 1–120, 55–110, 115–285, 120–310, 290–385, 310–470, 391–445, 455–485, 470–740, 495–575, 575–670, 669–725, 720–780, 720–900, 732–825, and 826–890.
- `scripts/dispatch-family-review.sh` at 385–475, 500–620, 675–790, 790–925, 910–940, 2415–2485, 2443–2635, 2815–2885, 2835–2860, 3010–3055, 3315–3600, 3685–3750, 3795–3990, 4235–4260, 4550–4650, 4835–4930, 5085–5340, 5300–5335, 5415–5468, 5585–5785, and 5750–5780.
- `scripts/verify-family-dispatch.sh` at 360–435, 370–435, 3160–3330, 3325–3425, 3415–3470, 3425–3465, 4875–5010, and 4955–5005.
- `templates/02-phase-dispatch-handoff.md` at 1340–1480.

Contract reads used:

- `sed -n '84,176p;214,274p;328,440p;521,705p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '1,110p;180,245p' manifests/i205-sboxfs.yaml`
- `sed -n '80,160p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '160,270p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '323,388p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '390,445p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '558,705p' docs/specs/i205-sboxfs-spec.md`
- `sed -n '1,110p' manifests/i205-sboxfs.yaml`
- `sed -n '180,225p' manifests/i205-sboxfs.yaml`

Those commands exited 0. Additional commit-scoped `git grep -n` and `rg -n` searches were limited to the seven product paths and the two contract files. All exited 0 except these expected no-match searches, which exited 1:

- `git grep -n -E '\bHOME=|XDG_CONFIG_HOME=|XDG_CACHE_HOME=' 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md`
- `git grep -n '3600\|drain timeout\|kill grace\|bounded KILL\|bounded.*timeout\|timeout.*seconds' 3849a742477177e721eac0971a94c9e8f36f821f -- docs/specs/i205-sboxfs-spec.md`

The bounded product comparison reported exactly the seven authorized product paths. In accordance with the prohibition on broad discovery, no broader target-tree path claim is made; no forbidden path was inspected or changed by this review.

## Issues Found

The mandatory F36 correction is genuinely implemented. The OpenCode supervisor writes sanitized stdout to the dispatcher’s `raw_stdout` destination, and F36 subsequently classifies, hashes, and promotes that sanitized file. I found no route from the raw spool into F36, generic classification, result hashes, receipts, or attestation content. The raw local decision returns only the closed enum value. Strong Bun/SQLite markers precede the capture-bound sandbox signature, and the latter uses this capture’s lexical/resolved `opencode.log` path with full-line stderr matching.

The shipped implementation nevertheless has blocking defects:

1. High — A caught signal can still permit capture-derived persistence. In `scripts/_lib/opencode_capture.py`, the code tests `result.capture_stable and not latch["signal"]` once around line 672. It then reads the spools, performs raw classification, sanitizes, and writes the stdout/stderr destinations around lines 698–700 without rechecking the latch. Python signal handlers execute between bytecode operations, so a signal caught after the branch check but before the first write resumes inside the already-entered branch and persists data. This violates the exact rule that a caught signal before the first persistence write yields no capture-derived persistence. The fixture signals a still-running child before `capture-stable`; it does not exercise this window.

2. High — Intent-controlled environment names can overwrite the mandatory XDG marker values. Generic GLM route validation accepts any uppercase `opencode_base_url_env` and `opencode_api_key_env`. The producer constructs `command_env_redacted` with fixed XDG markers first and the two dynamic keys afterward. An intent naming `XDG_DATA_HOME` or `XDG_STATE_HOME` therefore overwrites `"<redacted>"` with `"<redacted:env>"`, after which the malformed map is persisted on the result and receipt. The verifier may reject that output, but the producer’s requirement is to emit both exact markers, not generate self-invalid records. Reserved-name collisions are not tested by the fixture.

3. High — Final runtime-root deletion is not fd-rooted or identity-checked. `cleanup_runtime_root()` validates and purges through the recorded root fd, then closes that fd and calls path-based `os.rmdir(root)`. A rename-and-replace between those operations can make cleanup delete an unrecorded empty replacement, report `removed`, and leave the recorded root under another name. That contradicts the promised identity check, fd-rooted final cleanup, and ambiguity-abort behavior. The fixture’s repopulation seam adds a file to the same path; it does not test identity replacement.

4. Medium — The protected environment invariant is not enforced at the helper boundary. `run_supervised()` sets the two wrapper-owned XDG homes and then blindly applies arbitrary `env_overrides`; the helper CLI exposes those overrides through repeatable `--env`. A direct helper invocation can consequently override the wrapper-owned homes or set/rebind `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`. The normal dispatcher currently passes only its pre-existing inline configuration input, but the shipped seam does not enforce the contract it claims. The fixture tests only a benign override.

The green fixture does not invalidate these findings. Its fixed counts are correct, but it omits the post-stable signal window, marker-name collisions, protected-name overrides, and cleanup identity replacement. Its fallback-suppression cases also dynamically exercise only `sandbox-filesystem-denied`, not `local-cli-error`.

## Verdict

Request changes

The sanitized F36 path and raw-local classifier are correctly implemented, but the signal/persistence race, marker collision, and non-fd-rooted final cleanup violate mandatory shipped behavior. The helper’s unrestricted protected-environment overrides should also be closed before approval.
