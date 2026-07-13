#!/usr/bin/env python3
"""i198-remediation review-target integrity fixture.

The i198-readj Round-1 intents cited the 40-hex value
`75a37e3fa5c3e73168758bc3a9e0901c82df6d84`, which is not a commit in this
repository; only its 8-character prefix matched the real charter commit. Nothing
rejected it, because nothing validated `review_target_commit` at all, and every
board seat dispatched against a target that does not exist.

The trap is that a bare `git rev-parse <unknown-40-hex>` EXITS 0 and echoes the
value straight back. This fixture therefore drives the PRODUCTION verifier
(`scripts/verify-family-dispatch.sh`) — it does not reimplement the guard — over
a real wrapper-produced intent/result pair, rewriting only the intent's
`review_target_commit`:

  * a real full commit verifies                                     (AC-7)
  * a nonexistent lookalike whose short prefix matches a real commit
    is rejected, not silently resolved through that prefix          (AC-8)
  * an abbreviated citation is rejected: full 40-hex is required    (AC-9)
  * an intent that omits the field verifies exactly as before       (AC-10)

The intent/result pair is produced by the existing AGY substrate harness through
its production entry path, so the receipt under test is wrapper-attested rather
than hand-written.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

FIXTURE_DIR = Path(__file__).resolve().parent


def load_agy_substrate_harness():
    """Reuse the existing AGY substrate harness rather than cloning its stub."""
    path = FIXTURE_DIR / "v1_10_0-agy-substrate-fixture.py"
    spec = importlib.util.spec_from_file_location("_i198_agy_substrate_harness", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load AGY substrate harness at {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


H = load_agy_substrate_harness()
ROOT = H.ROOT
VERIFY = H.VERIFY


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, text=True
    )


def run_verifier(intent: Path, result: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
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


def intent_variant(intent: Path, tag: str, target_commit) -> Path:
    """Copy the wrapper-produced intent, setting only review_target_commit."""
    doc = yaml.safe_load(intent.read_text()) or {}
    if target_commit is None:
        doc.pop("review_target_commit", None)
    else:
        doc["review_target_commit"] = target_commit
    variant = intent.parent / f"agy-fixture-{tag}-dispatch-intent.yaml"
    H.write(variant, yaml.safe_dump(doc, sort_keys=False))
    return variant


def nonexistent_lookalike(real_sha: str) -> str:
    """A 40-hex value that shares `real_sha`'s 8-char prefix but does not exist.

    This reproduces the exact i198-readj Round-1 shape without depending on that
    slice's history remaining reachable.
    """
    for filler in "0123456789abcdef":
        candidate = real_sha[:8] + (filler * 32)
        if candidate == real_sha:
            continue
        if git("rev-parse", "--verify", "--quiet", candidate + "^{commit}").returncode != 0:
            return candidate
    raise RuntimeError("could not construct a nonexistent lookalike commit id")


def main() -> int:
    print("::: i198-remediation review-target integrity fixture :::")
    tmp = Path(tempfile.mkdtemp(prefix=".i198-target-commit-fixture-", dir=ROOT))
    try:
        agy_bin = tmp / "bin" / "agy"
        H.write_executable(agy_bin, H.AGY_STUB)

        head_proc = git("rev-parse", "HEAD")
        if head_proc.returncode != 0:
            H.fail("target-commit setup", "fixture requires a git repository with a HEAD commit")
        real_commit = head_proc.stdout.strip()

        # A real wrapper-attested dispatch: PATH-resolved and non-test-mode so the
        # receipt is eligible for --require-complete.
        reviews = tmp / "target-commit" / "reviews"
        intent, result, prompt, artifact = H.make_intent(reviews)
        proc = H.invoke_wrapper(
            intent=intent, result=result, prompt=prompt, artifact=artifact,
            agy_bin=agy_bin, mode="prompt_file_reference_required",
            test_mode=False, use_path_binary=True,
        )
        if proc.returncode != 0:
            H.fail("target-commit dispatch", f"expected a completed dispatch, got {proc.returncode}", proc)

        # AC-10: legacy omission compatibility. The wrapper-produced intent does
        # not declare review_target_commit; it must verify exactly as before.
        baseline = run_verifier(intent, result)
        if baseline.returncode != 0:
            H.fail(
                "target-commit omitted",
                "an intent that never declared review_target_commit must still verify",
                baseline,
            )
        H.passed("target-commit omitted: legacy intents without a cited target still verify")

        # AC-7: a real full commit resolves and verifies.
        good = intent_variant(intent, "real-target", real_commit)
        good_proc = run_verifier(good, result)
        if good_proc.returncode != 0:
            H.fail(
                "target-commit real",
                f"a real full commit {real_commit} must verify",
                good_proc,
            )
        H.passed("target-commit real: a cited full commit that exists in the adopter repo verifies")

        # AC-8: the nonexistent lookalike. First prove the trap is real — the
        # prefix resolves, and a bare `git rev-parse` accepts the bogus value —
        # then prove the production verifier refuses it anyway.
        lookalike = nonexistent_lookalike(real_commit)
        if git("rev-parse", "--verify", "--quiet", lookalike[:8] + "^{commit}").returncode != 0:
            H.fail("target-commit lookalike setup", f"expected prefix {lookalike[:8]} to name a real commit")
        naive = git("rev-parse", lookalike)
        if naive.returncode != 0 or naive.stdout.strip() != lookalike:
            H.fail(
                "target-commit lookalike setup",
                "expected a bare `git rev-parse` to echo the nonexistent value back — "
                "that silent acceptance is what the guard exists to defeat",
                naive,
            )
        bad_proc = run_verifier(intent_variant(intent, "lookalike-target", lookalike), result)
        if bad_proc.returncode == 0:
            H.fail(
                "target-commit lookalike",
                f"verifier accepted the nonexistent lookalike {lookalike}",
                bad_proc,
            )
        if "review-target-commit" not in bad_proc.stderr:
            H.fail(
                "target-commit lookalike diagnostic",
                "rejection must name the review-target-commit guard",
                bad_proc,
            )
        H.passed("target-commit lookalike: a nonexistent full SHA is refused, not resolved through its prefix")

        # The historical i198-readj Round-1 citation itself. Its bytes stay
        # preserved; this proves the guard makes that intent mechanically
        # rejectable when it is explicitly verified.
        historical = "75a37e3fa5c3e73168758bc3a9e0901c82df6d84"
        hist_proc = run_verifier(intent_variant(intent, "i198-readj-target", historical), result)
        if hist_proc.returncode == 0 or "review-target-commit" not in hist_proc.stderr:
            H.fail(
                "target-commit i198-readj citation",
                f"the preserved Round-1 citation {historical} must be rejectable",
                hist_proc,
            )
        H.passed("target-commit i198-readj citation: the preserved Round-1 target is now mechanically rejectable")

        # AC-9: an abbreviated citation cannot bind a review target.
        short_proc = run_verifier(intent_variant(intent, "short-target", real_commit[:8]), result)
        if short_proc.returncode == 0 or "review-target-commit" not in short_proc.stderr:
            H.fail(
                "target-commit abbreviated",
                f"an abbreviated citation {real_commit[:8]} must be refused; full 40-hex is required",
                short_proc,
            )
        H.passed("target-commit abbreviated: a short prefix cannot bind a review target")
    finally:
        if os.environ.get("KEEP_I198_TARGET_COMMIT_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
