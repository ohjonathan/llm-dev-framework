---
id: i205-sboxfs-D.2-gemini-peer-r11
deliverable_id: i205-sboxfs
phase: D.2
role: peer
family: gemini
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Gemini Peer Review (Round 11)

## Scope Checked

The following verification and inspection commands were run:
- Running git rev-parse --show-toplevel
- Running git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f
- Running git merge-base --is-ancestor 3849a742477177e721eac0971a94c9e8f36f821f HEAD
- Running git diff --name-status between 02436f567a530bbc0fd4f4b96d416facb7b2ab8a and 3849a742477177e721eac0971a94c9e8f36f821f for the seven product paths
- Validating target-to-HEAD and target-to-worktree file hash equality for product paths
- Running bash -n on dispatch-family-review.sh and verify-family-dispatch.sh
- Running verify-schema.sh manifest validation checks
- Running git diff --check
- Running git status --short
- Inspecting scripts/_lib/opencode_capture.py lines 1 to 300, 500 to 720, and 721 to 897
- Inspecting scripts/dispatch-family-review.sh lines 2450 to 2615 and 2830 to 2875
- Inspecting examples/model-routing-opencode-fixture.py lines 1995 to 2025, 2100 to 2140, and 2680 to 2730

## Issues Found

### 1. Signal arrival race condition between capture-stable and first persistence write
- The severity is Low.
- The target path is scripts/_lib/opencode_capture.py (lines 668 to 702).
- The impact is that a caught signal (such as SIGINT) that arrives after the capture-stable check but before the first persistence write begins will not prevent the supervisor from proceeding to write the sanitized stdout and stderr output files and setting the persisted status to True. This violates the temporal contract stating that a caught signal before the first persistence write must result in no capture-derived persistence.
- The trace begins when the supervisor validates the state of capture-stable and checks that no signal has been latched. If a signal arrives immediately after this check, the handler sets the latch state, but the main thread continues running the persistence block, writing out the sanitized logs, and exiting successfully.

### 2. Environment key collisions with protected XDG variables
- The severity is Medium.
- The target paths are scripts/dispatch-family-review.sh (lines 2842 to 2856) and scripts/_lib/opencode_capture.py (lines 537 to 544).
- The impact is twofold. First, if a provider configuration sets its base URL or API key environment variable name to XDG_DATA_HOME or XDG_STATE_HOME, the static python dictionary serialization will overwrite the marker value with "<redacted:env>" instead of the expected "<redacted>". This causes the verifier check to fail, rejecting the result. Second, the child environment setup will overwrite the API key variable with the runtime root path, causing authentication or child execution to fail.
- The trace shows that during dictionary creation in the dispatch script, XDG_DATA_HOME is hardcoded to "<redacted>", but if base_url_env or api_key_env matches XDG_DATA_HOME, that key is reassigned to "<redacted:env>". Additionally, inside the supervisor child environment setup, XDG_DATA_HOME is unconditionally overwritten with root.data_home.

### 3. Argument parsing failure in cleanup command under early exit
- The severity is Low.
- The target path is scripts/dispatch-family-review.sh (lines 2480 to 2486).
- The impact is that if the wrapper is interrupted or fails before parsing the dev and inode values of the runtime root, the cleanup-root command is invoked with empty arguments for --dev and --ino. Because these parameters are parsed as integers, the command fails with a syntax error, leaving the temporary directory on the disk.
- The trace shows that the cleanup command is called with empty variables, which triggers an argparse parsing error in the python helper, bypassing the best-effort cleanup process.

### 4. Unvalidated environment overrides in supervisor helper
- The severity is Low.
- The target path is scripts/_lib/opencode_capture.py (lines 537 to 544).
- The impact is that the helper accepts any overrides passed via --env and applies them directly to the child environment. This allows callers to pass overrides for protected keys such as HOME, XDG_CONFIG_HOME, or XDG_CACHE_HOME, bypassing the sandbox and wrapper boundaries.
- The trace shows that the run command parses variables and applies them directly to child_env without checking if they belong to the protected variable set.

## Verdict

Approve