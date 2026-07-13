---
id: i205-sboxfs-D.2-codex-adversarial-r11
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (Round 11)

## Scope Checked

- Repository proof confirmed the dedicated worktree, frozen target object, and target ancestry. `git rev-parse --show-toplevel`, `git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f`, and `git merge-base --is-ancestor … HEAD` all exited zero.

- The bounded comparison from `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` to the frozen target reported exactly the seven specified product paths. Pre-run and post-run binding confirmed every target blob equals both HEAD and the worktree.

- Required active checks ran exactly once. Shell syntax, manifest schema validation, and the deterministic fixture all reached normal exit zero. The fixture invocation was polled without restart. `git diff --check` exited zero.

- `git status --short` exited zero but reported modified and untracked review-board wave artifacts outside the seven product paths. No such evidence was read. The seven product paths remained post-run bound to the frozen target.

- Every source command used the absolute prefix `cd /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs &&`.

- Commit-scoped `git show … | sed -n …` reads covered `docs/specs/i205-sboxfs-spec.md` at 84–151, 160–220, 228–264, 330–382, 393–443, 492–556, 568–620, 630–676, and 515–556; `manifests/i205-sboxfs.yaml` at 17–96 and 200–221.

- Commit-scoped product reads covered `scripts/_lib/opencode_capture.py` at 1–149, 150–215, 216–385, 391–447, 448–494, 495–575, 576–668, 669–725, 726–823, and 824–888.

- Commit-scoped product reads covered `scripts/dispatch-family-review.sh` at 520–620, 780–925, 2440–2503, 2504–2630, 2770–2865, 3110–3210, 3425–3600, 3928–3985, and 4825–4865.

- Commit-scoped product reads covered `examples/model-routing-opencode-fixture.py` at 70–130, 1510–1665, 1730–1930, 1980–2030, 2100–2210, 2310–2490, 2680–2720, 1730–1815, 1816–1920, 1921–1980, 2208–2310, and 2490–2620.

- Commit-scoped product reads covered `scripts/verify-family-dispatch.sh` at 390–435, 3435–3460, and 4965–4990; `examples/model-routing-neuralwatt-opencode-live-probe.py` at 45–75 and 300–425; `templates/02-phase-dispatch-handoff.md` at 1345–1470; and `CHANGELOG.md` at 1–52.

- Commit-scoped `git grep -n` searches used these exact patterns and paths:

  - `protected\|XDG\|runtime-root\|runtime root`, `signal\|persistence\|persist`, `helper\|environment\|override`, and `failure\|marker\|sanit\|residual\|seven\|scope` against `docs/specs/i205-sboxfs-spec.md`.
  - `scope\|path\|acceptance\|fixture\|verify` against `manifests/i205-sboxfs.yaml`.
  - `^def \|XDG_DATA_HOME\|XDG_STATE_HOME\|signal\|cleanup\|capture-stable\|runtime_root` against `scripts/_lib/opencode_capture.py`.
  - `opencode_capture\|XDG_DATA_HOME\|XDG_STATE_HOME\|capture-stable\|persist\|trap \|failure_class\|sanitize\|raw_transcript` against `scripts/dispatch-family-review.sh`.
  - `XDG_DATA_HOME\|XDG_STATE_HOME\|sandbox-filesystem-denied\|command_env_redacted` against `scripts/verify-family-dispatch.sh`.
  - `^def test_\|signal\|collision\|identity\|override\|XDG_DATA_HOME\|XDG_STATE_HOME\|capture-stable\|POST_CAPTURE` against `examples/model-routing-opencode-fixture.py`.
  - `XDG_DATA_HOME\|XDG_STATE_HOME\|failure_class\|raw_transcript\|artifact_sha256` against the live probe.
  - `sandbox-filesystem-denied\|XDG_DATA_HOME\|XDG_STATE_HOME\|residual\|sanit` against `CHANGELOG.md` and the handoff template.
  - `env_override\|environment override\|protected\|OPENCODE_CAPTURE\|--env\|os.environ` against the helper, dispatcher, and fixture.
  - `command_env_redacted` against the dispatcher, verifier, and fixture.
  - `write_promotable_raw_transcript\|promote_raw_stdout_artifact\|raw_transcript_sha256\|opencode_attempt_local_class\|opencode_local_failure_class` and `opencode_probe_stdout\|opencode_stdout\|opencode_stderr` against the dispatcher.
  - `opencode_base_url_env\|opencode_api_key_env` against the dispatcher; `base_url_env\|api_key_env` against the fixture and template.
  - `WRAPPER_OWNED_ENV_KEYS` against the live probe.
  - `local class.*success\|local class.*accept\|Either local class\|EITHER local class` against the specification, and `opencode_local_failure_class` against the dispatcher.

## Issues Found

### D2-ADV-01 — High — caught-signal persistence race

- Target — `scripts/_lib/opencode_capture.py:669-695`; incomplete coverage at `examples/model-routing-opencode-fixture.py:1857-1910` and `2460-2470`.

- Impact — A caught signal arriving after the line 672 guard but before the first destination write can still leave capture-derived files on disk, contradicting the contract that a caught signal before the first persistence write yields no capture-derived persistence. The shell subsequently reports the capture as failed closed, making that assertion observably false.

- Bounded trace — Let `capture_stable` be true and the latch empty when line 672 evaluates. Deliver `HUP`, `INT`, or `TERM` while lines 673–689 read or classify the snapshot. The handler at 549–555 records the signal, but execution never rechecks the latch. Lines 691 and 693 call `write_sanitized`, and line 694 marks the capture persisted. The fixture only signals a still-running child before capture-stable, so its passing temporal assertion does not exercise this interval.

### D2-ADV-02 — High — protected environment-name collisions corrupt routing and marker evidence

- Target — `scripts/dispatch-family-review.sh:780-925` and `2787-2858`; downstream enforcement at `scripts/verify-family-dispatch.sh:405-430`.

- Impact — Generic GLM route validation accepts any uppercase environment-variable name without rejecting the wrapper-owned XDG keys, the injected config key, or collisions between the URL and API-key names. An accepted intent can therefore bind provider configuration to a wrapper-rebound runtime pathname rather than the caller’s intended routing input. It can also make the producer emit a nonconforming XDG marker value that its own verifier rejects. An API-key-name collision can expose the generated runtime-root spelling to the configured provider.

- Bounded trace — Use an otherwise-valid non-Neuralwatt GLM route whose API-key environment-name field equals `XDG_DATA_HOME`. The uppercase-only check at 911–913 accepts it. The inline provider configuration references that key, while the helper replaces the child’s key with the generated data-home path. In the dictionary constructed at 2849–2858, the later dynamic key overwrites the fixed `XDG_DATA_HOME` marker, changing it from the required marker to the generic environment marker. The verifier then rejects the newly produced row. The analogous base-URL collision also makes the pre-helper endpoint hash describe different material from the child-visible configuration.

### D2-ADV-03 — High — final cleanup can delete a replacement identity

- Target — `scripts/_lib/opencode_capture.py:774-818`; insufficient fixture case at `examples/model-routing-opencode-fixture.py:2103-2130`.

- Impact — Cleanup can return `removed` after deleting an empty replacement directory while leaving the actual wrapper-owned inode behind under a different name. This violates the identity-checked cleanup claim and crosses from best-effort residue into deletion of an identity the wrapper never owned.

- Bounded trace — Through the existing `after_purge_hook`, rename the verified runtime root after its descriptor is closed, then create a fresh empty directory at the original pathname. Lines 809–812 perform no final identity comparison. `os.rmdir(root)` removes the replacement, line 817 returns `removed`, and the recorded `(dev, ino)` remains as residue at the renamed pathname. The fixture’s hook only adds a file to the original directory, so it covers repopulation but not identity replacement.

### D2-ADV-04 — Medium — helper boundary permits protected environment overrides

- Target — `scripts/_lib/opencode_capture.py:495-543` and `824-874`; related sanitizer binding at 220–258.

- Impact — Both the module API and CLI accept unrestricted overrides. Because overrides are applied after the wrapper-owned XDG assignments, callers can replace `XDG_DATA_HOME` or `XDG_STATE_HOME`, or rebind `HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME`. The child then runs outside the declared runtime-root/configuration boundary while classification and sanitization remain bound to the original `RuntimeRoot`, allowing child-visible paths to evade the capture-bound classifier and root sanitizer.

- Bounded trace — Invoke the helper’s `run` command with an `--env` assignment for a wrapper-owned XDG key, or call `run_supervised` with the equivalent mapping. `_cmd_run` accepts the key at 832–837; line 542 applies it after lines 540–541. The child receives the caller-selected location, while `local_failure_class` and `sanitize_text` continue using the original root object. The fixture exercises only benign capture-control overrides and contains no protected-key rejection case.

## Verdict

Request changes

The frozen target passes its declared deterministic suite, but the suite misses three contract-breaking races/collisions and an unrestricted helper-boundary override. The signal window, protected-name validation, final identity recheck, and helper protected-key policy require implementation fixes plus adversarial fixture coverage before approval.
