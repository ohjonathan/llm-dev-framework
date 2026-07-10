#!/usr/bin/env python3
"""v1.10.0 Slice 2 AGY-substrate behavior fixture.

Exercises three runtime behaviors that the AGY structural fixture-
provenance loop does not cover:

  1. AGY stdout-429 + no usable fallback (M5 chain refused under AGY
     substrate). The wrapper must fail closed at the primary attempt
     with fallback_reason='429_no_fallback_for_agy_substrate' and a
     primary attempt entry whose detected_429=true + stderr_tail_200
     carries the matched 429 excerpt.
  2. AGY true auth failure (only when auth status is advertised). The
     wrapper must halt 'expected-cli-unavailable' BEFORE dispatch and
     only this class may suggest auth login.
  3. AGY flag drift (--help omits --print / --print-timeout). Same
     halt behavior as case 2.
  4. AGY prompt-file-reference delivery. AGY receives a canonical
     `@<prompt-path>` argument, never the prompt body; stdin is detached
     and receipts continue to bind the canonical prompt sidecar.
  5. Issue #198 health classes: no auth-status command is unobservable
     but not broken, --log-file is passed when advertised, listener bind
     denial is not auth, sandbox filesystem denial records the log
     mitigation, and transient pre-auth log noise is ignored only after a
     later definitive silent-auth recovery.

The fixture stubs the AGY binary as a small shell script whose
behavior is selected by AGY_FIXTURE_MODE. The wrapper resolves the
stub via --cli-binary so PATH manipulation is unnecessary.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "dispatch-family-review.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
ROOT = BUNDLE.parent.parent if BUNDLE.parent.name == "frameworks" else BUNDLE
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"
CLI_PROBE = BUNDLE / "scripts" / "cli-probe.sh"
VERIFY = BUNDLE / "scripts" / "verify-family-dispatch.sh"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def write_executable(path: Path, text: str) -> None:
    write(path, text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


AGY_STUB = r"""#!/usr/bin/env bash
# AGY behavior stub. Branches on AGY_FIXTURE_MODE.
mode="${AGY_FIXTURE_MODE:-healthy}"
log_file=""
print_value=""
args=()
while [[ "$#" -gt 0 ]]; do
  case "$1" in
    --log-file)
      log_file="${2:-}"
      shift 2
      ;;
    --print)
      print_value="${2:-}"
      args+=("$1" "$print_value")
      shift 2
      ;;
    *)
      args+=("$1")
      shift
      ;;
  esac
done
set -- "${args[@]}"

write_agy_log() {
  [[ -n "$log_file" ]] || return 0
  mkdir -p "$(dirname "$log_file")"
  printf '%s\n' "$*" >>"$log_file"
}

case "$1" in
  --version)
    case "$mode" in
      version_incompatible)    echo "agy fixture-stub 1.1.0" ;;
      version_prerelease)      echo "agy fixture-stub 1.1.1-rc.1" ;;
      version_extra_component) echo "agy fixture-stub 1.1.1.2" ;;
      version_leading_zero)    echo "agy fixture-stub 01.01.01" ;;
      version_dangling_build)  echo "agy fixture-stub 1.1.1+" ;;
      *)                       echo "agy fixture-stub 1.1.1" ;;
    esac
    exit 0
    ;;
  --help)
    case "$mode" in
      flag_drift)
        # --help present but advertises neither --print nor
        # --print-timeout. AGY is treated as flag_drift by preflight.
        echo "Usage: agy [--sandbox] [--help]"
        exit 0
        ;;
      partial_drift)
        # --help advertises --print-timeout but NOT the bare --print
        # flag. A naive substring grep for '--print' would match
        # '--print-timeout' and let preflight pass — the boundary
        # regex must reject this.
        echo "Usage: agy [--sandbox] [--print-timeout <seconds>] [PROMPT]"
        echo "  --sandbox          non-interactive sandbox"
        echo "  --print-timeout    wrapper-owned timeout"
        exit 0
        ;;
      help_broken)
        # --help itself exits non-zero. AGY is treated as broken.
        echo "broken" >&2
        exit 2
        ;;
      auth_broken|auth_stdout_unauth|auth_status_supported|auth_status_recovered|version_incompatible|version_prerelease|version_extra_component|version_leading_zero|version_dangling_build)
        echo "Usage: agy [--log-file <path>] [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --log-file        wrapper-owned diagnostic log"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        echo "Commands:"
        echo "  auth status       stable non-secret auth status"
        exit 0
        ;;
      no_log_file)
        echo "Usage: agy [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        exit 0
        ;;
      *)
        echo "Usage: agy [--log-file <path>] [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --log-file        wrapper-owned diagnostic log"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        exit 0
        ;;
    esac
    ;;
  auth)
    if [[ -n "${AGY_AUTH_STATUS_CALLED_MARKER:-}" ]]; then
      echo "called" >"$AGY_AUTH_STATUS_CALLED_MARKER"
    fi
    if [[ "$2" == "status" ]]; then
      case "$mode" in
        no_auth_status_command)
          echo "auth status should not be called when help does not advertise it" >&2
          exit 77
          ;;
        auth_broken)
          # Exit non-zero + login-required text. The exit-code branch
          # of preflight catches this.
          echo "login required" >&2
          exit 1
          ;;
        auth_stdout_unauth)
          # F17 §2: exit 0 with login-required text still counts as
          # broken. The content branch of preflight must catch this.
          echo "login required to use agy"
          exit 0
          ;;
        auth_status_supported)
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
        auth_status_recovered)
          write_agy_log "error getting token source: You are not logged into Antigravity."
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
        *)
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
      esac
    fi
    echo "agy auth: unknown subcommand $2" >&2
    exit 2
    ;;
  --sandbox)
    # Dispatch invocation. The wrapper passes:
    #   agy --sandbox --print-timeout <N> --print @<prompt-file>
    # with stdin detached. The prompt body never appears in argv.
    stdin_payload="$(cat)"
    case "$mode" in
      stdout_429)
        write_agy_log "agy fixture log: stdout_429"
        echo "WARNING: RESOURCE_EXHAUSTED — rate limit hit; not retrying"
        exit 0
        ;;
      listener_blocked)
        write_agy_log "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      sandbox_fs_denied)
        write_agy_log "Failed to redirect output for CLI /Users/example/.gemini/antigravity-cli/logs/agy.log: permission denied"
        echo "Failed to initialize crash reporter /Users/example/.gemini/antigravity-cli/crashes: operation not permitted" >&2
        exit 1
        ;;
      auth_stdout_listener_stderr)
        # Health-class precedence is global, not stream-ordered: a concrete
        # listener denial must win over an auth-shaped stdout line.
        echo "login required"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      sandbox_stdout_listener_stderr)
        # A listener denial must also win over a lower-priority sandbox
        # filesystem signal emitted by a different stream.
        echo "Failed to redirect output for CLI /Users/example/.gemini/antigravity-cli/logs/agy.log: permission denied"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      auth_noise_recovered|auth_failure_after_success|auth_stderr_after_log_recovery)
        if [[ "$mode" == "auth_noise_recovered" || "$mode" == "auth_stderr_after_log_recovery" ]]; then
          write_agy_log "error getting token source: You are not logged into Antigravity."
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
        else
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
          write_agy_log "error getting token source: You are not logged into Antigravity."
        fi
        if [[ "$mode" == "auth_stderr_after_log_recovery" ]]; then
          echo "login required" >&2
        fi
        cat <<'VERDICT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-substrate-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY auth-log ordering fixture verdict

## Verdict

Approve
VERDICT
        exit 0
        ;;
      prompt_file_reference_required|prompt_file_mutates|no_log_file)
        if [[ "$#" -ne 5 || "$2" != "--print-timeout" || "$3" != "10m" || "$4" != "--print" ]]; then
          echo "agy stub: expected prompt-file reference argv, got $# args: $*" >&2
          exit 64
        fi
        if [[ -n "$stdin_payload" ]]; then
          echo "agy stub: AGY stdin must be detached when --print uses a file reference" >&2
          exit 64
        fi
        if [[ "$print_value" != @/* ]]; then
          echo "agy stub: expected absolute @prompt-file print value, got '$print_value'" >&2
          exit 64
        fi
        prompt_file="${print_value#@}"
        if [[ ! -f "$prompt_file" ]] || ! grep -q "Review the AGY fixture" "$prompt_file"; then
          echo "agy stub: expected canonical AGY prompt-file reference" >&2
          exit 64
        fi
        if [[ "$mode" == "prompt_file_mutates" ]]; then
          printf '\nmutated during AGY dispatch\n' >>"$prompt_file"
        fi
        cat <<'VERDICT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: v1-10-1-agy-prompt-file-reference-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY prompt-file reference fixture verdict

## Verdict

Approve

The stub confirms the dispatch wrapper passes only a canonical @prompt-file
reference, detaches stdin, and keeps the prompt body out of argv. The fixture
body is static text; it exists only to exercise receipt provenance.

The canonical prompt sidecar is copied by the wrapper before dispatch. Its
repo-relative path and pre-dispatch SHA-256 are recorded in the result so a
portable verifier can bind the `@` reference to the exact prompt bytes without
storing an absolute host path or prompt body in command provenance. The stub
does not infer an authority claim from that evidence: it merely returns a
well-shaped deterministic verdict for the dispatch wrapper to capture.

The companion negative case mutates the referenced sidecar after reading its
fixture marker. The wrapper compares the post-dispatch hash with the captured
pre-dispatch hash, marks that dispatch failed, and withholds any strict-P3
lifecycle receipt. This length is intentional: the verifier's Gemini raw
stdout predicate requires a substantive verdict body as well as frontmatter,
heading, and a verdict section.
VERDICT
        exit 0
        ;;
      healthy)
        write_agy_log "agy fixture log: healthy"
        cat <<'VERDICT'
---
id: fixture-agy-verdict
phase: B.1
role: peer
family: gemini
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY fixture verdict

static-inspection only.
VERDICT
        exit 0
        ;;
      *)
        echo "agy stub: dispatch invoked under unexpected mode '$mode'" >&2
        exit 2
        ;;
    esac
    ;;
  *)
    echo "agy stub: unhandled args: $*" >&2
    exit 2
    ;;
esac
"""

def make_intent(reviews: Path) -> tuple[Path, Path, Path, Path]:
    prompts = reviews / ".prompts"
    raw = reviews / ".raw"
    artifact = reviews / "agy-fixture-peer.md"
    prompt = prompts / "agy-fixture-peer.md"
    intent = reviews / "agy-fixture-dispatch-intent.yaml"
    result = reviews / "agy-fixture-dispatch-result.yaml"

    write(prompt, "Review the AGY fixture. Static inspection only.\n")
    write(
        artifact,
        """---
id: agy-fixture-peer-placeholder
phase: B.1
role: peer
family: gemini
status: pending
---
""",
    )

    rel_root = reviews.relative_to(ROOT)
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    intent_data = {
        "authoring_session_family": "codex",
        "artifact_root": str(rel_root),
        "dispatches": [
            {
                "dispatch_id": "agy-substrate-fixture-peer",
                "family": "gemini",
                "role": "peer",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "gemini",
                "expected_cli": "agy",
                "expected_model": "auto",
                "expected_artifact": str(rel_artifact),
                "prompt_path": str(rel_prompt),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "AGY substrate behavior fixture.",
                "status": "pending",
            }
        ],
    }
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    return intent, result, prompt, artifact


def make_intent_with_fallback_policy(
    reviews: Path,
    allowed_clis: list[str] | None = None,
    allowed_reason_codes: list[str] | None = None,
) -> tuple[Path, Path, Path, Path]:
    """v1.10.0 Slice 5: intent factory with execution_cli_fallback policy.

    Mirrors make_intent but adds an execution_cli_fallback block under
    the lone dispatch entry. allowed_clis defaults to ['gemini'] and
    allowed_reason_codes defaults to the closed enum from
    docs/specs/v1.10.0-agy-fallback-contract-spec.md §3. Callers
    override either list to exercise scope-creep guards (F23) or
    narrow allowlist behavior (F24/F21 cases).
    """
    if allowed_clis is None:
        allowed_clis = ["gemini"]
    if allowed_reason_codes is None:
        allowed_reason_codes = [
            "agy-disabled",
            "agy-missing",
            "agy-unhealthy",
            "agy-flag-drift",
            "agy-auth-unobservable",
        ]
    intent, result, prompt, artifact = make_intent(reviews)
    intent_data = yaml.safe_load(intent.read_text())
    intent_data["dispatches"][0]["execution_cli_fallback"] = {
        "allowed": True,
        "allowed_clis": allowed_clis,
        "allowed_reason_codes": allowed_reason_codes,
    }
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    return intent, result, prompt, artifact


def invoke_wrapper(*, intent: Path, result: Path, prompt: Path, artifact: Path,
                   agy_bin: Path, mode: str,
                   extra_env: dict[str, str] | None = None,
                   model: str = "auto",
                   orchestrator_family: str | None = None,
                   extra_path_dir: Path | None = None,
                   expected_cli: str = "agy",
                   cli_binary: Path | None = None,
                   test_mode: bool = True,
                   use_path_binary: bool = False,
                   extra_args: list[str] | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = mode
    if extra_env:
        env.update(extra_env)
    if extra_path_dir is not None:
        env["PATH"] = f"{extra_path_dir}{os.pathsep}{env.get('PATH', '')}"
    if use_path_binary:
        env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    rel_intent = intent.relative_to(ROOT)
    rel_result = result.relative_to(ROOT)
    argv = [
        "bash", str(DISPATCH),
        "--family", "gemini",
        "--expected-cli", expected_cli,
        "--lens", "peer",
        "--prompt-file", str(rel_prompt),
        "--model", model,
        "--dispatch-id", "agy-substrate-fixture-peer",
        "--artifact-path", str(rel_artifact),
        "--intent-file", str(rel_intent),
        "--result-file", str(rel_result),
    ]
    if not use_path_binary:
        argv.extend(["--cli-binary", str(cli_binary or agy_bin)])
    if test_mode:
        argv.append("--test-mode")
    if orchestrator_family:
        argv.extend(["--orchestrator-family", orchestrator_family])
    if extra_args:
        argv.extend(extra_args)
    return subprocess.run(
        argv,
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )


def fail(label: str, detail: str, proc: subprocess.CompletedProcess[str] | None = None) -> None:
    print(f"  FAIL {label}: {detail}", file=sys.stderr)
    if proc is not None:
        if proc.stdout:
            print("    stdout:", file=sys.stderr)
            for line in proc.stdout.splitlines()[-30:]:
                print(f"      {line}", file=sys.stderr)
        if proc.stderr:
            print("    stderr:", file=sys.stderr)
            for line in proc.stderr.splitlines()[-30:]:
                print(f"      {line}", file=sys.stderr)
    raise SystemExit(1)


def passed(label: str) -> None:
    print(f"  PASS {label}")


def install_cli_probe_stubs(bin_dir: Path) -> None:
    write_executable(
        bin_dir / "claude",
        """#!/usr/bin/env bash
case "$1" in
  --version) echo "claude fixture 1.0.0"; exit 0 ;;
  --help) echo "Usage: claude --permission-mode bypassPermissions --add-dir ."; exit 0 ;;
esac
echo "claude fixture" >&2
exit 0
""",
    )
    write_executable(
        bin_dir / "codex",
        """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then echo "codex-cli 0.130.0"; exit 0; fi
if [[ "$1" == "exec" && "$2" == "--help" ]]; then
  echo "Usage: codex exec --sandbox workspace-write --dangerously-bypass-approvals-and-sandbox"
  exit 0
fi
if [[ "$1" == "--help" || "$1" == "help" ]]; then
  echo "Usage: codex exec --sandbox workspace-write --dangerously-bypass-approvals-and-sandbox"
  exit 0
fi
echo "codex fixture" >&2
exit 0
""",
    )
    write_executable(
        bin_dir / "opencode",
        """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then echo "opencode fixture 1.0.0"; exit 0; fi
if [[ "$1" == "run" && "$2" == "--help" ]]; then
  echo "Usage: opencode run --model provider/model --dir ."
  exit 0
fi
if [[ "$1" == "--help" ]]; then
  echo "Usage: opencode run"
  exit 0
fi
echo "opencode fixture" >&2
exit 0
""",
    )


def case_cli_probe_no_auth_status_command(tmp: Path, agy_bin: Path) -> None:
    marker = tmp / "auth-status-called.marker"
    install_cli_probe_stubs(agy_bin.parent)
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "no_auth_status_command"
    env["AGY_AUTH_STATUS_CALLED_MARKER"] = str(marker)
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    proc = subprocess.run(
        ["bash", str(CLI_PROBE)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if marker.exists():
        fail("cli-probe no-auth-status", "probe invoked agy auth status even though help did not advertise it", proc)
    if "UNOBSERVABLE_NO_STATUS_COMMAND" not in proc.stdout:
        fail("cli-probe no-auth-status state", "expected UNOBSERVABLE_NO_STATUS_COMMAND in probe output", proc)
    if "auth_broken" in combined or "auth broken" in combined.lower():
        fail("cli-probe no-auth-status diagnosis", "unadvertised auth status must not be reported as broken auth", proc)
    passed("cli-probe: absent auth status command is unobservable, not broken")


def case_cli_probe_recovered_auth_status(tmp: Path, agy_bin: Path) -> None:
    """An advertised status command may recover after early AGY log noise."""
    install_cli_probe_stubs(agy_bin.parent)
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "auth_status_recovered"
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    raw_dir = ROOT / "review-board" / ".raw"
    prior_outputs = set(raw_dir.glob("cli-probe-agy-auth-status-*"))
    try:
        proc = subprocess.run(
            ["bash", str(CLI_PROBE)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            env=env,
        )
        combined = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            fail("cli-probe recovered auth status exit", f"expected zero, got {proc.returncode}", proc)
        if "| auth state | OBSERVABLE |" not in proc.stdout:
            fail("cli-probe recovered auth status", "expected OBSERVABLE auth state", proc)
        if "AUTH_UNAVAILABLE" in combined or "agy_status=auth_unavailable" in combined:
            fail("cli-probe recovered auth diagnosis", "recovered log noise must not become auth_unavailable", proc)
        passed("cli-probe: ordered keyring recovery clears only earlier log noise")
    finally:
        for output in raw_dir.glob("cli-probe-agy-auth-status-*"):
            if output not in prior_outputs:
                output.unlink(missing_ok=True)


def case_stdout_429(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "stdout-429" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="stdout_429",
    )
    if proc.returncode == 0:
        fail("stdout-429 wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if not result.exists():
        fail("stdout-429 result file", "result file was not written", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("stdout-429 result count", f"expected 1 result entry, got {len(results)}", proc)
    res = results[0]
    if res.get("status") != "failed":
        fail("stdout-429 status", f"expected status=failed, got {res.get('status')!r}", proc)
    if res.get("fallback_reason") != "429_no_fallback_for_agy_substrate":
        fail(
            "stdout-429 fallback_reason",
            f"expected 429_no_fallback_for_agy_substrate, got {res.get('fallback_reason')!r}",
            proc,
        )
    if res.get("gemini_via_agy_substrate") is not True:
        fail("stdout-429 substrate flag", f"expected gemini_via_agy_substrate=true, got {res.get('gemini_via_agy_substrate')!r}", proc)
    attempts = res.get("fallback_attempts") or []
    if len(attempts) != 1:
        fail("stdout-429 attempt count", f"expected 1 attempt (no fallback), got {len(attempts)}: {json.dumps(attempts)}", proc)
    primary = attempts[0]
    if primary.get("mode") != "primary":
        fail("stdout-429 attempt mode", f"expected mode=primary, got {primary.get('mode')!r}", proc)
    if primary.get("detected_429") is not True:
        fail("stdout-429 primary detected_429", f"expected true, got {primary.get('detected_429')!r}", proc)
    tail = str(primary.get("stderr_tail_200") or "")
    if "RESOURCE_EXHAUSTED" not in tail and "rate" not in tail.lower() and "429" not in tail:
        fail("stdout-429 stderr_tail_200 evidence", f"expected 429 evidence in stderr_tail_200, got {tail!r}", proc)
    passed("stdout-429: refuses M5 fallback + records 429 evidence from stdout")


def case_prompt_file_reference_delivery(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "prompt-file-reference" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="prompt_file_reference_required", test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail("prompt-file-reference wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("prompt-file-reference result count", f"expected 1 result entry, got {len(results)}", proc)
    res = results[0]
    if res.get("status") != "completed":
        fail("prompt-file-reference status", f"expected completed, got {res.get('status')!r}", proc)
    capture_id = str(res.get("capture_id") or "")
    if not capture_id:
        fail("prompt-file-reference capture_id", "expected wrapper-generated capture_id", proc)
    if res.get("stdin_path") is not None or res.get("stdin_sha256") is not None:
        fail(
            "prompt-file-reference stdin provenance",
            "AGY file-reference delivery must leave stdin_path/stdin_sha256 null",
            proc,
        )
    prompt_path = ROOT / str(res.get("prompt_path"))
    raw_path = ROOT / str(res.get("raw_output_path"))
    stderr_path = ROOT / str(res.get("stderr_path"))
    if prompt_path.name != f"{capture_id}.md" or ".prompts" not in prompt_path.parts:
        fail("prompt-file-reference prompt capture path", f"unexpected prompt path {prompt_path}", proc)
    if raw_path.name != f"{capture_id}.raw.txt" or ".raw" not in raw_path.parts:
        fail("prompt-file-reference raw capture path", f"unexpected raw path {raw_path}", proc)
    if stderr_path.name != f"{capture_id}.stderr.txt" or ".raw" not in stderr_path.parts:
        fail("prompt-file-reference stderr capture path", f"unexpected stderr path {stderr_path}", proc)
    if not res.get("stderr_hash") or not stderr_path.is_file():
        fail("prompt-file-reference stderr_hash", "expected hash-bound stderr capture", proc)
    argv = res.get("command_argv_redacted") or []
    if "<prompt-body-redacted>" in argv:
        fail("prompt-file-reference argv redaction", "AGY argv must not include prompt body", proc)
    expected_ref = "@" + str(res.get("prompt_path") or "")
    if len(argv) != 8 or argv[:2] != ["agy", "--log-file"] or argv[3:] != ["--sandbox", "--print-timeout", "10m", "--print", expected_ref]:
        fail("prompt-file-reference argv shape", f"unexpected AGY argv redaction: {argv!r}", proc)
    if str(ROOT) in " ".join(argv) or expected_ref == "@":
        fail("prompt-file-reference portable argv", "AGY argv must bind the repo-relative prompt path without a host path", proc)
    if not str(argv[2]).endswith(".agy.log"):
        fail("prompt-file-reference log argv", f"expected wrapper-owned AGY log path, got {argv[2]!r}", proc)
    if res.get("agy_log_file_supported") is not True:
        fail("prompt-file-reference log support", f"expected agy_log_file_supported=true, got {res.get('agy_log_file_supported')!r}", proc)
    if res.get("agy_log_path") != argv[2]:
        fail("prompt-file-reference log path", f"expected agy_log_path={argv[2]!r}, got {res.get('agy_log_path')!r}", proc)
    if not str(res.get("agy_log_hash") or "").startswith("sha256:"):
        fail("prompt-file-reference log hash", f"expected sha256 log hash, got {res.get('agy_log_hash')!r}", proc)
    if res.get("agy_log_file_mitigated_normal_log_path") is not True:
        fail("prompt-file-reference log mitigation", "expected log-file mitigation flag", proc)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("prompt-file-reference verifier", "new @file provenance must verify", verify_proc)

    legacy_data = yaml.safe_load(yaml.safe_dump(data))
    legacy_entry = legacy_data["results"][0]
    legacy_entry["command_argv_redacted"] = [
        "agy", "--sandbox", "--print", "--print-timeout", "10m",
    ]
    legacy_entry["stdin_path"] = legacy_entry["prompt_path"]
    legacy_entry["stdin_sha256"] = legacy_entry["prompt_sha256"]
    legacy_result = reviews / "agy-fixture-legacy-dispatch-result.yaml"
    write(legacy_result, yaml.safe_dump(legacy_data, sort_keys=False))
    legacy_verify = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(legacy_result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if legacy_verify.returncode != 0:
        fail("prompt-file-reference legacy verifier", "historical AGY stdin receipt must remain valid", legacy_verify)

    bad_data = yaml.safe_load(yaml.safe_dump(data))
    bad_data["results"][0]["command_argv_redacted"][-1] = "@/tmp/foreign-prompt.md"
    bad_result = reviews / "agy-fixture-bad-reference-dispatch-result.yaml"
    write(bad_result, yaml.safe_dump(bad_data, sort_keys=False))
    bad_verify = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(bad_result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if bad_verify.returncode == 0 or "AGY @file receipt reference does not equal @prompt_path" not in bad_verify.stdout:
        fail("prompt-file-reference verifier rejection", "verifier must reject a forged @file reference", bad_verify)
    for bad_version in ("1.1.0", "1.1.1-rc.1", "1.1.1.2", "1.1.1+"):
        bad_version_data = yaml.safe_load(yaml.safe_dump(data))
        bad_version_data["results"][0]["cli_version"] = bad_version
        bad_version_result = reviews / f"agy-fixture-bad-version-{bad_version.replace('.', '_').replace('+', 'plus').replace('-', '_')}.yaml"
        write(bad_version_result, yaml.safe_dump(bad_version_data, sort_keys=False))
        bad_version_verify = subprocess.run(
            [
                "bash", str(VERIFY),
                "--intent", str(intent.relative_to(ROOT)),
                "--result", str(bad_version_result.relative_to(ROOT)),
                "--require-complete",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            bad_version_verify.returncode == 0
            or "AGY @file receipt requires stable cli_version >= 1.1.1"
            not in bad_version_verify.stdout
        ):
            fail(
                "prompt-file-reference verifier version rejection",
                f"verifier must reject unsupported AGY version {bad_version!r}",
                bad_version_verify,
            )
    passed("prompt-file-reference: AGY receives only @prompt-path with detached stdin")


def case_prompt_file_reference_without_log(tmp: Path, agy_bin: Path) -> None:
    """The @file contract does not depend on optional --log-file support."""
    reviews = tmp / "prompt-file-reference-no-log" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="no_log_file",
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail("prompt-file-reference-no-log wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("prompt-file-reference-no-log result count", f"expected one result, got {results!r}", proc)
    entry = results[0]
    expected_ref = "@" + str(entry.get("prompt_path") or "")
    expected_argv = ["agy", "--sandbox", "--print-timeout", "10m", "--print", expected_ref]
    if entry.get("command_argv_redacted") != expected_argv:
        fail("prompt-file-reference-no-log argv", f"expected {expected_argv!r}, got {entry.get('command_argv_redacted')!r}", proc)
    if entry.get("agy_log_file_supported") is not False or entry.get("agy_log_path"):
        fail("prompt-file-reference-no-log provenance", "unadvertised --log-file must not appear in the result", proc)
    if entry.get("stdin_path") is not None or entry.get("stdin_sha256") is not None:
        fail("prompt-file-reference-no-log stdin", "@file delivery must detach stdin", proc)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("prompt-file-reference-no-log verifier", "no-log @file receipt must verify", verify_proc)
    passed("prompt-file-reference-no-log: optional log support does not alter @file delivery")


def case_transient_auth_noise_recovered(tmp: Path, agy_bin: Path) -> None:
    """A recovered AGY log must not turn a valid verdict into auth failure."""
    reviews = tmp / "auth-noise-recovered" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="auth_noise_recovered",
    )
    if proc.returncode != 0:
        fail("auth-noise-recovered wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("auth-noise-recovered result count", f"expected 1 result entry, got {len(results)}", proc)
    entry = results[0]
    if entry.get("status") != "completed":
        fail("auth-noise-recovered status", f"expected completed, got {entry.get('status')!r}", proc)
    if entry.get("agy_auth_state") != "UNOBSERVABLE_NO_STATUS_COMMAND":
        fail(
            "auth-noise-recovered auth state",
            "expected the unsupported status command to remain unobservable",
            proc,
        )
    if entry.get("agy_dispatch_fatal_class") not in (None, ""):
        fail(
            "auth-noise-recovered fatal class",
            f"expected no AGY fatal class, got {entry.get('agy_dispatch_fatal_class')!r}",
            proc,
        )
    log_path = ROOT / str(entry.get("agy_log_path") or "")
    if not log_path.is_file():
        fail("auth-noise-recovered log", f"expected AGY log at {log_path}", proc)
    log_text = log_path.read_text()
    if "not logged into Antigravity" not in log_text or "silent auth succeeded" not in log_text:
        fail("auth-noise-recovered log sequence", "fixture did not persist the recovery sequence", proc)
    passed("auth-noise-recovered: later silent auth clears only earlier log noise")


def case_round2_prompt_artifact_path_drift(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "round2-path-drift" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="prompt_file_reference_required",
        extra_args=[
            "--append-receipt", str((reviews / "receipt-inventory.yaml").relative_to(ROOT)),
            "--phase", "B.1",
            "--template-id", "03-review-board-peer",
            "--template-version", "v1.10.1",
            "--round", "2",
        ],
    )
    if proc.returncode != 64:
        fail("round2 artifact-path drift exit", f"expected exit 64, got {proc.returncode}", proc)
    if "prompt-artifact-path-drift" not in proc.stderr:
        fail(
            "round2 artifact-path drift diagnostic",
            "expected prompt-artifact-path-drift in stderr",
            proc,
        )
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if data.get("results"):
            fail("round2 artifact-path drift no-result", "preflight must not append a result", proc)
    passed("round2 prompt preflight: stale artifact paths fail before dispatch")


def case_version_incompatible_preflight(
    tmp: Path,
    agy_bin: Path,
    mode: str,
    label: str,
) -> None:
    """Unsupported stable/prerelease/malformed versions halt before auth/model dispatch."""
    reviews = tmp / mode / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    marker = tmp / f"{mode}-auth-status.marker"
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode=mode,
        extra_env={"AGY_AUTH_STATUS_CALLED_MARKER": str(marker)},
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", "expected non-zero preflight halt", proc)
    if "agy-version-incompatible" not in proc.stderr:
        fail(f"{label} diagnostic", "expected agy-version-incompatible", proc)
    if marker.exists():
        fail(f"{label} auth order", "version preflight must halt before agy auth status", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail(f"{label} no-result", "version preflight must not append a result", proc)
    passed(f"{label}: AGY version preflight halts before dispatch")


def case_cli_probe_version_incompatible(tmp: Path, agy_bin: Path) -> None:
    """The operator probe must expose the same fail-closed version floor."""
    install_cli_probe_stubs(agy_bin.parent)
    marker = tmp / "cli-probe-version-incompatible-auth-status.marker"
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "version_incompatible"
    env["AGY_AUTH_STATUS_CALLED_MARKER"] = str(marker)
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    proc = subprocess.run(
        ["bash", str(CLI_PROBE)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        fail("cli-probe version-incompatible exit", "expected non-zero halt", proc)
    if "agy-version-incompatible" not in combined or "agy_status=version_incompatible" not in combined:
        fail("cli-probe version-incompatible diagnosis", "expected explicit AGY version floor diagnosis", proc)
    if "| `--print @file` contract | INCOMPATIBLE |" not in proc.stdout:
        fail("cli-probe version-incompatible contract row", "expected incompatible @file contract row", proc)
    if marker.exists() or "NOT_RUN_VERSION_INCOMPATIBLE" not in proc.stdout:
        fail("cli-probe version-incompatible auth order", "incompatible AGY must skip auth status", proc)
    passed("cli-probe: AGY <1.1.1 is version-incompatible")


def case_prompt_file_mutation_rejected(tmp: Path, agy_bin: Path) -> None:
    """A worker-side prompt mutation cannot retain strict-P3 receipt provenance."""
    reviews = tmp / "prompt-file-mutation" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    receipt = reviews / "receipt-inventory.yaml"
    original_sha256 = "sha256:" + hashlib.sha256(prompt.read_bytes()).hexdigest()
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="prompt_file_mutates",
        test_mode=False,
        use_path_binary=True,
        extra_args=[
            "--append-receipt", str(receipt.relative_to(ROOT)),
            "--phase", "B.1",
            "--template-id", "03-review-board-peer",
            "--template-version", "v1.10.1",
        ],
    )
    if proc.returncode == 0:
        fail("prompt-file-mutation wrapper exit", "expected non-zero integrity failure", proc)
    if "canonical prompt changed during AGY dispatch" not in proc.stderr:
        fail("prompt-file-mutation diagnostic", "expected canonical prompt integrity diagnostic", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1 or results[0].get("status") != "failed":
        fail("prompt-file-mutation failed result", f"expected one failed result, got {results!r}", proc)
    if results[0].get("prompt_sha256") != original_sha256:
        fail("prompt-file-mutation pre-dispatch hash", "result must retain the pre-dispatch prompt hash", proc)
    if receipt.exists():
        fail("prompt-file-mutation no-receipt", "failed prompt integrity must not append a lifecycle receipt", proc)
    passed("prompt-file-mutation: changed @file prompt fails and withholds receipt")


def case_forged_snapshot_rejected(tmp: Path) -> None:
    # Construct a minimal intent+result pair with an AGY dispatch and
    # an active model_restrictions policy. The receipt records a
    # snapshot whose denied_models disagrees with the intent's policy.
    # The verifier must reject the snapshot mismatch — presence alone
    # is not enough; the fields must match the recomputed policy.
    reviews = tmp / "forged-snapshot" / "reviews"
    reviews.mkdir(parents=True, exist_ok=True)
    intent_path = reviews / "intent.yaml"
    result_path = reviews / "result.yaml"
    rel_root = reviews.relative_to(ROOT)
    intent = {
        "authoring_session_family": "codex",
        "artifact_root": str(rel_root),
        "model_restrictions": {
            "gemini": {"denied_models": ["gemini-1.5-pro-actually-denied"]},
        },
        "dispatches": [
            {
                "dispatch_id": "forged-snapshot-fixture",
                "family": "gemini",
                "role": "peer",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "gemini",
                "expected_cli": "agy",
                "expected_model": "auto",
                "expected_artifact": str(rel_root / "forged.md"),
                "prompt_path": str(rel_root / ".prompts" / "forged.md"),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "Forged-snapshot verifier guard fixture.",
                "status": "pending",
            }
        ],
    }
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    forged_result = {
        "results": [
            {
                "dispatch_id": "forged-snapshot-fixture",
                "family": "gemini",
                "execution_provider": "gemini",
                "execution_cli": "agy",
                "model_id": "auto",
                "resolved_model": "cli-default-unknown",
                "status": "completed",
                "dispatch_method": "external-cli",
                "credential_class": "consumer",
                "gemini_via_agy_substrate": True,
                # Snapshot disagrees with intent.model_restrictions:
                # intent denies 'gemini-1.5-pro-actually-denied' but the
                # snapshot claims an empty denied_models list (forged).
                "intent_model_restrictions": {
                    "family": "gemini",
                    "execution_cli": "agy",
                    "denied_models": [],
                    "allowed_models": [],
                    "active": False,
                },
            }
        ],
    }
    write(result_path, yaml.safe_dump(forged_result, sort_keys=False))
    proc = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent_path), "--result", str(result_path)],
        cwd=ROOT, capture_output=True, text=True,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        fail("forged-snapshot verifier exit", "expected non-zero, got 0", proc)
    if "intent_model_restrictions.denied_models" not in combined:
        fail("forged-snapshot denied_models diagnostic",
             "expected denied_models mismatch in verifier output", proc)
    if "forged or stale snapshot" not in combined:
        fail("forged-snapshot diagnostic phrase",
             "expected 'forged or stale snapshot' phrase in verifier output", proc)
    passed("forged-snapshot: verifier rejects denied_models mismatch")


def case_expected_cli_gemini_override_for_agy_intent(
    tmp: Path,
    agy_bin: Path,
) -> None:
    # Issue #198: direct Gemini CLI override is retired. The wrapper
    # must refuse before any dispatch/result write.
    reviews = tmp / "expected-cli-gemini-override" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="healthy",
        expected_cli="gemini",
    )
    if proc.returncode != 64:
        fail("expected-cli-gemini-override wrapper exit",
             f"expected 64, got {proc.returncode}", proc)
    if "gemini-cli-retired" not in proc.stderr:
        fail("expected-cli-gemini-override diagnostic",
             "expected gemini-cli-retired diagnostic", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail("expected-cli-gemini-override no-result",
             "retired direct Gemini refusal must not append result", proc)
    passed("expected-cli-gemini-override: direct Gemini override is retired")


def case_literal_model_rejected(tmp: Path, agy_bin: Path) -> None:
    # AGY ignores -m/--model in v1.10.0 and has no model banner, so a
    # literal --model value cannot be enforced. The wrapper must
    # refuse with --model auto guidance BEFORE any AGY interaction.
    reviews = tmp / "literal-model" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    # --orchestrator-family=gemini lets the literal model pass P14
    # (cross-family model selection) so the test exercises the AGY-
    # specific rejection rather than the upstream P14 gate.
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy", model="gemini-1.5-pro",
        orchestrator_family="gemini",
    )
    if proc.returncode != 64:
        fail("literal-model wrapper exit", f"expected exit 64 (refusing), got {proc.returncode}", proc)
    if "requires --model auto" not in proc.stderr:
        fail("literal-model diagnostic", "expected 'requires --model auto' guidance in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if (data.get("results") or []):
            fail("literal-model no-result invariant", "literal --model refusal must not append a result entry", proc)
    passed("literal-model: refuses non-auto --model before AGY interaction")


def case_preflight_halt(tmp: Path, agy_bin: Path, mode: str, label: str,
                        expected_diag_token: str,
                        extra_env: dict[str, str] | None = None,
                        scope_id: str | None = None) -> None:
    scope = scope_id or mode
    reviews = tmp / f"preflight-{scope}" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode=mode, extra_env=extra_env,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if "expected-cli-unavailable" not in proc.stderr:
        fail(f"{label} diagnostic", "expected 'expected-cli-unavailable' in stderr", proc)
    if expected_diag_token not in proc.stderr:
        fail(f"{label} diagnostic detail", f"expected token {expected_diag_token!r} in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        results = data.get("results") or []
        if results:
            fail(f"{label} no-result invariant",
                 f"preflight halt must not append result entry, found {len(results)}", proc)
    passed(f"{label}: preflight halts before AGY invocation")


def case_dispatch_fatal_class(tmp: Path, agy_bin: Path, mode: str,
                              expected_class: str, label: str) -> None:
    reviews = tmp / f"dispatch-fatal-{mode}" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode=mode,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if not result.exists():
        fail(f"{label} result", "expected failed dispatch result to be written", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail(f"{label} result count", f"expected 1 result entry, got {len(results)}", proc)
    entry = results[0]
    if entry.get("agy_dispatch_fatal_class") != expected_class:
        fail(
            f"{label} fatal class",
            f"expected {expected_class!r}, got {entry.get('agy_dispatch_fatal_class')!r}",
            proc,
        )
    if "agy auth login" in proc.stderr:
        fail(f"{label} auth guidance", "non-auth AGY startup class must not recommend auth login", proc)
    if expected_class == "sandbox-filesystem-denied":
        if entry.get("agy_log_file_supported") is not True:
            fail(f"{label} log support", "expected agy_log_file_supported=true", proc)
        if entry.get("agy_log_file_mitigated_normal_log_path") is not True:
            fail(f"{label} log mitigation", "expected log mitigation flag", proc)
        if not str(entry.get("agy_log_path") or "").endswith(".agy.log"):
            fail(f"{label} log path", f"expected .agy.log path, got {entry.get('agy_log_path')!r}", proc)
    passed(f"{label}: dispatch records {expected_class}")


def case_fallback_policy_allowed_rejected(tmp: Path, agy_bin: Path, label: str) -> None:
    """Issue #198: active execution_cli_fallback.allowed=true is retired."""
    reviews = tmp / f"slice5-fallback-{label}" / "reviews"
    intent, result, prompt, artifact = make_intent_with_fallback_policy(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy",
    )
    if proc.returncode != 64:
        fail(f"{label} wrapper exit", f"expected 64, got {proc.returncode}", proc)
    if "execution_cli_fallback.allowed=true is retired" not in proc.stderr:
        fail(f"{label} diagnostic", "expected retired fallback policy diagnostic", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail(f"{label} no-result invariant", "policy refusal must not append a result", proc)
    passed(f"{label}: active AGY fallback policy is rejected")


def case_slice5_invalid_policy_rejected(tmp: Path, agy_bin: Path) -> None:
    """Issue #198: any active fallback policy is rejected at arg-time."""
    reviews = tmp / "slice5-invalid-policy" / "reviews"
    intent, result, prompt, artifact = make_intent_with_fallback_policy(
        reviews,
        allowed_clis=["codex"],          # scope-creep
        allowed_reason_codes=["agy-missing"],
    )
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy",
    )
    if proc.returncode != 64:
        fail("invalid-policy exit", f"expected 64, got {proc.returncode}", proc)
    if "execution_cli_fallback.allowed=true is retired" not in proc.stderr:
        fail("invalid-policy diagnostic",
             "expected retired fallback diagnostic in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if data.get("results"):
            fail("invalid-policy no-result invariant",
                 "arg-time rejection must not append a result entry", proc)
    passed("invalid-policy: active fallback policy rejected at arg-time")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix=".agy-substrate-fixture-", dir=ROOT))
    try:
        agy_bin = tmp / "bin" / "agy"
        write_executable(agy_bin, AGY_STUB)

        print("::: v1.10.0 AGY substrate behavior fixture :::")
        case_cli_probe_no_auth_status_command(tmp, agy_bin)
        case_cli_probe_recovered_auth_status(tmp, agy_bin)
        case_cli_probe_version_incompatible(tmp, agy_bin)
        case_stdout_429(tmp, agy_bin)
        case_prompt_file_reference_delivery(tmp, agy_bin)
        case_prompt_file_reference_without_log(tmp, agy_bin)
        case_prompt_file_mutation_rejected(tmp, agy_bin)
        case_transient_auth_noise_recovered(tmp, agy_bin)
        case_round2_prompt_artifact_path_drift(tmp, agy_bin)
        case_version_incompatible_preflight(tmp, agy_bin, "version_incompatible", "version-incompatible")
        case_version_incompatible_preflight(tmp, agy_bin, "version_prerelease", "version-prerelease")
        case_version_incompatible_preflight(tmp, agy_bin, "version_extra_component", "version-extra-component")
        case_version_incompatible_preflight(tmp, agy_bin, "version_leading_zero", "version-leading-zero")
        case_version_incompatible_preflight(tmp, agy_bin, "version_dangling_build", "version-dangling-build")
        case_preflight_halt(tmp, agy_bin, "auth_broken", "auth-broken preflight",
                            expected_diag_token="auth-unavailable")
        case_preflight_halt(tmp, agy_bin, "auth_stdout_unauth",
                            "auth-stdout-unauth preflight",
                            expected_diag_token="auth-unavailable")
        case_preflight_halt(tmp, agy_bin, "flag_drift", "flag-drift preflight",
                            expected_diag_token="--print")
        case_preflight_halt(tmp, agy_bin, "partial_drift",
                            "partial-drift preflight",
                            expected_diag_token="does not advertise --print")
        case_preflight_halt(tmp, agy_bin, "help_broken", "help-broken preflight",
                            expected_diag_token="--help")
        # Regression guard: the preflight must NOT be bypassable by any
        # ambient env var. Earlier drafts honored LLM_DEV_AGY_SKIP_PREFLIGHT=1
        # which let an inherited environment skip the F17 health check.
        # With the bypass removed, the broken stub still halts even when
        # the legacy var is set.
        case_preflight_halt(tmp, agy_bin, "auth_broken",
                            "no-env-bypass: LLM_DEV_AGY_SKIP_PREFLIGHT ignored",
                            expected_diag_token="auth-unavailable",
                            extra_env={"LLM_DEV_AGY_SKIP_PREFLIGHT": "1"},
                            scope_id="no-env-bypass")
        case_dispatch_fatal_class(
            tmp, agy_bin, "listener_blocked",
            "local-listener-blocked", "listener-bind-denial",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "sandbox_fs_denied",
            "sandbox-filesystem-denied", "sandbox-filesystem-denial",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_stdout_listener_stderr",
            "local-listener-blocked", "auth-stdout-listener-stderr-precedence",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "sandbox_stdout_listener_stderr",
            "local-listener-blocked", "sandbox-stdout-listener-stderr-precedence",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_failure_after_success",
            "auth-unavailable", "auth-failure-after-success",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_stderr_after_log_recovery",
            "auth-unavailable", "auth-stderr-after-log-recovery",
        )
        case_literal_model_rejected(tmp, agy_bin)
        case_forged_snapshot_rejected(tmp)

        print("::: Issue #198 retired Gemini fallback cases :::")
        case_expected_cli_gemini_override_for_agy_intent(tmp, agy_bin)
        case_fallback_policy_allowed_rejected(tmp, agy_bin, "fallback-policy-retired")
        case_slice5_invalid_policy_rejected(tmp, agy_bin)
    finally:
        if os.environ.get("KEEP_AGY_SUBSTRATE_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
