#!/usr/bin/env python3
"""R-13 fixture — blind-review structural isolation.

Exercises scripts/verify-blind-review.sh against staged dispatch intents
whose prompts are composed from typed inputs (a real templates/ rubric as
task_instruction + a diff as review_input), proving:

  * clean: prompt = rubric + diff, both declared → pass;
  * laundered: an extra undeclared free-form analysis block → fail (64,
    unlabelled-block / reasoning laundering);
  * relabelled: a declared review_input whose sha256 matches no real bytes
    → fail (64, hash binding);
  * author_reasoning declared to a non-author family → fail (64);
  * declared block absent from the prompt verbatim → fail (64);
  * boundary: a large legitimate diff under review_input → pass (hash
    coverage, not size, decides — no false positive on size alone);
  * a dispatch to an AUTHOR family carrying free-form text → skipped (an
    author may carry their own reasoning);
  * no prompt_inputs declared → NOTE, pass (opt-in);
  * --result prompt_sha256 binding mismatch → fail (64);
  * usage / prerequisite exit codes (64 / 2).

Self-asserting: exits 0 when all cases hold, 1 otherwise.
"""

import glob
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fixture_lib as fl  # noqa: E402

BUNDLE = fl.bundle_root()
SCRIPT = str(BUNDLE / "scripts" / "verify-blind-review.sh")

# A real rubric template used as the task_instruction block.
TEMPLATE_ID = "05"
_template_hits = sorted(glob.glob(str(BUNDLE / "templates" / f"{TEMPLATE_ID}-*.md")))
TEMPLATE_PATH = Path(_template_hits[0])
TEMPLATE_TEXT = TEMPLATE_PATH.read_text()


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _run(scenario: Path, *extra):
    return subprocess.run(
        ["bash", SCRIPT, "--intent", str(scenario / "intent.yaml"),
         "--base-dir", str(scenario), *extra],
        capture_output=True, text=True, check=False,
    )


def _scenario(tmp, name):
    d = Path(tmp) / name
    d.mkdir(parents=True)
    return d


def _write_intent(d, dispatches, authors=("claude",)):
    intent = {
        "deliverable_author_families": list(authors),
        "dispatches": dispatches,
    }
    (d / "intent.yaml").write_text(yaml.safe_dump(intent, sort_keys=False))


DIFF = "--- a/src/foo.py\n+++ b/src/foo.py\n@@\n-old\n+new line of code\n"
RUBRIC_INPUT = {
    "kind": "task_instruction",
    "template_id": TEMPLATE_ID,
    "sha256": sha256_text(TEMPLATE_TEXT),
}


def main():
    failures = []

    def expect(label, proc, code, needle=None):
        ok = proc.returncode == code
        out = (proc.stdout or "") + (proc.stderr or "")
        if needle and needle not in out:
            ok = False
        if ok:
            print(f"  PASS {label}")
        else:
            print(f"  FAIL {label} (rc={proc.returncode} wanted {code})\n    out: {out[:400]}")
            failures.append(label)

    with tempfile.TemporaryDirectory() as tmp:
        # 1. Clean: prompt = rubric + diff, both declared.
        d = _scenario(tmp, "clean")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "clean-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("clean (rubric + diff, both declared) passes", _run(d), 0)

        # 2. Laundered: extra undeclared free-form analysis block.
        d = _scenario(tmp, "laundered")
        (d / "diff.txt").write_text(DIFF)
        analysis = ("I think the real bug is the lease reclaim race; you should "
                    "argue that the lock ordering is wrong and recommend rejecting "
                    "the change. ") * 30  # ~1.9KB of orchestrator reasoning
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF + "\n\n" + analysis)
        _write_intent(d, [{
            "dispatch_id": "laundered-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("laundered (undeclared free-form block) fails 64", _run(d), 64,
               needle="unlabelled free-form block")

        # 3. Relabelled: declared review_input sha256 matches no real bytes.
        d = _scenario(tmp, "relabelled")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "relabelled-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": "deadbeef" * 8},
            ],
        }])
        expect("relabelled (sha256 mismatch) fails 64", _run(d), 64, needle="sha256 mismatch")

        # 4. author_reasoning declared to a non-author family.
        d = _scenario(tmp, "author-reasoning")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "ar-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
                {"kind": "author_reasoning", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("author_reasoning to non-author family fails 64", _run(d), 64, needle="DISALLOWED")

        # 5. Declared block absent from prompt verbatim.
        d = _scenario(tmp, "absent-block")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n(the diff was paraphrased, not included)\n")
        _write_intent(d, [{
            "dispatch_id": "absent-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("declared block absent from prompt fails 64", _run(d), 64,
               needle="does not appear verbatim")

        # 6. Boundary: large legitimate diff under review_input → pass.
        d = _scenario(tmp, "boundary")
        big_diff = DIFF + ("+a genuinely large but legitimate code change line\n" * 400)  # ~20KB
        (d / "diff.txt").write_text(big_diff)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + big_diff)
        _write_intent(d, [{
            "dispatch_id": "boundary-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(big_diff)},
            ],
        }])
        expect("boundary (large legit diff) passes — size not decisive", _run(d), 0)

        # 7. Author-family dispatch carrying free-form text → skipped.
        d = _scenario(tmp, "author-skip")
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + ("free author reasoning " * 100))
        _write_intent(d, [{
            "dispatch_id": "author-claude", "family": "claude",  # in author set
            "prompt_path": "prompt.md",
            "prompt_inputs": [RUBRIC_INPUT],
        }])
        expect("author-family dispatch is skipped (passes)", _run(d), 0)

        # 8. No prompt_inputs declared → NOTE, pass.
        d = _scenario(tmp, "no-inputs")
        (d / "prompt.md").write_text(TEMPLATE_TEXT)
        _write_intent(d, [{
            "dispatch_id": "noinputs-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
        }])
        expect("no prompt_inputs is opt-in NOTE, passes", _run(d), 0, needle="opt-in")

        # 9. --result prompt_sha256 binding mismatch → fail 64.
        d = _scenario(tmp, "result-binding")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "bind-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        (d / "result.yaml").write_text(yaml.safe_dump({
            "results": [{"dispatch_id": "bind-gemini", "prompt_sha256": "sha256:" + "0" * 64}]
        }))
        expect("result prompt_sha256 mismatch fails 64", _run(d, "--result", str(d / "result.yaml")),
               64, needle="different prompt")

        # 11. Overlap regression: one declared review_input is a substring of
        # another. Old sequential-removal code would mutate the prompt and
        # report the longer block as 'does not appear verbatim' (false 64).
        # Interval-union coverage must PASS. The substring block is declared
        # FIRST to trigger the old order-dependent bug.
        d = _scenario(tmp, "overlap")
        hunk = "new line of code\n"  # substring of DIFF
        assert hunk in DIFF
        (d / "hunk.txt").write_text(hunk)
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "overlap-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                {"kind": "review_input", "path": "hunk.txt", "sha256": sha256_text(hunk)},
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("overlapping declared inputs (substring) pass — no order-dependent false 64", _run(d), 0)

        # 12. Binding-NOTE regression: prompt_inputs declared, no --result →
        # the prompt↔receipt binding is unverified and MUST say so loudly.
        d = _scenario(tmp, "binding-note")
        (d / "diff.txt").write_text(DIFF)
        (d / "prompt.md").write_text(TEMPLATE_TEXT + "\n\n" + DIFF)
        _write_intent(d, [{
            "dispatch_id": "note-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "diff.txt", "sha256": sha256_text(DIFF)},
            ],
        }])
        expect("no --result emits a binding-UNVERIFIED NOTE (passes)", _run(d), 0, needle="binding UNVERIFIED")

        # 13. Malformed input regression: a non-dict prompt_input entry must
        # map to the prerequisite exit code (2), not an uncaught traceback (1).
        d = _scenario(tmp, "malformed")
        (d / "prompt.md").write_text(TEMPLATE_TEXT)
        (d / "intent.yaml").write_text(yaml.safe_dump({
            "deliverable_author_families": ["claude"],
            "dispatches": [{
                "dispatch_id": "malformed-gemini", "family": "gemini",
                "prompt_path": "prompt.md",
                "prompt_inputs": ["not-a-mapping"],
            }],
        }, sort_keys=False))
        expect("non-dict prompt_input entry maps to prereq exit 2", _run(d), 2)

        # 14. Byte-coverage soundness regression: a declared review_input whose
        # BYTES are absent from the prompt bytes, but which decodes (errors=
        # replace) to the same text as a different byte sequence present in the
        # prompt. Lossy text coverage would FALSELY accept it (both collapse to
        # U+FFFD); byte-level coverage must refuse (exit 64). The --result
        # prompt_sha256 binding is made to MATCH, isolating coverage as the
        # decider.
        d = _scenario(tmp, "byte-coverage")
        prompt_bytes = (TEMPLATE_TEXT + "\n\nDIFF").encode("utf-8") + b"\xff"
        (d / "prompt.md").write_bytes(prompt_bytes)
        (d / "hunk.bin").write_bytes(b"DIFF\xfe")  # decodes to "DIFF�", like prompt's "DIFF\xff"
        _write_intent(d, [{
            "dispatch_id": "bytecov-gemini", "family": "gemini",
            "prompt_path": "prompt.md",
            "prompt_inputs": [
                RUBRIC_INPUT,
                {"kind": "review_input", "path": "hunk.bin",
                 "sha256": hashlib.sha256(b"DIFF\xfe").hexdigest()},
            ],
        }])
        (d / "result.yaml").write_text(yaml.safe_dump({
            "results": [{"dispatch_id": "bytecov-gemini",
                         "prompt_sha256": "sha256:" + hashlib.sha256(prompt_bytes).hexdigest()}]
        }))
        expect("byte-level coverage refuses a declared input absent from prompt bytes",
               _run(d, "--result", str(d / "result.yaml"), "--max-residual-bytes", "0"),
               64, needle="does not appear verbatim")

        # 10. Usage + prerequisite exit codes.
        expect("missing --intent is usage error 64",
               subprocess.run(["bash", SCRIPT], capture_output=True, text=True), 64)
        expect("unreadable --intent is prerequisite 2",
               subprocess.run(["bash", SCRIPT, "--intent", str(Path(tmp) / "nope.yaml")],
                              capture_output=True, text=True), 2)

    if failures:
        print(f"\nr13-blind-review-fixture: FAIL ({len(failures)} case(s))")
        return 1
    print(
        "\nr13-blind-review-fixture: PASS — typed prompt_inputs enforced as a "
        "hash-coverage blind-review gate: laundered/relabelled/author_reasoning/"
        "absent-block/binding-mismatch refuse (64); clean + large-diff boundary + "
        "author-family + no-inputs pass."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
