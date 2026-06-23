#!/usr/bin/env python3
"""v2 Wave 0 Board B — SC-3b Falsifier-B coverage fixture.

CLAIM UNDER TEST (proposal §13 Falsifier B / §2.1 SC-3):
  Adding the #86 coverage binding (`coverage_complete`) is ADDITIVE. It
  changes how D.6 closure is COMPUTED, never what `strict_p3_core` MEANS.
  `strict_p3_core` is the v1 family/trust predicate: verified receipt
  evidence of >=3 distinct non-author families across B.1/B.2/D.2/D.5,
  no same-provider adversarial, no undeclared self-review, trust
  verifier-derived. Its accept/reject verdict is whatever
  `verify-lifecycle.sh --mode strict-p3` decides (exit 0 + status
  `strict_p3_review_complete` => ACCEPT; otherwise REJECT).

MECHANICAL TEST:
  Over a small corpus of lifecycle manifests (both ACCEPT and REJECT
  cases), compute the `strict_p3_core` verdict SET twice:
    v1 = strict_p3_core with NO coverage binding present
    v2 = strict_p3_core with the ADDITIVE coverage binding present
         (a hash-bound coverage manifest sitting alongside the run,
          exactly as SC-7 records it — referenced, never restamping
          existing receipts)
  Require the two verdict sets to be BYTE-IDENTICAL.

SCOPE — ASSERT ON strict_p3_core ALONE:
  We assert ONLY that the `strict_p3_core` verdict set is identical. We
  do NOT assert overall-D.6 identity: overall D.6 closure (strict_p3_core
  AND coverage_complete) is EXPECTED to DIVERGE on a drift fixture — that
  divergence is added strictness, not a meaning change, and does NOT fire
  Falsifier B (SC-3). Asserting overall-D.6 identity would be wrong.

FAIL-CLOSED:
  If any `strict_p3_core` verdict flips between v1 and v2, Falsifier B has
  fired: print FAIL and exit nonzero. The fixture reads the strict-P3 core
  logic via `scripts/verify-lifecycle.sh` WITHOUT modifying it (no engine
  edit). Wave 0 does not wire coverage into the gate; this fixture proves
  the ADDITIVE binding is verdict-neutral on strict_p3_core against the
  UNCHANGED engine.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
FIXTURE_DIR = ROOT / "examples" / "lifecycle-receipt-fixtures"
COVERAGE_SCHEMA = ROOT / "manifest" / "coverage-manifest.schema.yaml"

# strict_p3_core ACCEPT/REJECT corpus. Each manifest is run through
# `verify-lifecycle.sh --mode strict-p3`; ACCEPT == exit 0 + status
# strict_p3_review_complete. The corpus deliberately mixes accept and
# reject so an identical verdict SET is a meaningful (non-trivial) result.
CORPUS = [
    "manifest-strict-happy.yaml",            # ACCEPT
    "manifest-self-authored.yaml",           # REJECT (undeclared self-review)
    "manifest-same-provider-adversarial.yaml",  # REJECT (same-provider adversarial)
    "manifest-missing-family.yaml",          # REJECT (cardinality < 3 families)
    "manifest-no-receipts.yaml",             # REJECT (no receipt evidence)
    "manifest-hash-mismatch.yaml",           # REJECT (hash binding broken)
]

# A schema-valid additive coverage binding. Its PRESENCE is the v2
# condition; strict_p3_core must ignore it entirely. It is hash-bound /
# referenced data per SC-7 — it never restamps a receipt.
#
# This binding asserts `coverage_complete: true`, so per the B1 schema
# conditional it MUST carry the full closure proof: a quiet
# `diff_quiet_predicate` (`quiet: true`), `governed_code_pathspec`, and
# `path_coverage`, and NO `sha_ack_override`. Carrying the proof keeps the
# binding schema-valid AND exercises the positive (complete) closure shape.
COVERAGE_BINDING = """\
schema_version: 1
run_id: wave0-falsifier-b-corpus
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "sha256:{d}"
review_scope_digest: "sha256:{d}"
base_tree_digest: "sha256:{d}"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
path_coverage:
  - path: "scripts/verify-lifecycle.sh"
    reviewed: true
    reviewed_blob_digest: "sha256:{d}"
diff_quiet_predicate:
  reviewed_treeish: "{t}"
  target_treeish: "{t}"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
""".format(d="a" * 64, t="a" * 40)


def strict_p3_core_verdict(manifest_path: Path) -> str:
    """Read the strict_p3_core verdict via the UNCHANGED verifier.

    ACCEPT iff `verify-lifecycle.sh --mode strict-p3` exits 0 with status
    `strict_p3_review_complete`; otherwise REJECT. We never edit the
    verifier; we only read its verdict.
    """
    env = dict(os.environ)
    env["LLM_DEV_TEST_FIXTURE"] = "1"
    proc = subprocess.run(
        [
            "bash",
            str(ROOT / "scripts" / "verify-lifecycle.sh"),
            str(manifest_path),
            "--mode",
            "strict-p3",
            "--skip-dispatch-verification",
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = proc.stdout + proc.stderr
    accept = proc.returncode == 0 and "status=strict_p3_review_complete" in combined
    return "ACCEPT" if accept else "REJECT"


def verdict_set(corpus_dir: Path) -> dict[str, str]:
    return {name: strict_p3_core_verdict(corpus_dir / name) for name in CORPUS}


def main() -> int:
    print("::: v2-wave0-falsifier-b-coverage-fixture :::")
    failures: list[str] = []

    for name in CORPUS:
        if not (FIXTURE_DIR / name).is_file():
            print(f"  FAIL corpus member missing: {name}", file=sys.stderr)
            failures.append(f"missing-{name}")
    if failures:
        print("FAIL v2-wave0-falsifier-b-coverage-fixture:", ", ".join(failures), file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix=".falsifier-b-", dir=ROOT / "examples") as td:
        tmp = Path(td)

        # v1 corpus: receipts/manifests as-is, NO coverage binding.
        v1_dir = tmp / "v1-no-coverage"
        shutil.copytree(FIXTURE_DIR, v1_dir)

        # v2 corpus: byte-identical receipts/manifests PLUS an additive,
        # schema-valid coverage binding alongside the run. Existing
        # receipts are untouched (grandfathered, never restamped).
        v2_dir = tmp / "v2-with-coverage"
        shutil.copytree(FIXTURE_DIR, v2_dir)
        (v2_dir / "coverage-binding.yaml").write_text(COVERAGE_BINDING, encoding="utf-8")

        # Sanity: the additive binding is schema-valid (it is real coverage
        # state, not an inert stub). Skipped (not failed) if the validator
        # is unavailable, so the verdict-identity assertion still runs.
        if shutil.which("check-jsonschema"):
            vproc = subprocess.run(
                [
                    "check-jsonschema",
                    "--schemafile",
                    str(COVERAGE_SCHEMA),
                    str(v2_dir / "coverage-binding.yaml"),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if vproc.returncode == 0:
                print("  PASS additive coverage binding validates against draft-07 schema")
            else:
                print(f"  FAIL coverage binding failed schema validation:\n{vproc.stdout}{vproc.stderr}", file=sys.stderr)
                failures.append("coverage-binding-schema")
        else:
            print("  SKIP coverage-binding schema validation (check-jsonschema absent)")

        v1 = verdict_set(v1_dir)
        v2 = verdict_set(v2_dir)

        # Falsifier B fires iff any strict_p3_core verdict flips. We assert
        # on strict_p3_core ALONE — NOT overall D.6 (which is EXPECTED to
        # diverge on drift; asserting its identity would be incorrect).
        if v1 == v2:
            print("  PASS strict_p3_core verdict SET is byte-identical with/without coverage")
        else:
            print("  FAIL strict_p3_core verdict SET diverged — Falsifier B FIRED", file=sys.stderr)
            failures.append("falsifier-b-fired")

        for name in CORPUS:
            tag = "==" if v1[name] == v2[name] else "!! FLIP"
            flag = "" if v1[name] == v2[name] else "  <- Falsifier B"
            print(f"    {name}: v1={v1[name]} v2={v2[name]} {tag}{flag}")
            if v1[name] != v2[name]:
                failures.append(f"flip-{name}")

        # Guard the corpus is non-degenerate: it must contain at least one
        # ACCEPT and one REJECT, else "identical sets" would be vacuous.
        verdicts = set(v1.values())
        if {"ACCEPT", "REJECT"} <= verdicts:
            print("  PASS corpus exercises both ACCEPT and REJECT strict_p3_core verdicts")
        else:
            print(f"  FAIL corpus is degenerate (verdicts={sorted(verdicts)}); identity is vacuous", file=sys.stderr)
            failures.append("degenerate-corpus")

    if failures:
        print("FAIL v2-wave0-falsifier-b-coverage-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave0-falsifier-b-coverage-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
