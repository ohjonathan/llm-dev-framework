You are the Gemini alignment reviewer for `i122-timeout` at phase B.1, **round 2** — a static
re-review of the diff after its Round-1 blocker fixes.

## REVIEW TARGET

Post-fix head `e1a458569d95c5750bae556de0e9a8953a2155b8` (PR #235; base
`origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). **Static-inspection seat** — review ONLY
from the embedded packet below; you have no repository shell.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict on stdout, EXACTLY ONCE. First byte `-`; first line exactly `---` (frontmatter).**
No narration/preamble/code-fence before or after. Label evidence `static-inspection`.

Required frontmatter:
---
id: i122-timeout-B.1-gemini-alignment-r2
deliverable_id: i122-timeout
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Gemini Alignment Review (Round 2)

Round 1 found three blockers (group-SIGKILL skip + diagnostic clobber; exit-124 `timed_out`
inference; empty `--timeout` silently disabling the watchdog), all claimed fixed on this head. Judge
whether the fixes stay strictly inside issue #122's tactical dispatch-watchdog half and preserve the
frozen contracts: (1) scope containment — no RP-3 semantics / run_event_log / AGY classification /
#123 telemetry change; (2) additive, truthful reporting (`timed_out` now keyed on the out-of-band
marker; `dispatch_timeout_seconds` conditional); (3) no-`--timeout` behavior preserved; (4)
family/route neutrality; (5) sibling fixtures preserve their invariants. Flag any scope breach or
regression as blocker-grade with a file + hunk reference.

## Verdict

End with a single fenced verdict line — exactly one of `Approve`, `Approve with nits`,
`Request changes`, `Reject`.

---

## CODE DIFF PACKET (review target `e1a4585`, `git diff base...head -- scripts/ examples/`)

```diff
diff --git a/examples/dispatch-timeout-fixture.sh b/examples/dispatch-timeout-fixture.sh
new file mode 100644
index 0000000..3388245
--- /dev/null
+++ b/examples/dispatch-timeout-fixture.sh
@@ -0,0 +1,153 @@
+#!/usr/bin/env bash
+# Fixture for dispatch-family-review.sh --timeout (Issue #122, tactical half).
+#
+# Proves the wrapper-owned watchdog end-to-end, deterministically and locally
+# (no live model/provider call):
+#   A. A wedged CLI with a SIGTERM-SENSITIVE descendant is process-group-killed;
+#      the attempt records exit_code 124 + timed_out + dispatch_timeout_seconds,
+#      the process-timeout diagnostic survives, no orphaned grandchild remains.
+#   B. A wedged CLI with a SIGTERM-IGNORING descendant is STILL killed (the group
+#      SIGKILL reaps it) and the diagnostic is NOT clobbered — the failure class
+#      the earlier TERM-only fixture missed (B.1 finding B1).
+#   C. A CLI that NATURALLY exits 124 (no wedge) is NOT falsely reported as timed
+#      out — timed_out keys on the out-of-band watchdog marker, not exit code 124
+#      (B.1 finding B2).
+#   D. A supplied-but-empty --timeout (trailing flag) is rejected with exit 64
+#      before any provider execution, never a silent unbounded run (B.1 finding B3).
+
+set -uo pipefail
+
+bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
+script="$bundle/scripts/dispatch-family-review.sh"
+tmp="$(mktemp -d)"
+trap 'rm -rf "$tmp"' EXIT
+failures=0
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
+# Build a throwaway adopter repo (intent + prompt + a fake `claude` whose real
+# dispatch body is $1). The probe surfaces (--version/--help) always return fast
+# so the wrapper resolves version + model normally.
+make_repo() {
+  local repo="$1" body="$2"
+  mkdir -p "$repo/review-board/.prompts" "$repo/bin"
+  printf 'Write a timeout fixture verdict.\n' > "$repo/review-board/.prompts/p.md"
+  cat > "$repo/review-board/to-dispatch-intent.yaml" <<'YAML'
+authoring_session_family: codex
+artifact_root: review-board
+dispatches:
+  - dispatch_id: to-claude-peer
+    family: claude
+    role: peer
+    review_mode: phase-b-spec-review
+    expected_provider: claude
+    expected_cli: claude
+    expected_model: auto
+    expected_artifact: review-board/to-claude-peer.md
+    prompt_path: review-board/.prompts/p.md
+    evidence_cap: static-inspection
+    dispatch_method: external-cli
+    scope: Timeout fixture.
+    status: pending
+YAML
+  {
+    printf '%s\n' '#!/usr/bin/env bash'
+    printf '%s\n' 'case "${1:-}" in'
+    printf '%s\n' '  --version) echo "claude fake 1.0"; exit 0 ;;'
+    printf '%s\n' "  --help) echo \"'opus'\"; echo \"'sonnet'\"; exit 0 ;;"
+    printf '%s\n' 'esac'
+    printf '%s\n' "$body"
+  } > "$repo/bin/claude"
+  chmod +x "$repo/bin/claude"
+}
+
+# Run one dispatch against the fake CLI. Extra args (e.g. --timeout 1s) follow.
+run_dispatch() {
+  local repo="$1" marker="$2"; shift 2
+  ( cd "$repo" && LLM_DEV_TIMEOUT_MARKER="$marker" bash "$script" \
+      --family claude --lens peer --prompt-file "$repo/review-board/.prompts/p.md" \
+      --model auto --dispatch-id to-claude-peer \
+      --artifact-path review-board/to-claude-peer.md \
+      --intent-file "$repo/review-board/to-dispatch-intent.yaml" \
+      --result-file "$repo/review-board/to-dispatch-result.yaml" \
+      --artifact-root review-board --adopter-root "$repo" \
+      --cli-binary "$repo/bin/claude" --test-mode "$@" )
+}
+
+# ---- Case A: SIGTERM-sensitive descendant — killed; truthful timeout report ----
+repoA="$tmp/A"
+make_repo "$repoA" '( sleep 3; printf "grandchild survived\n" >> "$LLM_DEV_TIMEOUT_MARKER" ) &
+sleep 30'
+markerA="$tmp/A.marker"
+set +e; run_dispatch "$repoA" "$markerA" --timeout 1s > "$tmp/A.out" 2>&1; rcA=$?; set -e
+sleep 4
+if [[ "$rcA" -eq 1 ]]; then echo "  PASS A wrapper rc=1 on timed-out failed dispatch"; else echo "  FAIL A wrapper rc=$rcA (want 1)"; cat "$tmp/A.out"; failures=$((failures+1)); fi
+if [[ ! -e "$markerA" ]]; then echo "  PASS A no orphaned grandchild (process group killed)"; else echo "  FAIL A grandchild survived"; failures=$((failures+1)); fi
+if python3 - "$repoA/review-board/to-dispatch-result.yaml" <<'PY'
+import sys, yaml
+r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
+import pathlib
+ok = r.get("exit_code")==124 and r.get("timed_out") is True and r.get("dispatch_timeout_seconds")==1.0
+sp=r.get("stderr_path")
+diag = sp and "process-timeout" in (pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace")
+sys.exit(0 if (ok and diag) else 1)
+PY
+then echo "  PASS A exit_code 124 + timed_out + dispatch_timeout_seconds + surviving diagnostic"; else echo "  FAIL A result/diagnostic assertions"; failures=$((failures+1)); fi
+
+# ---- Case B (B.1 finding B1): SIGTERM-IGNORING descendant — still SIGKILLed ----
+repoB="$tmp/B"
+make_repo "$repoB" '( trap "" TERM; sleep 6; printf "grandchild survived\n" >> "$LLM_DEV_TIMEOUT_MARKER"; printf "CLOBBER\n" >&2 ) &
+sleep 30'
+markerB="$tmp/B.marker"
+set +e; run_dispatch "$repoB" "$markerB" --timeout 1s > "$tmp/B.out" 2>&1; rcB=$?; set -e
+sleep 7
+if [[ ! -e "$markerB" ]]; then echo "  PASS B SIGTERM-ignoring descendant was SIGKILLed (no survival)"; else echo "  FAIL B SIGTERM-ignoring descendant survived the group kill"; failures=$((failures+1)); fi
+if python3 - "$repoB/review-board/to-dispatch-result.yaml" <<'PY'
+import sys, yaml, pathlib
+r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
+sp=r.get("stderr_path")
+txt=(pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace") if sp else ""
+sys.exit(0 if (r.get("timed_out") is True and "process-timeout" in txt and "CLOBBER" not in txt) else 1)
+PY
+then echo "  PASS B timed_out true + diagnostic intact (not clobbered)"; else echo "  FAIL B timed_out/diagnostic-clobber assertions"; failures=$((failures+1)); fi
+
+# ---- Case C (B.1 finding B2): natural exit 124 is NOT a timeout ----
+repoC="$tmp/C"
+make_repo "$repoC" 'exit 124'
+markerC="$tmp/C.marker"
+set +e; run_dispatch "$repoC" "$markerC" --timeout 30s > "$tmp/C.out" 2>&1; rcC=$?; set -e
+if python3 - "$repoC/review-board/to-dispatch-result.yaml" <<'PY'
+import sys, yaml, pathlib
+r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
+sp=r.get("stderr_path")
+txt=(pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace") if sp and (pathlib.Path(sys.argv[1]).parent.parent/sp).exists() else ""
+# exit_code is the provider's own 124; but this was NOT a watchdog timeout:
+ok = r.get("exit_code")==124 and r.get("timed_out") is not True and "process-timeout" not in txt \
+     and r.get("dispatch_timeout_seconds")==30.0
+sys.exit(0 if ok else 1)
+PY
+then echo "  PASS C provider exit 124 recorded but NOT falsely marked timed_out"; else echo "  FAIL C natural exit 124 misreported as timeout"; failures=$((failures+1)); fi
+
+# ---- Case D (B.1 finding B3): supplied-but-empty --timeout is exit 64 ----
+repoD="$tmp/D"
+make_repo "$repoD" 'exit 0'
+markerD="$tmp/D.marker"
+set +e; run_dispatch "$repoD" "$markerD" --timeout > "$tmp/D.out" 2>&1; rcD=$?; set -e
+if [[ "$rcD" -eq 64 ]] && grep -q 'requires a duration' "$tmp/D.out"; then
+  echo "  PASS D trailing --timeout without a value fails fast with exit 64"
+else
+  echo "  FAIL D trailing --timeout gave rc=$rcD (want 64) / missing diagnostic"; cat "$tmp/D.out"; failures=$((failures+1))
+fi
+
+if [[ "$failures" -ne 0 ]]; then
+  echo "dispatch-timeout-fixture: FAIL ($failures assertion(s) failed)"
+  exit 1
+fi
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
index 0000000..c3d1484
--- /dev/null
+++ b/scripts/_lib/process_timeout.py
@@ -0,0 +1,150 @@
+#!/usr/bin/env python3
+"""Run one command with macOS-safe process-group timeout handling.
+
+Issue #122 (tactical half): a framework primitive for the dispatch
+wrapper's `--timeout` watchdog. macOS ships no GNU `timeout(1)`, so we
+implement the bound ourselves: launch the command in its own process
+group (`start_new_session=True`), wait up to `--timeout-seconds`, and on
+the deadline terminate the WHOLE group with SIGTERM, wait a bounded grace
+period, then **unconditionally SIGKILL the whole group** — reaping any
+descendant that ignored SIGTERM or outlived the leader. Returns the child
+exit status, or 124 (the conventional timeout status) when the deadline
+fired.
+
+Timeout is signalled out-of-band via `--marker`: on (and only on) a
+deadline kill, an empty marker file is created at that path. The marker
+lives at a path the child never receives a descriptor to, so — unlike the
+exit code (a child may legitimately exit 124) or the stderr diagnostic (a
+surviving/escaped descendant may clobber it) — it is an unambiguous,
+tamper-resistant timeout signal for the caller to key `timed_out` on. The
+human-readable diagnostic is still appended to the captured stderr AFTER
+the group has been killed and the leader reaped, best-effort.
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
+    parser.add_argument("--marker", default="")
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
+    SIGKILL is sent UNCONDITIONALLY after the grace window — not only when
+    the group leader is still alive — so a descendant that ignored SIGTERM
+    (or outlived the leader) is still reaped and can no longer run or write.
+    Returns the signalled process-group id (for diagnostics), or None if the
+    group had already gone away before we could signal it.
+    """
+    try:
+        pgid = os.getpgid(proc.pid)
+    except ProcessLookupError:
+        return None
+    try:
+        os.killpg(pgid, signal.SIGTERM)
+    except ProcessLookupError:
+        return pgid
+    # Give the group a bounded chance to exit gracefully on SIGTERM. We wait
+    # on the leader as a proxy for progress, but do NOT return early: we must
+    # still SIGKILL the group to catch any surviving descendant.
+    deadline = time.time() + grace_seconds
+    while time.time() < deadline and proc.poll() is None:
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
+    # A stale marker from a previous run must never be read as this run's
+    # timeout, so clear it up front.
+    if ns.marker:
+        try:
+            os.unlink(ns.marker)
+        except FileNotFoundError:
+            pass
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
+            # Out-of-band, tamper-resistant timeout signal: written only on a
+            # deadline kill, to a path the child never held a descriptor to.
+            if ns.marker:
+                try:
+                    with open(ns.marker, "w", encoding="utf-8") as m:
+                        m.write("timeout\n")
+                except OSError:
+                    pass
+            # Human diagnostic, appended AFTER the group is killed + leader
+            # reaped (no live group member can clobber it), through a fresh
+            # handle. Best-effort — the marker above is the authoritative signal.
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
index d40ae22..599b73a 100755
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
@@ -201,6 +212,18 @@ orchestrator_family=""
 artifact_root_arg=""
 adopter_root_arg=""
 test_mode=0
+# Issue #122: wrapper-owned --timeout watchdog. dispatch_timeout holds the
+# raw operator value (e.g. 90s / 3m); dispatch_timeout_seconds holds the
+# validated numeric seconds. Both empty = no watchdog (prior behavior).
+dispatch_timeout=""
+dispatch_timeout_seconds=""
+# Whether --timeout was supplied at all, so a trailing/empty --timeout is a
+# usage error rather than a silent no-watchdog (Issue #122, B.1 finding B3).
+timeout_seen=0
+# Set by run_dispatch_command from the process_timeout marker: 1 iff the last
+# attempt was killed by the watchdog deadline (Issue #122, B.1 finding B2 —
+# out-of-band, not exit-code-124 inference).
+dispatch_timed_out=0
 
 # Issue #5: strict-P3 lifecycle receipt append. When --append-receipt is
 # set, the wrapper appends one receipt entry to the named inventory
@@ -290,6 +313,7 @@ while [[ $# -gt 0 ]]; do
     --artifact-root)       shift; artifact_root_arg="${1:-}" ;;
     --adopter-root)        shift; adopter_root_arg="${1:-}" ;;
     --cli-binary)          shift; cli_binary_override="${1:-}" ;;
+    --timeout)             timeout_seen=1; shift; dispatch_timeout="${1:-}" ;;
     --evidence-cap)        shift; cap_override="${1:-}" ;;
     --orchestrator-family) shift; orchestrator_family="${1:-}" ;;
     --test-mode)           test_mode=1 ;;
@@ -1371,6 +1395,44 @@ if ! python3 -c "import yaml" >/dev/null 2>&1; then
   exit 2
 fi
 
+# Issue #122: validate/normalize the wrapper-owned --timeout watchdog
+# duration BEFORE any provider execution. Accepts a bare number of
+# seconds or an s/m/h suffix; anything else (or a value <= 0) is a usage
+# error (exit 64), so a bad --timeout fails fast rather than during a
+# dispatch attempt.
+#
+# B.1 finding B3: a supplied-but-empty --timeout (a trailing `--timeout`
+# with no value, or `--timeout ''`) must ALSO be a usage error — otherwise
+# the watchdog would silently disable and the provider would run unbounded,
+# defeating the flag's entire purpose. Distinguish "not supplied" from
+# "supplied empty" via timeout_seen.
+if [[ "$timeout_seen" == "1" && -z "$dispatch_timeout" ]]; then
+  echo "dispatch-family-review: --timeout requires a duration argument (seconds or an s/m/h suffix, e.g. 90s, 3m); refusing to run unbounded" >&2
+  exit 64
+fi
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
@@ -3209,6 +3271,54 @@ is_promotable_raw_verdict_output() {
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
+  # Reset the per-attempt timeout signal; only a genuine deadline kill sets it.
+  dispatch_timed_out=0
+  if [[ -n "$dispatch_timeout_seconds" ]]; then
+    # B.1 finding B2: signal a watchdog timeout out-of-band via a marker file
+    # (a path the child never receives a descriptor to), so `timed_out` keys on
+    # a genuine deadline kill rather than the ambiguous exit code 124 — which a
+    # provider may legitimately return on its own. Sidecar the stderr path.
+    local timeout_marker="${stderr_path}.timedout"
+    rm -f "$timeout_marker"
+    local -a runner_args=(
+      "$here/_lib/process_timeout.py"
+      --timeout-seconds "$dispatch_timeout_seconds"
+      --stdout "$stdout_path"
+      --stderr "$stderr_path"
+      --stdin "$stdin_arg"
+      --marker "$timeout_marker"
+    )
+    if [[ -n "$run_cwd" ]]; then
+      runner_args+=(--cwd "$run_cwd")
+    fi
+    runner_args+=(-- "$@")
+    python3 "${runner_args[@]}"
+    local _rdc_rc=$?
+    [[ -f "$timeout_marker" ]] && dispatch_timed_out=1
+    return "$_rdc_rc"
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
@@ -3238,19 +3348,19 @@ invoke_cli_attempt() {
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
@@ -3274,9 +3384,11 @@ invoke_cli_attempt() {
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
@@ -3291,9 +3403,11 @@ invoke_cli_attempt() {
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
@@ -3315,22 +3429,24 @@ invoke_cli_attempt() {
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
@@ -5126,6 +5242,8 @@ python3 - \
   "$opencode_promoted_artifact_path" "$opencode_promoted_artifact_sha256" \
   "$route_attestation_profile_id" \
   "$route_attestation_evidence_json" \
+  "$dispatch_timeout_seconds" \
+  "$dispatch_timed_out" \
 <<'PY'
 import sys, yaml, os, json, tempfile, shutil
 (_script, result_file,
@@ -5174,7 +5292,8 @@ import sys, yaml, os, json, tempfile, shutil
  opencode_endpoint_label, opencode_command_env_redacted_json,
  opencode_provider_config_redacted_json,
  opencode_promoted_artifact_path, opencode_promoted_artifact_sha256,
- route_attestation_profile_id, route_attestation_evidence_json) = sys.argv
+ route_attestation_profile_id, route_attestation_evidence_json,
+ dispatch_timeout_seconds_arg, dispatch_timed_out_arg) = sys.argv
 
 entry = {
     "dispatch_id": dispatch_id,
@@ -5227,6 +5346,22 @@ entry = {
     "artifact_prewrite_sha256": artifact_prewrite_sha256 or None,
 }
 
+# Issue #122 — wrapper-owned --timeout watchdog provenance. Emitted only
+# when --timeout was set (dispatch_timeout_seconds_arg non-empty). Keys are
+# absent otherwise, so result shapes without --timeout stay byte-compatible
+# for legacy verifier consumers.
+#
+# B.1 finding B2: `timed_out` keys on the process_timeout marker signal
+# (dispatch_timed_out_arg == "1"), set ONLY on a genuine deadline kill — NOT
+# on exit_code == 124, which a provider may legitimately return on its own.
+if dispatch_timeout_seconds_arg:
+    try:
+        entry["dispatch_timeout_seconds"] = float(dispatch_timeout_seconds_arg)
+    except ValueError:
+        pass
+    if dispatch_timed_out_arg == "1":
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
