#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) G1 pin — hash-pinned at-rest redaction exemption.

G1 (Meta-Orchestrator adjudicated): T2 hardened the KV-literal / comment-key
scanner (`route_redaction.scan_text_for_secrets` / `_scan_secret_key_literals`).
On the integration tree the committed-artifact RE-SCAN in verify-family-dispatch
now trips on ILLUSTRATIVE fake secrets baked into a handful of §11-grandfathered
historical GLM review-prose / stderr sidecars that validated clean before the
hardening. Editing those receipts is a §2 hard stop, so the fix is a hash-pinned,
AT-REST-ONLY exemption consulted by exactly ONE new function,
`scan_committed_artifact`, and NEVER by capture-time or cache/run-state scanning.

This fixture proves the exemption is correctly SCOPED and correctly VOID-ON-EDIT.
It builds a throwaway bundle root with its own tiny exemption registry (so it is
self-contained and does not depend on any committed bundle being present) and
asserts, with NO real credentials (only an obvious fake literal):

  (a) identical secret-shaped content at a NON-exempt path → scan_committed_artifact
      still FLAGS it (the exemption keys on path, not just content).
  (b) an exempted (path, sha256) whose CONTENT is modified → sha256 differs →
      FLAGS it (exemption void on any edit).
  (c) the capture-time path is UNAFFECTED: `scan_text_for_secrets` directly, and
      `scan_committed_artifact` with a NON-registered path, both still FLAG the
      exempt content — the registry is never consulted at capture time.
  (+) a genuinely-registered (path, sha256) IS exempt via scan_committed_artifact.

Also asserts the loader tolerates a missing registry (returns {}), so trees /
scans outside a bundle root simply have no exemptions.

FAIL-CLOSED: exits nonzero if any assertion fails. This fixture READS
route_redaction and ASSERTS; it edits no engine file.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"

# Obvious fake secret literal keyed by a secret-bearing profile key. This exact
# shape is what T2's hardened `#api_key: <literal>` comment-key scan flags in the
# historical GLM prose — reproduced here from parts so no real credential appears.
FAKE_SECRET_LINE = "#api_key: " + "abcd1234efgh5678"
EXEMPT_REL = "review-board/historical-glm-prose.md"
NONEXEMPT_REL = "review-board/other-glm-prose.md"


def load_rr():
    spec = importlib.util.spec_from_file_location("_fixture_route_redaction_at_rest", LIB)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def sha256_of(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_registry(manifest_dir: Path, path_rel: str, content_sha: str) -> None:
    manifest_dir.mkdir(parents=True, exist_ok=True)
    (manifest_dir / "redaction-at-rest-exemptions.yaml").write_text(
        "schema_version: 1\n"
        "exemptions:\n"
        f"- path: {path_rel}\n"
        f'  sha256: "{content_sha}"\n'
        '  reason: "fixture at-rest exemption for illustrative fake secret."\n',
        encoding="utf-8",
    )


def main() -> int:
    print("::: v2-wave2-rp4-at-rest-exemption-fixture :::")
    rr = load_rr()
    failures: list[str] = []

    def check(label: str, cond: bool) -> None:
        print(f"  {'PASS' if cond else 'FAIL'} {label}")
        if not cond:
            failures.append(label)

    # Sanity: the illustrative content really does trip the hardened scanner, so
    # the exemption is exercising a genuine finding (not a no-op).
    base_problems = rr.scan_text_for_secrets(FAKE_SECRET_LINE, "sanity")
    check("illustrative content is flagged by scan_text_for_secrets (setup)",
          bool(base_problems))

    exempt_sha = sha256_of(FAKE_SECRET_LINE)

    with tempfile.TemporaryDirectory() as td:
        bundle = Path(td)
        write_registry(bundle / "manifest", EXEMPT_REL, exempt_sha)
        # The registry resolves under the temp bundle root (per-bundle-root cache
        # keyed by the resolved registry path, so distinct temp dirs never alias).

        # (+) A genuinely-registered (path, sha256) IS exempt.
        p_registered = rr.scan_committed_artifact(
            EXEMPT_REL, FAKE_SECRET_LINE, "registered", bundle_root=bundle)
        check("(+) registered (path, sha256) is EXEMPT (no problems)",
              p_registered == [])

        # (a) Identical secret-shaped content at a NON-exempt path still FLAGS.
        p_nonexempt = rr.scan_committed_artifact(
            NONEXEMPT_REL, FAKE_SECRET_LINE, "nonexempt-path", bundle_root=bundle)
        check("(a) identical content at NON-exempt path is FLAGGED",
              bool(p_nonexempt))

        # (b) Exempted path but MODIFIED content → sha256 differs → FLAGS.
        modified = FAKE_SECRET_LINE + "  # tampered\n"
        assert sha256_of(modified) != exempt_sha
        p_modified = rr.scan_committed_artifact(
            EXEMPT_REL, modified, "edited", bundle_root=bundle)
        check("(b) exempted path with EDITED content is FLAGGED (void on edit)",
              bool(p_modified))

        # (c) Capture-time path is UNAFFECTED by the registry:
        #   (c1) scan_text_for_secrets directly still flags the exempt content.
        p_capture_direct = rr.scan_text_for_secrets(FAKE_SECRET_LINE, "capture")
        check("(c1) scan_text_for_secrets (capture-time) still FLAGS exempt content",
              bool(p_capture_direct))
        #   (c2) scan_committed_artifact with a NON-registered path still flags,
        #        i.e. exempt CONTENT alone (wrong path) is not grandfathered.
        p_capture_wrongpath = rr.scan_committed_artifact(
            "review-board/not-in-registry.md", FAKE_SECRET_LINE,
            "wrong-path", bundle_root=bundle)
        check("(c2) exempt CONTENT at an unregistered path is FLAGGED",
              bool(p_capture_wrongpath))

    # Missing-registry tolerance: no bundle → no exemptions → content flagged.
    with tempfile.TemporaryDirectory() as td2:
        empty_bundle = Path(td2)
        loaded = rr.load_at_rest_exemptions(empty_bundle)
        check("missing registry loads as {} (tolerated)", loaded == {})
        p_missing = rr.scan_committed_artifact(
            EXEMPT_REL, FAKE_SECRET_LINE, "no-registry", bundle_root=empty_bundle)
        check("no-registry: exempt-shaped content is FLAGGED",
              bool(p_missing))

    if failures:
        print("FAIL v2-wave2-rp4-at-rest-exemption-fixture:", ", ".join(failures),
              file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp4-at-rest-exemption-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
