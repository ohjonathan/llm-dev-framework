#!/usr/bin/env python3
"""Deterministic coverage for the closed lifecycle artifact_source enum."""

from __future__ import annotations

from pathlib import Path

import yaml
from jsonschema import Draft7Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "manifest" / "lifecycle-receipt-inventory.schema.yaml"
FIXTURE_DIR = Path(__file__).resolve().with_name(
    "lifecycle-receipt-artifact-source-fixtures"
)
ARTIFACT_SOURCE_PATH = ["receipts", 0, "artifact_source"]

CASES = (
    ("positive-agy-transcript-final.yaml", True),
    ("positive-opencode-written-file-promoted.yaml", True),
    ("negative-unknown-source.yaml", False),
    ("negative-case-variant.yaml", False),
)


def load_yaml(path: Path) -> object:
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def main() -> int:
    schema = load_yaml(SCHEMA_PATH)
    Draft7Validator.check_schema(schema)
    validator = Draft7Validator(schema)
    failures: list[str] = []

    for name, should_validate in CASES:
        fixture = load_yaml(FIXTURE_DIR / name)
        errors = sorted(
            validator.iter_errors(fixture),
            key=lambda error: (
                tuple(str(part) for part in error.absolute_path),
                error.message,
            ),
        )

        if should_validate:
            if errors:
                failures.append(f"{name}: expected valid, got {len(errors)} error(s)")
                print(f"FAIL {name}: expected schema acceptance")
            else:
                print(f"PASS {name}: accepted")
            continue

        artifact_source_errors = [
            error
            for error in errors
            if list(error.absolute_path) == ARTIFACT_SOURCE_PATH
            and error.validator == "enum"
        ]
        if len(errors) == 1 and len(artifact_source_errors) == 1:
            print(f"PASS {name}: rejected at receipts[0].artifact_source")
        else:
            failures.append(
                f"{name}: expected one artifact_source enum rejection, "
                f"got {len(errors)} total / {len(artifact_source_errors)} matching"
            )
            print(f"FAIL {name}: rejection was not the closed artifact_source enum")

    if failures:
        for failure in failures:
            print(f"  {failure}")
        return 1

    print("lifecycle-receipt-artifact-source-fixture: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
