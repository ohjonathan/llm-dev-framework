#!/usr/bin/env python3
"""F36 (v1.7.0, Issue #17) wrapper integration fixture.

Exercises the four strict-P3-hardening recovery paths added to
scripts/dispatch-family-review.sh:

  1. Retired direct-Gemini stderr 429 + verdict-shaped stdout refuses
     before provider invocation; Google-family work must use AGY.
  2. Retired direct-Gemini stderr 429 + empty stdout also refuses
     before provider invocation.
  3. Codex/GPT raw-transcript promotion happy path: artifact is a
     summary stub but raw stdout is verdict-shaped -> wrapper
     atomic-writes raw to artifact, records
     `artifact_source: raw_transcript_promoted`, completes.
  4. Codex/GPT raw-transcript promotion fail-closed: artifact is
     a summary stub AND raw stdout is meta-commentary -> wrapper
     exit 1, no write to artifact path.
  5. Issue #217 round-2 finding P1-A: SPLIT-FENCE promotion fail-closed.
     Raw stdout carries valid TOP-LEVEL F35 frontmatter but its only H1,
     `## Verdict` heading and bare verdict word are inside a ```markdown
     fence holding quoted tool output -> wrapper exit 1, nothing
     promoted, the fenced dump never persisted. Against the round-1 head
     this returned exit 0 / status=completed /
     artifact_source=raw_transcript_promoted.

The fixture uses synthetic CLI binaries + `--test-mode` so no real
provider dispatch occurs. Asserts wrapper exit code, dispatch-result
entry fields, and (for promotion paths) that the artifact bytes were
overwritten with the raw transcript content.
"""

from __future__ import annotations

import os  # used to inherit + extend env when invoking the wrapper
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"


GEMINI_VERDICT_OUTPUT = """---
id: f36-gemini-429-fixture
deliverable_id: f36-gemini-429-fixture
phase: B.1
role: adversarial
family: gemini
status: completed
---

# F36 fixture — Gemini 429 shape-gated recovery

## Summary
Throttled but recovered.

## Verdict
Approve

## Notes
Substantive verdict body. """ + ("Padding line. " * 80) + "\n"


def _stage_root(tmp: Path) -> Path:
    """Create a synthetic adopter root layout with framework symlink."""
    adopter = tmp / "adopter"
    (adopter / ".llm-dev").mkdir(parents=True)
    (adopter / ".llm-dev" / "config.yaml").write_text("framework_ref: v1.7.0\n")
    # Symlink the bundle as .llm-dev/framework so the wrapper resolves
    # repo_root to the adopter. F32 expects bundle.parent.parent ==
    # adopter; an explicit --adopter-root <adopter> overrides anyway.
    (adopter / ".llm-dev" / "framework").symlink_to(BUNDLE)
    (adopter / "review-board").mkdir(parents=True)
    return adopter


def _write_cli(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    path.chmod(0o755)


def _intent(
    artifact_root_rel: str,
    dispatch_id: str,
    family: str,
    artifact_path_rel: str,
    expected_cli: str = None,
    expected_provider: str = None,
) -> dict:
    expected_cli = expected_cli or family
    expected_provider = expected_provider or family
    return {
        "artifact_root": artifact_root_rel,
        "authoring_session_family": "codex",
        "dispatches": [
            {
                "dispatch_id": dispatch_id,
                "family": family,
                "role": "adversarial",
                "review_mode": "fixture",
                "expected_provider": expected_provider,
                "expected_cli": expected_cli,
                "expected_model": "auto",
                "expected_artifact": artifact_path_rel,
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "status": "pending",
            }
        ],
    }


def _read_entry(result_file: Path) -> dict:
    if not result_file.exists():
        return {}
    doc = yaml.safe_load(result_file.read_text()) or {}
    results = doc.get("results") or []
    return results[0] if results else {}


def _run_wrapper(
    adopter: Path,
    *,
    family: str,
    cli_bin: Path,
    prompt_file: Path,
    artifact_rel: str,
    intent_file: Path,
    result_file: Path,
    dispatch_id: str,
    env_extra: dict | None = None,
) -> subprocess.CompletedProcess:
    cmd = [
        "bash",
        str(DISPATCH),
        "--adopter-root", str(adopter),
        "--family", family,
        "--lens", "adversarial",
        "--prompt-file", str(prompt_file),
        "--model", "auto",
        "--dispatch-id", dispatch_id,
        "--artifact-path", artifact_rel,
        "--intent-file", str(intent_file),
        "--result-file", str(result_file),
        "--cli-binary", str(cli_bin),
        "--test-mode",
    ]
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        cmd,
        cwd=adopter,
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )


def _is_retired_direct_gemini(cp: subprocess.CompletedProcess) -> bool:
    output = (cp.stdout or "") + (cp.stderr or "")
    return cp.returncode == 64 and "gemini-cli-retired" in output


def case_gemini_429_recovered(tmp: Path, failures: list) -> None:
    """Direct Gemini stderr-429 path is retired before provider invocation."""
    adopter = _stage_root(tmp / "case1")
    cli = adopter / "bin" / "gemini"
    # Synthetic Gemini binary: print verdict to stdout, 429 marker to stderr.
    _write_cli(
        cli,
        "#!/bin/sh\n"
        "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
        + "python3 - <<'PY'\n"
        + "import sys\n"
        + "sys.stdout.write('''" + GEMINI_VERDICT_OUTPUT.replace("'", "\\'") + "''')\n"
        + "sys.stderr.write('Status 429: too many requests; retry in 30s\\n')\n"
        + "PY\n"
        + "exit 0\n"
    )
    prompt = adopter / "review-board" / "prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("fixture prompt\n")
    artifact_rel = "review-board/f36-gemini-429-fixture.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(_intent(
        "review-board", "f36-gemini-429", "gemini", artifact_rel,
    ), sort_keys=False))
    cp = _run_wrapper(
        adopter, family="gemini", cli_bin=cli,
        prompt_file=prompt, artifact_rel=artifact_rel,
        intent_file=intent_file, result_file=result_file,
        dispatch_id="f36-gemini-429",
    )
    entry = _read_entry(result_file)
    if not _is_retired_direct_gemini(cp) or entry:
        failures.append(
            "case1 (retired gemini 429 recovered): expected direct Gemini refusal before result write; "
            f"rc={cp.returncode} entry={entry!r}\n{cp.stderr}"
        )
        return
    print("  PASS case1 retired direct-gemini-429-recovered refuses before provider invocation")


def case_gemini_429_empty_fails(tmp: Path, failures: list) -> None:
    """Direct Gemini stderr-429 + empty stdout is retired before provider invocation."""
    adopter = _stage_root(tmp / "case2")
    cli = adopter / "bin" / "gemini"
    _write_cli(
        cli,
        "#!/bin/sh\n"
        "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
        "echo 'Status 429: rate limit exceeded' >&2\n"
        "exit 0\n",
    )
    prompt = adopter / "review-board" / "prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("fixture prompt\n")
    artifact_rel = "review-board/f36-gemini-429-empty.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(_intent(
        "review-board", "f36-gemini-429-empty", "gemini", artifact_rel,
    ), sort_keys=False))
    cp = _run_wrapper(
        adopter, family="gemini", cli_bin=cli,
        prompt_file=prompt, artifact_rel=artifact_rel,
        intent_file=intent_file, result_file=result_file,
        dispatch_id="f36-gemini-429-empty",
    )
    entry = _read_entry(result_file)
    if not _is_retired_direct_gemini(cp) or entry:
        failures.append(
            "case2 (retired gemini 429 empty): expected direct Gemini refusal before result write; "
            f"rc={cp.returncode} entry={entry!r}\n{cp.stderr}"
        )
        return
    print("  PASS case2 retired direct-gemini-429-empty refuses before provider invocation")


def case_codex_promotion_happy(tmp: Path, failures: list) -> None:
    """Codex artifact is summary stub, raw stdout is verdict-shaped → promotion."""
    adopter = _stage_root(tmp / "case3")
    cli = adopter / "bin" / "codex"
    # Synthetic Codex CLI: writes a summary stub to --output-last-message,
    # but emits verdict-shaped content to stdout (the "raw transcript").
    # The wrapper should promote the raw stdout to the artifact path.
    verdict_content = """---
id: f36-codex-promotion
deliverable_id: f36-codex-promotion
phase: B.1
role: adversarial
family: codex
status: completed
---

# F36 codex raw-transcript promotion

## Verdict
Approve

## Notes
""" + ("Detailed reasoning. " * 80) + "\n"
    # Synthetic Codex CLI: writes a summary stub to the artifact path
    # (received via F36_FIXTURE_ARTIFACT env var so the fixture isn't
    # tied to --output-last-message argv parsing) and emits the
    # verdict-shaped content to stdout. Mirrors the failure mode where
    # the worker writes a "I wrote it to X" stub but the verdict is in
    # the raw transcript — the promotion path should recover the
    # verdict.
    _write_cli(
        cli,
        "#!/bin/sh\n"
        "if [ \"$1\" = \"--version\" ]; then echo 'codex fixture'; exit 0; fi\n"
        "if [ -n \"$F36_FIXTURE_ARTIFACT\" ]; then\n"
        "  printf 'I wrote the verdict to %s.\\n' \"$F36_FIXTURE_ARTIFACT\" > \"$F36_FIXTURE_ARTIFACT\"\n"
        "fi\n"
        + "python3 - <<'PY'\n"
        + "import sys\n"
        + "sys.stdout.write('''" + verdict_content.replace("'", "\\'") + "''')\n"
        + "PY\n"
        + "exit 0\n"
    )
    prompt = adopter / "review-board" / "prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("fixture prompt\n")
    artifact_rel = "review-board/f36-codex-promotion.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(_intent(
        "review-board", "f36-codex-promotion", "codex", artifact_rel,
    ), sort_keys=False))
    cp = _run_wrapper(
        adopter, family="codex", cli_bin=cli,
        prompt_file=prompt, artifact_rel=artifact_rel,
        intent_file=intent_file, result_file=result_file,
        dispatch_id="f36-codex-promotion",
        env_extra={"F36_FIXTURE_ARTIFACT": str(adopter / artifact_rel)},
    )
    entry = _read_entry(result_file)
    if cp.returncode != 0:
        failures.append(f"case3 (codex promotion happy): expected wrapper exit 0; got {cp.returncode}\n{cp.stderr}")
        return
    if entry.get("status") != "completed":
        failures.append(f"case3: expected status=completed after promotion; got {entry.get('status')!r}")
        return
    if entry.get("artifact_source") != "raw_transcript_promoted":
        failures.append(f"case3: expected artifact_source=raw_transcript_promoted; got {entry.get('artifact_source')!r}")
        return
    if not entry.get("raw_transcript_sha256"):
        failures.append("case3: expected raw_transcript_sha256 to be populated")
        return
    if not entry.get("promoted_artifact_sha256"):
        failures.append("case3: expected promoted_artifact_sha256 to be populated")
        return
    if not (entry.get("recovery_caveat") or "").startswith("raw_transcript_promoted:"):
        failures.append(f"case3: expected recovery_caveat to start with raw_transcript_promoted:; got {entry.get('recovery_caveat')!r}")
        return
    # The artifact on disk should now contain the verdict (not the stub).
    artifact_text = (adopter / artifact_rel).read_text()
    if "I wrote the verdict to" in artifact_text:
        failures.append("case3: artifact still contains summary stub after promotion")
        return
    if "## Verdict" not in artifact_text:
        failures.append("case3: artifact missing `## Verdict` heading after promotion")
        return
    print("  PASS case3 codex-promotion-happy (summary stub artifact + verdict-shaped raw → promotion)")


def case_codex_promotion_fail_closed(tmp: Path, failures: list) -> None:
    """Codex artifact is summary stub AND raw stdout is meta-commentary → fails."""
    adopter = _stage_root(tmp / "case4")
    cli = adopter / "bin" / "codex"
    # Synthetic Codex: artifact summary stub, raw stdout is also non-verdict.
    # Synthetic Codex CLI: writes a summary stub to the artifact path
    # AND emits non-verdict meta-commentary to stdout (no promotable
    # raw content). The wrapper must reject closed.
    _write_cli(
        cli,
        "#!/bin/sh\n"
        "if [ \"$1\" = \"--version\" ]; then echo 'codex fixture'; exit 0; fi\n"
        "if [ -n \"$F36_FIXTURE_ARTIFACT\" ]; then\n"
        "  printf 'I wrote the verdict to %s.\\n' \"$F36_FIXTURE_ARTIFACT\" > \"$F36_FIXTURE_ARTIFACT\"\n"
        "fi\n"
        "echo 'I will now compose the review.'\n"
        "echo 'OK, done. The artifact has been written to the path you specified.'\n"
        "exit 0\n",
    )
    prompt = adopter / "review-board" / "prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("fixture prompt\n")
    artifact_rel = "review-board/f36-codex-fail.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(_intent(
        "review-board", "f36-codex-fail", "codex", artifact_rel,
    ), sort_keys=False))
    cp = _run_wrapper(
        adopter, family="codex", cli_bin=cli,
        prompt_file=prompt, artifact_rel=artifact_rel,
        intent_file=intent_file, result_file=result_file,
        dispatch_id="f36-codex-fail",
        env_extra={"F36_FIXTURE_ARTIFACT": str(adopter / artifact_rel)},
    )
    entry = _read_entry(result_file)
    if cp.returncode == 0:
        failures.append(f"case4 (codex promotion fail-closed): expected wrapper exit nonzero; got 0\n{cp.stderr}")
        return
    if entry.get("status") not in {"failed", "shape_invalid"}:
        failures.append(f"case4: expected status=failed/shape_invalid; got {entry.get('status')!r}")
        return
    if entry.get("artifact_source") == "raw_transcript_promoted":
        failures.append("case4: artifact_source must NOT be raw_transcript_promoted when raw is non-verdict")
        return
    if entry.get("raw_transcript_sha256"):
        failures.append(f"case4: raw_transcript_sha256 must be absent on fail-closed; got {entry.get('raw_transcript_sha256')!r}")
        return
    # Artifact at disk should still contain the original stub (no
    # verdict-shaped overwrite by the wrapper). The CLI wrote the stub
    # itself; the wrapper leaves it untouched on fail-closed.
    artifact_disk = adopter / artifact_rel
    if artifact_disk.exists():
        artifact_text = artifact_disk.read_text()
        if "## Verdict" in artifact_text:
            failures.append("case4: wrapper wrote a verdict-shaped artifact despite fail-closed expectation")
            return
    print("  PASS case4 codex-promotion-fail-closed (summary stub + non-verdict raw → fail, no write)")


SPLIT_FENCED_STDOUT = """I read the diff and the fixtures. Quoting what the tool printed:

---
id: f36-split-fenced-body
deliverable_id: f36-split-fenced-body
phase: B.1
role: adversarial
family: codex
status: completed
---

```markdown
# Quoted tool result
## Verdict
Concur
```

The fenced text above is tool output, not my verdict. """ + ("Padding line. " * 80) + "\n"


def case_split_fenced_body_not_promoted(tmp: Path, failures: list) -> None:
    """Issue #217 ROUND-2 finding P1-A — THE SPLIT-FENCE NEGATIVE, END TO END.

    A raw transcript carrying legitimate TOP-LEVEL F35 frontmatter whose only
    H1, `## Verdict` heading and bare verdict word live INSIDE a ```markdown
    fence holding quoted tool output must NOT be promoted.

    This is the exact input the maintainer falsification re-review used to
    falsify the round-1 invariant. Against the pre-correction head the
    production wrapper returned:

        wrapper exit=0
        status=completed
        artifact_source=raw_transcript_promoted

    and persisted the fenced tool dump at the artifact path as the reviewer's
    verdict. Round 1 masked only the candidate BOUNDARY in
    extract_final_verdict_document; classify_verdict_shape's own heading and
    verdict scans were fence-unaware, so the split document satisfied F35.

    NON-VACUITY: this case exercises the SHIPPED wrapper path, not the library
    API. Revert the fence awareness in classify_verdict_shape and the wrapper
    promotes again with exit 0, and every assertion below fails. It is the
    wrapper twin of `issue-217-r2-split-frontmatter-fenced-body` in
    examples/verdict-shape-predicate-fixture.py, which additionally asserts
    that the pre-correction scans ACCEPTED this document.
    """
    adopter = _stage_root(tmp / "case5")
    cli = adopter / "bin" / "codex"
    _write_cli(
        cli,
        "#!/bin/sh\n"
        "if [ \"$1\" = \"--version\" ]; then echo 'codex fixture'; exit 0; fi\n"
        "if [ -n \"$F36_FIXTURE_ARTIFACT\" ]; then\n"
        "  printf 'I wrote the verdict to %s.\\n' \"$F36_FIXTURE_ARTIFACT\" > \"$F36_FIXTURE_ARTIFACT\"\n"
        "fi\n"
        + "python3 - <<'PY'\n"
        + "import sys\n"
        + "sys.stdout.write('''" + SPLIT_FENCED_STDOUT.replace("'", "\\'") + "''')\n"
        + "PY\n"
        + "exit 0\n"
    )
    prompt = adopter / "review-board" / "prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("fixture prompt\n")
    artifact_rel = "review-board/f36-split-fenced-body.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(_intent(
        "review-board", "f36-split-fenced-body", "codex", artifact_rel,
    ), sort_keys=False))
    cp = _run_wrapper(
        adopter, family="codex", cli_bin=cli,
        prompt_file=prompt, artifact_rel=artifact_rel,
        intent_file=intent_file, result_file=result_file,
        dispatch_id="f36-split-fenced-body",
        env_extra={"F36_FIXTURE_ARTIFACT": str(adopter / artifact_rel)},
    )
    entry = _read_entry(result_file)
    if cp.returncode == 0:
        failures.append(
            "case5 (split-fence promotion): expected wrapper exit nonzero; got 0 — "
            f"a fenced tool dump was promoted as the verdict\n    entry={entry!r}"
        )
        return
    if entry.get("artifact_source") == "raw_transcript_promoted":
        failures.append(
            "case5: artifact_source must NOT be raw_transcript_promoted when the "
            "candidate's H1/`## Verdict`/verdict word are all inside a code fence"
        )
        return
    if entry.get("status") not in {"failed", "shape_invalid"}:
        failures.append(f"case5: expected status=failed/shape_invalid; got {entry.get('status')!r}")
        return
    if entry.get("raw_transcript_sha256"):
        failures.append(
            "case5: raw_transcript_sha256 must be absent on fail-closed; got "
            f"{entry.get('raw_transcript_sha256')!r}"
        )
        return
    artifact_disk = adopter / artifact_rel
    if artifact_disk.exists():
        artifact_text = artifact_disk.read_text()
        if "Quoted tool result" in artifact_text or "## Verdict" in artifact_text:
            failures.append(
                "case5: the fenced tool dump was persisted at the artifact path"
            )
            return
    print("  PASS case5 split-fence-not-promoted (top-level frontmatter + fenced verdict body → fail, no write)")


def main() -> int:
    failures: list = []
    with tempfile.TemporaryDirectory(prefix="f36-wrapper-integration-") as raw_tmp:
        tmp = Path(raw_tmp)
        case_gemini_429_recovered(tmp, failures)
        case_gemini_429_empty_fails(tmp, failures)
        case_codex_promotion_happy(tmp, failures)
        case_codex_promotion_fail_closed(tmp, failures)
        # Issue #217 round-2 finding P1-A — the split-fence negative, run
        # through the SHIPPED wrapper. See the case docstring.
        case_split_fenced_body_not_promoted(tmp, failures)
    if failures:
        print()
        print("F36 wrapper integration fixture: FAIL")
        for f in failures:
            print(f"  ↳ {f}")
        return 1
    print()
    print("F36 wrapper integration fixture: PASS — Gemini 429 shape-gated recovery + Codex/GPT raw-transcript promotion (happy + fail-closed) hold.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
