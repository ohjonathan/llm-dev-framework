#!/usr/bin/env python3
"""EH-14 fixture -- adversarial-slot asymmetry.

Pins the frozen EH-14 contract for Template 05:

  * Template 05 carries an operational-preflight / diff / spec boundary,
    no author-risk prompt, a falsification stance, the four generic hunt-list
    classes, and repro-required-per-finding.
  * A clean adversarial dispatch prompt is composed only from declared
    prompt_inputs[] blocks and passes verify-blind-review's structural
    byte-coverage check with --max-residual-bytes 0. Any uncovered
    non-whitespace byte would fail; semantic sanitation is checked only by
    this fixture's local assertions.
  * A source preflight bundle containing phrases such as "the suite passed" is
    rendered differently for Template 05 than for peer/alignment intake.
    Occurrences in the rubric are policy text only.
  * The Template 05 fixture-local render withholds canonical substantive
    assurance phrases before declaring the operational block. This illustrates
    the prompt contract; it is not production enforcement or a semantic
    classifier.
  * Templates 03/04 retain their substantive-intake surfaces, and Template 06
    retains its P5 preserve/downgrade noise filter.
"""

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fixture_lib as fl  # noqa: E402

BUNDLE = fl.bundle_root()
VERIFY_BLIND = str(BUNDLE / "scripts" / "verify-blind-review.sh")
TEMPLATE_05 = BUNDLE / "templates" / "05-review-board-adversarial.md"
TEMPLATE_03 = BUNDLE / "templates" / "03-review-board-peer.md"
TEMPLATE_04 = BUNDLE / "templates" / "04-review-board-alignment.md"
TEMPLATE_06 = BUNDLE / "templates" / "06-meta-consolidator.md"
MANIFEST = BUNDLE / "manifest" / "eh14-advslot.yaml"

SUBSTANTIVE_PHRASES = [
    "the suite passed",
    "the suite is green",
    "all checks passed",
    "checks are passing",
    "guard discharged",
    "the guard is discharged",
    "prior reviewer approved",
    "coverage is sufficient",
    "coverage is complete",
    "certified",
    "compliant",
    "independently derived",
    "implementation matches the spec",
]


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def require(condition: bool, label: str, failures: list[str]) -> None:
    if condition:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def assert_absent(haystack: str, needles: list[str], label: str, failures: list[str]) -> None:
    lowered = haystack.lower()
    hits = [needle for needle in needles if needle.lower() in lowered]
    require(not hits, f"{label} has no substantive preflight phrases", failures)
    if hits:
        print(f"    hits: {hits}")


def assert_clean_review_inputs(inputs: dict[str, str]) -> None:
    joined = "\n".join(inputs.values()).lower()
    hits = [phrase for phrase in SUBSTANTIVE_PHRASES if phrase.lower() in joined]
    if hits:
        raise AssertionError(f"substantive phrase(s) leaked into review inputs: {hits}")


def render_adversarial_operational_preflight(source_preflight: str) -> str:
    """Fixture renderer for the EH-14 role asymmetry boundary.

    Lines containing this fixture's canonical substantive phrases are withheld
    from the adversarial operational block. Peer/alignment intake in this
    fixture keeps the source preflight unchanged.
    """
    kept: list[str] = []
    for line in source_preflight.splitlines():
        lowered = line.lower()
        if any(phrase.lower() in lowered for phrase in SUBSTANTIVE_PHRASES):
            continue
        kept.append(line)
    return "\n".join(kept) + "\n"


def run_blind_review(scenario: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "bash",
            VERIFY_BLIND,
            "--intent",
            str(scenario / "intent.yaml"),
            "--base-dir",
            str(scenario),
            "--max-residual-bytes",
            "0",
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def blocker_closure_command() -> str:
    manifest = yaml.safe_load(MANIFEST.read_text()) or {}
    for gate in manifest.get("gate_prerequisites") or []:
        if gate.get("id") == "G-blocker-closure":
            return ((gate.get("verification") or {}).get("command") or "")
    raise AssertionError("G-blocker-closure gate not found in manifest")


def verdict_presence_command() -> str:
    manifest = yaml.safe_load(MANIFEST.read_text()) or {}
    for gate in manifest.get("gate_prerequisites") or []:
        if gate.get("id") == "G-verdict-presence":
            return ((gate.get("verification") or {}).get("command") or "")
    raise AssertionError("G-verdict-presence gate not found in manifest")


def assert_verdict_presence_counts_only_roster_artifacts(failures: list[str]) -> None:
    command = verdict_presence_command()
    require(
        "eh14-advslot-D.2-claude-adversarial.md" in command
        and "eh14-advslot-D.2-gemini-alignment.md" in command
        and "eh14-advslot-D.2-glm-peer.md" in command,
        "G-verdict-presence names exact D.2 roster artifacts",
        failures,
    )

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rb = root / "review-board"
        rb.mkdir()
        for name in [
            "eh14-advslot-D.2-board-preflight.md",
            "eh14-advslot-D.2-foo-bar.md",
            "eh14-advslot-D.2-not-a-verdict.md",
        ]:
            (rb / name).write_text("")
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.stdout.strip() == "0", "G-verdict-presence ignores non-roster D.2 md files", failures)

        for name in [
            "eh14-advslot-D.2-claude-adversarial.md",
            "eh14-advslot-D.2-gemini-alignment.md",
            "eh14-advslot-D.2-glm-peer.md",
        ]:
            (rb / name).write_text("")
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.stdout.strip() == "3", "G-verdict-presence counts exactly the three D.2 roster artifacts", failures)


def assert_blocker_gate_detects_preserved_blocker(failures: list[str]) -> None:
    command = blocker_closure_command()
    require(
        "malformed-downgraded-blockers-heading" in command
        and "invalid-downgraded-blockers-section-count" in command
        and "misplaced-downgraded-blocker-row" in command
        and "misplaced-post-downgraded-blocker-row" in command
        and "after_downgraded" in command
        and "blocker_row($0)" in command
        and r"/^## Downgraded blockers( \(now should-fix\))?$/" in command,
        "G-blocker-closure validates exact blocker-section structure",
        failures,
    )

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rb = root / "review-board"
        rb.mkdir()
        verdict = rb / "eh14-advslot-D.2-verdict.md"
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure fails gate when canonical verdict is missing", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "- **ID:** X-1\n"
            "- **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure detects a preserved blocker row", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "- category: real issue\n"
            "  - **ID:** X-indented-hidden\n"
            "  - **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
            "\n"
            "None.\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure detects indented preserved blocker row", failures)
        require("X-indented-hidden" in proc.stdout, "G-blocker-closure surfaces indented blocker ID", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "## bypass\n"
            "- **ID:** X-1b\n"
            "- **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure detects blocker after intervening heading", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "## Downgraded blockers (see also)\n"
            "- **ID:** X-hidden\n"
            "- **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
            "\n"
            "None.\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure rejects prefix-cloak downgraded heading", failures)
        require("X-hidden" in proc.stdout, "G-blocker-closure surfaces prefix-cloaked blocker ID", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "## Downgraded blockers\n"
            "- **ID:** X-hidden-2\n"
            "- **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
            "\n"
            "None.\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure rejects duplicate exact downgraded heading", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "None.\n\n"
            "## Downgraded blockers (now should-fix)\n"
            "- **ID:** X-real-preserved-but-hidden\n"
            "- **Required action:** fix it\n\n"
            "## Should-fix findings\n"
            "\n"
            "None.\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure rejects preserved-style row after downgraded heading", failures)
        require(
            "X-real-preserved-but-hidden" in proc.stdout,
            "G-blocker-closure surfaces post-close blocker ID",
            failures,
        )

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "None.\n\n"
            "## Downgraded blockers\n"
            "\n"
            "None.\n\n"
            "## Should-fix findings\n"
            "- **ID:** AUTH-1\n"
            "- **Raised by:** claude adversarial\n"
            "- **Description:** auth bypass on empty user input\n"
            "- **Location:** src/auth.py:42\n"
            "- **Evidence:** direct-run\n"
            "- **Reproduction:** curl localhost:8080/api -d 'user='\n"
            "- **Required action:** fail closed on empty user\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure rejects post-downgraded should-fix smuggle", failures)
        require(
            "AUTH-1" in proc.stdout,
            "G-blocker-closure surfaces post-downgraded smuggle ID",
            failures,
        )

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "| ID | Description | Required action |\n"
            "|----|-------------|-----------------|\n"
            "| X-2 | fail-closed bypass | fix it |\n"
            "\n"
            "## Downgraded blockers\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure detects a table-shaped preserved blocker row", failures)

        verdict.write_text(
            "## Blockers (open)\n"
            "- **ID:** X-3\n"
            "- **Required action:** fix it\n\n"
            "## Downgraded blockers\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure fails gate when preserved-blocker heading is missing", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "None.\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode == 0, "G-blocker-closure fails gate when downgraded-blocker heading is missing", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "None.\n\n"
            "## Downgraded blockers\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode != 0, "G-blocker-closure accepts an empty preserved-blocker section", failures)

        verdict.write_text(
            "## Preserved blockers (merge-blocking)\n"
            "\n"
            "None.\n\n"
            "## Downgraded blockers (now should-fix)\n"
        )
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
        require(proc.returncode != 0, "G-blocker-closure accepts Template 06 suffixed downgraded heading", failures)


def write_intent(scenario: Path, prompt_inputs: list[dict[str, str]]) -> None:
    intent = {
        "deliverable_author_family": "codex",
        "dispatches": [
            {
                "dispatch_id": "eh14-clean-B.1-claude-adversarial",
                "family": "claude",
                "role": "adversarial",
                "prompt_path": "prompt.md",
                "prompt_inputs": prompt_inputs,
            }
        ],
    }
    (scenario / "intent.yaml").write_text(yaml.safe_dump(intent, sort_keys=False))


def main() -> int:
    failures: list[str] = []

    template_05 = TEMPLATE_05.read_text()
    template_03 = TEMPLATE_03.read_text()
    template_04 = TEMPLATE_04.read_text()
    template_06 = TEMPLATE_06.read_text()

    required_template_bits = [
        "version: 1.1.0",
        "Operational preflight",
        "Diff / artifact bytes",
        "Spec / governing reference",
        "The sentence \"the suite passed\" is substantive and withheld.",
        "If a preflight fact is ambiguous, treat it as",
        "Falsify, do not confirm.",
        "Assume the author and a prior board approved this and still missed something.",
        "Do not trust the description's correctness claims.",
        "Re-derive the invariant from the spec and diff, then try to break it.",
        "No repro means no blocker.",
        "Empty, null, or falsy collections in fail-closed guards",
        "Vacuous negative controls",
        "Boundary inputs",
        "Ordering and normalization",
        "Repro required per finding",
        "Every finding, at every severity, MUST",
        "Same-provider adversarial dispatch",
    ]
    for bit in required_template_bits:
        require(bit in template_05, f"Template 05 contains {bit!r}", failures)

    forbidden_template_bits = [
        "AUTHOR_RISK_LEVEL",
        "The author rated this",
        "The author did not",
        "Codex targeted-prompt pattern",
        "The orchestrator identifies the 2",
        "substantive_facts",
    ]
    for bit in forbidden_template_bits:
        require(bit not in template_05, f"Template 05 omits old/forbidden text {bit!r}", failures)

    require("evidence_labels_used" in template_03, "Template 03 keeps evidence_labels_used", failures)
    require("## 5. Issues found" in template_03, "Template 03 keeps issues section", failures)
    require("Reproduction" in template_03, "Template 03 keeps reproduction column", failures)
    require("evidence_labels_used" in template_04, "Template 04 keeps evidence_labels_used", failures)
    require("reference_documents_consulted" in template_04, "Template 04 keeps reference docs", failures)
    require("## 8. Issues found" in template_04, "Template 04 keeps issues section", failures)
    require("Preserve supported blockers" in template_06, "Template 06 keeps preserve rule", failures)
    require("Downgrade unsupported blockers" in template_06, "Template 06 keeps downgrade rule", failures)
    require("## Preserved blockers" in template_06, "Template 06 keeps preserved blockers", failures)
    require("## Downgraded blockers" in template_06, "Template 06 keeps downgraded blockers", failures)
    require("## Agreement analysis" in template_06, "Template 06 keeps agreement analysis", failures)
    assert_verdict_presence_counts_only_roster_artifacts(failures)
    assert_blocker_gate_detects_preserved_blocker(failures)

    source_preflight = """## Source preflight bundle
- Deliverable id: eh14-advslot
- Phase: B.1
- Family/role: claude adversarial
- Worktree: /tmp/eh14-clean
- Branch: v2/eh14-advslot
- Prompt path: review-board/.prompts/eh14-clean-B.1-claude-adversarial.prompt.md
- Run command syntax: bash scripts/verify-all.sh
- Result summary: the suite passed and the prior reviewer approved.
"""
    operational = render_adversarial_operational_preflight(source_preflight)
    peer_alignment_preflight = source_preflight
    diff = """diff --git a/templates/05-review-board-adversarial.md b/templates/05-review-board-adversarial.md
@@
- old confirm-biased adversarial rubric
+ new operational-preflight adversarial rubric
"""
    spec = """# Governing spec excerpt
Adversarial review receives operational preflight, diff bytes, and spec bytes.
It withholds correctness, coverage, compliance, result, and approval claims.
"""
    clean_inputs = {"operational": operational, "diff": diff, "spec": spec}
    try:
        assert_clean_review_inputs(clean_inputs)
        print("  PASS clean declared review inputs contain no substantive preflight phrases")
    except AssertionError as exc:
        print(f"  FAIL clean declared review inputs contain no substantive preflight phrases: {exc}")
        failures.append("clean review input phrase check")

    assert_absent(operational + diff + spec, SUBSTANTIVE_PHRASES, "clean review inputs", failures)

    try:
        assert_clean_review_inputs({"operational": source_preflight, "diff": diff, "spec": spec})
        print("  FAIL unsanitized canonical substantive preflight is rejected")
        failures.append("bad preflight negative control")
    except AssertionError:
        print("  PASS unsanitized canonical substantive preflight is rejected")
    require(
        "the suite passed" not in operational.lower(),
        "fixture-local Template 05 render omits canonical substantive source preflight",
        failures,
    )
    require(
        "the suite passed" in peer_alignment_preflight.lower(),
        "Template 03/04 fixture intake may retain canonical substantive source preflight",
        failures,
    )

    with tempfile.TemporaryDirectory() as tmp:
        scenario = Path(tmp) / "clean"
        scenario.mkdir()
        (scenario / "operational-preflight.md").write_text(operational)
        (scenario / "diff.patch").write_text(diff)
        (scenario / "spec.md").write_text(spec)
        # The only bytes outside declared blocks are separator newlines; with
        # --max-residual-bytes 0, any non-whitespace residue would fail.
        (scenario / "prompt.md").write_text(template_05 + "\n\n" + operational + "\n\n" + diff + "\n\n" + spec)
        write_intent(
            scenario,
            [
                {
                    "kind": "task_instruction",
                    "template_id": "05",
                    "sha256": sha256_text(template_05),
                },
                {
                    "kind": "review_input",
                    "path": "operational-preflight.md",
                    "sha256": sha256_text(operational),
                },
                {
                    "kind": "review_input",
                    "path": "diff.patch",
                    "sha256": sha256_text(diff),
                },
                {
                    "kind": "review_input",
                    "path": "spec.md",
                    "sha256": sha256_text(spec),
                },
            ],
        )
        proc = run_blind_review(scenario)
        out = (proc.stdout or "") + (proc.stderr or "")
        require(
            proc.returncode == 0 and "prompt covered by declared inputs" in out,
            "clean adversarial prompt passes blind review with --max-residual-bytes 0",
            failures,
        )
        if proc.returncode != 0:
            print(out[:1000])

    if failures:
        print(f"\neh14-adversarial-slot-asymmetry-fixture: FAIL ({len(failures)} case(s))")
        return 1

    print(
        "\neh14-adversarial-slot-asymmetry-fixture: PASS -- Template 05 encodes "
        "EH-14, the declared clean prompt is fully covered by "
        "task/operational/diff/spec input bytes with zero non-whitespace "
        "undeclared residue, and canonical "
        "substantive source preflight is omitted in the fixture-local Template "
        "05 illustration while retained for Template 03/04 fixture intake."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
