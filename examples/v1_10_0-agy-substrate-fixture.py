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
  4. AGY stdin prompt delivery. The wrapper must not pass prompt text
     as argv; receipts record stdin_path / stdin_sha256 for AGY.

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
    #   agy --sandbox --print --print-timeout <N>
    # with the prompt body on stdin.
    stdin_payload="$(cat)"
    case "$mode" in
      stdout_429)
        echo "WARNING: RESOURCE_EXHAUSTED — rate limit hit; not retrying"
        exit 0
        ;;
      stdin_required)
        if [[ "$#" -ne 4 ]]; then
          echo "agy stub: expected stdin prompt delivery with 4 argv entries, got $# args: $*" >&2
          exit 64
        fi
        if [[ "$stdin_payload" != *"Review the AGY fixture"* ]]; then
          echo "agy stub: expected AGY fixture prompt on stdin" >&2
          exit 64
        fi
        cat <<'VERDICT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: v1-10-1-agy-stdin-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY stdin fixture verdict

## Verdict

Approve

The stub confirms the dispatch wrapper sends AGY prompt content through
stdin and keeps argv limited to wrapper-owned flags. The fixture body is
static text; it exists only to exercise receipt provenance.
VERDICT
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


GEMINI_STUB = r"""#!/usr/bin/env bash
# Minimal Gemini stub used by v1.10.0 Slice 5 fallback cases. The
# wrapper's switch_to_gemini_fallback helper resolves `gemini` via
# `command -v`, so the runner prepends this stub's directory to PATH.
# The stub returns a deterministic verdict-shaped stdout so the
# downstream artifact-write + verifier path can complete without a
# real Gemini install. AGY-substrate dispatch never reaches this stub
# unless the wrapper has switched state to the Gemini codepath under
# the Slice 5 fallback contract.
case "$1" in
  --version)
    echo "0.43.0"
    exit 0
    ;;
  --help)
    cat <<'HELP'
Usage: gemini [-p <prompt>] [-m <model>]
  -p, --prompt   Headless prompt mode (stdout output)
  -m, --model    Model selector
HELP
    exit 0
    ;;
  -p)
    # Verdict-shaped stdout for the wrapper's F35 verdict-shape gate.
    # The gate requires YAML frontmatter with phase/role/family/
    # deliverable_id/status (status in {completed, approved}), at
    # least one ATX heading outside the frontmatter, a `## Verdict`
    # heading, and a verdict line (Approve / Request changes / Reject
    # / Concur) directly beneath it. See scripts/_lib/verdict_shape.py.
    cat <<'OUT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: v1-10-0-antigravity-cli-migration-fallback-contract
status: completed
---

# AGY -> Gemini fallback fixture verdict

## Verdict

Approve

The Slice 5 Gemini fixture stub emits a deterministic verdict-shaped
payload so the wrapper-side fallback path can complete its artifact
write + receipt emit. No review semantics apply; the runner exercises
only the wrapper-side fallback-field emission contract.

This paragraph intentionally keeps the raw stdout above the verifier's
minimum substantive-length threshold for Gemini completed receipts. The
content is static fixture prose, not review evidence: it proves that
direct Gemini rollback and policy-authorized fallback both write a
canonical verdict-shaped artifact from wrapper-captured stdout rather
than from an out-of-band worker file. Keeping the text long also guards
against regressions where a terse stub would pass the wrapper but fail
the verifier's F35/F36 stdout-shape predicate.
OUT
    exit 0
    ;;
  *)
    echo "gemini-stub: unhandled arg: $*" >&2
    exit 64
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
                   extra_args: list[str] | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = mode
    if extra_env:
        env.update(extra_env)
    if extra_path_dir is not None:
        # v1.10.0 Slice 5: prepend the directory containing the gemini
        # stub so switch_to_gemini_fallback's `command -v gemini` finds
        # it. The Slice 5 fallback helper does not honor --cli-binary
        # for the secondary CLI; PATH-prepend is the supported test
        # affordance.
        env["PATH"] = f"{extra_path_dir}{os.pathsep}{env.get('PATH', '')}"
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
        "--cli-binary", str(cli_binary or agy_bin),
        "--test-mode",
    ]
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


def case_stdin_prompt_delivery(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "stdin-prompt" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="stdin_required",
    )
    if proc.returncode != 0:
        fail("stdin-prompt wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("stdin-prompt result count", f"expected 1 result entry, got {len(results)}", proc)
    res = results[0]
    if res.get("status") != "completed":
        fail("stdin-prompt status", f"expected completed, got {res.get('status')!r}", proc)
    capture_id = str(res.get("capture_id") or "")
    if not capture_id:
        fail("stdin-prompt capture_id", "expected wrapper-generated capture_id", proc)
    expected_stdin = res.get("prompt_path")
    if res.get("stdin_path") != expected_stdin:
        fail(
            "stdin-prompt stdin_path",
            f"expected {expected_stdin!r}, got {res.get('stdin_path')!r}",
            proc,
        )
    stdin_path = ROOT / str(res.get("stdin_path"))
    raw_path = ROOT / str(res.get("raw_output_path"))
    stderr_path = ROOT / str(res.get("stderr_path"))
    if stdin_path.name != f"{capture_id}.md" or ".prompts" not in stdin_path.parts:
        fail("stdin-prompt prompt capture path", f"unexpected prompt path {stdin_path}", proc)
    if raw_path.name != f"{capture_id}.raw.txt" or ".raw" not in raw_path.parts:
        fail("stdin-prompt raw capture path", f"unexpected raw path {raw_path}", proc)
    if stderr_path.name != f"{capture_id}.stderr.txt" or ".raw" not in stderr_path.parts:
        fail("stdin-prompt stderr capture path", f"unexpected stderr path {stderr_path}", proc)
    if res.get("stdin_sha256") != res.get("prompt_sha256"):
        fail(
            "stdin-prompt stdin_sha256",
            "expected stdin_sha256 to mirror prompt_sha256",
            proc,
        )
    if not res.get("stderr_hash") or not stderr_path.is_file():
        fail("stdin-prompt stderr_hash", "expected hash-bound stderr capture", proc)
    argv = res.get("command_argv_redacted") or []
    if "<prompt-body-redacted>" in argv:
        fail("stdin-prompt argv redaction", "AGY argv must not include prompt placeholder", proc)
    if argv != ["agy", "--sandbox", "--print", "--print-timeout", "10m"]:
        fail("stdin-prompt argv shape", f"unexpected AGY argv redaction: {argv!r}", proc)
    passed("stdin-prompt: AGY prompt is delivered through stdin and recorded")


def case_v1101_gemini_direct_requires_override_reason(tmp: Path) -> None:
    reviews = tmp / "v1101-legacy-gemini" / "reviews"
    reviews.mkdir(parents=True, exist_ok=True)
    rel_root = reviews.relative_to(ROOT)

    def write_intent(expected_cli: str | None, reason: str | None) -> Path:
        suffix = expected_cli or "missing"
        intent_path = reviews / f"intent-{suffix}-{bool(reason)}.yaml"
        dispatch = {
            "dispatch_id": f"legacy-gemini-{suffix}-{bool(reason)}",
            "family": "gemini",
            "role": "peer",
            "review_mode": "phase-b-spec-review",
            "expected_provider": "gemini",
            "expected_model": "auto",
            "expected_artifact": str(rel_root / f"{suffix}.md"),
            "prompt_path": str(rel_root / ".prompts" / f"{suffix}.md"),
            "evidence_cap": "static-inspection",
            "dispatch_method": "external-cli",
            "scope": "v1.10.1 Gemini legacy override fixture.",
            "status": "pending",
        }
        if expected_cli is not None:
            dispatch["expected_cli"] = expected_cli
        if reason is not None:
            dispatch["legacy_execution_cli_override_reason"] = reason
        write(
            intent_path,
            yaml.safe_dump(
                {
                    "manifest_version": "1.10.1",
                    "authoring_session_family": "codex",
                    "artifact_root": str(rel_root),
                    "dispatches": [dispatch],
                },
                sort_keys=False,
            ),
        )
        return intent_path

    missing_cli = write_intent(None, None)
    legacy_without_reason = write_intent("gemini", None)
    legacy_with_reason = write_intent("gemini", "Pinned legacy Gemini CLI during staged AGY rollout.")

    for label, intent_path in (
        ("missing expected_cli", missing_cli),
        ("legacy without reason", legacy_without_reason),
    ):
        proc = subprocess.run(
            ["bash", str(VERIFY), "--intent", str(intent_path), "--result", str(reviews / f"{label}.yaml")],
            cwd=ROOT, capture_output=True, text=True,
        )
        combined = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode == 0:
            fail(f"v1.10.1 {label}", "expected verifier failure", proc)
        if "legacy-gemini-without-override" not in combined:
            fail(
                f"v1.10.1 {label} diagnostic",
                "expected legacy-gemini-without-override diagnostic",
                proc,
            )

    proc = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(legacy_with_reason), "--result", str(reviews / "ok.yaml")],
        cwd=ROOT, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        fail("v1.10.1 legacy with reason", "expected pending verifier success", proc)
    passed("v1.10.1 Gemini-direct: verifier requires explicit legacy override reason")


def case_round2_prompt_artifact_path_drift(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "round2-path-drift" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="stdin_required",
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


def case_fallback_missing_snapshot_rejected(tmp: Path) -> None:
    # PR #48 review regression: a Slice 5 fallback receipt has
    # result.execution_cli=gemini, but its preferred/fallback-from CLI
    # is still AGY. Active model_restrictions must therefore require
    # the AGY-keyed intent_model_restrictions snapshot even though the
    # actual CLI was Gemini.
    reviews = tmp / "fallback-missing-snapshot" / "reviews"
    reviews.mkdir(parents=True, exist_ok=True)
    intent_path = reviews / "intent.yaml"
    result_path = reviews / "result.yaml"
    rel_root = reviews.relative_to(ROOT)
    intent = {
        "authoring_session_family": "codex",
        "artifact_root": str(rel_root),
        "model_restrictions": {
            "gemini": {"denied_models": ["gemini-2.5-flash"]},
        },
        "dispatches": [
            {
                "dispatch_id": "fallback-missing-snapshot-fixture",
                "family": "gemini",
                "role": "peer",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "gemini",
                "expected_cli": "agy",
                "expected_model": "auto",
                "expected_artifact": str(rel_root / "fallback.md"),
                "prompt_path": str(rel_root / ".prompts" / "fallback.md"),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "Fallback missing-snapshot verifier guard fixture.",
                "status": "pending",
                "execution_cli_fallback": {
                    "allowed": True,
                    "allowed_clis": ["gemini"],
                    "allowed_reason_codes": ["agy-missing"],
                },
            }
        ],
    }
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    forged_result = {
        "results": [
            {
                "dispatch_id": "fallback-missing-snapshot-fixture",
                "family": "gemini",
                "role": "peer",
                "execution_provider": "gemini",
                "execution_cli": "gemini",
                "expected_cli": "agy",
                "preferred_execution_cli": "agy",
                "fallback_from_execution_cli": "agy",
                "fallback_policy_applied": True,
                "fallback_reason_code": "agy-missing",
                "fallback_reason_detail": "command -v agy returned empty",
                "model_id": "auto",
                "resolved_model": "gemini-1.5-pro",
                "status": "completed",
                "dispatch_method": "external-cli",
                # intent_model_restrictions intentionally omitted.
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
        fail("fallback-missing-snapshot verifier exit", "expected non-zero, got 0", proc)
    if "missing intent_model_restrictions snapshot" not in combined:
        fail("fallback-missing-snapshot diagnostic",
             "expected missing snapshot diagnostic in verifier output", proc)
    passed("fallback-missing-snapshot: verifier rejects fallback receipt without AGY policy snapshot")


def case_expected_cli_gemini_override_for_agy_intent(
    tmp: Path,
    agy_bin: Path,
    gemini_bin: Path,
) -> None:
    # PR #48 review regression: --expected-cli gemini is documented as
    # the operator rollback path even when the intent's preferred CLI is
    # AGY. The wrapper should run Gemini directly, record override
    # provenance, and the verifier should accept that as direct
    # operator override rather than policy fallback.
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
        cli_binary=gemini_bin,
    )
    if proc.returncode != 0:
        fail("expected-cli-gemini-override wrapper exit",
             f"expected zero, got {proc.returncode}", proc)
    if "intent cross-check failed" in proc.stderr:
        fail("expected-cli-gemini-override cross-check",
             "override should satisfy the intent cross-check", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("expected-cli-gemini-override result count",
             f"expected one result entry, got {len(results)}", proc)
    entry = results[0]
    if entry.get("execution_cli") != "gemini":
        fail("expected-cli-gemini-override execution_cli",
             f"expected gemini, got {entry.get('execution_cli')!r}", proc)
    if entry.get("expected_cli_override_applied") is not True:
        fail("expected-cli-gemini-override provenance",
             "expected expected_cli_override_applied=true", proc)
    if entry.get("expected_cli") != "gemini":
        fail("expected-cli-gemini-override expected_cli",
             f"expected gemini, got {entry.get('expected_cli')!r}", proc)
    if entry.get("intent_expected_cli") != "agy":
        fail("expected-cli-gemini-override intent_expected_cli",
             f"expected agy, got {entry.get('intent_expected_cli')!r}", proc)
    forbidden_fallback_fields = {
        "preferred_execution_cli",
        "fallback_from_execution_cli",
        "fallback_policy_applied",
        "fallback_reason_code",
        "fallback_reason_detail",
    }
    present = sorted(forbidden_fallback_fields.intersection(entry.keys()))
    if present:
        fail("expected-cli-gemini-override fallback fields",
             f"direct override must not emit fallback fields, found {present!r}", proc)
    verify_proc = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent), "--result", str(result)],
        cwd=ROOT, capture_output=True, text=True,
    )
    if verify_proc.returncode != 0:
        fail("expected-cli-gemini-override verifier",
             f"expected verifier success, got {verify_proc.returncode}", verify_proc)
    passed("expected-cli-gemini-override: AGY intent can roll back to Gemini with verifier acceptance")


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


def case_slice5_fallback_succeeds(tmp: Path, agy_bin: Path, gemini_bin_dir: Path,
                                    mode: str, expected_reason_code: str,
                                    label: str,
                                    extra_env: dict[str, str] | None = None,
                                    scope_id: str | None = None) -> None:
    """v1.10.0 Slice 5: AGY-unhealthy + policy permits fallback → Gemini runs.

    Exercises F19 (auth_broken / flag_drift with policy) and F21 (kill
    switch with policy). The wrapper is expected to switch state to
    the Gemini codepath, run the Gemini stub, and emit a receipt with
    the five Slice 5 fallback fields populated.
    """
    scope = scope_id or mode
    reviews = tmp / f"slice5-fallback-{scope}" / "reviews"
    intent, result, prompt, artifact = make_intent_with_fallback_policy(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode=mode,
        extra_env=extra_env,
        extra_path_dir=gemini_bin_dir,
    )
    if proc.returncode != 0:
        fail(f"{label} wrapper exit", f"expected zero, got {proc.returncode}", proc)
    if "AGY → Gemini CLI fallback" not in proc.stderr and "kill switch → Gemini CLI fallback" not in proc.stderr:
        fail(f"{label} diagnostic", "expected fallback diagnostic in stderr", proc)
    if not result.exists():
        fail(f"{label} result", "expected dispatch-result.yaml to exist after successful fallback", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if not results:
        fail(f"{label} result entry", "expected one result entry, got none", proc)
    entry = results[0]
    if entry.get("execution_cli") != "gemini":
        fail(f"{label} execution_cli", f"expected 'gemini', got {entry.get('execution_cli')!r}", proc)
    if entry.get("expected_cli") != "agy":
        fail(f"{label} expected_cli", f"expected 'agy', got {entry.get('expected_cli')!r}", proc)
    if entry.get("preferred_execution_cli") != "agy":
        fail(f"{label} preferred_execution_cli",
             f"expected 'agy', got {entry.get('preferred_execution_cli')!r}", proc)
    if entry.get("fallback_from_execution_cli") != "agy":
        fail(f"{label} fallback_from_execution_cli",
             f"expected 'agy', got {entry.get('fallback_from_execution_cli')!r}", proc)
    if entry.get("fallback_policy_applied") is not True:
        fail(f"{label} fallback_policy_applied",
             f"expected True, got {entry.get('fallback_policy_applied')!r}", proc)
    if entry.get("fallback_reason_code") != expected_reason_code:
        fail(f"{label} fallback_reason_code",
             f"expected {expected_reason_code!r}, got {entry.get('fallback_reason_code')!r}", proc)
    detail = entry.get("fallback_reason_detail")
    if not isinstance(detail, str) or not detail.strip():
        fail(f"{label} fallback_reason_detail",
             f"expected non-empty string, got {detail!r}", proc)
    passed(f"{label}: AGY → Gemini fallback recorded ({expected_reason_code})")


def case_slice5_invalid_policy_rejected(tmp: Path, agy_bin: Path) -> None:
    """v1.10.0 Slice 5 (F23): scope-creep intents are rejected at arg-time.

    The wrapper validates intent.execution_cli_fallback.allowed_clis
    against the v1.10.0 narrow scope (must be exactly ['gemini']).
    Cross-provider variants (codex, claude, gpt) exit 64 before any
    AGY interaction.
    """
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
    if "execution_cli_fallback.allowed_clis must be exactly" not in proc.stderr:
        fail("invalid-policy diagnostic",
             "expected allowed_clis narrow-scope diagnostic in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if data.get("results"):
            fail("invalid-policy no-result invariant",
                 "arg-time rejection must not append a result entry", proc)
    passed("invalid-policy: cross-provider allowed_clis rejected at arg-time")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix=".agy-substrate-fixture-", dir=ROOT))
    try:
        agy_bin = tmp / "bin" / "agy"
        write_executable(agy_bin, AGY_STUB)
        gemini_bin = tmp / "bin" / "gemini"
        write_executable(gemini_bin, GEMINI_STUB)

        print("::: v1.10.0 AGY substrate behavior fixture :::")
        case_stdout_429(tmp, agy_bin)
        case_stdin_prompt_delivery(tmp, agy_bin)
        case_v1101_gemini_direct_requires_override_reason(tmp)
        case_round2_prompt_artifact_path_drift(tmp, agy_bin)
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
        case_fallback_missing_snapshot_rejected(tmp)

        # v1.10.0 Slice 5 cases — F19, F21, F23.
        print("::: v1.10.0 Slice 5 AGY → Gemini fallback contract cases :::")
        gemini_bin_dir = tmp / "bin"
        case_expected_cli_gemini_override_for_agy_intent(tmp, agy_bin, gemini_bin)
        case_slice5_fallback_succeeds(
            tmp, agy_bin, gemini_bin_dir,
            mode="auth_broken",
            expected_reason_code="agy-auth-unobservable",
            label="F19 auth-broken-policy-permits",
        )
        case_slice5_fallback_succeeds(
            tmp, agy_bin, gemini_bin_dir,
            mode="flag_drift",
            expected_reason_code="agy-flag-drift",
            label="F19 flag-drift-policy-permits",
        )
        case_slice5_fallback_succeeds(
            tmp, agy_bin, gemini_bin_dir,
            mode="healthy",
            expected_reason_code="agy-disabled",
            label="F21 kill-switch-policy-routes",
            extra_env={"LLM_DEV_AGY_DISABLE": "1"},
            scope_id="kill-switch",
        )
        case_slice5_invalid_policy_rejected(tmp, agy_bin)
    finally:
        if os.environ.get("KEEP_AGY_SUBSTRATE_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
