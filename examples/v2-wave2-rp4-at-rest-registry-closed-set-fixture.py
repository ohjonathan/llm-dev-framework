#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) — CLOSED-SET pin on the at-rest redaction exemption registry.

Meta re-review of the G1 round (2026-07-03) required an EH-6-style drift-pin on
`manifest/redaction-at-rest-exemptions.yaml`: the committed registry must contain
EXACTLY the 13 shipped `(path, sha256)` pairs — exact SET and exact COUNT. Any
addition, removal, or hash change fails this fixture, so a future exemption entry
cannot land silently: it forces a reviewed change to the FROZEN expected set
below. That review gate is the whole point — a hash-pinned exemption list is a
security-relevant allowlist (each entry suppresses the committed-artifact secret
re-scan for one file), so it gets the same closed-set discipline EH-6 applies to
the model catalog.

Relationship to the sibling fixture: `v2-wave2-rp4-at-rest-exemption-fixture.py`
proves the exemption is correctly SCOPED (at-rest-only) and VOID-ON-EDIT — i.e.
the MECHANISM is sound. THIS fixture freezes the CONTENTS — exactly WHICH files,
at exactly WHICH content hashes, are grandfathered — so the allowlist cannot grow
or drift without a reviewed diff to this file.

FAIL-CLOSED: exits nonzero on any set/count drift. Reads the committed registry
via `route_redaction.load_at_rest_exemptions` and independently counts the raw
`- path:` list entries (so a duplicate path line with an identical hash — which
the parsed dict would silently dedup — is still caught). This fixture READS the
registry + route_redaction and ASSERTS; it edits no engine file.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"
REGISTRY = ROOT / "manifest" / "redaction-at-rest-exemptions.yaml"

# ---------------------------------------------------------------------------
# FROZEN expected set — the 13 §11-grandfathered historical GLM capture files and
# their exact committed content hashes (G1, PR #145 + issue #196). Changing the registry
# REQUIRES a reviewed change to THIS literal set: that is the drift-pin. Held as
# a set of (repo-relative path, "sha256:<hex>") tuples, exactly the key shape
# `route_redaction.load_at_rest_exemptions` returns.
# ---------------------------------------------------------------------------
EXPECTED = {
    (
        "review-board/.raw/eh-1-route-trust-pins-D.2-glm-peer.r1."
        "c20260703T024350Z.66840.2e2e0e134faef2bb3961087d324b6e5e."
        "stderr.redacted.txt",
        "sha256:6e4dccb10360570ee8efebcf1c709b1d765e91b62be58acef42870f85a95b02b",
    ),
    (
        "review-board/v2-wave1-RP4-B.1-glm-peer.md",
        "sha256:5ec7b3d9bf92f08f2c7462cd97ba8b16fe70ca884b315f5b47b190bf517c913c",
    ),
    (
        "review-board/.prompts/v2-wave1-RP4-B.1-glm-peer.r1."
        "c20260627T062402Z.82090.2104141d70af8093f2906aedd43225e9.md",
        "sha256:e20efc63471d3adc862c9458f061196aae671e127ef5a7fb4c26885375c7a856",
    ),
    (
        "review-board/.raw/v2-wave1-RP4-B.1-glm-peer.r1."
        "c20260627T062402Z.82090.2104141d70af8093f2906aedd43225e9."
        "stderr.redacted.txt",
        "sha256:a6e4bf749404402890fcb2262d6d09f54c5f091f59d8985a0e0e2f1a862264fa",
    ),
    (
        "review-board/v2-wave1-RP4-D.2-glm-peer.md",
        "sha256:de87cf525dd13c2e563c9245ca2c23c7e2a2e3332c260ee3f924099535141513",
    ),
    (
        "review-board/.raw/v2-wave1-RP4-D.2-glm-peer.r1."
        "c20260627T014432Z.81221.d0308fbfeaebb02899614f1de575ff20."
        "stderr.redacted.txt",
        "sha256:3e9d05126d752a1ea1ee6ff015b6b47c26c3115a322817ba1068a3cecf7ae44e",
    ),
    (
        "review-board/v2-wave1-RP4-D.5-glm-verifier.md",
        "sha256:03cfb8ea1d900b895505607e2c6ab8b4d96f909eebf74a96f26dc87150d19f90",
    ),
    (
        "review-board/.prompts/v2-wave1-RP4-D.5-glm-verifier.r1."
        "c20260627T063545Z.95154.f0890624d692f1b2974b11f465e86a32.md",
        "sha256:e4638fe4877351789bc146684ecaff40297ca7959c4aeb320e6c6fd09bcd7acc",
    ),
    (
        "review-board/.raw/v2-wave1-RP4-D.5-glm-verifier.r1."
        "c20260627T063545Z.95154.f0890624d692f1b2974b11f465e86a32."
        "stderr.redacted.txt",
        "sha256:3b75a25446516b998c9260928a0e659c749ee6a117dece7f8805505c554be14c",
    ),
    (
        "review-board/.raw/v2-wave1-I91-D.2-glm-peer.r1."
        "c20260627T014211Z.78226.0bbe2ae97484c1448b962951c546e222."
        "stderr.redacted.txt",
        "sha256:6408bb22bd080771f6605fe41dff30306467068e43d3c7c08cbf7e5e68fffbe8",
    ),
    (
        "review-board/.raw/v2-wave1-I91-D.5-glm-verifier.r1."
        "c20260627T063555Z.96721.fedfaa059ed701a7b80148d030a7194b."
        "stderr.redacted.txt",
        "sha256:a7bc405f58561e2e706f0c50c0c06b693a46a2ecb8d8643b40710592fa6973a5",
    ),
    (
        "review-board/.raw/v2-wave1-RP2-D.5-glm-verifier.r1."
        "c20260627T063546Z.95501.928bb46bca8a6d73086fb4c813282bfe."
        "stderr.redacted.txt",
        "sha256:2fb472ed7b629b71c55a23415b1e19a78e2c93c44a88c4647bba26dac6bb8b4b",
    ),
    (
        "review-board/.raw/v2-wave3-C3-D.5-glm-verifier.r1."
        "c20260704T151319Z.17632.117df79e33e11576719a4a347a6d7ffe."
        "stderr.redacted.txt",
        "sha256:44e16054afdcbfd2e8c100fb6812228d9709118d976023cc7273cf133c914522",
    ),
}


def load_rr():
    spec = importlib.util.spec_from_file_location(
        "_fixture_route_redaction_closed_set", LIB
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("::: v2-wave2-rp4-at-rest-registry-closed-set-fixture :::")
    failures: list[str] = []

    def check(label: str, cond: bool) -> None:
        print(f"  {'PASS' if cond else 'FAIL'} {label}")
        if not cond:
            failures.append(label)

    check("committed registry exists on this branch", REGISTRY.is_file())
    if not REGISTRY.is_file():
        print("FAIL v2-wave2-rp4-at-rest-registry-closed-set-fixture: "
              "registry absent", file=sys.stderr)
        return 1

    rr = load_rr()
    registry = rr.load_at_rest_exemptions(ROOT)  # {(path, "sha256:<hex>"): reason}
    got = set(registry.keys())

    # (1) exact COUNT.
    check(f"registry has exactly {len(EXPECTED)} (path, sha256) entries "
          f"(got {len(got)})",
          len(got) == len(EXPECTED))

    # (2) exact SET — report drift precisely so a reviewer sees what moved.
    missing = EXPECTED - got  # frozen entry no longer in the registry
    extra = got - EXPECTED    # registry entry not in the frozen set
    check("no expected (path, sha256) entry was removed or hash-changed",
          not missing)
    if missing:
        for path, sha in sorted(missing):
            print(f"    MISSING/CHANGED: {path} {sha}", file=sys.stderr)
    check("no unreviewed (path, sha256) entry was added or hash-changed",
          not extra)
    if extra:
        for path, sha in sorted(extra):
            print(f"    UNEXPECTED: {path} {sha}", file=sys.stderr)

    # (3) raw `- path:` line count — catches a duplicate path line whose hash
    # matches an existing entry (the parsed dict would dedup it, so the set
    # checks above would miss it, but the count of physical list entries drifts).
    raw = REGISTRY.read_text(encoding="utf-8")
    raw_path_lines = sum(
        1 for ln in raw.splitlines() if ln.lstrip().startswith("- path:")
    )
    check(f"raw registry has exactly {len(EXPECTED)} `- path:` list entries "
          f"(got {raw_path_lines}; guards duplicate-with-same-hash)",
          raw_path_lines == len(EXPECTED))

    if failures:
        print("FAIL v2-wave2-rp4-at-rest-registry-closed-set-fixture:",
              ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp4-at-rest-registry-closed-set-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
