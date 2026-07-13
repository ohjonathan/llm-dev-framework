---
id: i205-sboxfs-D.2-codex-adversarial-r8
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (Round 8)

## Scope Checked

The repository binding printed exactly `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`. Target `3849a742477177e721eac0971a94c9e8f36f821f` resolved as a commit and reported `ANCESTOR-OK`.

The bounded base-to-target comparison reported six modified paths and one added path, exactly the seven selected product paths. Before active testing, every path reported `BOUND`, proving target-to-HEAD-to-worktree blob equality.

The observed active-check exits were:

- Shell syntax reached `EXIT-SYNTAX 0`.
- Manifest validation reached `EXIT-SCHEMA 0`.
- The fixture ran once, remained in the foreground while the same process was polled, reached its normal terminal exit, and printed `EXIT-FIXTURE 0`.
- Post-run whitespace validation reached `EXIT-DIFFCHECK 0`.

The fixture output contained exactly:

- 17 `PASS xdg-isolation:` assertions.
- 10 `PASS supervisor:` assertions.
- 6 `PASS local-class:` assertions.
- 4 `PASS historical-compat:` assertions.
- 1 observed capture-bound sandbox positive.
- 3 further sandbox positives.
- 1 Bun/SQLite collision classified `local-cli-error`.
- 9 enumerated near-miss negatives, including the foreign-root case.

Those counts match the independently read manifest expectations.

Post-run binding remained intact. Both hashes for `scripts/_lib/opencode_capture.py` were `c4034f57b192c44c1e080a138e99c32fddbc0e87`.

`git status --short` reported nine untracked files under `review-board/i205-sboxfs/`: three round-8 prompt captures, two current Codex raw-capture files, one round-9 intent, and three round-9 prompt files. No tracked product path changed and no fixture-named residue appeared. These are review-dispatch surfaces, not target drift; because the required protocol did not include a pre-run status, I cannot independently prove when each untracked file first appeared.

The bounded source ranges read were:

- `CHANGELOG.md` lines 1–58.
- `examples/model-routing-neuralwatt-opencode-live-probe.py` lines 1–80 and 280–435.
- `examples/model-routing-opencode-fixture.py` lines 320–700, 1500–2710, 3800–3905, and 3980–4085.
- `scripts/_lib/opencode_capture.py` lines 1–890 in bounded overlapping ranges.
- `scripts/dispatch-family-review.sh` lines 2438–2640, 2828–2862, 2950–3235, 3310–3370, 3410–4270, 4548–4668, 4825–4935, 5295–5338, and 5750–5778.
- `scripts/verify-family-dispatch.sh` lines 370–435, 2810–2840, 3435–3470, 3685–3785, and 4890–4995.
- `templates/02-phase-dispatch-handoff.md` lines 1340–1470.
- The allowed contract sources `manifests/i205-sboxfs.yaml` lines 1–520 and `docs/specs/i205-sboxfs-spec.md` lines 80–385, 390–445, and 560–705.

Target-scoped `git grep` results were also read for the patterns shown below. No source outside the seven product paths and the two expressly permitted contract files was inspected.

Every shell command below ran from the pinned repository, in this order. Blank-line-separated groups represent separate shell invocations.

```bash
cd /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs && git rev-parse --show-toplevel

git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f
git merge-base --is-ancestor 3849a742477177e721eac0971a94c9e8f36f821f HEAD && echo ANCESTOR-OK || echo ANCESTOR-FAIL

git diff --name-status 02436f567a530bbc0fd4f4b96d416facb7b2ab8a 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md

for p in CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md; do
  t=$(git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:$p)
  h=$(git rev-parse HEAD:$p)
  w=$(git hash-object "$p")
  if [ "$t" = "$h" ] && [ "$t" = "$w" ]; then echo "BOUND $p"; else echo "DRIFT $p"; fi
done

sed -n '1,260p' manifests/i205-sboxfs.yaml

sed -n '261,520p' manifests/i205-sboxfs.yaml

rg -n "F36|sanitized stdout|raw snapshot|capture-stable|managed-group-drained|both-or-neither|XDG_DATA_HOME|XDG_STATE_HOME|HOME|sandbox-filesystem-denied|foreign root|cleanup|closed enum|17|10|6|4" docs/specs/i205-sboxfs-spec.md

sed -n '80,160p' docs/specs/i205-sboxfs-spec.md
sed -n '160,385p' docs/specs/i205-sboxfs-spec.md
sed -n '390,445p' docs/specs/i205-sboxfs-spec.md
sed -n '560,705p' docs/specs/i205-sboxfs-spec.md

git grep -n -E 'sanitize|raw_stdout|raw_stderr|failure_class|sandbox|capture_stable|managed_group|XDG_|HOME|cleanup|snapshot|sha256|persist|diagnostic|stderr_tail|stdout' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/_lib/opencode_capture.py

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '1,80p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '100,150p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '160,290p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '140,190p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '290,385p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '388,445p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '78,105p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '380,405p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '490,725p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '445,490p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '725,830p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py | sed -n '830,890p'

git grep -n -E 'opencode_capture|capture_stdout|capture_stderr|raw_transcript|stdout|F36|promot|sanitize|local_failure|XDG_|HOME|command_env_redacted|failure_class|cleanup-root|--env|stderr_tail|sha256' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/dispatch-family-review.sh

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '2438,2640p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '2950,3235p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '3310,3370p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '3410,3690p'

git grep -n -E 'raw_transcript_sha256=|write_promotable_raw_transcript|classify_verdict_shape_file.*raw_stdout|raw_stdout.*artifact|promoted_artifact_sha256=' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/dispatch-family-review.sh

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '3700,3990p'

git grep -n 'opencode_runtime_root' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/dispatch-family-review.sh
git grep -n -E 'raw_stdout|raw_stderr|opencode_local_failure_class|opencode_attempt_local_class' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/dispatch-family-review.sh

git grep -n -E 'sandbox-filesystem-denied|command_env_redacted|XDG_DATA_HOME|XDG_STATE_HOME|both|neither|failure_class' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/verify-family-dispatch.sh

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/verify-family-dispatch.sh | sed -n '370,435p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/verify-family-dispatch.sh | sed -n '2810,2840p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/verify-family-dispatch.sh | sed -n '3435,3470p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/verify-family-dispatch.sh | sed -n '3685,3785p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/verify-family-dispatch.sh | sed -n '4890,4995p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '2828,2862p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '5295,5338p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '5750,5778p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '4825,4935p'

git grep -n -E 'PASS xdg-isolation:|PASS supervisor:|PASS local-class:|PASS historical-compat:|sandbox-fs-|wrapper sandbox-filesystem-denied|assert_count|expected.*17|expected.*10|expected.*6|expected.*4|F36|sanitized|raw snapshot|cleanup|marker|foreign-root' 3849a742477177e721eac0971a94c9e8f36f821f -- examples/model-routing-opencode-fixture.py

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '320,700p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '1500,1810p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '1810,2165p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '2165,2375p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '2370,2650p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '2650,2710p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '2638,2668p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '3800,3905p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-opencode-fixture.py | sed -n '3980,4085p'

git grep -n -E 'sanitize|runtime-root|XDG_|HOME|stdout|stderr|artifact_sha256|sidecar|command_env_redacted|failure_class|raw' 3849a742477177e721eac0971a94c9e8f36f821f -- examples/model-routing-neuralwatt-opencode-live-probe.py

git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-neuralwatt-opencode-live-probe.py | sed -n '1,80p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:examples/model-routing-neuralwatt-opencode-live-probe.py | sed -n '280,435p'

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '3990,4270p'

git grep -n -E 'route_attestation_evidence_json=|live_probe|evidence_artifact|capture-derived|sanitized' 3849a742477177e721eac0971a94c9e8f36f821f -- scripts/dispatch-family-review.sh

git show 3849a742477177e721eac0971a94c9e8f36f821f:scripts/dispatch-family-review.sh | sed -n '4548,4668p'

git grep -n -E 'i205|sandbox-filesystem-denied|capture-stable|managed-group-drained|safe cleanup|proven quiescence|XDG_DATA_HOME|XDG_STATE_HOME|F36|sanitized|raw snapshot|same-UID|cleanup|both-or-neither' 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md
git grep -n -E 'sandbox-filesystem-denied|capture-stable|managed-group-drained|safe cleanup|proven quiescence|XDG_DATA_HOME|XDG_STATE_HOME|F36|sanitized|raw snapshot|same-UID|cleanup|both-or-neither' 3849a742477177e721eac0971a94c9e8f36f821f -- templates/02-phase-dispatch-handoff.md

git show 3849a742477177e721eac0971a94c9e8f36f821f:CHANGELOG.md | sed -n '1,58p'
git show 3849a742477177e721eac0971a94c9e8f36f821f:templates/02-phase-dispatch-handoff.md | sed -n '1340,1470p'

bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh; echo "EXIT-SYNTAX $?"

bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml; echo "EXIT-SCHEMA $?"

python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"

git diff --check; echo "EXIT-DIFFCHECK $?"
git status --short
git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py
git hash-object scripts/_lib/opencode_capture.py
```

## Issues Found

1. **The helper exposes a forbidden environment-rebinding bypass.**

   In `scripts/_lib/opencode_capture.py` lines 537–544, the helper first sets its owned data/state homes and then blindly applies every `env_overrides` entry. Lines 830–845 expose those overrides through repeatable unrestricted `--env` arguments.

   A direct helper invocation can therefore pass `--env HOME=…`, `--env XDG_CONFIG_HOME=…`, or `--env XDG_CACHE_HOME=…`; it can also override the helper’s own `XDG_DATA_HOME` or `XDG_STATE_HOME` assignments because overrides are applied afterward. That contradicts the contract’s unconditional requirement that the three forbidden homes never be set, cleared, or rebound.

   The dispatcher currently supplies only `OPENCODE_CONFIG_CONTENT`, which is why the fixture passes. The fixture’s environment assertion compares the ordinary path but never supplies a forbidden override. The helper must reject these five protected names, or accept only an explicit safe allowlist while keeping its owned XDG assignments authoritative.

2. **A caught signal can race past the sole pre-persistence check.**

   In `scripts/_lib/opencode_capture.py` lines 669–701, `latch["signal"]` is checked once when entering post-capture processing. The code then reads both spools, closes them, classifies raw content, and performs the first `write_sanitized` without checking or synchronizing the latch again.

   If `HUP`, `INT`, or `TERM` is caught after the initial condition but before the first write, the handler records the signal yet the helper still persists capture-derived output and marks `result.persisted = True`. This violates the stated temporal rule that a caught signal before the first persistence write produces no capture-derived persistence.

   The fixture sends its signal while the child is still running; it does not exercise the post-`capture-stable`, pre-first-write window. The persistence transition needs signal-safe synchronization, and the shell should also consume the helper’s `signal_latched` status rather than relying only on its own trap variable.

3. **Final cleanup drops the verified inode before pathname removal.**

   `cleanup_runtime_root` verifies the root identity and recursively purges through a no-follow directory descriptor, but lines 774–823 close that descriptor before calling `os.rmdir(root)` by pathname.

   Between descriptor close and `rmdir`, a concurrent same-UID actor can rename the verified root and place a different empty directory at the original pathname. Cleanup then removes the replacement, reports `removed`, and leaves the original runtime root under its new name. That is neither fd-rooted nor identity-checked at the final destructive step, and it fails to abort on replacement/repopulation ambiguity.

   The fixture’s repopulation test adds a file to the same pathname; it does not test rename-and-replacement. Cleanup must retain a verified parent/root binding through final removal, revalidate the leaf identity immediately at that boundary, and fail closed on replacement.

The central mandatory correction itself is present: the OpenCode supervisor writes sanitized stdout to the dispatcher’s `$raw_stdout` destination, and F36 subsequently classifies, hashes, and promotes that sanitized file. The root-bearing fixture case confirmed sanitized promoted bytes and final-byte hash bindings. I found no raw-root leakage through the exercised result, receipt, stderr, raw-output, artifact, or route-attestation surfaces.

The capture-bound classifier also behaved as required in the direct run: strong Bun/SQLite markers outranked the sandbox signature; exact current-root positives matched; the foreign root and eight other declared near misses did not; and either local class suppressed fallback in the exercised primary and fallback cases. Producer/verifier marker behavior passed for both result and appended-receipt rows.

## Verdict

Request changes

The mandatory sanitized-F36 product change is shipped and the required suite passes, but the unrestricted protected-environment override, signal-before-first-write race, and unbound final cleanup removal violate explicit frozen-contract requirements. These paths need implementation fixes and adversarial fixture coverage before approval.
