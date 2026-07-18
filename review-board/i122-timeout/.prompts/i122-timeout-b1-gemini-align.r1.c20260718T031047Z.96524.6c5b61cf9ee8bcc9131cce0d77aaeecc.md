You are the Gemini alignment reviewer for `i122-timeout` at phase B.1, **round 1** — one fresh
coordinated strict three-seat board (Board C, dispatch behavior).

## REVIEW TARGET

The implemented diff is pinned at commit `c4e07790280dc2ea4e543e5b6b9e3b128c0ff337` (PR #235 head;
base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). **This is a static-inspection seat**:
review ONLY from the packet below (the full code diff is embedded). You have no repository shell.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict on stdout. The first byte must be `-`; the first line exactly `---` (YAML
frontmatter).** No narration, preamble, plan, or code fence before/after — anything before the
frontmatter invalidates the dispatch.

## Honesty rules (violating these fails the dispatch)

- Label your evidence `static-inspection` — you did not run anything.
- Never begin a line/bullet/cell with a word-then-colon-then-value; write a sentence.
- No API keys, tokens, absolute paths, or environment values.

## Fresh, independent review — no carryover. No same-round retry; this is your one pass.

Required frontmatter:
---
id: i122-timeout-B.1-gemini-alignment-r1
deliverable_id: i122-timeout
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Gemini Alignment Review (Round 1)

Judge whether the change stays **strictly inside issue #122's tactical dispatch-watchdog half** and
preserves the framework's frozen contracts. Alignment questions (answer each from the packet):

1. **Scope containment.** Does the diff add ONLY the wrapper-owned `--timeout` process-group kill,
   the `scripts/_lib/process_timeout.py` primitive, and fixtures — WITHOUT reopening the shipped
   RP-3 `estimated_duration`/timeout-state semantics, changing `run_event_log` transitions/schemas,
   altering the AGY `--print-timeout` / `is_agy_timeout` classification, or implementing the separate
   #123 wall-clock telemetry (`duration_seconds`)?
2. **Additive, truthful reporting.** Are `timed_out` and `dispatch_timeout_seconds` emitted only
   when `--timeout` is set (conditional emit), so result shapes without `--timeout` stay
   byte-compatible for legacy consumers? Is the reporting honest (124 ⇒ timed_out)?
3. **Behavior preservation.** Does omitting `--timeout` preserve prior dispatch behavior (the
   `run_dispatch_command` passthrough)? Is the OpenCode/glm path left to its own supervisor?
4. **Family/route neutrality.** Are family, provider, trust tier, evidence class, and certifying
   board composition unchanged?
5. **Sibling-fixture fidelity.** Are the two touched fixtures (`v1_7_1-gemini-workspace-fixture.py`,
   `i92-stdin-detachment-fixture.sh`) updated to PRESERVE their invariants (Gemini adopter-root cwd
   anchoring; the #92 stdin-detachment guard), not weakened to force a pass?
6. **Portability.** Is the primitive macOS-safe (no GNU `timeout(1)`) and portable to Linux?

Call out any scope breach or contract regression as blocker-grade, tied to a file + hunk in the
packet.

## Verdict

End with a single fenced verdict line — exactly one of `Approve`, `Approve with nits`,
`Request changes`, `Reject`.

---

## CODE DIFF PACKET (review target `c4e07790`, `git diff base...head -- scripts/ examples/`)

```diff
diff --git a/examples/dispatch-timeout-fixture.sh b/examples/dispatch-timeout-fixture.sh
new file mode 100644
index 0000000..8db1e22
--- /dev/null
+++ b/examples/dispatch-timeout-fixture.sh
@@ -0,0 +1,157 @@
+#!/usr/bin/env bash
+# Fixture for dispatch-family-review.sh --timeout (Issue #122, tactical half).
+#
+# Proves the wrapper-owned watchdog: a wedged provider CLI (and its
+# descendants) is process-group-killed on the deadline, the attempt records
+# the conventional exit_code 124 + timed_out: true + dispatch_timeout_seconds,
+# the process-timeout diagnostic survives in the captured stderr, and no
+# orphaned grandchild is left behind. Deterministic and local — no live
+# model/provider call.
+
+set -euo pipefail
+
+bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
+tmp="$(mktemp -d)"
+trap 'rm -rf "$tmp"' EXIT
+
+if ! command -v python3 >/dev/null 2>&1; then
+  echo "dispatch-timeout-fixture: SKIP (python3 missing)"
+  exit 0
+fi
+if ! python3 -c "import yaml" >/dev/null 2>&1; then
+  echo "dispatch-timeout-fixture: SKIP (python3 pyyaml missing)"
+  exit 0
+fi
+
+repo="$tmp/repo"
+mkdir -p "$repo/review-board/.prompts" "$tmp/bin"
+prompt="$repo/review-board/.prompts/timeout-fixture.prompt.md"
+artifact_rel="review-board/timeout-fixture-claude-peer.md"
+intent="$repo/review-board/timeout-fixture-dispatch-intent.yaml"
+result="$repo/review-board/timeout-fixture-dispatch-result.yaml"
+marker="$tmp/grandchild-marker.txt"
+fake="$tmp/bin/claude"
+dispatch_out="$tmp/dispatch.out"
+
+cat >"$prompt" <<'EOF'
+Write a timeout fixture verdict.
+EOF
+
+cat >"$intent" <<'YAML'
+authoring_session_family: codex
+artifact_root: review-board
+dispatches:
+  - dispatch_id: timeout-fixture-claude-peer
+    family: claude
+    role: peer
+    review_mode: phase-b-spec-review
+    expected_provider: claude
+    expected_cli: claude
+    expected_model: auto
+    expected_artifact: review-board/timeout-fixture-claude-peer.md
+    prompt_path: review-board/.prompts/timeout-fixture.prompt.md
+    evidence_cap: static-inspection
+    dispatch_method: external-cli
+    scope: Timeout fixture.
+    status: pending
+YAML
+
+# Fake `claude` CLI. The probe surfaces (--version / --help) return fast so
+# the wrapper resolves version + model normally; every real dispatch invocation
+# instead spawns a grandchild (which would write the marker only if it outlives
+# the deadline) and then wedges. The watchdog must terminate the whole group
+# before the grandchild's sleep elapses.
+cat >"$fake" <<'SH'
+#!/usr/bin/env bash
+case "${1:-}" in
+  --version)
+    echo "claude fake 1.0"
+    exit 0
+    ;;
+  --help)
+    echo "'opus'"
+    echo "'sonnet'"
+    exit 0
+    ;;
+esac
+(
+  sleep 3
+  printf 'grandchild survived\n' >> "$LLM_DEV_TIMEOUT_MARKER"
+) &
+sleep 30
+SH
+chmod +x "$fake"
+
+set +e
+(
+  cd "$repo" && \
+  LLM_DEV_TIMEOUT_MARKER="$marker" bash "$bundle/scripts/dispatch-family-review.sh" \
+    --family claude \
+    --lens peer \
+    --prompt-file "$prompt" \
+    --model auto \
+    --dispatch-id timeout-fixture-claude-peer \
+    --artifact-path "$artifact_rel" \
+    --intent-file "$intent" \
+    --result-file "$result" \
+    --artifact-root review-board \
+    --adopter-root "$repo" \
+    --cli-binary "$fake" \
+    --test-mode \
+    --timeout 1s
+) >"$dispatch_out" 2>&1
+rc=$?
+set -e
+
+# A timed-out dispatch is a FAILED dispatch: the wrapper's own process exit is
+# its conventional failure status 1 (the 124 rides on the recorded attempt).
+if [[ "$rc" -ne 1 ]]; then
+  echo "dispatch-timeout-fixture: FAIL expected wrapper rc=1 after timed-out failed dispatch, got $rc"
+  cat "$dispatch_out"
+  exit 1
+fi
+
+# No orphaned grandchild: the whole process group was killed before the
+# grandchild's 3s sleep completed, so the marker must never appear.
+sleep 4
+if [[ -e "$marker" ]]; then
+  echo "dispatch-timeout-fixture: FAIL grandchild process survived timeout kill"
+  cat "$marker"
+  exit 1
+fi
+
+python3 - "$result" "$repo" <<'PY'
+import sys
+from pathlib import Path
+
+import yaml
+
+result_path = Path(sys.argv[1])
+repo = Path(sys.argv[2])
+doc = yaml.safe_load(open(result_path, encoding="utf-8")) or {}
+rows = doc.get("results") or []
+row = None
+try:
+    assert len(rows) == 1, f"expected exactly 1 result row, got {len(rows)}"
+    row = rows[0]
+    assert row["exit_code"] == 124, f"top-level exit_code={row.get('exit_code')} (want 124)"
+    assert row.get("timed_out") is True, f"timed_out={row.get('timed_out')!r} (want True)"
+    assert row.get("dispatch_timeout_seconds") == 1.0, \
+        f"dispatch_timeout_seconds={row.get('dispatch_timeout_seconds')!r} (want 1.0)"
+    attempt = row["fallback_attempts"][0]
+    assert attempt["exit_code"] == 124, f"attempt exit_code={attempt.get('exit_code')} (want 124)"
+    stderr_path = repo / row["stderr_path"]
+    stderr_text = stderr_path.read_text(encoding="utf-8", errors="replace") if stderr_path.exists() else ""
+    assert "process-timeout" in stderr_text, (
+        f"'process-timeout' diagnostic missing from {row['stderr_path']} "
+        f"(exists={stderr_path.exists()}, size="
+        f"{stderr_path.stat().st_size if stderr_path.exists() else 'NA'}); "
+        f"content={stderr_text!r}"
+    )
+except AssertionError as exc:
+    print(f"dispatch-timeout-fixture: {exc}", file=sys.stderr)
+    print(f"  result row = {row if row is not None else rows}", file=sys.stderr)
+    raise
+PY
+
+echo "dispatch-timeout-fixture: PASS"
diff --git a/examples/i92-stdin-detachment-fixture.sh b/examples/i92-stdin-detachment-fixture.sh
index 8ef796e..27394b7 100755
--- a/examples/i92-stdin-detachment-fixture.sh
+++ b/examples/i92-stdin-detachment-fixture.sh
@@ -133,8 +133,10 @@ wait "$holder_pid" 2>/dev/null || true
 # ---------------------------------------------------------------------
 # Lines in the wrapper that invoke the resolved external CLI. We classify
 # each by how it sources stdin and assert each is SAFE: it either delivers
-# the prompt on stdin via the prompt-file redirect, or detaches with
-# `</dev/null`. Anything else is a HANG RISK and fails the guard.
+# the prompt on stdin via the prompt-file redirect, detaches with
+# `</dev/null`, or is routed through the `run_dispatch_command` wrapper
+# (Issue #122), which always supplies the child stdin itself. Anything else
+# is a HANG RISK and fails the guard.
 #
 # We scan two CLASSES of live external-CLI invocation:
 #
@@ -213,7 +215,12 @@ guard_report="$(awk '
 
     # SAFE if the logical command delivers the prompt on stdin (prompt-file
     # redirect) or detaches stdin (</dev/null). Otherwise it is a hang risk.
-    safe = (logical ~ /<"\$canonical_prompt_abs"/ || logical ~ /<"\$prompt_file"/ || logical ~ /<\/dev\/null/)
+    # Issue #122: an invocation routed through the `run_dispatch_command`
+    # wrapper is stdin-safe BY CONSTRUCTION — the wrapper always supplies the
+    # child stdin from its 2nd positional arg (a prompt file, or /dev/null when
+    # empty), so the child never inherits the never-EOF stdin of a
+    # backgrounded runner.
+    safe = (logical ~ /<"\$canonical_prompt_abs"/ || logical ~ /<"\$prompt_file"/ || logical ~ /<\/dev\/null/ || logical ~ /(^|[[:space:]])run_dispatch_command[[:space:]]/)
     printf "%s\t%d\t%s\n", (safe ? "SAFE" : "UNGUARDED"), startln, logical
     logical=""
   }
diff --git a/examples/v1_7_1-gemini-workspace-fixture.py b/examples/v1_7_1-gemini-workspace-fixture.py
index c71f100..dee36c9 100644
--- a/examples/v1_7_1-gemini-workspace-fixture.py
+++ b/examples/v1_7_1-gemini-workspace-fixture.py
@@ -8,17 +8,25 @@ still run with workspace cwd pinned to the adopter root, otherwise the
 prompt body's tool-use blocks (file edits, glob queries) anchor under
 the submodule.
 
-This fixture pins the wrapper source so a future edit that removes the
-`cd "$repo_root"` wrapping fails closed at conformance time:
-
-  1. The gemini branch of the dispatch case-statement wraps AGY
-     prompt-file-reference execution in `(cd "$repo_root" && ...)`.
+This fixture pins the wrapper source so a future edit that drops the
+adopter-root cwd anchoring for Gemini fails closed at conformance time.
+
+Issue #122 moved the per-attempt exec through the shared
+`run_dispatch_command <cwd> <stdin> <stdout> <stderr> -- cmd...` helper
+(so the optional `--timeout` process-group watchdog can wrap it). The
+cwd anchoring is now expressed by that helper's FIRST argument rather
+than a literal `(cd "$repo_root" && ...)` subshell, but the behavioral
+invariant is unchanged:
+
+  1. The gemini branch anchors AGY at the adopter root — it calls
+     `run_dispatch_command "$repo_root" ...` with the AGY argv.
   2. Retired Gemini-direct invocation variants are not live routes.
-  3. The other family branches (codex, claude, gpt) DO NOT have a
-     wrapping `cd "$repo_root"` — preserving their v1.7.0 behavior
-     (codex passes the prompt via stdin and reads the workspace from
-     its own sandbox flags; claude uses --add-dir; gpt routes through
-     codex). Confirms the change is scoped to Gemini.
+  3. The other family branches (codex, claude, gpt) DO NOT anchor at
+     `$repo_root` — they pass an empty cwd (`run_dispatch_command ""
+     ...`) and carry no `(cd "$repo_root" ...)` — preserving their
+     v1.7.0 behavior (codex passes the prompt via stdin and reads the
+     workspace from its own sandbox flags; claude uses --add-dir; gpt
+     routes through codex). Confirms the anchoring is scoped to Gemini.
   4. The Workstream A containment helper `v171_containment_check` is
      defined and called for --artifact-path and --result-file BEFORE
      F19/F23.
@@ -58,14 +66,18 @@ def main() -> int:
             print(f"  FAIL {label}", file=sys.stderr)
             failed.append(label)
 
-    # ------- (1) gemini branch has the AGY `(cd "$repo_root" && ...)` wrap -------
+    # ------- (1) gemini branch anchors AGY cwd at $repo_root via run_dispatch_command -------
+    # `run_dispatch_command "$repo_root"` appears ONLY in the gemini exec
+    # branch (every other family passes an empty cwd), so an in-source match
+    # unambiguously pins Gemini's adopter-root anchoring alongside the AGY argv.
     check(
-        "(1) gemini branch wraps AGY invocation in `(cd \"$repo_root\" && ...)`",
-        '(cd "$repo_root" && "$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"' in source
+        "(1) gemini branch anchors AGY cwd at `$repo_root` via run_dispatch_command",
+        'run_dispatch_command "$repo_root"' in source
+        and '"$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"' in source
         and "retired direct Gemini CLI argv route reached" in source,
     )
 
-    # ------- (2) codex branch is NOT wrapped (preserves v1.7.0 stdin-driven semantics) -------
+    # ------- (2) codex branch does NOT anchor at $repo_root (preserves v1.7.0 stdin-driven semantics) -------
     codex_match = re.search(
         r'codex\)\s*\n((?:(?!\;\;).)*?);;',
         source,
@@ -73,12 +85,12 @@ def main() -> int:
     )
     codex_branch = codex_match.group(1) if codex_match else ""
     check(
-        "(2) codex branch is not wrapped in `(cd \"$repo_root\" && ...)`",
-        'cd "$repo_root" && "$resolved_realpath" exec' not in codex_branch
-        and '(cd "$repo_root"' not in codex_branch,
+        "(2) codex branch does not anchor cwd at `$repo_root`",
+        '(cd "$repo_root"' not in codex_branch
+        and 'run_dispatch_command "$repo_root"' not in codex_branch,
     )
 
-    # ------- (3) claude branch is NOT wrapped (preserves --add-dir semantics) -------
+    # ------- (3) claude branch does NOT anchor at $repo_root (preserves --add-dir semantics) -------
     claude_match = re.search(
         r'claude\)\s*\n((?:(?!\;\;).)*?);;',
         source,
@@ -86,11 +98,12 @@ def main() -> int:
     )
     claude_branch = claude_match.group(1) if claude_match else ""
     check(
-        "(3) claude branch is not wrapped in `(cd \"$repo_root\" && ...)`",
-        '(cd "$repo_root"' not in claude_branch,
+        "(3) claude branch does not anchor cwd at `$repo_root`",
+        '(cd "$repo_root"' not in claude_branch
+        and 'run_dispatch_command "$repo_root"' not in claude_branch,
     )
 
-    # ------- (4) gpt branch is NOT wrapped (routes through codex substrate) -------
+    # ------- (4) gpt branch does NOT anchor at $repo_root (routes through codex substrate) -------
     gpt_match = re.search(
         r'gpt\)\s*\n((?:(?!\;\;).)*?);;',
         source,
@@ -98,8 +111,9 @@ def main() -> int:
     )
     gpt_branch = gpt_match.group(1) if gpt_match else ""
     check(
-        "(4) gpt branch is not wrapped in `(cd \"$repo_root\" && ...)`",
-        '(cd "$repo_root"' not in gpt_branch,
+        "(4) gpt branch does not anchor cwd at `$repo_root`",
+        '(cd "$repo_root"' not in gpt_branch
+        and 'run_dispatch_command "$repo_root"' not in gpt_branch,
     )
 
     # ------- (5) v1.7.1 Workstream A containment helper is defined -------
diff --git a/scripts/_lib/process_timeout.py b/scripts/_lib/process_timeout.py
new file mode 100644
index 0000000..306a667
--- /dev/null
+++ b/scripts/_lib/process_timeout.py
@@ -0,0 +1,121 @@
+#!/usr/bin/env python3
+"""Run one command with macOS-safe process-group timeout handling.
+
+Issue #122 (tactical half): a framework primitive for the dispatch
+wrapper's `--timeout` watchdog. macOS ships no GNU `timeout(1)`, so we
+implement the bound ourselves: launch the command in its own process
+group (`start_new_session=True`), wait up to `--timeout-seconds`, and on
+the deadline terminate the WHOLE group with SIGTERM, wait a bounded grace
+period, then SIGKILL any survivor. Returns the child exit status, or 124
+(the conventional timeout status) when the deadline fired.
+
+The timeout diagnostic is appended to the captured stderr file only AFTER
+the child-facing stderr handle is closed and the process group has been
+terminated, through a fresh append handle — so no lingering descriptor
+can truncate or clobber it.
+
+Pure POSIX (`os.killpg` / `signal` / `subprocess`); works on macOS and on
+supported Linux hosts without relying on any external timeout binary.
+"""
+
+from __future__ import annotations
+
+import argparse
+import os
+import signal
+import subprocess
+import sys
+import time
+
+GRACE_SECONDS = 2.0
+
+
+def parse_args(argv: list[str]) -> argparse.Namespace:
+    parser = argparse.ArgumentParser()
+    parser.add_argument("--timeout-seconds", type=float, required=True)
+    parser.add_argument("--cwd", default="")
+    parser.add_argument("--stdin", default="")
+    parser.add_argument("--stdout", required=True)
+    parser.add_argument("--stderr", required=True)
+    parser.add_argument("cmd", nargs=argparse.REMAINDER)
+    ns = parser.parse_args(argv)
+    if ns.cmd and ns.cmd[0] == "--":
+        ns.cmd = ns.cmd[1:]
+    if not ns.cmd:
+        parser.error("missing command after --")
+    if ns.timeout_seconds <= 0:
+        parser.error("--timeout-seconds must be > 0")
+    return ns
+
+
+def terminate_group(proc: subprocess.Popen, grace_seconds: float = GRACE_SECONDS) -> int | None:
+    """TERM the child's process group, wait a bounded grace, then KILL.
+
+    Returns the process-group id that was signalled (for diagnostics), or
+    None if the group had already gone away.
+    """
+    try:
+        pgid = os.getpgid(proc.pid)
+    except ProcessLookupError:
+        return None
+    try:
+        os.killpg(pgid, signal.SIGTERM)
+    except ProcessLookupError:
+        return pgid
+    deadline = time.time() + grace_seconds
+    while time.time() < deadline:
+        if proc.poll() is not None:
+            return pgid
+        time.sleep(0.05)
+    try:
+        os.killpg(pgid, signal.SIGKILL)
+    except ProcessLookupError:
+        pass
+    return pgid
+
+
+def main(argv: list[str]) -> int:
+    ns = parse_args(argv)
+    stdin_fh = open(ns.stdin or os.devnull, "rb")
+    stdout_fh = open(ns.stdout, "wb")
+    stderr_fh = open(ns.stderr, "wb")
+    timed_out = False
+    killed_pgid: int | None = None
+    try:
+        proc = subprocess.Popen(
+            ns.cmd,
+            cwd=ns.cwd or None,
+            stdin=stdin_fh,
+            stdout=stdout_fh,
+            stderr=stderr_fh,
+            start_new_session=True,
+        )
+        try:
+            return proc.wait(timeout=ns.timeout_seconds)
+        except subprocess.TimeoutExpired:
+            timed_out = True
+            killed_pgid = terminate_group(proc)
+            try:
+                proc.wait(timeout=GRACE_SECONDS)
+            except subprocess.TimeoutExpired:
+                pass
+            return 124
+    finally:
+        stdin_fh.close()
+        stdout_fh.close()
+        stderr_fh.close()
+        if timed_out:
+            group = f" (process group {killed_pgid})" if killed_pgid is not None else ""
+            try:
+                with open(ns.stderr, "a", encoding="utf-8", errors="replace") as err:
+                    err.write(
+                        f"\nprocess-timeout: deadline exceeded after "
+                        f"{ns.timeout_seconds:g}s; terminated the spawned process"
+                        f"{group} with SIGTERM then SIGKILL after a bounded grace period\n"
+                    )
+            except OSError:
+                pass
+
+
+if __name__ == "__main__":
+    raise SystemExit(main(sys.argv[1:]))
diff --git a/scripts/dispatch-family-review.sh b/scripts/dispatch-family-review.sh
index d40ae22..e3a0d0b 100755
--- a/scripts/dispatch-family-review.sh
+++ b/scripts/dispatch-family-review.sh
@@ -149,6 +149,17 @@
 #                             MUST resolve the CLI binary via the
 #                             PATH allowlist (codex|gemini|claude
 #                             stem allowlist; see F1).
+#   --timeout <duration>      (Issue #122) bound each provider-CLI attempt
+#                             with a wrapper-owned process-group watchdog.
+#                             Accepts seconds or an s/m/h suffix (e.g. 90s,
+#                             3m, 1.5h). On the deadline the whole spawned
+#                             process group gets SIGTERM, a bounded grace
+#                             period, then SIGKILL; the attempt records
+#                             exit_code 124 and timed_out: true. Omit to
+#                             preserve prior (unbounded) behavior. Covers
+#                             the direct-exec families (codex, gemini,
+#                             claude, gpt); the OpenCode/glm path keeps its
+#                             own process-group supervisor.
 #   --test-mode               opt-in test-fixture mode. Required
 #                             when --cli-binary is used. Records
 #                             test_mode: true in the dispatch-result
@@ -201,6 +212,11 @@ orchestrator_family=""
 artifact_root_arg=""
 adopter_root_arg=""
 test_mode=0
+# Issue #122: wrapper-owned --timeout watchdog. dispatch_timeout holds the
+# raw operator value (e.g. 90s / 3m); dispatch_timeout_seconds holds the
+# validated numeric seconds. Both empty = no watchdog (prior behavior).
+dispatch_timeout=""
+dispatch_timeout_seconds=""
 
 # Issue #5: strict-P3 lifecycle receipt append. When --append-receipt is
 # set, the wrapper appends one receipt entry to the named inventory
@@ -290,6 +306,7 @@ while [[ $# -gt 0 ]]; do
     --artifact-root)       shift; artifact_root_arg="${1:-}" ;;
     --adopter-root)        shift; adopter_root_arg="${1:-}" ;;
     --cli-binary)          shift; cli_binary_override="${1:-}" ;;
+    --timeout)             shift; dispatch_timeout="${1:-}" ;;
     --evidence-cap)        shift; cap_override="${1:-}" ;;
     --orchestrator-family) shift; orchestrator_family="${1:-}" ;;
     --test-mode)           test_mode=1 ;;
@@ -1371,6 +1388,34 @@ if ! python3 -c "import yaml" >/dev/null 2>&1; then
   exit 2
 fi
 
+# Issue #122: validate/normalize the wrapper-owned --timeout watchdog
+# duration BEFORE any provider execution. Accepts a bare number of
+# seconds or an s/m/h suffix; anything else (or a value <= 0) is a usage
+# error (exit 64), so a bad --timeout fails fast rather than during a
+# dispatch attempt.
+if [[ -n "$dispatch_timeout" ]]; then
+  dispatch_timeout_seconds="$(python3 - "$dispatch_timeout" <<'PY'
+import re
+import sys
+
+raw = sys.argv[1].strip().lower()
+m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)([smh]?)", raw)
+if not m:
+    raise SystemExit(64)
+value = float(m.group(1))
+unit = m.group(2) or "s"
+factor = {"s": 1, "m": 60, "h": 3600}[unit]
+seconds = value * factor
+if seconds <= 0:
+    raise SystemExit(64)
+print(("%f" % seconds).rstrip("0").rstrip("."))
+PY
+)" || {
+    echo "dispatch-family-review: invalid --timeout duration '$dispatch_timeout' (use seconds or an s/m/h suffix, e.g. 90s, 3m)" >&2
+    exit 64
+  }
+fi
+
 # ---- CLI binary resolution ------------------------------------------
 
 # ADR 0007 §4 + v1.6: the gpt family has no standalone CLI binary on
@@ -3209,6 +3254,42 @@ is_promotable_raw_verdict_output() {
   [[ "$(predicate_shape "$shape_json")" == "verdict_shaped" ]]
 }
 
+# Issue #122 (tactical half): route one provider-CLI attempt either
+# through the process-group timeout watchdog (when --timeout was given)
+# or, by default, exactly as before. scripts/_lib/process_timeout.py
+# launches the child in its own process group (start_new_session=True)
+# and, on the deadline, SIGTERMs the whole group, waits a bounded grace
+# period, then SIGKILLs any survivor, returning 124. With no --timeout
+# the call is a byte-for-byte passthrough of the prior cwd/stdin/stdout/
+# stderr redirection, so existing dispatch behavior is unchanged. Used by
+# the direct-exec families (codex, gemini, claude, gpt); the OpenCode/glm
+# path keeps its own supervisor (opencode_supervised_capture).
+#
+# Usage: run_dispatch_command <cwd-or-empty> <stdin-or-empty> <stdout> <stderr> <cmd> [args...]
+run_dispatch_command() {
+  local run_cwd="$1" stdin_path="$2" stdout_path="$3" stderr_path="$4"
+  shift 4
+  local stdin_arg="${stdin_path:-/dev/null}"
+  if [[ -n "$dispatch_timeout_seconds" ]]; then
+    local -a runner_args=(
+      "$here/_lib/process_timeout.py"
+      --timeout-seconds "$dispatch_timeout_seconds"
+      --stdout "$stdout_path"
+      --stderr "$stderr_path"
+      --stdin "$stdin_arg"
+    )
+    if [[ -n "$run_cwd" ]]; then
+      runner_args+=(--cwd "$run_cwd")
+    fi
+    runner_args+=(-- "$@")
+    python3 "${runner_args[@]}"
+  elif [[ -n "$run_cwd" ]]; then
+    ( cd "$run_cwd" && "$@" >"$stdout_path" 2>"$stderr_path" <"$stdin_arg" )
+  else
+    "$@" >"$stdout_path" 2>"$stderr_path" <"$stdin_arg"
+  fi
+}
+
 # Invoke the CLI once with the given model + raw path pair. Per-family
 # argv branching identical to v1.3 behavior. Returns CLI exit code;
 # does NOT inspect stderr for 429 (caller's responsibility).
@@ -3238,19 +3319,19 @@ invoke_cli_attempt() {
       # byte-compatible with v1.3-v1.5 receipts; gpt-family dispatch (PR #12)
       # opts into --output-last-message because that family is new.
       if [[ -n "$model_to_use" ]]; then
-        "$resolved_realpath" exec \
+        run_dispatch_command "" "$canonical_prompt_abs" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" exec \
           --dangerously-bypass-approvals-and-sandbox \
           --sandbox workspace-write \
           --skip-git-repo-check \
-          --model "$model_to_use" - \
-          <"$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path"
+          --model "$model_to_use" -
       else
-        "$resolved_realpath" exec \
+        run_dispatch_command "" "$canonical_prompt_abs" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" exec \
           --dangerously-bypass-approvals-and-sandbox \
           --sandbox workspace-write \
           --skip-git-repo-check \
-          - \
-          <"$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path"
+          -
       fi
       ;;
     gemini)
@@ -3274,9 +3355,11 @@ invoke_cli_attempt() {
       # retired; a non-AGY path here is an internal routing defect.
       if [[ "$gemini_via_agy_substrate" == "1" ]]; then
         if [[ "$agy_log_file_supported" == "1" ]]; then
-          (cd "$repo_root" && "$resolved_realpath" --log-file "$agy_dispatch_log_path_abs" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path" </dev/null)
+          run_dispatch_command "$repo_root" "" "$stdout_path" "$stderr_path" \
+            "$resolved_realpath" --log-file "$agy_dispatch_log_path_abs" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"
         else
-          (cd "$repo_root" && "$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs" >"$stdout_path" 2>"$stderr_path" </dev/null)
+          run_dispatch_command "$repo_root" "" "$stdout_path" "$stderr_path" \
+            "$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"
         fi
       else
         echo "dispatch-family-review: internal error — retired direct Gemini CLI route reached" >&2
@@ -3291,9 +3374,11 @@ invoke_cli_attempt() {
       # to avoid inheriting/blocking on the runner's stdin under a
       # backgrounded/CI launch. Receipt fields are unchanged (stdin_path="").
       if [[ -n "$model_to_use" ]]; then
-        "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body" --model "$model_to_use" >"$stdout_path" 2>"$stderr_path" </dev/null
+        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body" --model "$model_to_use"
       else
-        "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body" >"$stdout_path" 2>"$stderr_path" </dev/null
+        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body"
       fi
       ;;
     gpt)
@@ -3315,22 +3400,24 @@ invoke_cli_attempt() {
       # inheriting/blocking on the runner's stdin under a backgrounded/CI
       # launch. Receipt fields are unchanged (stdin_path="").
       if [[ "$gpt_code_mode_host_available" == "1" ]]; then
-        "$resolved_realpath" exec \
+        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" exec \
           --disable code_mode_host \
           --dangerously-bypass-approvals-and-sandbox \
           --sandbox workspace-write \
           --skip-git-repo-check \
           --output-last-message "$resolved_artifact" \
           --model "$model_to_use" \
-        "$prompt_body" >"$stdout_path" 2>"$stderr_path" </dev/null
+          "$prompt_body"
       else
-        "$resolved_realpath" exec \
+        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
+          "$resolved_realpath" exec \
           --dangerously-bypass-approvals-and-sandbox \
           --sandbox workspace-write \
           --skip-git-repo-check \
           --output-last-message "$resolved_artifact" \
           --model "$model_to_use" \
-        "$prompt_body" >"$stdout_path" 2>"$stderr_path" </dev/null
+          "$prompt_body"
       fi
       ;;
     glm|qwen)
@@ -5126,6 +5213,7 @@ python3 - \
   "$opencode_promoted_artifact_path" "$opencode_promoted_artifact_sha256" \
   "$route_attestation_profile_id" \
   "$route_attestation_evidence_json" \
+  "$dispatch_timeout_seconds" \
 <<'PY'
 import sys, yaml, os, json, tempfile, shutil
 (_script, result_file,
@@ -5174,7 +5262,8 @@ import sys, yaml, os, json, tempfile, shutil
  opencode_endpoint_label, opencode_command_env_redacted_json,
  opencode_provider_config_redacted_json,
  opencode_promoted_artifact_path, opencode_promoted_artifact_sha256,
- route_attestation_profile_id, route_attestation_evidence_json) = sys.argv
+ route_attestation_profile_id, route_attestation_evidence_json,
+ dispatch_timeout_seconds_arg) = sys.argv
 
 entry = {
     "dispatch_id": dispatch_id,
@@ -5227,6 +5316,19 @@ entry = {
     "artifact_prewrite_sha256": artifact_prewrite_sha256 or None,
 }
 
+# Issue #122 — wrapper-owned --timeout watchdog provenance. Emitted only
+# when --timeout was set (dispatch_timeout_seconds_arg non-empty); a 124
+# exit means the watchdog fired and process-group-killed the wedged
+# child. Keys are absent otherwise, so result shapes without --timeout
+# stay byte-compatible for legacy verifier consumers.
+if dispatch_timeout_seconds_arg:
+    try:
+        entry["dispatch_timeout_seconds"] = float(dispatch_timeout_seconds_arg)
+    except ValueError:
+        pass
+    if int(exit_code_str) == 124:
+        entry["timed_out"] = True
+
 # F36 (v1.7.0) — raw-transcript promotion + Gemini stderr-429 shape-
 # gating provenance. Emitted only when the corresponding recovery
 # path fired; otherwise the keys are absent from the result entry to
diff --git a/scripts/verify-all.sh b/scripts/verify-all.sh
index cc92a77..6d4ba66 100755
--- a/scripts/verify-all.sh
+++ b/scripts/verify-all.sh
@@ -2086,6 +2086,15 @@ else
 fi
 echo
 
+# V2-I122 (#122): dispatch-family-review.sh --timeout process-group watchdog.
+echo "::: dispatch-timeout-fixture.sh (V2-I122) :::"
+if bash "$bundle/examples/dispatch-timeout-fixture.sh"; then
+  :
+else
+  failed+=("dispatch-timeout-fixture.sh")
+fi
+echo
+
 echo "-----------------------------------------------------------------"
 if [[ ${#failed[@]} -gt 0 ]]; then
   echo "verify-all: FAILED: ${failed[*]}"
```
