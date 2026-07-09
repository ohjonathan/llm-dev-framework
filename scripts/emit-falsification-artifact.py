#!/usr/bin/env python3
"""Emit V2-I127 advisory falsification request/adjudication artifacts."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - shell wrappers surface this.
    print("emit-falsification-artifact: PyYAML is required", file=sys.stderr)
    raise SystemExit(2)


VALID_REQUEST_STAGES = ("bootstrap", "post-board", "rerun")
VALID_ADJUDICATION_STAGES = ("bootstrap", "post_board", "rerun")


def fail(message: str) -> None:
    print(f"emit-falsification-artifact: {message}", file=sys.stderr)
    raise SystemExit(64)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as exc:
        fail(f"cannot write {path}: {exc}")


def load_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(read_text(path)) or {}
    except yaml.YAMLError as exc:
        fail(f"cannot parse YAML from {path}: {exc}")
    if not isinstance(data, dict):
        fail(f"{path} must contain a YAML mapping")
    return data


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def normalize_stage(stage: str) -> str:
    return stage.replace("-", "_")


def manifest_context(path: Path) -> dict[str, Any]:
    manifest = load_yaml(path)
    return {
        "path": rel(path),
        "id": manifest.get("id") or manifest.get("slug") or path.stem,
        "summary": manifest.get("summary") or "",
        "version": manifest.get("manifest_version") or "",
    }


def stance_block() -> str:
    charter = Path(__file__).resolve().parents[1] / "docs/v2/falsification-review-charter.md"
    text = read_text(charter)
    marker = "## The falsification charter"
    idx = text.find(marker)
    if idx == -1:
        fail(f"cannot find {marker!r} in {charter}")
    match = re.search(r"```(.*?)```", text[idx:], re.DOTALL)
    if not match:
        fail(f"cannot find fenced stance block in {charter}")
    return match.group(1).strip()


def frontmatter(kind: str, stage: str, manifest_path: str, status: str) -> str:
    return "\n".join(
        [
            "---",
            f"artifact_kind: {kind}",
            f"stage: {stage}",
            f"manifest_path: {manifest_path}",
            "lifecycle_effect: none",
            "evidence_effect: none",
            "strict_p3_evidence: false",
            f"status: {status}",
            "---",
            "",
        ]
    )


def request_kind(stage: str) -> str:
    return {
        "bootstrap": "bootstrap-falsification-request",
        "post_board": "post-board-falsification-request",
        "rerun": "falsification-rerun-request",
    }[stage]


def build_request(args: argparse.Namespace) -> str:
    stage = normalize_stage(args.stage)
    manifest = manifest_context(Path(args.manifest))
    title_stage = stage.replace("_", " ").title()
    prior = args.prior_finding or "<prior finding id>"
    rerun_mode = args.rerun_mode or "targeted"
    ask = {
        "bootstrap": (
            "Attack the manifest, handoff, scope, gate rows, and launch "
            "conditions for contradictions that would deadlock implementation."
        ),
        "post_board": (
            "Attack the reviewed tree after strict-P3 concurrence. Re-derive "
            "the core invariant yourself and try to construct a breaking input."
        ),
        "rerun": (
            f"Re-attack {prior}. Mode={rerun_mode}. If targeted, prove the "
            "prior repro no longer works; if fresh, look for new breaks caused "
            "by the fix."
        ),
    }[stage]
    return (
        frontmatter(request_kind(stage), stage, manifest["path"], "ready")
        + f"# {title_stage} Advisory Falsification Request\n\n"
        + "## Stance\n\n"
        + "```text\n"
        + stance_block()
        + "\n```\n\n"
        + "## Fluid ask\n\n"
        + f"{ask}\n\n"
        + "## Context\n\n"
        + f"- Manifest: `{manifest['path']}`\n"
        + f"- Deliverable: `{manifest['id']}`\n"
        + f"- Manifest version: `{manifest['version']}`\n"
        + f"- Summary: {manifest['summary'] or 'not declared'}\n\n"
        + "## Output\n\n"
        + "Post one terse paragraph: what you attacked, verdict, and any repro. "
        + "Do not claim approval, concurrence, certification, D.6 approval, "
        + "merge readiness, or release authority.\n"
    )


def build_adjudication(args: argparse.Namespace) -> str:
    stage = normalize_stage(args.stage)
    manifest = manifest_context(Path(args.manifest))
    title_stage = stage.replace("_", " ").title()
    return (
        frontmatter("falsification-adjudication", stage, manifest["path"], "draft")
        + f"# {title_stage} Falsification Adjudication\n\n"
        + "## Boundary\n\n"
        + "This artifact records implementation-orchestrator dispositions for "
        + "advisory falsification findings. It is not review-family evidence, "
        + "strict-P3 evidence, D.5 verification, D.6 approval, merge authority, "
        + "or release authority.\n\n"
        + "## Finding dispositions\n\n"
        + "Use `No reproduced blockers found.` when the pass produced no finding "
        + "requiring disposition. Otherwise fill the table below.\n\n"
        + "| Finding ID | Disposition | Status | Rationale | Evidence | Follow-up |\n"
        + "| --- | --- | --- | --- | --- | --- |\n"
        + "| none | accepted-nonblocking | closed | No reproduced blockers found. | falsification review reported no reproduced blocker | none |\n"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scripts/llm-dev falsification")
    sub = parser.add_subparsers(dest="command", required=True)

    request = sub.add_parser("request", help="emit an advisory falsification request")
    request.add_argument("stage", choices=VALID_REQUEST_STAGES)
    request.add_argument("--manifest", required=True)
    request.add_argument("--out", required=True)
    request.add_argument("--rerun-mode", choices=("targeted", "fresh"))
    request.add_argument("--prior-finding")

    adjudication = sub.add_parser("adjudication", help="emit an adjudication scaffold")
    adjudication.add_argument("--manifest", required=True)
    adjudication.add_argument("--stage", required=True, choices=VALID_ADJUDICATION_STAGES)
    adjudication.add_argument("--out", required=True)
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "request":
        text = build_request(args)
    elif args.command == "adjudication":
        text = build_adjudication(args)
    else:  # pragma: no cover - argparse prevents this.
        fail(f"unknown command {args.command}")
    out = Path(args.out)
    write_text(out, text)
    print(f"emit-falsification-artifact: wrote {rel(out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
