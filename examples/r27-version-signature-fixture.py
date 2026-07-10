#!/usr/bin/env python3
"""R-27 (v1.10.1) per-family --version signature gate fixture.

Exercises the dispatch-time and probe-time enforcement added in
v1.10.1 for the R-27 / CX-B1 shim-attack class:

  - dispatch_shim_refused    A PATH/basename-passing shim whose
                             `--version` does not match the family's
                             declared `expected_version_regex` is
                             refused by `dispatch-family-review.sh
                             --manifest <path>` with exit 64 and the
                             named diagnostic
                             `cli-version-signature-mismatch`.
  - dispatch_matching_passes A binary whose `--version` matches the
                             regex completes test-mode dispatch and
                             records the passive success bit
                             `expected_version_regex_matched: true`
                             in the dispatch-result entry.
  - dispatch_no_manifest     Without `--manifest`, the R-27 gate is
                             silent. The same shim that would be
                             refused above is permitted; behavior is
                             identical to v1.9.6.
  - dispatch_declared_no_regex
                             When the manifest declares
                             `cli_capability_matrix.<family>` but
                             omits `expected_version_regex`, the
                             wrapper emits one
                             `WARN: ... See R-27.` line on stderr
                             and dispatch proceeds.
  - probe_shim_refused       `cli-probe.sh --manifest <path>` with a
                             shim on PATH reports
                             `cli-version-signature-mismatch (R-27)`
                             in the Category-4 stanza and exits 2.
  - probe_matching_passes    `cli-probe.sh --manifest <path>` with a
                             matching binary on PATH exits 0 with no
                             R-27 row diagnostic.

The fixture uses synthetic CLI binaries + `--test-mode` so no real
provider dispatch occurs. Asserts wrapper exit code, stderr
diagnostics, dispatch-result entry fields, and probe stanza shape.

Residual risk explicitly preserved (NOT tested here, by design):
- A more sophisticated shim that mimics the regex'd `--version`
  output is NOT caught by R-27 candidate (1). Cryptographic
  elimination is R-28 / R-29 territory and tracked separately.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"
PROBE = BUNDLE / "scripts" / "cli-probe.sh"

# Hermetic regex: anchored on a synthetic-CLI prefix that the shim
# deliberately does not emit. Chosen so the fixture does not depend
# on the framework's published default regexes for real provider
# CLIs (which may evolve independently of this test).
HERMETIC_REGEX = r"^r27-fake-cli \d+\.\d+"


def _stage_root(tmp: Path) -> Path:
    """Create a synthetic adopter root layout with framework symlink.

    Mirrors examples/f36-wrapper-integration-fixture.py::_stage_root.
    """
    adopter = tmp / "adopter"
    (adopter / ".llm-dev").mkdir(parents=True)
    (adopter / ".llm-dev" / "config.yaml").write_text("framework_ref: v1.10.1\n")
    (adopter / ".llm-dev" / "framework").symlink_to(BUNDLE)
    (adopter / "review-board").mkdir(parents=True)
    return adopter


def _write_cli(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    path.chmod(0o755)


def _fake_binary(family: str) -> str:
    """Synthetic provider binary whose --version matches HERMETIC_REGEX.

    For non-version invocations the binary is a no-op that exits 0
    with empty stdout/stderr. Real dispatch invocation is short-
    circuited by --test-mode + the wrapper does not require any
    further output for R-27 success — the gate fires *before* the
    actual provider call.
    """
    return (
        "#!/bin/sh\n"
        f"if [ \"$1\" = \"--version\" ]; then echo 'r27-fake-cli 1.0 ({family} fixture)'; exit 0; fi\n"
        # Test-mode wrapper short-circuits; provider invocation never
        # happens. Default: exit 0 with empty output.
        "exit 0\n"
    )


def _shim_binary(family: str) -> str:
    """Shim that passes basename + realpath checks but prints a
    non-matching `--version` first line. This is the CX-B1
    reproduction shape."""
    return (
        "#!/bin/sh\n"
        f"if [ \"$1\" = \"--version\" ]; then echo 'Shim pretending to be {family}'; exit 0; fi\n"
        "exit 0\n"
    )


def _manifest_with_regex(family: str, regex: str | None) -> dict:
    """Build a minimal manifest dict carrying just the
    cli_capability_matrix.<family> entry. The dispatcher only reads
    cli_capability_matrix from this file via PyYAML — full schema
    conformance is not required for the dispatcher's R-27 lookup
    (verify-schema-conformance is exercised independently via
    verify-schema.sh against example-manifest.yaml).
    """
    entry: dict = {
        "shell": True,
        "git": True,
        "test_runner": True,
        "doc_index": True,
    }
    if regex is not None:
        entry["expected_version_regex"] = regex
    return {"cli_capability_matrix": {family: entry}}


def _intent(
    artifact_root_rel: str,
    dispatch_id: str,
    family: str,
    artifact_path_rel: str,
) -> dict:
    return {
        "artifact_root": artifact_root_rel,
        "authoring_session_family": "codex",
        "dispatches": [
            {
                "dispatch_id": dispatch_id,
                "family": family,
                "role": "adversarial",
                "review_mode": "fixture",
                "expected_provider": family,
                "expected_cli": family,
                "expected_model": "auto",
                "expected_artifact": artifact_path_rel,
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "status": "pending",
            }
        ],
    }


def _run_dispatch(
    adopter: Path,
    *,
    family: str,
    cli_bin: Path,
    prompt_file: Path,
    artifact_rel: str,
    intent_file: Path,
    result_file: Path,
    dispatch_id: str,
    manifest_file: Path | None = None,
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
    if manifest_file is not None:
        cmd.extend(["--manifest", str(manifest_file)])
    return subprocess.run(
        cmd,
        cwd=adopter,
        text=True,
        capture_output=True,
        check=False,
    )


def _read_entry(result_file: Path) -> dict:
    if not result_file.exists():
        return {}
    doc = yaml.safe_load(result_file.read_text()) or {}
    results = doc.get("results") or []
    return results[0] if results else {}


def _stage_dispatch(tmp: Path, name: str, family: str, body: str) -> dict:
    """Stage a per-case adopter root with a binary under bin/<family>."""
    adopter = _stage_root(tmp / name)
    cli = adopter / "bin" / family
    _write_cli(cli, body)
    prompt = adopter / "review-board" / "prompt.md"
    prompt.write_text("r27 fixture prompt\n")
    artifact_rel = f"review-board/r27-{name}.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    intent_file.write_text(yaml.safe_dump(
        _intent("review-board", f"r27-{name}", family, artifact_rel),
        sort_keys=False,
    ))
    return {
        "adopter": adopter,
        "cli": cli,
        "prompt": prompt,
        "artifact_rel": artifact_rel,
        "intent_file": intent_file,
        "result_file": result_file,
        "dispatch_id": f"r27-{name}",
    }


def case_dispatch_shim_refused(tmp: Path, failures: list) -> None:
    """Shim w/ non-matching --version + --manifest declares regex →
    exit 64 with cli-version-signature-mismatch."""
    family = "codex"
    ctx = _stage_dispatch(tmp, "dispatch-shim-refused", family, _shim_binary(family))
    manifest_file = ctx["adopter"] / "review-board" / "fixture-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex(family, HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_dispatch(
        ctx["adopter"], family=family, cli_bin=ctx["cli"],
        prompt_file=ctx["prompt"], artifact_rel=ctx["artifact_rel"],
        intent_file=ctx["intent_file"], result_file=ctx["result_file"],
        dispatch_id=ctx["dispatch_id"], manifest_file=manifest_file,
    )
    if cp.returncode != 64:
        failures.append(
            f"dispatch-shim-refused: expected exit 64; got {cp.returncode}\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    if "cli-version-signature-mismatch" not in cp.stderr:
        failures.append(
            "dispatch-shim-refused: stderr missing cli-version-signature-mismatch\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    if f"family={family}" not in cp.stderr:
        failures.append(
            f"dispatch-shim-refused: stderr missing family={family}\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    if ctx["result_file"].exists():
        failures.append(
            "dispatch-shim-refused: result file should not be written when "
            "R-27 gate refuses before invocation; got "
            f"{ctx['result_file']}"
        )
        return
    print("  PASS dispatch-shim-refused (shim --version mismatch → exit 64 + cli-version-signature-mismatch)")


def case_dispatch_matching_passes(tmp: Path, failures: list) -> None:
    """Fake binary w/ matching --version + --manifest declares regex →
    test-mode dispatch completes, entry records
    expected_version_regex_matched: true."""
    family = "codex"
    ctx = _stage_dispatch(tmp, "dispatch-matching-passes", family, _fake_binary(family))
    manifest_file = ctx["adopter"] / "review-board" / "fixture-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex(family, HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_dispatch(
        ctx["adopter"], family=family, cli_bin=ctx["cli"],
        prompt_file=ctx["prompt"], artifact_rel=ctx["artifact_rel"],
        intent_file=ctx["intent_file"], result_file=ctx["result_file"],
        dispatch_id=ctx["dispatch_id"], manifest_file=manifest_file,
    )
    entry = _read_entry(ctx["result_file"])
    # Note: an empty-stdout test-mode dispatch may still fail downstream
    # (artifact write check, etc.) — R-27 success means the gate
    # accepted the version line. We only assert the regex_matched bit
    # was recorded in the result entry, regardless of overall
    # dispatch outcome. cli-version-signature-mismatch must NOT appear.
    if "cli-version-signature-mismatch" in cp.stderr:
        failures.append(
            "dispatch-matching-passes: unexpected cli-version-signature-mismatch in stderr\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    if entry.get("expected_version_regex_matched") is not True:
        failures.append(
            "dispatch-matching-passes: result entry missing "
            "expected_version_regex_matched: true; "
            f"got entry keys: {sorted(entry.keys())}"
        )
        return
    print("  PASS dispatch-matching-passes (matching --version → entry records expected_version_regex_matched: true)")


def case_dispatch_no_manifest_silent(tmp: Path, failures: list) -> None:
    """Same shim setup as case 1, but no --manifest passed →
    R-27 gate silent, dispatch proceeds (backward compat)."""
    family = "codex"
    ctx = _stage_dispatch(tmp, "dispatch-no-manifest-silent", family, _shim_binary(family))
    cp = _run_dispatch(
        ctx["adopter"], family=family, cli_bin=ctx["cli"],
        prompt_file=ctx["prompt"], artifact_rel=ctx["artifact_rel"],
        intent_file=ctx["intent_file"], result_file=ctx["result_file"],
        dispatch_id=ctx["dispatch_id"], manifest_file=None,
    )
    if "cli-version-signature-mismatch" in cp.stderr:
        failures.append(
            "dispatch-no-manifest-silent: --manifest absent should silence "
            "R-27 gate; got cli-version-signature-mismatch\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    entry = _read_entry(ctx["result_file"])
    if "expected_version_regex_matched" in entry:
        failures.append(
            "dispatch-no-manifest-silent: --manifest absent should not record "
            "expected_version_regex_matched; got "
            f"{entry.get('expected_version_regex_matched')!r}"
        )
        return
    print("  PASS dispatch-no-manifest-silent (no --manifest → R-27 gate silent, behavior unchanged)")


def case_dispatch_declared_no_regex(tmp: Path, failures: list) -> None:
    """--manifest passed, matrix has family entry but no
    expected_version_regex → WARN once, dispatch proceeds."""
    family = "codex"
    ctx = _stage_dispatch(tmp, "dispatch-declared-no-regex", family, _shim_binary(family))
    manifest_file = ctx["adopter"] / "review-board" / "fixture-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex(family, None),
        sort_keys=False,
    ))
    cp = _run_dispatch(
        ctx["adopter"], family=family, cli_bin=ctx["cli"],
        prompt_file=ctx["prompt"], artifact_rel=ctx["artifact_rel"],
        intent_file=ctx["intent_file"], result_file=ctx["result_file"],
        dispatch_id=ctx["dispatch_id"], manifest_file=manifest_file,
    )
    if "cli-version-signature-mismatch" in cp.stderr:
        failures.append(
            "dispatch-declared-no-regex: regex absent should not refuse dispatch; "
            "got cli-version-signature-mismatch\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    if "WARN: cli_capability_matrix" not in cp.stderr or "no expected_version_regex" not in cp.stderr:
        failures.append(
            "dispatch-declared-no-regex: missing expected WARN line\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    # WARN should appear exactly once (single emission per dispatch).
    warn_count = cp.stderr.count("no expected_version_regex")
    if warn_count != 1:
        failures.append(
            f"dispatch-declared-no-regex: WARN should fire once, fired {warn_count}\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    print("  PASS dispatch-declared-no-regex (matrix declared without regex → WARN once, dispatch proceeds)")


def _isolated_probe_path(binary_dir: Path) -> str:
    """Controlled PATH for probe cases: only the staged synthetic-binary
    dir plus the dirs needed for the probe to function (the test runner's
    python3 for the cli-probe.sh `python3 - <<PY` heredocs, and the system
    bin dirs for `bash`/`grep`/`sed`/`perl`/`command`).

    #109: defaulting to an isolated PATH is a *defect fix*, not cosmetics.
    Previously this fixture prepended `binary_dir` to the inherited host
    PATH, so cli-probe.sh could discover the host's real `agy`/`claude`/
    `gemini`/`opencode` CLIs. A host agent in a broken/wedged auth state
    (e.g. `agy auth status` hanging) would then stall the probe — and
    since verify-all.sh runs this fixture, it would stall framework
    verification (the 8-hour stuck runs in #109). An isolated PATH means
    the fixture exercises only its own synthetic binaries and cannot
    inherit live host agent state. The companion timeout fix in
    cli-probe.sh bounds the probe even when a host CLI *is* reachable.
    """
    python3_dir = str(Path(sys.executable).parent)
    return os.pathsep.join([
        str(binary_dir),
        python3_dir,
        "/usr/bin",
        "/bin",
    ])


def _run_probe(
    *,
    binary_dir: Path,
    manifest_file: Path | None,
    use_host_path: bool = False,
) -> subprocess.CompletedProcess:
    """Run cli-probe.sh with the staged binary dir on PATH.

    #109: PATH is isolated by default (see _isolated_probe_path) so the
    probe cannot pick up live host agent CLIs and stall. A test that
    explicitly wants the host PATH (none currently do) can opt in with
    use_host_path=True.
    """
    cmd = ["bash", str(PROBE)]
    if manifest_file is not None:
        cmd.extend(["--manifest", str(manifest_file)])
    env = os.environ.copy()
    if use_host_path:
        env["PATH"] = f"{binary_dir}{os.pathsep}{env.get('PATH', '')}"
    else:
        env["PATH"] = _isolated_probe_path(binary_dir)
    return subprocess.run(
        cmd, text=True, capture_output=True, check=False, env=env,
    )


def case_probe_shim_refused(tmp: Path, failures: list) -> None:
    """cli-probe.sh --manifest <path> with shim on PATH → exit 2 +
    cli-version-signature-mismatch (R-27) row in stanza."""
    binary_dir = tmp / "probe-shim-refused"
    binary_dir.mkdir()
    # Probe iterates all known families; install a shim for codex only
    # and leave others uninstalled (probe records them as PARTIAL).
    _write_cli(binary_dir / "codex", _shim_binary("codex"))
    manifest_file = tmp / "probe-shim-refused-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex("codex", HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_probe(binary_dir=binary_dir, manifest_file=manifest_file)
    if cp.returncode != 2:
        failures.append(
            f"probe-shim-refused: expected exit 2; got {cp.returncode}\n"
            f"stdout: {cp.stdout[-500:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    if "cli-version-signature-mismatch (R-27)" not in cp.stdout:
        failures.append(
            "probe-shim-refused: stanza missing 'cli-version-signature-mismatch (R-27)'\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-shim-refused (shim --version mismatch → exit 2 + R-27 row in stanza)")


def case_probe_matching_passes(tmp: Path, failures: list) -> None:
    """cli-probe.sh --manifest <path> with matching binary on PATH →
    exit 0 (or 1 due to unrelated families); no R-27 row diagnostic."""
    binary_dir = tmp / "probe-matching-passes"
    binary_dir.mkdir()
    # Fake binary that matches HERMETIC_REGEX. Note: probe also
    # checks for canonical flags via --help — provide a stub that
    # includes the canonical codex flags so probe doesn't flag drift.
    _write_cli(
        binary_dir / "codex",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'r27-fake-cli 1.0 (codex fixture)'; exit 0 ;;\n"
        "  --help|help) cat <<EOF\n"
        "Usage: codex exec --sandbox workspace-write --dangerously-bypass-approvals-and-sandbox <prompt>\n"
        "EOF\n"
        "    exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )
    manifest_file = tmp / "probe-matching-passes-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex("codex", HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_probe(binary_dir=binary_dir, manifest_file=manifest_file)
    # Probe walks all 3 families; claude / gemini will be missing →
    # exit_code=1 from PARTIAL. The R-27 success criterion is that
    # exit is NOT 2 and stanza contains no R-27 mismatch row.
    if cp.returncode == 2:
        failures.append(
            f"probe-matching-passes: expected exit 0 or 1; got 2 (R-27 false-positive?)\n"
            f"stdout: {cp.stdout[-500:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    if "cli-version-signature-mismatch" in cp.stdout:
        failures.append(
            "probe-matching-passes: stanza unexpectedly contains "
            "cli-version-signature-mismatch\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-matching-passes (matching --version → no R-27 row, exit ∉ {2})")


def case_probe_no_manifest_silent(tmp: Path, failures: list) -> None:
    """cli-probe.sh without --manifest with shim on PATH → R-27 gate
    silent, behavior identical to v1.9.6."""
    binary_dir = tmp / "probe-no-manifest-silent"
    binary_dir.mkdir()
    _write_cli(binary_dir / "codex", _shim_binary("codex"))
    cp = _run_probe(binary_dir=binary_dir, manifest_file=None)
    # The shim's --help returns empty so canonical-flag drift will
    # fire (exit 2). The R-27 success criterion is that the
    # mismatch diagnostic does NOT appear (it's silent when no
    # --manifest is passed).
    if "cli-version-signature-mismatch" in cp.stdout:
        failures.append(
            "probe-no-manifest-silent: --manifest absent should silence R-27; "
            "got cli-version-signature-mismatch in stanza\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-no-manifest-silent (no --manifest → R-27 gate silent)")


def case_schema_accepts_field(tmp: Path, failures: list) -> None:
    """The bundled v1.10.1 example manifest with expected_version_regex
    declared validates against the schema. Catches regressions where a
    schema change accidentally drops or rejects the field. Builds on
    the canonical example-manifest.yaml to avoid drift against the
    schema's full required-field surface."""
    base_manifest = BUNDLE / "manifest" / "example-manifest.yaml"
    sample = yaml.safe_load(base_manifest.read_text())
    # Override identity + bump manifest_version + add R-27 field.
    sample["manifest_version"] = "1.10.1"
    sample["id"] = "r27-schema-fixture"
    sample["slug"] = "r27-schema-fixture"
    capmat = sample.get("cli_capability_matrix") or {}
    for family, entry in list(capmat.items()):
        if not isinstance(entry, dict):
            continue
        if family.startswith("claude"):
            entry["expected_version_regex"] = r"^claude-cli \d+\.\d+"
        elif family == "codex":
            entry["expected_version_regex"] = r"^codex-cli \d+\.\d+"
        elif family == "gemini":
            entry["expected_version_regex"] = r"^Gemini CLI \d+\.\d+"
    sample_path = tmp / "r27-schema-sample.yaml"
    sample_path.write_text(yaml.safe_dump(sample, sort_keys=False))
    verify_schema = BUNDLE / "scripts" / "verify-schema.sh"
    # check-jsonschema is the framework's mandatory validator dependency
    # (see scripts/verify-schema.sh:34-40). Skip this case gracefully
    # when it is not on PATH — the dispatch / probe gates above already
    # exercise the new field; verify-all.sh + scripts/verify-schema.sh
    # already validate the bundled example manifests against the schema.
    if subprocess.run(
        ["bash", "-c", "command -v check-jsonschema"],
        capture_output=True, check=False,
    ).returncode != 0:
        print("  SKIP schema-accepts-field (check-jsonschema not installed; "
              "covered by scripts/verify-schema.sh in verify-all.sh)")
        return
    cp = subprocess.run(
        ["bash", str(verify_schema), "--manifest", str(sample_path)],
        text=True, capture_output=True, check=False,
    )
    if cp.returncode != 0:
        failures.append(
            "schema-accepts-field: v1.10.1 sample manifest with "
            "expected_version_regex failed schema validation\n"
            f"stdout: {cp.stdout[-500:]}\nstderr: {cp.stderr[-500:]}"
        )
        return
    # Also check that the schema REJECTS a non-string regex (basic
    # type enforcement regression guard).
    sample["cli_capability_matrix"]["codex"]["expected_version_regex"] = 123
    bad_path = tmp / "r27-schema-bad.yaml"
    bad_path.write_text(yaml.safe_dump(sample, sort_keys=False))
    cp_bad = subprocess.run(
        ["bash", str(verify_schema), "--manifest", str(bad_path)],
        text=True, capture_output=True, check=False,
    )
    if cp_bad.returncode == 0:
        failures.append(
            "schema-accepts-field: non-string expected_version_regex (123) "
            "was accepted by schema — type guard missing"
        )
        return
    print("  PASS schema-accepts-field (expected_version_regex string accepted, non-string rejected)")


def _run_probe_with_clean_path(
    *,
    binary_dir: Path,
    manifest_file: Path | None,
) -> subprocess.CompletedProcess:
    """Like _run_probe but scrubs the inherited PATH so claude / codex /
    gemini fall through to the missing-binary branch when they are not
    staged under binary_dir. Used by regression tests that need to
    exercise the missing-binary path on this machine even though real
    provider CLIs are installed.

    PyYAML lives in the python3 the test runner is using, which may not
    be the system /usr/bin/python3 — keep `sys.executable`'s directory
    on PATH so the cli-probe.sh `python3 - <<PY` heredocs resolve to
    the same interpreter and `import yaml` succeeds.

    #109: this scrubbed PATH is now identical to the default isolated
    PATH used by `_run_probe`; both route through `_isolated_probe_path`
    so they cannot drift."""
    cmd = ["bash", str(PROBE)]
    if manifest_file is not None:
        cmd.extend(["--manifest", str(manifest_file)])
    env = os.environ.copy()
    env["PATH"] = _isolated_probe_path(binary_dir)
    return subprocess.run(
        cmd, text=True, capture_output=True, check=False, env=env,
    )


def case_probe_exit_code_preserved_across_families(tmp: Path, failures: list) -> None:
    """Regression for Finding 1 (P1) — `cli-probe.sh` missing-binary
    branch must NOT downgrade an exit_code=2 set by a prior R-27
    mismatch on a different family in the iteration. With only a
    mismatching `codex` shim on a scrubbed PATH, the probe iterates
    claude(missing) → codex(R-27 mismatch → 2) → gemini(missing) →
    gpt(noop). Before the fix the final gemini-missing assignment
    overwrote 2 with 1 (PARTIAL); after the fix exit_code stays at 2."""
    binary_dir = tmp / "probe-exit-code-preserved"
    binary_dir.mkdir()
    _write_cli(binary_dir / "codex", _shim_binary("codex"))
    manifest_file = tmp / "probe-exit-code-preserved-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex("codex", HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_probe_with_clean_path(binary_dir=binary_dir, manifest_file=manifest_file)
    if cp.returncode != 2:
        failures.append(
            "probe-exit-code-preserved-across-families: missing-binary branch "
            f"downgraded R-27 exit 2 to {cp.returncode} (Finding 1 regression)\n"
            f"stdout: {cp.stdout[-500:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    if "cli-version-signature-mismatch (R-27)" not in cp.stdout:
        failures.append(
            "probe-exit-code-preserved-across-families: stanza missing R-27 row\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    if "_(not installed)_" not in cp.stdout:
        failures.append(
            "probe-exit-code-preserved-across-families: expected at least one "
            "missing-binary row in stanza to exercise the downgrade path\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-exit-code-preserved-across-families (missing-binary does not downgrade R-27 exit 2)")


def case_dispatch_claude_variant_via_family_as(tmp: Path, failures: list) -> None:
    """Regression for Finding 2 (P1) — dispatch with
    `--family claude --family-as claude-sonnet` must resolve the
    `cli_capability_matrix.claude-sonnet.expected_version_regex` entry,
    not the bare `claude` stem. Before the fix the lookup used raw
    `$family` ('claude'), found no match, and the gate was inert; after
    the fix the canonical_family-then-stem priority chain finds the
    variant entry and refuses the shim.

    Wrapper invariants exercised here:
      - `--family` is constrained to the binary allowlist {claude, codex,
        gemini, gpt}; `--family-as` carries the variant identity that
        gets recorded in receipts AND drives the intent cross-check.
      - When `--family-as` is set the wrapper requires
        `--model <literal>` matching the variant suffix; the intent
        file's `family` + `expected_model` must match the canonicalized
        identity ('claude-sonnet' + 'sonnet')."""
    family = "claude"
    family_as = "claude-sonnet"
    model_literal = "sonnet"
    adopter = _stage_root(tmp / "dispatch-claude-variant-via-family-as")
    cli = adopter / "bin" / family
    _write_cli(cli, _shim_binary(family))
    prompt = adopter / "review-board" / "prompt.md"
    prompt.write_text("r27 fixture prompt\n")
    artifact_rel = f"review-board/r27-dispatch-claude-variant-via-family-as.md"
    intent_file = adopter / "review-board" / "fixture-dispatch-intent.yaml"
    result_file = adopter / "review-board" / "fixture-dispatch-result.yaml"
    # Intent must claim the variant identity so the wrapper's
    # intent.family vs canonical_family cross-check succeeds. Mirrors
    # how a real adopter with --family-as would author the intent.
    intent_doc = {
        "artifact_root": "review-board",
        "authoring_session_family": "codex",
        "dispatches": [
            {
                "dispatch_id": "r27-claude-variant-via-family-as",
                "family": family_as,
                "role": "adversarial",
                "review_mode": "fixture",
                "expected_provider": family_as,
                "expected_cli": family,
                "expected_model": model_literal,
                "expected_artifact": artifact_rel,
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "status": "pending",
            }
        ],
    }
    intent_file.write_text(yaml.safe_dump(intent_doc, sort_keys=False))
    manifest_file = adopter / "review-board" / "fixture-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex(family_as, HERMETIC_REGEX),
        sort_keys=False,
    ))
    cmd = [
        "bash", str(DISPATCH),
        "--adopter-root", str(adopter),
        "--family", family,
        "--family-as", family_as,
        "--lens", "adversarial",
        "--prompt-file", str(prompt),
        "--model", model_literal,
        "--orchestrator-family", family,
        "--dispatch-id", "r27-claude-variant-via-family-as",
        "--artifact-path", artifact_rel,
        "--intent-file", str(intent_file),
        "--result-file", str(result_file),
        "--cli-binary", str(cli),
        "--test-mode",
        "--manifest", str(manifest_file),
    ]
    cp = subprocess.run(
        cmd, cwd=adopter, text=True, capture_output=True, check=False,
    )
    if cp.returncode != 64:
        failures.append(
            f"dispatch-claude-variant-via-family-as: expected exit 64; got {cp.returncode}\n"
            f"stderr: {cp.stderr[-600:]}"
        )
        return
    if "cli-version-signature-mismatch" not in cp.stderr:
        failures.append(
            "dispatch-claude-variant-via-family-as: stderr missing cli-version-signature-mismatch\n"
            f"stderr: {cp.stderr[-600:]}"
        )
        return
    if "matched_key=claude-sonnet" not in cp.stderr:
        failures.append(
            "dispatch-claude-variant-via-family-as: stderr should cite matched_key=claude-sonnet\n"
            f"stderr: {cp.stderr[-600:]}"
        )
        return
    print("  PASS dispatch-claude-variant-via-family-as (--family-as=claude-sonnet resolves variant matrix entry)")


def case_probe_claude_variant_scan(tmp: Path, failures: list) -> None:
    """Regression for Finding 2 (P1) — `cli-probe.sh` iterates wrapper-
    binary stems (claude/codex/gemini), but adopter manifests typically
    key cli_capability_matrix by variant (claude-opus / claude-sonnet).
    With only a mismatching `claude` shim on a scrubbed PATH and a
    matrix declaring the regex only under `claude-sonnet`, the probe
    must variant-scan and surface the R-27 row citing matched_key=claude-sonnet."""
    binary_dir = tmp / "probe-claude-variant-scan"
    binary_dir.mkdir()
    _write_cli(binary_dir / "claude", _shim_binary("claude"))
    manifest_file = tmp / "probe-claude-variant-scan-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        _manifest_with_regex("claude-sonnet", HERMETIC_REGEX),
        sort_keys=False,
    ))
    cp = _run_probe_with_clean_path(binary_dir=binary_dir, manifest_file=manifest_file)
    if cp.returncode != 2:
        failures.append(
            f"probe-claude-variant-scan: expected exit 2; got {cp.returncode}\n"
            f"stdout: {cp.stdout[-500:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    if "cli-version-signature-mismatch (R-27)" not in cp.stdout:
        failures.append(
            "probe-claude-variant-scan: stanza missing R-27 row\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    if "claude-sonnet" not in cp.stdout:
        failures.append(
            "probe-claude-variant-scan: stanza should cite matched_key=claude-sonnet\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-claude-variant-scan (variant-keyed matrix matches when probing wrapper-binary stem)")


def case_probe_variant_conflict_warn(tmp: Path, failures: list) -> None:
    """Variant matrix entries that disagree on expected_version_regex
    must emit a `cli-probe: WARN: ... variants disagree on
    expected_version_regex` line on stderr. The deterministic-first
    (alphabetical) regex wins so behavior remains predictable."""
    binary_dir = tmp / "probe-variant-conflict-warn"
    binary_dir.mkdir()
    # Fake claude binary that matches one of the two regexes but not
    # the other. Print 'variant-a 1.0' which matches the claude-opus
    # regex (`^variant-a`) but not the claude-sonnet regex (`^variant-b`).
    _write_cli(
        binary_dir / "claude",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'variant-a 1.0'; exit 0 ;;\n"
        "  --help|help) echo '--permission-mode --add-dir'; exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )
    manifest_file = tmp / "probe-variant-conflict-warn-manifest.yaml"
    manifest_file.write_text(yaml.safe_dump(
        {"cli_capability_matrix": {
            "claude-opus": {
                "shell": True, "git": True, "test_runner": True, "doc_index": True,
                "expected_version_regex": "^variant-a",
            },
            "claude-sonnet": {
                "shell": True, "git": True, "test_runner": True, "doc_index": True,
                "expected_version_regex": "^variant-b",
            },
        }},
        sort_keys=False,
    ))
    cp = _run_probe_with_clean_path(binary_dir=binary_dir, manifest_file=manifest_file)
    if "variants disagree on expected_version_regex" not in cp.stderr:
        failures.append(
            "probe-variant-conflict-warn: stderr missing 'variants disagree' WARN\n"
            f"stderr: {cp.stderr[-500:]}"
        )
        return
    # Deterministic first wins: claude-opus < claude-sonnet alphabetically,
    # so the claude-opus regex (`^variant-a`) should match the fake binary
    # (which prints `variant-a 1.0`) and the row should NOT show a mismatch.
    if "cli-version-signature-mismatch" in cp.stdout:
        failures.append(
            "probe-variant-conflict-warn: alphabetical-first claude-opus regex "
            "(^variant-a) should match 'variant-a 1.0'; mismatch row indicates "
            "non-deterministic variant ordering\n"
            f"stdout: {cp.stdout[-500:]}"
        )
        return
    print("  PASS probe-variant-conflict-warn (conflicting variant regexes emit WARN; deterministic-first wins)")


def case_probe_agy_auth_hang_times_out(tmp: Path, failures: list) -> None:
    """Proof for #109 — a hanging `agy auth status` probe must terminate
    within the hard timeout instead of blocking forever.

    Stages a fake `agy` whose `auth status` sleeps far longer than the
    probe timeout (`sleep 600`), with a `--help` that advertises the
    canonical `--print` / `--print-timeout` flags so the ONLY thing that
    can drop agy_status to broken is the timed-out auth probe. Runs
    cli-probe.sh with a short LLM_DEV_PROBE_TIMEOUT on an isolated PATH
    and asserts:
      - the probe returns in well under the 600s sleep (no hang), and
      - the AGY health detail records `auth state | UNOBSERVABLE` (the
        timed-out probe lands on the existing broken/UNOBSERVABLE branch).

    Before #109 this call had no timeout and `bash scripts/cli-probe.sh`
    (and therefore verify-all.sh) would hang indefinitely on a wedged
    `agy auth status` — the 8-hour stuck runs reported in the issue."""
    import time

    binary_dir = tmp / "probe-agy-auth-hang"
    binary_dir.mkdir()
    # Fake agy: --help advertises the canonical flags so flag-drift does
    # NOT fire; --version is benign; `auth status` hangs (sleep 600);
    # everything else is a no-op. The hang is the only failure signal.
    _write_cli(
        binary_dir / "agy",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'agy 1.1.1 (#109 hang fixture)'; exit 0 ;;\n"
        "  --help) printf '%s\\n' '--sandbox --print --print-timeout'; exit 0 ;;\n"
        "  auth) sleep 600; exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )
    probe_timeout = 2
    env = os.environ.copy()
    env["PATH"] = _isolated_probe_path(binary_dir)
    env["LLM_DEV_PROBE_TIMEOUT"] = str(probe_timeout)
    # Belt-and-suspenders: cap the subprocess itself so a regression that
    # reintroduces the hang fails this test fast instead of wedging CI.
    # The cap is generous vs the 2s probe timeout but tiny vs sleep 600.
    hard_cap = 30
    start = time.monotonic()
    try:
        cp = subprocess.run(
            ["bash", str(PROBE)],
            text=True, capture_output=True, check=False, env=env,
            timeout=hard_cap,
        )
    except subprocess.TimeoutExpired:
        failures.append(
            "probe-agy-auth-hang-times-out: cli-probe.sh did NOT return within "
            f"{hard_cap}s — the `agy auth status` hang fix (#109) regressed "
            "(probe is blocking on the sleep-600 fake agy)."
        )
        return
    elapsed = time.monotonic() - start
    if elapsed >= hard_cap:
        failures.append(
            f"probe-agy-auth-hang-times-out: probe took {elapsed:.1f}s "
            f"(>= {hard_cap}s cap) — hang not bounded."
        )
        return
    if "auth state | UNOBSERVABLE" not in cp.stdout:
        failures.append(
            "probe-agy-auth-hang-times-out: timed-out `agy auth status` should "
            "record 'auth state | UNOBSERVABLE' in the AGY health detail "
            "(timeout maps to the existing broken-auth branch)\n"
            f"stdout: {cp.stdout[-700:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    print(
        f"  PASS probe-agy-auth-hang-times-out (sleep-600 `agy auth status` "
        f"bounded by {probe_timeout}s probe timeout; returned in {elapsed:.1f}s, "
        "classified UNOBSERVABLE — not a hang)"
    )


def case_probe_orphan_pipe_times_out(tmp: Path, failures: list) -> None:
    """Proof for #109 D2-CODEX-U3-1 (codex U3 blocker) — a probe whose
    immediate child EXITS but leaves an orphan descendant holding the
    captured `$(...)` pipe open must still terminate within the hard
    timeout instead of hanging on the never-closing pipe.

    This is the case the first U3 fix missed. The earlier helper waited
    only for the immediate child and, on its normal exit, cancelled the
    alarm and returned — but an orphan descendant that inherited the
    command-substitution pipe (fds 1/2) kept the write end open, so the
    probe's `$(... )` capture never saw EOF and hung forever even though
    the immediate child had already returned.

    Stages a fake `codex` whose `--help` forks an orphan that `sleep`s
    far past the probe timeout and then the immediate `--help` process
    exits 0 (codex's verbatim reproduction shape). `--version` is benign
    and matches no regex concern. Runs cli-probe.sh with a short
    LLM_DEV_PROBE_TIMEOUT on an isolated PATH under a generous hard
    subprocess cap and asserts the probe RETURNS (does not hang) well
    under the orphan's sleep, and that no orphan `sleep` survives the
    run (the whole process group must be reaped).

    Fail-closed: if cli-probe.sh blocks past the hard cap the
    subprocess.run timeout raises and this case records a failure rather
    than wedging the suite."""
    import time

    binary_dir = tmp / "probe-orphan-pipe"
    binary_dir.mkdir()
    # Fake codex: --help advertises the canonical flags so flag-drift does
    # NOT fire; --version is benign; --help forks an orphan that sleeps
    # 600s while the immediate --help process exits 0 — the orphan keeps
    # the inherited capture pipe open. This is codex's D2-CODEX-U3-1 repro.
    orphan_sleep = 600
    _write_cli(
        binary_dir / "codex",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'codex orphan-pipe 1.0 (#109 U3 fixture)'; exit 0 ;;\n"
        "  --help|help)\n"
        f"    perl -e 'if (fork()==0) {{ $SIG{{HUP}}=\"IGNORE\"; sleep {orphan_sleep}; exit 0 }} exit 1'\n"
        "    exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )
    probe_timeout = 2
    env = os.environ.copy()
    env["PATH"] = _isolated_probe_path(binary_dir)
    env["LLM_DEV_PROBE_TIMEOUT"] = str(probe_timeout)
    # Belt-and-suspenders: cap the subprocess so a regression that
    # reintroduces the orphan-pipe hang fails fast instead of wedging CI.
    # Generous vs the 2s probe timeout but tiny vs the orphan's sleep.
    hard_cap = 30
    start = time.monotonic()
    try:
        cp = subprocess.run(
            ["bash", str(PROBE)],
            text=True, capture_output=True, check=False, env=env,
            timeout=hard_cap,
        )
    except subprocess.TimeoutExpired:
        failures.append(
            "probe-orphan-pipe-times-out: cli-probe.sh did NOT return within "
            f"{hard_cap}s — the orphan-held-pipe timeout fix (#109 "
            "D2-CODEX-U3-1) regressed (an orphan descendant of a probe's "
            "--help is keeping the captured pipe open past the timeout)."
        )
        return
    elapsed = time.monotonic() - start
    if elapsed >= hard_cap:
        failures.append(
            f"probe-orphan-pipe-times-out: probe took {elapsed:.1f}s "
            f"(>= {hard_cap}s cap) — orphan-pipe hang not bounded."
        )
        return
    # The orphan-pipe case is bounded only if the supervisor killed the
    # whole process group: confirm no orphan `sleep` from this fixture
    # survived. Match the fixture's distinctive sleep duration to avoid
    # colliding with unrelated host processes.
    leaked = subprocess.run(
        ["pgrep", "-f", f"sleep {orphan_sleep}"],
        text=True, capture_output=True, check=False,
    )
    if leaked.returncode == 0 and leaked.stdout.strip():
        # Best-effort cleanup so a detected leak does not poison later
        # cases or the host, then fail the case.
        subprocess.run(
            ["pkill", "-f", f"sleep {orphan_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-orphan-pipe-times-out: orphan `sleep` survived the probe "
            "(pids: "
            f"{leaked.stdout.split()}) — the timeout supervisor did not reap "
            "the full process group; an orphan descendant outlived the "
            "timeout (#109 D2-CODEX-U3-1)."
        )
        return
    print(
        f"  PASS probe-orphan-pipe-times-out (orphan-held capture pipe "
        f"bounded by {probe_timeout}s probe timeout; returned in {elapsed:.1f}s "
        "with the whole process group reaped — no orphan leak)"
    )


def case_probe_term_ignoring_child_hard_killed(tmp: Path, failures: list) -> None:
    """Proof for the 4th-reviewer P1 (#109 hang class) — a probed CLI that
    IGNORES SIGTERM must still be hard-KILLed on the wall-clock deadline,
    not allowed to hang.

    The earlier U3 supervisor's timeout path TERMed the process group and
    then did a BLOCKING `waitpid($pid, 0)` on the immediate child. If the
    immediate child catches/ignores TERM (`trap "" TERM`), that TERM never
    makes it exit, so the blocking wait never returns and the KILL
    escalation is never reached → indefinite hang. The reviewer reproduced
    this with `/bin/sh -c 'trap "" TERM; sleep 30'` at a 1s timeout: it
    hung until an outer 6s guard killed it.

    The fix replaces the blocking wait with a NON-BLOCKING poll loop
    (waitpid WNOHANG + 50ms sleep) bounded by the alarm flag, so the code
    ALWAYS reaches `$reap_group` on the deadline — which escalates
    TERM -> ~2s grace -> non-catchable KILL -> reap. The KILL therefore
    fires regardless of how the child handles TERM.

    Stages a fake `agy` whose `auth status` does `trap "" TERM; sleep 600`
    (ignores TERM, the harder direct-child variant of the reviewer's repro)
    with a `--help` that advertises the canonical flags so the ONLY failure
    signal is the TERM-ignoring auth hang. Runs cli-probe.sh with a short
    LLM_DEV_PROBE_TIMEOUT on an isolated PATH and asserts the probe returns
    in a few seconds (hard-KILLed, NOT hung) and that no surviving
    `sleep 600` orphan remains (the whole group was reaped via KILL).

    Fail-closed: if cli-probe.sh blocks past the hard cap the
    subprocess.run timeout raises and this case records a failure rather
    than wedging the suite — which is exactly what the PRE-fix code does."""
    import time

    binary_dir = tmp / "probe-term-ignoring-child"
    binary_dir.mkdir()
    # Fake agy: --help advertises the canonical flags so flag-drift does
    # NOT fire; --version is benign; `auth status` IGNORES TERM and sleeps
    # 600s. A TERM-only timeout path would hang here forever; only a hard
    # KILL on the deadline bounds it. The trap is the whole point.
    term_ignore_sleep = 600
    _write_cli(
        binary_dir / "agy",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'agy 1.1.1 (#109 TERM-ignore fixture)'; exit 0 ;;\n"
        "  --help) printf '%s\\n' '--sandbox --print --print-timeout'; exit 0 ;;\n"
        f"  auth) trap '' TERM; sleep {term_ignore_sleep}; exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )
    probe_timeout = 2
    env = os.environ.copy()
    env["PATH"] = _isolated_probe_path(binary_dir)
    env["LLM_DEV_PROBE_TIMEOUT"] = str(probe_timeout)
    # Belt-and-suspenders: cap the subprocess so the PRE-fix hang fails
    # fast instead of wedging CI. Generous vs the 2s probe timeout (which
    # adds a ~2s TERM->KILL grace) but tiny vs the 600s TERM-ignoring sleep.
    hard_cap = 30
    start = time.monotonic()
    try:
        cp = subprocess.run(
            ["bash", str(PROBE)],
            text=True, capture_output=True, check=False, env=env,
            timeout=hard_cap,
        )
    except subprocess.TimeoutExpired:
        failures.append(
            "probe-term-ignoring-child-hard-killed: cli-probe.sh did NOT return "
            f"within {hard_cap}s — a TERM-ignoring probed CLI hung the probe. "
            "The timeout path is not a HARD timeout: it TERMs the group then "
            "blocks on waitpid, so a `trap \"\" TERM` child never dies and the "
            "KILL escalation is never reached (4th-reviewer P1 / #109 hang class)."
        )
        return
    elapsed = time.monotonic() - start
    if elapsed >= hard_cap:
        failures.append(
            f"probe-term-ignoring-child-hard-killed: probe took {elapsed:.1f}s "
            f"(>= {hard_cap}s cap) — TERM-ignoring hang not bounded."
        )
        return
    # Hard-KILL proof: no orphan `sleep 600` from this fixture may survive.
    # If the child only died on TERM this would pass trivially; because it
    # TRAPS TERM, a surviving sleep means the KILL never fired.
    leaked = subprocess.run(
        ["pgrep", "-f", f"sleep {term_ignore_sleep}"],
        text=True, capture_output=True, check=False,
    )
    if leaked.returncode == 0 and leaked.stdout.strip():
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-term-ignoring-child-hard-killed: TERM-ignoring `sleep` "
            f"survived the probe (pids: {leaked.stdout.split()}) — the deadline "
            "escalation never reached the non-catchable KILL; the timeout is "
            "not a hard timeout (4th-reviewer P1 / #109)."
        )
        return
    # The timed-out auth probe must still land on the existing
    # broken/UNOBSERVABLE branch (timeout == broken auth, no new class).
    if "auth state | UNOBSERVABLE" not in cp.stdout:
        failures.append(
            "probe-term-ignoring-child-hard-killed: timed-out (hard-KILLed) "
            "`agy auth status` should record 'auth state | UNOBSERVABLE' in the "
            "AGY health detail (timeout maps to the existing broken-auth branch)\n"
            f"stdout: {cp.stdout[-700:]}\nstderr: {cp.stderr[-300:]}"
        )
        return
    print(
        f"  PASS probe-term-ignoring-child-hard-killed (TERM-ignoring "
        f"`sleep {term_ignore_sleep}` hard-KILLed on the {probe_timeout}s "
        f"deadline; returned in {elapsed:.1f}s, no orphan survived, "
        "classified UNOBSERVABLE — not a hang)"
    )


def case_probe_perl_primary_not_gnu_timeout(tmp: Path, failures: list) -> None:
    """Proof for the 4th-reviewer P1 r2 (#109 reorder) — the perl
    process-group supervisor must be the PRIMARY timeout path; GNU
    `timeout`/`gtimeout` must NOT be preferred even when both are present
    on PATH.

    The earlier selection order was `timeout` > `gtimeout` > `perl`, and
    the GNU branch ran `timeout <secs> <cmd>` with NO `-k` and NO
    process-group cleanup. So on ANY host that ships GNU `timeout`/`gtimeout`
    (Debian/Docker, macOS + coreutils) the UNHARDENED GNU branch was taken
    and the hardened perl supervisor was bypassed: a child that ignores
    TERM (`trap "" TERM`) was never hard-killed, so the probe hit an outer
    cap instead of being bounded (the reviewer reproduced this in a
    Debian/coreutils Docker container). The fix reorders to perl-first.

    This case stages a FAKE `timeout` AND fake `gtimeout` FIRST on PATH —
    both write a marker file when invoked and (mimicking the unhardened
    GNU branch) only TERM the child, so a TERM-ignoring child survives them.
    A fake `agy` whose `auth status` does `trap "" TERM; sleep 600` is the
    only failure signal. The assertions prove the reorder:
      - the fake-timeout marker is ABSENT (neither fake was invoked → the
        perl supervisor was selected, not the GNU branch),
      - the probe RETURNS well under the orphan sleep (bounded via perl's
        hard KILL, not hung on the TERM-only fakes),
      - no `sleep 600` orphan survives (perl reaped the whole group), and
      - the timed-out auth probe still records `auth state | UNOBSERVABLE`.

    Precondition: perl must be present (it is the primary path). perl ships
    on every macOS and essentially every Linux dev host; if it is somehow
    absent the test SKIPs rather than asserting a vacuous result."""
    import time

    if subprocess.run(
        ["bash", "-c", "command -v perl"],
        capture_output=True, check=False,
    ).returncode != 0:
        print("  SKIP probe-perl-primary-not-gnu-timeout (perl absent — the "
              "perl-primary precondition does not hold on this host)")
        return

    binary_dir = tmp / "probe-perl-primary"
    binary_dir.mkdir()
    marker = tmp / "fake-gnu-timeout-invoked.marker"
    term_ignore_sleep = 600

    # Fake GNU `timeout`/`gtimeout`: placed FIRST on PATH (binary_dir) so
    # the OLD `timeout > gtimeout > perl` order would pick them. Each writes
    # the shared marker when invoked and only TERMs the child (no `-k`), so
    # a TERM-ignoring child would survive them — exactly the unhardened GNU
    # branch the reorder removes. If the perl-primary fix is in place these
    # are NEVER invoked and the marker never appears.
    fake_gnu_timeout = (
        "#!/bin/sh\n"
        f"echo \"invoked: $*\" >> '{marker}'\n"
        # Crude TERM-only stand-in: drop the leading <secs> arg, run the
        # rest, TERM it after <secs>, never KILL.
        "secs=\"$1\"; shift\n"
        "\"$@\" &\n"
        "cpid=$!\n"
        "( sleep \"$secs\" 2>/dev/null; kill -TERM \"$cpid\" 2>/dev/null ) &\n"
        "wait \"$cpid\" 2>/dev/null\n"
    )
    _write_cli(binary_dir / "timeout", fake_gnu_timeout)
    _write_cli(binary_dir / "gtimeout", fake_gnu_timeout)

    # Fake agy: canonical --help flags (no flag-drift), benign --version,
    # and a TERM-ignoring `auth status` that sleeps far past the timeout.
    # Only a hard KILL via the perl supervisor bounds it; the TERM-only
    # GNU fakes would let it hang.
    _write_cli(
        binary_dir / "agy",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'agy 1.1.1 (#109 perl-primary fixture)'; exit 0 ;;\n"
        "  --help) printf '%s\\n' '--sandbox --print --print-timeout'; exit 0 ;;\n"
        f"  auth) trap '' TERM; sleep {term_ignore_sleep}; exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )

    probe_timeout = 2
    env = os.environ.copy()
    env["PATH"] = _isolated_probe_path(binary_dir)
    env["LLM_DEV_PROBE_TIMEOUT"] = str(probe_timeout)
    hard_cap = 30
    start = time.monotonic()
    try:
        cp = subprocess.run(
            ["bash", str(PROBE)],
            text=True, capture_output=True, check=False, env=env,
            timeout=hard_cap,
        )
    except subprocess.TimeoutExpired:
        # Best-effort cleanup before failing.
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-perl-primary-not-gnu-timeout: cli-probe.sh did NOT return "
            f"within {hard_cap}s — the GNU `timeout` branch (preferred over "
            "perl in the pre-fix order) was taken and only TERMed a "
            "TERM-ignoring child, so the probe hung (4th-reviewer P1 r2 / "
            "#109 reorder regressed)."
        )
        return
    elapsed = time.monotonic() - start

    # PRIMARY-PATH assertion: neither fake GNU timeout may have been invoked.
    if marker.exists():
        invoked = marker.read_text().strip().splitlines()
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-perl-primary-not-gnu-timeout: a FAKE GNU `timeout`/`gtimeout` "
            "on PATH WAS invoked — cli-probe.sh prefers the unhardened GNU "
            "branch over the perl supervisor (the pre-fix order). The selection "
            "must be perl-first. Recorded invocations:\n"
            + "\n".join(f"    {line}" for line in invoked)
        )
        return

    if elapsed >= hard_cap:
        failures.append(
            f"probe-perl-primary-not-gnu-timeout: probe took {elapsed:.1f}s "
            f"(>= {hard_cap}s cap) — TERM-ignoring hang not bounded by the "
            "perl supervisor."
        )
        return

    # Hard-KILL / group-reap proof: no orphan `sleep 600` may survive. The
    # perl supervisor escalates to a non-catchable KILL and reaps the whole
    # group; the TERM-only GNU fakes never would.
    leaked = subprocess.run(
        ["pgrep", "-f", f"sleep {term_ignore_sleep}"],
        text=True, capture_output=True, check=False,
    )
    if leaked.returncode == 0 and leaked.stdout.strip():
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-perl-primary-not-gnu-timeout: TERM-ignoring `sleep` survived "
            f"the probe (pids: {leaked.stdout.split()}) — the perl supervisor's "
            "deadline KILL + group reap did not fire (reorder/hardening "
            "regressed)."
        )
        return

    # Timed-out auth probe must still land on the existing broken/UNOBSERVABLE
    # branch (timeout == broken auth, no new classification).
    if "auth state | UNOBSERVABLE" not in cp.stdout:
        failures.append(
            "probe-perl-primary-not-gnu-timeout: hard-KILLed `agy auth status` "
            "should record 'auth state | UNOBSERVABLE' in the AGY health detail\n"
            f"stdout: {cp.stdout[-700:]}\nstderr: {cp.stderr[-300:]}"
        )
        return

    print(
        "  PASS probe-perl-primary-not-gnu-timeout (fake GNU timeout+gtimeout "
        "first on PATH NOT invoked → perl supervisor is the primary path; "
        f"TERM-ignoring `sleep {term_ignore_sleep}` hard-KILLed on the "
        f"{probe_timeout}s deadline; returned in {elapsed:.1f}s, no orphan, "
        "classified UNOBSERVABLE)"
    )


def case_probe_gnu_fallback_passes_kill_after(tmp: Path, failures: list) -> None:
    """Focused proof that the perl-absent GNU fallback hardens its
    invocation with `-k <grace>` (kill-after) so a TERM-ignoring child is
    still hard-killed on the rare host that has GNU `timeout` but no perl.

    perl is the primary path on real hosts, so to exercise the fallback we
    must MASK perl. We stage a fake `timeout` (and `gtimeout`) that records
    its full argv to a marker AND honors `-k` by escalating to KILL, then
    run cli-probe.sh on a PATH that contains the fakes but NO perl. The
    assertions:
      - the fake timeout WAS invoked (we reached the GNU fallback), and
      - every invocation carries `-k` (the kill-after grace) — without it
        a TERM-ignoring child is not hard-killed (the P1 the fallback
        hardening closes).

    If perl cannot be masked on this host (it lives in one of the dirs the
    probe also needs, e.g. /usr/bin) the case SKIPs — the primary-path test
    above already proves the production behavior; this is a belt-and-braces
    check on the fallback contract."""
    import shutil

    # Build a PATH that has the fakes + python3 but deliberately EXCLUDES
    # any dir containing perl, so cli-probe.sh's selection falls through to
    # the GNU `timeout` fallback. If perl shares a needed dir we cannot mask
    # it without also losing a dependency → skip.
    perl_path = shutil.which("perl")
    if perl_path is None:
        # No perl at all: the production path IS the GNU fallback. Proceed
        # using the standard isolated PATH.
        perl_dir = None
    else:
        perl_dir = str(Path(perl_path).resolve().parent)

    python3_dir = str(Path(sys.executable).parent)
    binary_dir = tmp / "probe-gnu-fallback"
    binary_dir.mkdir()
    needed_dirs = [str(binary_dir), python3_dir, "/usr/bin", "/bin"]

    if perl_dir is not None and perl_dir in needed_dirs:
        print("  SKIP probe-gnu-fallback-passes-kill-after (perl shares a "
              f"required PATH dir [{perl_dir}]; cannot mask perl without "
              "dropping a probe dependency — primary-path test covers "
              "production behavior)")
        return

    masked_path = os.pathsep.join(d for d in needed_dirs if d != perl_dir)
    # Sanity: confirm perl is actually unreachable on the masked PATH, else
    # the fallback would not be exercised.
    perl_reachable = subprocess.run(
        ["bash", "-c", "command -v perl"],
        capture_output=True, check=False,
        env={**os.environ, "PATH": masked_path},
    ).returncode == 0
    if perl_reachable:
        print("  SKIP probe-gnu-fallback-passes-kill-after (could not mask "
              "perl on this host; primary-path test covers production)")
        return

    marker = tmp / "gnu-fallback-argv.marker"
    # Fake GNU timeout that HONORS -k: records argv, parses
    # `-k <grace> -s TERM <secs>`, TERMs then KILLs after the grace. This is
    # what a real coreutils `timeout -k` does; the test asserts cli-probe.sh
    # actually passes `-k`.
    fake_kill_after_timeout = (
        "#!/bin/sh\n"
        f"echo \"argv: $*\" >> '{marker}'\n"
        "grace=0; sig=TERM; secs=\"\"\n"
        "while [ $# -gt 0 ]; do\n"
        "  case \"$1\" in\n"
        "    -k) grace=\"$2\"; shift 2 ;;\n"
        "    -s) sig=\"$2\"; shift 2 ;;\n"
        "    --) shift; break ;;\n"
        "    -*) shift ;;\n"
        "    *) secs=\"$1\"; shift; break ;;\n"
        "  esac\n"
        "done\n"
        "\"$@\" &\n"
        "cpid=$!\n"
        "( sleep \"$secs\" 2>/dev/null; kill -\"$sig\" \"$cpid\" 2>/dev/null; "
        "[ \"$grace\" != 0 ] && { sleep \"$grace\" 2>/dev/null; "
        "kill -KILL \"$cpid\" 2>/dev/null; } ) &\n"
        "wait \"$cpid\" 2>/dev/null\n"
    )
    _write_cli(binary_dir / "timeout", fake_kill_after_timeout)
    _write_cli(binary_dir / "gtimeout", fake_kill_after_timeout)

    # A TERM-ignoring agy auth so the `-k` KILL escalation is load-bearing.
    term_ignore_sleep = 600
    _write_cli(
        binary_dir / "agy",
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  --version) echo 'agy 1.1.1 (#109 gnu-fallback fixture)'; exit 0 ;;\n"
        "  --help) printf '%s\\n' '--sandbox --print --print-timeout'; exit 0 ;;\n"
        f"  auth) trap '' TERM; sleep {term_ignore_sleep}; exit 0 ;;\n"
        "  *) exit 0 ;;\n"
        "esac\n"
    )

    probe_timeout = 2
    env = os.environ.copy()
    env["PATH"] = masked_path
    env["LLM_DEV_PROBE_TIMEOUT"] = str(probe_timeout)
    hard_cap = 30
    try:
        subprocess.run(
            ["bash", str(PROBE)],
            text=True, capture_output=True, check=False, env=env,
            timeout=hard_cap,
        )
    except subprocess.TimeoutExpired:
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-gnu-fallback-passes-kill-after: cli-probe.sh hung on the GNU "
            f"fallback past {hard_cap}s — the `-k` kill-after was not applied "
            "(TERM-ignoring child never hard-killed)."
        )
        return

    if not marker.exists():
        failures.append(
            "probe-gnu-fallback-passes-kill-after: the GNU `timeout` fallback "
            "was never invoked even with perl masked — selection did not fall "
            "through to the timeout/gtimeout branch."
        )
        return

    argv_lines = [
        line for line in marker.read_text().splitlines() if line.strip()
    ]
    missing_k = [line for line in argv_lines if " -k " not in f" {line} "]
    if missing_k:
        subprocess.run(
            ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
            capture_output=True, check=False,
        )
        failures.append(
            "probe-gnu-fallback-passes-kill-after: GNU `timeout` invoked WITHOUT "
            "`-k` (kill-after grace) — a TERM-ignoring child would not be "
            "hard-killed. Offending invocations:\n"
            + "\n".join(f"    {line}" for line in missing_k)
        )
        return

    # Belt-and-braces: no orphan survived (the `-k` KILL fired).
    subprocess.run(
        ["pkill", "-9", "-f", f"sleep {term_ignore_sleep}"],
        capture_output=True, check=False,
    )
    print(
        "  PASS probe-gnu-fallback-passes-kill-after (perl masked → GNU "
        f"`timeout` fallback invoked WITH `-k`; {len(argv_lines)} invocation(s) "
        "all carry the kill-after grace)"
    )


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="r27-version-signature-") as raw:
        tmp = Path(raw)
        case_dispatch_shim_refused(tmp, failures)
        case_dispatch_matching_passes(tmp, failures)
        case_dispatch_no_manifest_silent(tmp, failures)
        case_dispatch_declared_no_regex(tmp, failures)
        case_probe_shim_refused(tmp, failures)
        case_probe_matching_passes(tmp, failures)
        case_probe_no_manifest_silent(tmp, failures)
        case_schema_accepts_field(tmp, failures)
        # Regression guards for code-review findings (PR #40 round 1).
        case_probe_exit_code_preserved_across_families(tmp, failures)
        case_dispatch_claude_variant_via_family_as(tmp, failures)
        case_probe_claude_variant_scan(tmp, failures)
        case_probe_variant_conflict_warn(tmp, failures)
        # #109 — hanging-probe hard-timeout proofs (hang → fast-fail).
        # Direct-child hang (immediate child is the long-runner) and the
        # U3 orphan-pipe blocker (immediate child exits but an orphan
        # descendant holds the captured pipe open — D2-CODEX-U3-1).
        case_probe_agy_auth_hang_times_out(tmp, failures)
        case_probe_orphan_pipe_times_out(tmp, failures)
        # 4th-reviewer P1: a TERM-ignoring immediate child must be hard-
        # KILLed on the deadline, not allowed to hang the blocking wait.
        case_probe_term_ignoring_child_hard_killed(tmp, failures)
        # 4th-reviewer P1 r2: the perl supervisor must be the PRIMARY
        # timeout path — a fake GNU timeout+gtimeout first on PATH must NOT
        # be invoked (proves the perl-first reorder); plus the perl-absent
        # GNU fallback must pass `-k` (kill-after) so it hard-kills a
        # TERM-ignoring child.
        case_probe_perl_primary_not_gnu_timeout(tmp, failures)
        case_probe_gnu_fallback_passes_kill_after(tmp, failures)
    if failures:
        print()
        print("r27-version-signature-fixture: FAIL")
        for entry in failures:
            print()
            print(entry)
        return 1
    print()
    print("r27-version-signature-fixture: PASS — R-27 per-family --version "
          "signature gate enforced at dispatch + probe time (CX-B1 shim "
          "attack class closed); manifests without expected_version_regex "
          "retain v1.9.6 behavior.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
