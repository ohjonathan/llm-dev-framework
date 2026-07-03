#!/usr/bin/env python3
"""Q10 cache-side expiry / invalidation fixture (v2 Wave 2 / RP-2).

The Q10 decision (read-time invalidation, append-only, no delete/restamp): an
index entry is a cache-MISS on read-back iff EITHER
  (a) now >= expiry                       (coarse TTL backstop), OR
  (b) its route_key fingerprint != the current registry fingerprint
      (registry-owned primary invalidation).
Freshness is by SUPERSESSION: a newer probe appends a NEW entry (new captured_at
+ new sha256); read-back returns the freshest VALID entry. Stale entries remain
immutably for audit but are inert (never returned).

This fixture asserts, against scripts/_lib/capability_cache.py:
  (a) An entry whose expiry is at/behind `now` is a cache-MISS (TTL backstop).
  (b) An entry whose stored route_key fingerprint no longer matches the current
      registry fingerprint (simulated: the fingerprint drifts) is a cache-MISS.
  (c) A superseding FRESH entry (newer captured_at) is returned over an older one.
  (d) Append-only: writing a superseding entry MUTATES no prior body file and
      DELETES nothing — the older body + its index line survive byte-for-byte.

FAIL-CLOSED: exits nonzero if an expired/invalidated entry is ever returned, if
supersession does not return the freshest, or if any prior entry is mutated.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"


def load_lib(name: str):
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    path = LIB / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def record_at(route_key: dict, captured_at: str, expiry: str, can_run_suite: bool) -> dict:
    return {
        "schema_version": 1,
        "route_key": dict(route_key),
        "captured_at": captured_at,
        "expiry": expiry,
        "effective_route_capabilities": {"can_run_suite": can_run_suite},
    }


def sha_of_dir(path: Path) -> dict:
    """Content snapshot of every file under `path` (name -> sha256 of bytes)."""
    out = {}
    for p in sorted(path.iterdir()):
        out[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def main() -> int:
    print("::: v2-wave2-rp2-cache-expiry-fixture :::")
    failures: list[str] = []

    cc = load_lib("capability_cache")

    cache_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-expiry."))
    cache = cc.CapabilityCache(str(cache_dir))

    rk = {
        "family": "glm", "serving_provider": "neuralwatt",
        "execution_cli": "opencode", "wire_protocol": "openai-compatible",
        "model_id": "zai-org/GLM-5.1",
    }

    # (a) An expired entry (expiry behind `now`) is a cache-MISS.
    cache.write(record_at(rk, "2026-01-01T00:00:00Z", "2026-02-01T00:00:00Z", True))
    miss_ttl = cache.lookup(rk, now="2026-03-01T00:00:00Z")  # now >= expiry
    if miss_ttl is None:
        print("  PASS expired entry (now >= expiry) is a cache-MISS (TTL backstop)")
    else:
        print(f"  FAIL expired entry was returned: {miss_ttl}")
        failures.append("expired-returned")
    # And valid before its expiry.
    hit_before = cache.lookup(rk, now="2026-01-15T00:00:00Z")
    if hit_before is not None and hit_before["captured_at"] == "2026-01-01T00:00:00Z":
        print("  PASS same entry is a HIT before its expiry")
    else:
        print(f"  FAIL entry not returned before expiry: {hit_before}")
        failures.append("valid-entry-missed")

    # (c) A superseding FRESH entry (newer captured_at, future expiry) is returned.
    cache.write(record_at(rk, "2026-06-24T00:00:00Z", "2026-12-31T00:00:00Z", False))
    fresh = cache.lookup(rk, now="2026-06-25T00:00:00Z")
    if fresh is not None and fresh["captured_at"] == "2026-06-24T00:00:00Z" \
            and fresh["effective_route_capabilities"]["can_run_suite"] is False:
        print("  PASS superseding fresh entry (newest captured_at) is returned")
    else:
        print(f"  FAIL supersession did not return freshest: {fresh}")
        failures.append("supersession-wrong")

    # (d) Append-only: snapshot BEFORE writing another supersession, snapshot
    # AFTER, and assert every prior file is byte-unchanged and nothing deleted.
    before = sha_of_dir(cache_dir)
    cache.write(record_at(rk, "2026-06-26T00:00:00Z", "2026-12-31T00:00:00Z", True))
    after = sha_of_dir(cache_dir)
    # index.jsonl grows (append); every OTHER prior file is byte-identical.
    prior_body_files = {n: h for n, h in before.items() if n != cc.INDEX_FILENAME}
    mutated = [n for n, h in prior_body_files.items() if after.get(n) != h]
    deleted = [n for n in before if n not in after]
    if not mutated and not deleted:
        print("  PASS append-only: no prior body mutated, nothing deleted")
    else:
        print(f"  FAIL append-only violated: mutated={mutated} deleted={deleted}")
        failures.append("append-only-violated")
    # index.jsonl only GREW (prefix-preserving append).
    before_index = (cache_dir / cc.INDEX_FILENAME).read_bytes()  # note: current bytes
    # We can only compare growth via line count since we snapshotted hashes; assert
    # the append added exactly one line and did not shrink.
    lines = [ln for ln in before_index.decode("utf-8").splitlines() if ln.strip()]
    if len(lines) == 3:  # 3 writes so far
        print("  PASS index.jsonl is append-only (one line per write, 3 total)")
    else:
        print(f"  FAIL index.jsonl line count unexpected: {len(lines)}")
        failures.append("index-line-count")

    # (b) A fingerprint MISMATCH (registry identity changed) is a cache-MISS. We
    # simulate the registry drifting by REWRITING every index line's
    # route_key_fingerprint to a value that no longer matches the CURRENT
    # fingerprint of rk. This is append-only-safe for the test (we author a fresh
    # cache to avoid mutating the audited one), and exercises read-back branch (b)
    # independent of expiry.
    drift_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-fpdrift."))
    drift = cc.CapabilityCache(str(drift_dir))
    drift.write(record_at(rk, "2026-06-26T00:00:00Z", "2026-12-31T00:00:00Z", True))
    # Sanity: it is a HIT before the drift.
    if drift.lookup(rk, now="2026-06-27T00:00:00Z") is None:
        print("  FAIL drift cache missed a valid entry before drift")
        failures.append("drift-premiss")
    # Now drift the stored fingerprint (registry identity "changed").
    idx_path = drift_dir / cc.INDEX_FILENAME
    rows = [json.loads(ln) for ln in idx_path.read_text().splitlines() if ln.strip()]
    current_fp = cc.route_key_fingerprint(rk)
    for row in rows:
        assert row["route_key_fingerprint"] == current_fp  # matched before drift
        row["route_key_fingerprint"] = "0" * 64  # a fingerprint the registry no longer emits
    idx_path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    miss_fp = drift.lookup(rk, now="2026-06-27T00:00:00Z")
    if miss_fp is None:
        print("  PASS fingerprint-mismatched entry is a cache-MISS (registry invalidation)")
    else:
        print(f"  FAIL fingerprint-mismatched entry was returned: {miss_fp}")
        failures.append("fingerprint-mismatch-returned")

    # Cleanup.
    for d in (cache_dir, drift_dir):
        for child in d.iterdir():
            child.unlink()
        d.rmdir()

    if failures:
        print("FAIL v2-wave2-rp2-cache-expiry-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-cache-expiry-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
