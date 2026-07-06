#!/usr/bin/env python3
"""Emit bounded, non-evidence goal cards for human-operated goal mode."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - exercised by shell-level dependency checks.
    print("emit-goal-card: PyYAML is required", file=sys.stderr)
    raise SystemExit(2)


DEFAULT_MAX_CHARS = 2000
VALID_KINDS = ("orchestrator", "worker", "continuation", "verify")
VALID_SURFACES = ("plain", "codex", "claude", "agy")


def fail(message: str) -> None:
    print(f"emit-goal-card: {message}", file=sys.stderr)
    raise SystemExit(64)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def load_yaml_file(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(read_text(path)) or {}
    except yaml.YAMLError as exc:
        fail(f"cannot parse YAML from {path}: {exc}")
    if not isinstance(data, dict):
        fail(f"{path} must contain a YAML mapping")
    return data


def parse_markdown_frontmatter(path: Path) -> tuple[dict[str, Any], str | None]:
    text = read_text(path)
    frontmatter: dict[str, Any] = {}
    body = text
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            raw = text[4:end]
            body = text[end + 5 :]
            try:
                parsed = yaml.safe_load(raw) or {}
            except yaml.YAMLError as exc:
                fail(f"cannot parse frontmatter from {path}: {exc}")
            if isinstance(parsed, dict):
                frontmatter = parsed
            else:
                fail(f"{path} frontmatter must be a YAML mapping")
    title = None
    for line in body.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    return frontmatter, title


def parse_tracker_row(path: Path, slice_id: str) -> dict[str, str]:
    lines = read_text(path).splitlines()
    header: list[str] | None = None
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        normalized = [strip_markdown(cell).lower() for cell in cells]
        if "slice" in normalized and "status" in normalized:
            header = [strip_markdown(cell).lower().replace(" ", "_") for cell in cells]
            continue
        if header and any(cell == "---" or set(cell) <= {"-", ":"} for cell in normalized):
            continue
        if header and cells and strip_markdown(cells[0]) == slice_id:
            row: dict[str, str] = {}
            for idx, key in enumerate(header):
                if idx < len(cells):
                    row[key] = strip_markdown(cells[idx])
            return row
    fail(f"tracker row for {slice_id!r} not found in {path}")


def strip_markdown(value: str) -> str:
    value = value.strip()
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = re.sub(r"\*\*([^*]*)\*\*", r"\1", value)
    return value.strip()


def short(value: Any, limit: int = 220) -> str:
    text = " ".join(str(value).split())
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def comma(items: list[str], limit: int = 6) -> str:
    cleaned = [item for item in items if item]
    if not cleaned:
        return "none declared"
    if len(cleaned) > limit:
        return ", ".join(cleaned[:limit]) + f", and {len(cleaned) - limit} more"
    return ", ".join(cleaned)


def manifest_context(manifest_path: Path) -> dict[str, Any]:
    manifest = load_yaml_file(manifest_path)
    artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), dict) else {}
    scope = manifest.get("scope") if isinstance(manifest.get("scope"), dict) else {}
    references = manifest.get("references") if isinstance(manifest.get("references"), list) else []
    return {
        "path": rel(manifest_path),
        "id": manifest.get("id") or manifest.get("slug") or manifest_path.stem,
        "summary": manifest.get("summary"),
        "artifacts": artifacts,
        "scope": scope,
        "references": references,
        "model_assignments": manifest.get("model_assignments") or [],
        "smoke_checks": manifest.get("smoke_checks") or [],
        "gate_prerequisites": manifest.get("gate_prerequisites") or [],
    }


def assignment_for(manifest: dict[str, Any], phase: str, family: str) -> str | None:
    for entry in manifest.get("model_assignments") or []:
        if not isinstance(entry, dict) or str(entry.get("phase")) != phase:
            continue
        assignments = entry.get("assignments")
        if isinstance(assignments, dict) and family in assignments:
            return str(assignments[family])
    return None


def phase_checks(manifest: dict[str, Any], phase: str) -> list[str]:
    checks: list[str] = []
    for entry in manifest.get("smoke_checks") or []:
        if not isinstance(entry, dict) or str(entry.get("phase")) != phase:
            continue
        for check in entry.get("checks") or []:
            if isinstance(check, dict) and check.get("command"):
                checks.append(str(check["command"]))
    return checks


def gate_commands(manifest: dict[str, Any]) -> list[str]:
    commands: list[str] = []
    for gate in manifest.get("gate_prerequisites") or []:
        if not isinstance(gate, dict):
            continue
        verification = gate.get("verification")
        if isinstance(verification, dict) and verification.get("command"):
            commands.append(str(verification["command"]))
    return commands


def read_first_from_manifest(manifest: dict[str, Any]) -> list[str]:
    paths = [manifest["path"]]
    artifacts = manifest.get("artifacts") or {}
    for key in ("spec", "final_approval", "retro"):
        value = artifacts.get(key)
        if value and "<" not in str(value):
            paths.append(str(value))
    for ref in manifest.get("references") or []:
        if isinstance(ref, dict) and ref.get("path"):
            paths.append(str(ref["path"]))
    return paths


def base_boundaries() -> str:
    return (
        "Goal cards are operator-owned launch aids only. Do not treat goal-mode "
        "status as evidence, do not create receipts or lifecycle artifacts from "
        "this card, and never claim review certification, D.6 approval, merge "
        "readiness, or release authority from it."
    )


def build_orchestrator(args: argparse.Namespace) -> dict[str, str]:
    parts: list[str] = []
    context: list[str] = []
    read_first: list[str] = []
    done: list[str] = []

    if args.handoff:
        fm, title = parse_markdown_frontmatter(Path(args.handoff))
        label = title or fm.get("id") or Path(args.handoff).stem
        parts.append(f"execute the operator-owned work described by {rel(Path(args.handoff))}")
        context.append(f"handoff={rel(Path(args.handoff))}")
        if fm.get("id"):
            context.append(f"handoff_id={fm['id']}")
        read_first.append(rel(Path(args.handoff)))
        if title:
            context.append(f"title={short(title, 120)}")
    if args.tracker and args.slice:
        row = parse_tracker_row(Path(args.tracker), args.slice)
        context.append(f"tracker={rel(Path(args.tracker))} row={args.slice}")
        if row.get("scope"):
            parts.append(f"advance {args.slice}: {short(row['scope'])}")
        if row.get("status"):
            context.append(f"tracker_status={short(row['status'], 120)}")
        read_first.append(rel(Path(args.tracker)))
    if args.manifest:
        manifest = manifest_context(Path(args.manifest))
        context.append(f"manifest={manifest['path']} id={manifest['id']}")
        if manifest.get("summary"):
            parts.append(f"advance manifest {manifest['id']}: {short(manifest['summary'])}")
        read_first.extend(read_first_from_manifest(manifest))
        done.extend(gate_commands(manifest))

    if not parts:
        fail("orchestrator requires --handoff, --tracker --slice, or --manifest")

    return {
        "objective": "; ".join(parts),
        "context": "; ".join(context) or "operator-supplied orchestrator context",
        "read_first": comma(unique(read_first)),
        "done": done_text(done, "Complete the requested adapter work, run declared checks, or surface a framework-defined halt."),
        "halt": "Halt if the requested orchestration would cross the goal-card boundary.",
    }


def build_worker(args: argparse.Namespace) -> dict[str, str]:
    if not (args.manifest and args.phase and args.role and args.family):
        fail("worker requires --manifest, --phase, --role, and --family")
    manifest = manifest_context(Path(args.manifest))
    declared_role = assignment_for(manifest, args.phase, args.family)
    checks = phase_checks(manifest, args.phase)
    assignment = (
        f"manifest assignment confirms role={declared_role}"
        if declared_role
        else "manifest assignment for this exact family/phase was not found; confirm before launch"
    )
    return {
        "objective": f"perform {args.phase} {args.role} work for {manifest['id']} as {args.family}",
        "context": f"manifest={manifest['path']} id={manifest['id']}; phase={args.phase}; role={args.role}; family={args.family}; {assignment}",
        "read_first": comma(unique(read_first_from_manifest(manifest) + ["templates/01-worker-session-contract.md"])),
        "done": done_text(checks, "Produce only the assigned worker artifact or an explicit halt/surface report under the existing worker contract."),
        "halt": "Halt if scope, role, family, or writable paths do not match the manifest or dispatch context.",
    }


def build_continuation(args: argparse.Namespace) -> dict[str, str]:
    if not args.halt_report:
        fail("continuation requires --halt-report")
    fm, title = parse_markdown_frontmatter(Path(args.halt_report))
    phase = args.phase or fm.get("phase")
    role = args.role or fm.get("role")
    family = args.family or fm.get("family")
    if not (phase and role and family):
        fail("continuation requires phase, role, and family from flags or halt-report frontmatter")
    deliverable = args.deliverable_id or fm.get("deliverable_id") or fm.get("id") or "<deliverable>"
    reason = fm.get("halt_reason") or fm.get("reason") or title or "halt report"
    return {
        "objective": f"resume halted {phase}/{role}/{family} work for {deliverable}",
        "context": f"halt_report={rel(Path(args.halt_report))}; phase={phase}; role={role}; family={family}; halt_reason={short(reason, 160)}",
        "read_first": rel(Path(args.halt_report)),
        "done": "Resolve only the missing or flagged continuation work, preserve valid prior work, rerun relevant checks, or surface a continued halt.",
        "halt": "Halt if the report lacks enough structured context to continue without guessing lifecycle state.",
    }


def build_verify(args: argparse.Namespace) -> dict[str, str]:
    if not args.manifest:
        fail("verify requires --manifest")
    manifest = manifest_context(Path(args.manifest))
    artifacts = manifest.get("artifacts") or {}
    commands = [f"scripts/llm-dev strict-p3-commands {manifest['path']}"]
    commands.extend(gate_commands(manifest))
    if artifacts.get("final_approval"):
        commands.append(f"bash scripts/verify-d6-gate.sh {artifacts['final_approval']}")
    return {
        "objective": f"run the existing verification path for {manifest['id']}",
        "context": f"manifest={manifest['path']} id={manifest['id']}; final_approval={artifacts.get('final_approval', 'not declared')}",
        "read_first": comma(unique([manifest["path"], "scripts/llm-dev strict-p3-commands"])),
        "done": done_text(commands, "Run canonical command emitters and preserve their output; framework verifiers, not this card, determine closure."),
        "halt": "Halt if the manifest lacks the artifacts or commands needed to verify without inventing status.",
    }


def done_text(commands: list[str], fallback: str) -> str:
    cleaned = [short(cmd, 180) for cmd in commands if cmd]
    if not cleaned:
        return fallback
    return "Run or preserve: " + comma(cleaned, limit=4) + "."


def unique(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if not item or item in seen:
            continue
        seen.add(item)
        out.append(item)
    return out


def render_card(fields: dict[str, str]) -> str:
    sections = [
        ("Objective", fields["objective"]),
        ("Context", fields["context"]),
        ("Read first", fields["read_first"]),
        ("Hard boundaries", base_boundaries()),
        ("Done when", fields["done"]),
        ("Halt/surface", fields["halt"]),
    ]
    return "\n".join(f"{label}: {value}" for label, value in sections)


def apply_surface(text: str, surface: str) -> str:
    if surface == "plain":
        return text
    return "/goal " + text


def slug_for(args: argparse.Namespace) -> str:
    raw = args.deliverable_id or args.slice
    if not raw and args.manifest:
        raw = str(manifest_context(Path(args.manifest))["id"])
    if not raw and args.handoff:
        raw = Path(args.handoff).stem
    if not raw and args.halt_report:
        raw = Path(args.halt_report).stem
    raw = raw or "goal-card"
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "-", raw).strip("-").lower()
    return slug or "goal-card"


def persist_card(args: argparse.Namespace, pasteable: str) -> Path:
    output_dir = Path(args.output_dir or ".llm-dev/goal-cards")
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{args.kind}-{slug_for(args)}.md"
    frontmatter = {
        "goal_card_version": 1,
        "lifecycle_effect": "none",
        "evidence_effect": "none",
        "operator_owned": True,
    }
    body = (
        "---\n"
        + yaml.safe_dump(frontmatter, sort_keys=False)
        + "---\n\n"
        + "# Goal Card\n\n"
        + pasteable
        + "\n"
    )
    path.write_text(body, encoding="utf-8")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scripts/llm-dev goal-card",
        description="Emit non-evidence goal cards for human-operated goal mode.",
    )
    parser.add_argument("kind", choices=VALID_KINDS)
    parser.add_argument("--manifest")
    parser.add_argument("--handoff")
    parser.add_argument("--halt-report")
    parser.add_argument("--tracker")
    parser.add_argument("--slice")
    parser.add_argument("--deliverable-id")
    parser.add_argument("--phase")
    parser.add_argument("--role")
    parser.add_argument("--family")
    parser.add_argument("--surface", choices=VALID_SURFACES, default="plain")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    parser.add_argument("--output-dir")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    if args.max_chars < 120:
        fail("--max-chars must be at least 120 so the pointer output fits")
    builders = {
        "orchestrator": build_orchestrator,
        "worker": build_worker,
        "continuation": build_continuation,
        "verify": build_verify,
    }
    fields = builders[args.kind](args)
    pasteable = apply_surface(render_card(fields), args.surface)
    if len(pasteable) > args.max_chars:
        path = persist_card(args, pasteable)
        print(
            f"Goal card exceeds --max-chars ({len(pasteable)} > {args.max_chars}). "
            f"Wrote persisted goal card to {path}. Review that file and paste its goal text."
        )
    else:
        print(pasteable)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
