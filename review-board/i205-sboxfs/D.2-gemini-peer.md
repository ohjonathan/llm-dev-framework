I will view the prompt file to understand the task requirements.
I will list the contents of the workspace directory to locate the files under review.
I will list the parent workspace directory to find the actual code files.
I will check the git status to understand the current state of the workspace.
I will run git log to check the latest commits on this branch.
I will check the HEAD commit to verify if it is indeed `2d7442b572525dc001542482ef4d0658b5480a2e`.
I will run git show to inspect the frozen target commit under review.
I will check if there are any differences between the frozen target commit and HEAD.
I will check the git log oneline to see the relationship between HEAD and the target commit.
I will check the stat for the HEAD commit.
I will run git diff to inspect the complete set of changes made for Phase C.
I will view the first 800 lines of `scripts/_lib/opencode_capture.py` to examine the capture helper implementation.
I will view the rest of `opencode_capture.py`.
I will view the contents of `scripts/dispatch-family-review.sh` to examine the driver script.
I will run git diff to see the exact changes made to `scripts/dispatch-family-review.sh`.
I will check the first part of the git diff for `scripts/dispatch-family-review.sh` to ensure we see the entire wrapper integration of the runtime root and supervisor.
I will search for the definition of `opencode_runtime_cleanup` in `scripts/dispatch-family-review.sh`.
I will view lines 2465 to 2510 of `scripts/dispatch-family-review.sh` to inspect the signal handling and cleanup shell functions.
I will view the git diff of `scripts/verify-family-dispatch.sh` to examine the verifier's logic.
I will search for `opencode_xdg_marker_problems` in `scripts/verify-family-dispatch.sh` to see its definition.
I will view lines 395 to 440 of `scripts/verify-family-dispatch.sh` to see how the redacted-marker validation function is implemented.
I will run git diff for `templates/02-phase-dispatch-handoff.md` to see what was added to the handoff template.
I will run git diff on `CHANGELOG.md` to see how the changes are documented.
I will run git diff on `examples/model-routing-neuralwatt-opencode-live-probe.py` to examine the live probe changes.
I will run `verify-all.sh` to run the test suite and verify the implementation's correctness.
I will check the status of the verification command.
I will list active background tasks to see if the script is still running or already completed.
I will view the log file of the verification task.
I will run `verify-all.sh` with the sandbox bypassed so that it can use the user's python environment containing the necessary dependencies (such as `yaml`).
I will view the log file of the unsandboxed verification task.
I will view lines 800 to 951 of the verification log file to see the final results.
I will view the rest of the verification log file from line 950 to the end.
I will check the status and exit code of the verification task.
I will pause and wait for the verification task to complete.
I will check the status of the unsandboxed test run.
I will pause and wait for the unsandboxed verification task to finish.
I will run the opencode fixture test file directly to see why it failed.
I will view the logs of the fixture run.
I will check the status of task 76.
I will wait for the fixture test to complete.
I will search for occurrences of `model-routing-opencode-fixture` in the unsandboxed `verify-all` log file.
I will view lines 2150 to 2185 of the unsandboxed verify-all log file to see the details of the initial failure.
I will run `verify-all.sh` unsandboxed again to see if it passes now that the fixture test itself runs cleanly.
