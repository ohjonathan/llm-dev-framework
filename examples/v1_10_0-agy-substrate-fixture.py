#!/usr/bin/env python3
"""v1.10.0 Slice 2 AGY-substrate behavior fixture.

Exercises three runtime behaviors that the AGY structural fixture-
provenance loop does not cover:

  1. AGY stdout-429 + no usable fallback (M5 chain refused under AGY
     substrate). The wrapper must fail closed at the primary attempt
     with fallback_reason='429_no_fallback_for_agy_substrate' and a
     primary attempt entry whose detected_429=true + stderr_tail_200
     carries the matched 429 excerpt.
  2. AGY broken auth (auth status exits non-zero). The wrapper must
     halt 'expected-cli-unavailable' BEFORE invoking AGY for dispatch;
     no result entry is appended.
  3. AGY flag drift (--help omits --print / --print-timeout). Same
     halt behavior as case 2.

The fixture stubs the AGY binary as a small shell script whose
behavior is selected by AGY_FIXTURE_MODE. The wrapper resolves the
stub via --cli-binary so PATH manipulation is unnecessary.
"""

from __future__ import annotations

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

case "$1" in
  --version)
    echo "agy fixture-stub 0.0.0"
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
      *)
        echo "Usage: agy [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --sandbox          non-interactive sandbox"
        echo "  --print            wrapper-owned print mode"
        echo "  --print-timeout    wrapper-owned timeout"
        exit 0
        ;;
    esac
    ;;
  auth)
    if [[ "$2" == "status" ]]; then
      case "$mode" in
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
    #   agy --sandbox --print --print-timeout <N> <prompt>
    case "$mode" in
      stdout_429)
        echo "WARNING: RESOURCE_EXHAUSTED — rate limit hit; not retrying"
        exit 0
        ;;
      healthy)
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


def invoke_wrapper(*, intent: Path, result: Path, prompt: Path, artifact: Path,
                   agy_bin: Path, mode: str,
                   extra_env: dict[str, str] | None = None,
                   model: str = "auto",
                   orchestrator_family: str | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = mode
    if extra_env:
        env.update(extra_env)
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    rel_intent = intent.relative_to(ROOT)
    rel_result = result.relative_to(ROOT)
    argv = [
        "bash", str(DISPATCH),
        "--family", "gemini",
        "--expected-cli", "agy",
        "--lens", "peer",
        "--prompt-file", str(rel_prompt),
        "--model", model,
        "--dispatch-id", "agy-substrate-fixture-peer",
        "--artifact-path", str(rel_artifact),
        "--intent-file", str(rel_intent),
        "--result-file", str(rel_result),
        "--cli-binary", str(agy_bin),
        "--test-mode",
    ]
    if orchestrator_family:
        argv.extend(["--orchestrator-family", orchestrator_family])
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


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix=".agy-substrate-fixture-", dir=ROOT))
    try:
        agy_bin = tmp / "bin" / "agy"
        write_executable(agy_bin, AGY_STUB)

        print("::: v1.10.0 AGY substrate behavior fixture :::")
        case_stdout_429(tmp, agy_bin)
        case_preflight_halt(tmp, agy_bin, "auth_broken", "auth-broken preflight",
                            expected_diag_token="agy auth status")
        case_preflight_halt(tmp, agy_bin, "auth_stdout_unauth",
                            "auth-stdout-unauth preflight",
                            expected_diag_token="login-required")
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
                            expected_diag_token="agy auth status",
                            extra_env={"LLM_DEV_AGY_SKIP_PREFLIGHT": "1"},
                            scope_id="no-env-bypass")
        case_literal_model_rejected(tmp, agy_bin)
        case_forged_snapshot_rejected(tmp)
    finally:
        if os.environ.get("KEEP_AGY_SUBSTRATE_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
