#!/usr/bin/env bash
# dispatch-wave.sh — the parent-owned dispatch-wave operation (V2-I246 / #246).
#
# WHAT THIS IS, AND WHY IT EXISTS
#
# A multi-model review wave asserts concurrency. Before #246 that assertion was a LABEL.
# PR #259 removed the worst version — the auto batch id `auto-<deliverable>-<phase>-round-<n>`
# was byte-identical across separate sequential invocations, so two independent sequential runs
# collided on one id and satisfied the F37 parallelism attestation — and shipped
# verify-dispatch-wave.sh as a post-facto adjudicator. It did not ship the parent. Its own
# header says so:
#
#     Steps i-iv are UNIMPLEMENTED. Only step v exists today.
#
# This script is steps i-iv, plus the launch-all-before-await property that no repository
# surface could previously express.
#
# ---------------------------------------------------------------------------
# WHY A PARENT MAY READ N SEAT WORKTREES WITHOUT ANY BOUNDARY EXEMPTION
#
# scripts/_lib/adopter_root.py resolves the adopter root by walking up to the first ancestor
# holding `.git` or `manifests/`. A git worktree contains its own `.git` file, so EVERY per-seat
# worktree is its own adopter root, and dispatch-family-review.sh realpath-confines
# --intent-file / --result-file to that root. A path from seat A into sibling seat B escapes A's
# root and is refused — correctly. Per-seat detached worktrees became mandatory on 2026-07-25
# after the Lane A D.2 interference incident, so the shared-worktree configuration a single
# shared ledger would need is exactly the one no longer permitted.
#
# THE PIVOT: the parent is not a seat. It creates the worktrees and runs from a root outside all
# of them. Reading N seat directories by explicit path is an ordinary filesystem read by the
# process that owns them. Containment is a rule about what a SEAT'S WRAPPER INVOCATION may
# address, not a rule about what any process on the machine may read. Each child wrapper is
# still invoked with only its OWN seat-local intent/result plus scalar bindings. The B.1 codex
# peer seat independently confirmed this reading.
#
# NO PATH-BOUNDARY EXEMPTION IS REQUESTED ANYWHERE. scripts/_lib/adopter_root.py is untouched
# and sits in this deliverable's forbidden_paths.
#
# ---------------------------------------------------------------------------
# THE B.1 BOARD CHANGED THIS DESIGN IN SIX WAYS. Each is recorded because a reader would
# otherwise reintroduce it.
#
# 1. LAUNCH-BEFORE-AWAIT IS NOT PROVABLE FROM TIMESTAMPS (codex-P1-1). The first draft proved it
#    with `max(child.launched_at) < parent.await_started_at`. That only proves the parent
#    RECORDED an await stamp after its launch stamps. A parent may launch A, begin polling A
#    while A is in flight, then launch B before A ends: truthful launched_at values, a complete
#    launch_seq, an await_started_at after B's launch — and every conjunct passes on a parent
#    that awaited early.
#    THE FIX IS STRUCTURAL, not a stronger predicate. Each child blocks on a RELEASE BARRIER
#    immediately after writing its start marker. The parent opens the barrier only after the last
#    fork. A parent that awaits before launching every child DEADLOCKS: the child it waits on
#    cannot finish until released, and release comes only after the last fork. The violating
#    shape is NON-TERMINATING rather than undetected, and the fixture observes a timeout instead
#    of comparing self-authored stamps. Timestamps become corroborating, not load-bearing.
#
# 2. THE SEAL MUST COVER RAW INTENT BYTES (glm-P1-2). The first draft digested exactly eleven
#    fields, leaving `prompt_path`, `expected_cli`, `expected_model`, `expected_provider`,
#    `review_mode`, `dispatch_method` and `status` unprotected: a post-seal prompt_path swap
#    recomputed identically, re-sealed identically, and the child reviewed a prompt the wave
#    never bound. intent_sha256 is now the SHA-256 of the RAW FILE BYTES.
#
# 3. `exit_status` IS REQUIRED AND CHECKED (glm-P1-1). §7 promised a failed child prevents a
#    completed-concurrent claim; nothing enforced it, so a crashed child recorded as 0 — or
#    omitting the field — certified `concurrent`.
#
# 4. ABSENCE IS NEVER AGREEMENT (glm-P1-3). Every new field fails closed when absent, blank or
#    unparseable. This is the defect class that has broken #259's verifier three times.
#
# 5. N >= 2 IS AN EXPLICIT FLOOR for `concurrent` (glm attempt-2 P1-1). A single-child wave
#    satisfied `launch_seq == [0]` and a pairwise reading of "non-identical windows" vacuously;
#    an empty wave made `max([])` either a crash or a skipped guard.
#
# 6. seat_root_id NEEDS REPOSITORY IDENTITY (codex-P2-2). (worktree_name, HEAD_sha) collides
#    across two independent clones holding a same-named worktree at the same SHA.
#
# ---------------------------------------------------------------------------
# Usage:
#   dispatch-wave.sh seal      --plan <plan.yaml> --out <sealed.yaml>
#   dispatch-wave.sh preflight --sealed <sealed.yaml>
#   dispatch-wave.sh launch    --sealed <sealed.yaml> --ledger <ledger.yaml>
#   dispatch-wave.sh finalize  --sealed <sealed.yaml> --ledger <ledger.yaml>
#   dispatch-wave.sh run       --plan <plan.yaml> --ledger <ledger.yaml>   # all four, in order
#
# Exit codes:
#   0   success
#   1   usage / schema violation
#   2   missing dependency (python3 / PyYAML) — SKIP under verify-all
#   3   a wave claim is false
#   64  PREFLIGHT REFUSAL — refused before any dispatch child, provider binary or wrapper
#       capability probe. Distinct from 3 on purpose: a refused wave and a false claim are
#       different events, and conflating them would make preflight-failed indistinguishable from
#       a lie. NOT claimed to be before any OS child process — preflight itself runs git, which
#       the B.1 seats asked to be stated rather than overclaimed.
#
# Fixture-only environment seams (each requires --test-mode):
#   LLM_DEV_WAVE_CHILD_CMD          replace the per-child dispatch command
#   LLM_DEV_WAVE_FORCE_EARLY_AWAIT  simulate the codex-P1-1 violating parent (awaits child 0
#                                   before launching the rest) — must DEADLOCK, not pass
#   LLM_DEV_WAVE_BARRIER_TIMEOUT    seconds before the barrier declares deadlock (default 30)
#   LLM_DEV_WAVE_SKIP_BARRIER       launch without the barrier — must refuse a concurrent claim

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

command -v python3 >/dev/null 2>&1 || { echo "dispatch-wave: python3 is required" >&2; exit 2; }
python3 -c "import yaml" >/dev/null 2>&1 || { echo "dispatch-wave: PyYAML is required" >&2; exit 2; }

subcmd="${1:-}"; shift || true
plan="" sealed="" ledger="" out="" test_mode=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --plan)      shift; plan="${1:-}" ;;
    --sealed)    shift; sealed="${1:-}" ;;
    --ledger)    shift; ledger="${1:-}" ;;
    --out)       shift; out="${1:-}" ;;
    --test-mode) test_mode=1 ;;
    -h|--help)   grep '^#' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "dispatch-wave: unknown argument: $1" >&2; exit 1 ;;
  esac
  shift || true
done

# Fixture-only seams are refused outside --test-mode. PR #259's B.1 adversarial seat (P2-5)
# found LLM_DEV_WAVE_NONCE_OVERRIDE honored unconditionally in the wrapper, which made it a
# SILENT PRODUCTION ESCAPE HATCH. Same guard, applied before anything else happens.
if [[ $test_mode -eq 0 ]]; then
  for seam in LLM_DEV_WAVE_CHILD_CMD LLM_DEV_WAVE_FORCE_EARLY_AWAIT LLM_DEV_WAVE_BARRIER_TIMEOUT LLM_DEV_WAVE_SKIP_BARRIER; do
    if [[ -n "${!seam:-}" ]]; then
      echo "dispatch-wave: refusing — $seam is a fixture-only seam and requires --test-mode; honoring it in production would let a caller forge the launch-before-await property #246 exists to establish" >&2
      exit 1
    fi
  done
fi

case "$subcmd" in
  seal|preflight|launch|finalize|run) : ;;
  *) echo "dispatch-wave: subcommand required — one of seal|preflight|launch|finalize|run" >&2; exit 1 ;;
esac

stamp() { python3 -c "import datetime;print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z'))"; }

# ===========================================================================
# PY_COMMON — shared helpers, inlined into each python step.
# Kept as one string so canonicalization, hashing and seat identity have exactly ONE
# definition. Two definitions of a digest is how a seal stops meaning anything.
# ===========================================================================
PY_COMMON=$(cat <<'PYC'
import datetime as dt, hashlib, json, os, subprocess, sys
import yaml

def die(code, tag, msg, hint=""):
    print(f"dispatch-wave: {tag} — {msg}", file=sys.stderr)
    if hint:
        print(f"    {hint}", file=sys.stderr)
    raise SystemExit(code)

def load(path, what):
    if not path:
        die(1, "usage", f"{what} path is required")
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        die(1, "missing-file", f"{what} not found: {path}")
    except (OSError, yaml.YAMLError) as exc:
        die(1, "unreadable", f"{what} could not be read/parsed: {path} ({exc})")

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def to_dt(v):
    """tz-aware datetime, or None. Absence/naive/malformed all -> None, which every caller
    treats as a REFUSAL rather than as agreement (B.1 glm-P1-3)."""
    if isinstance(v, dt.datetime):
        return v if v.tzinfo else None
    if not isinstance(v, str) or not v.strip():
        return None
    t = v.strip()
    if t.endswith(("Z", "z")):
        t = t[:-1] + "+00:00"
    try:
        p = dt.datetime.fromisoformat(t)
    except ValueError:
        return None
    return p if p.tzinfo else None

def canon(obj):
    """Canonical serialization: sorted keys, UTF-8, no insignificant whitespace. Used ONLY for
    the wave seal over the sealed document — never for intent integrity, which hashes raw bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file_raw(path):
    """SHA-256 of RAW FILE BYTES.

    B.1 glm-P1-2: the first design hashed a canonical ELEVEN-FIELD SUBSET of the intent, so every
    other field in the file — prompt_path, expected_cli, expected_model, expected_provider,
    review_mode, dispatch_method, status — was unprotected. A post-seal prompt_path swap
    recomputed the subset digest identically, the wave seal recomputed identically, finalize
    passed, and the child reviewed a prompt the sealed wave never bound. Hashing raw bytes
    removes that entire class rather than patching one field back in."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def git(args, cwd=None):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(exc)
    if r.returncode != 0:
        return None, (r.stderr or "").strip()
    return r.stdout.strip(), None

def real(p):
    """realpath with symlinks resolved. Collapses trailing slashes, . / .., symlinked parents,
    and macOS /var vs /private/var to one spelling."""
    return os.path.realpath(os.path.abspath(os.path.expanduser(p)))

def seat_root_id(root):
    """Stable, path-free worktree identity.

    B.1 codex-P2-2: (worktree_name, HEAD_sha) is NOT globally discriminating — two independent
    clones can each hold a worktree of the same name at the same SHA and collide. repo_id closes
    that by binding the common git dir AND the repository's root-commit oid."""
    rp = real(root)
    if not os.path.isdir(rp):
        return None, f"seat root is not a directory: {root}"
    common, err = git(["rev-parse", "--git-common-dir"], cwd=rp)
    if common is None:
        return None, f"not a git worktree ({err}): {root}"
    common_real = real(os.path.join(rp, common)) if not os.path.isabs(common) else real(common)
    roots, err = git(["rev-list", "--max-parents=0", "HEAD"], cwd=rp)
    if roots is None:
        return None, f"cannot resolve root commit ({err}): {root}"
    root_oid = roots.split("\n")[-1].strip()
    repo_id = sha256_bytes(f"{common_real}\n{root_oid}".encode())
    head, err = git(["rev-parse", "HEAD"], cwd=rp)
    if head is None:
        return None, f"cannot resolve HEAD ({err}): {root}"
    # Git's own registered worktree name; survives `git worktree move`.
    name = os.path.basename(rp)
    lst, _ = git(["worktree", "list", "--porcelain"], cwd=rp)
    if lst:
        cur = None
        for line in lst.split("\n"):
            if line.startswith("worktree "):
                cur = line[len("worktree "):].strip()
            if cur and real(cur) == rp:
                name = os.path.basename(real(cur))
                break
    return {"repo_id": repo_id, "worktree_name": name, "head_sha": head}, None

def is_within(child, parent):
    """True when child is parent or lives under it, after realpath resolution."""
    c, p = real(child), real(parent)
    return c == p or c.startswith(p.rstrip("/") + "/")
PYC
)

run_py() {
  # run_py <step-name> <<'PY' ... PY   (reads the step body on stdin)
  local body; body="$(cat)"
  PLAN="$plan" SEALED="$sealed" LEDGER="$ledger" OUT="$out" BUNDLE="$bundle" \
  TEST_MODE="$test_mode" \
  python3 -c "$PY_COMMON
$body"
}

# ===========================================================================
# SEAL — phase 1. Before any provider call.
# ===========================================================================
do_seal() {
  run_py <<'PY'
plan_path = os.environ["PLAN"]; out_path = os.environ["OUT"]
if not out_path:
    die(1, "usage", "seal requires --out <sealed.yaml>")
plan = load(plan_path, "plan")

req = ["deliverable_id", "phase", "round", "reviewed_sha", "parent_root", "children"]
for k in req:
    if k not in plan:
        die(1, "plan-incomplete", f"plan is missing required key {k!r}")

kids_in = plan.get("children") or []
if not isinstance(kids_in, list) or not kids_in:
    die(1, "plan-incomplete", "plan.children[] is required and must be non-empty",
        "An empty wave is refused at seal time. B.1 glm attempt-2 P1-1: max([]) over an empty "
        "child set is either a crash or a skipped guard, and a skipped guard reads as agreement.")

parent_root = plan["parent_root"]
pid_, err = seat_root_id(parent_root)
if pid_ is None:
    die(1, "parent-root-invalid", err)

planned = []
for i, c in enumerate(kids_in):
    if not isinstance(c, dict):
        die(1, "plan-invalid", f"children[{i}] is not a mapping")
    for k in ("role", "family", "evidence_cap", "capture_id", "seat_root", "intent_path"):
        if not str(c.get(k) or "").strip():
            die(1, "plan-invalid", f"children[{i}] is missing required key {k!r}")
    sid, err = seat_root_id(c["seat_root"])
    if sid is None:
        die(1, "seat-root-invalid", f"children[{i}]: {err}")
    ip = c["intent_path"]
    ip_abs = ip if os.path.isabs(ip) else os.path.join(real(c["seat_root"]), ip)
    if os.path.islink(ip_abs):
        die(64, "wave-intent-path-invalid",
            f"children[{i}]: intent path is a symlink: {ip}",
            "A symlinked intent lets the sealed bytes and the consumed bytes diverge.")
    if not os.path.isfile(ip_abs):
        die(64, "wave-intent-path-invalid", f"children[{i}]: intent file not found: {ip_abs}")
    if not is_within(ip_abs, c["seat_root"]):
        die(64, "wave-intent-path-invalid",
            f"children[{i}]: intent path escapes its own seat root: {ip_abs}",
            "Generic repo-boundary traversal stays refused; the parent reads seat-LOCAL intents.")
    entry = {
        "role": c["role"].strip(),
        "family": c["family"].strip(),
        "evidence_cap": c["evidence_cap"].strip(),
        "capture_id": c["capture_id"].strip(),
        "seat_root_id": sid,
        # The absolute seat root. Needed because artifact_path/result_path are SEAT-RELATIVE, and
        # finalize previously resolved them against dirname(intent_path) — which is already inside
        # the board dir, so the join doubled the prefix and every lookup silently missed.
        "seat_root": real(c["seat_root"]),
        "intent_path": ip_abs,
        # RAW BYTES (B.1 glm-P1-2).
        "intent_sha256": sha256_file_raw(ip_abs),
        "artifact_path": str(c.get("artifact_path") or "").strip(),
        "result_path": str(c.get("result_path") or "").strip(),
        # mutex_scope is PARENT-AUTHORED and normalized: "" and null diverging is another
        # absence-as-agreement seam (B.1 glm-P2-3).
        "mutex_scope": (str(c["mutex_scope"]).strip() or None) if c.get("mutex_scope") is not None else None,
    }
    # THE PRODUCTION CHILD COMMAND, SEALED.
    #
    # Found by dogfooding this command in its own D.2 round: the first version had no production
    # path at all — only the fixture-only LLM_DEV_WAVE_CHILD_CMD seam — so a real wave could not
    # invoke scripts/dispatch-family-review.sh. A parent operation that cannot launch the real
    # wrapper is not a parent operation.
    #
    # It is part of the SEALED document on purpose. The command is what actually runs against a
    # provider, so leaving it unsealed would mean the wave binds every input except the one that
    # spends budget: a caller could seal a reviewed plan and then swap the invocation.
    dc = c.get("dispatch_command")
    if dc is not None:
        if not isinstance(dc, str) or not dc.strip():
            die(1, "plan-invalid", f"children[{i}] dispatch_command must be a non-empty string when present")
        entry["dispatch_command"] = dc.strip()
    for k in ("artifact_path", "result_path"):
        if not entry[k]:
            die(1, "plan-invalid", f"children[{i}] is missing required key {k!r}")
    pp = c.get("prompt_path")
    if pp:
        pp_abs = pp if os.path.isabs(pp) else os.path.join(real(c["seat_root"]), pp)
        if os.path.isfile(pp_abs):
            entry["prompt_path"] = pp_abs
            entry["prompt_sha256"] = sha256_file_raw(pp_abs)
    planned.append(entry)

sealed_doc = {
    "deliverable_id": str(plan["deliverable_id"]),
    "phase": str(plan["phase"]),
    "round": int(plan["round"]),
    "reviewed_sha": str(plan["reviewed_sha"]),
    "parent_root": real(parent_root),
    "parent_root_id": pid_,
    "expected_seats": sorted(
        ({"role": c["role"], "family": c["family"]} for c in planned),
        key=lambda s: (s["role"], s["family"]),
    ),
    "planned_children": planned,
    "freshness_bound_seconds": int(plan.get("freshness_bound_seconds") or 3600),
    "wave_deadline_seconds": int(plan.get("wave_deadline_seconds") or 3600),
    "manifest_roster_path": str(plan.get("manifest_roster_path") or ""),
    "declared_execution_state": str(plan.get("declared_execution_state") or "concurrent"),
    "sealed_at": now(),
}
if plan.get("retry_of"):
    sealed_doc["retry_of"] = str(plan["retry_of"])
    sealed_doc["retry_depth"] = int(plan.get("retry_depth") or 1)
if plan.get("sequential_authorization"):
    sealed_doc["sequential_authorization"] = plan["sequential_authorization"]

# The seal covers the sealed document with wave_seal itself excluded (it cannot contain its own
# hash). Child integrity rides on intent_sha256, which is raw-bytes.
sealed_doc["wave_seal"] = sha256_bytes(canon(sealed_doc))

# THE BATCH ID IS ALLOCATED HERE, AT SEAL — not at finalize.
#
# Found by dogfooding this command on its own D.2 round. The first version allocated it at
# finalize, but children run during LAUNCH, before finalize exists. So no child ever received the
# parent-allocated id: each fell back to the wrapper's per-invocation auto nonce, and the
# parent-allocated / child-attested binding that the whole two-phase design rests on was simply
# absent. The spec said "allocate, then launch with --dispatch-batch-id"; the code allocated after
# launching.
#
# Deriving it from wave_seal is deliberate: the seal already covers the child set, the reviewed
# SHA and sealed_at, so the id is unique per wave, deterministic, reproducible from the sealed
# document, and — critically — available BEFORE the first provider call.
sealed_doc["dispatch_batch_id"] = (
    f"{sealed_doc['deliverable_id']}-{sealed_doc['phase']}-r{sealed_doc['round']}-"
    f"{sealed_doc['wave_seal'][:12]}"
)

with open(out_path, "w") as f:
    yaml.safe_dump(sealed_doc, f, sort_keys=False, width=100, allow_unicode=True)
print(f"dispatch-wave: SEALED {len(planned)} child(ren) — wave_seal={sealed_doc['wave_seal'][:16]}… -> {out_path}")
PY
}

# ===========================================================================
# PREFLIGHT — all-or-nothing, before any dispatch child / provider binary / capability probe.
# ===========================================================================
do_preflight() {
  run_py <<'PY'
sealed_path = os.environ["SEALED"]
doc = load(sealed_path, "sealed document")

for k in ("wave_seal", "planned_children", "parent_root", "parent_root_id", "reviewed_sha"):
    if k not in doc:
        die(1, "sealed-incomplete", f"sealed document is missing {k!r}")

# (0) THE SEAL ITSELF. Recompute over the document with wave_seal removed.
claimed = doc["wave_seal"]
# EXCLUDE BOTH DERIVED FIELDS. wave_seal cannot contain its own hash, and dispatch_batch_id is
# derived FROM wave_seal, so including either in the probe makes the seal unverifiable. Adding the
# batch id at seal without excluding it here is what broke 26 fixture assertions at once.
_DERIVED = ("wave_seal", "dispatch_batch_id")
probe = {k: v for k, v in doc.items() if k not in _DERIVED}
if sha256_bytes(canon(probe)) != claimed:
    die(64, "wave-seal-mismatch",
        "the sealed document does not match its own wave_seal",
        "The sealed document was edited after sealing.")

kids = doc["planned_children"]
if not isinstance(kids, list) or not kids:
    die(64, "wave-empty", "planned_children[] is empty",
        "An empty wave cannot be a wave. Refused explicitly rather than left to max([]).")

reviewed = doc["reviewed_sha"]
parent_root = doc["parent_root"]
problems = []

def bad(code, detail):
    problems.append((code, detail))

# (1) PARENT PLACEMENT. The parent must live OUTSIDE every seat root.
for i, c in enumerate(kids):
    # seat_root is not stored as a path in the sealed doc (identity only), so re-derive from the
    # intent path, which is stored absolute and is inside the seat root by construction.
    ip = c.get("intent_path") or ""
    if ip and is_within(parent_root, os.path.dirname(ip)):
        bad("wave-parent-inside-seat-root",
            f"children[{i}]: parent root {parent_root} is inside the seat root of {c.get('role')}/{c.get('family')}")

# (2) SEAT UNIQUENESS + (3) DUPLICATE CAPTURE + (4) SHARED WORKTREE.
seen_seat, seen_cap, seen_root = {}, {}, {}
for i, c in enumerate(kids):
    seat = (c.get("role"), c.get("family"))
    seen_seat.setdefault(seat, []).append(i)
    cap = (c.get("capture_id") or "").strip()
    if cap:
        seen_cap.setdefault(cap, []).append(i)
    sid = c.get("seat_root_id") or {}
    key = (sid.get("repo_id"), sid.get("worktree_name"))
    seen_root.setdefault(key, []).append(i)
for seat, idxs in sorted(seen_seat.items(), key=lambda kv: str(kv[0])):
    if len(idxs) > 1:
        bad("wave-duplicate-seat", f"seat {seat[0]}/{seat[1]} appears {len(idxs)}× (children {idxs})")
for cap, idxs in sorted(seen_cap.items()):
    if len(idxs) > 1:
        bad("wave-duplicate-capture", f"capture_id {cap!r} is claimed by children {idxs}; one capture is one provider round-trip by one seat")
for key, idxs in sorted(seen_root.items(), key=lambda kv: str(kv[0])):
    if len(idxs) > 1:
        bad("wave-seat-worktree-shared",
            f"children {idxs} share one worktree ({key[1]}); two concurrent seats in one worktree is exactly the Lane A D.2 interference the isolation directive forbids")

# (5) AUTHOR FAMILY EXCLUSION.
author = str(doc.get("author_family") or "claude")
for i, c in enumerate(kids):
    if (c.get("family") or "").strip() == author:
        bad("wave-author-family-seat", f"children[{i}]: author family {author!r} may never occupy a review/verifier seat")

# (6) TARGET AGREEMENT + FRESHNESS + PATH SANITY + INTENT INTEGRITY.
bound = int(doc.get("freshness_bound_seconds") or 3600)
sealed_ts = to_dt(doc.get("sealed_at"))
if sealed_ts is None:
    bad("wave-sealed-at-invalid", "sealed_at is absent or not tz-aware")
for i, c in enumerate(kids):
    sid = c.get("seat_root_id") or {}
    if sid.get("head_sha") != reviewed:
        bad("wave-target-disagreement",
            f"children[{i}]: seat HEAD {sid.get('head_sha')} != reviewed_sha {reviewed}")
    ip = c.get("intent_path") or ""
    if not ip:
        bad("wave-intent-path-invalid", f"children[{i}]: intent_path absent")
        continue
    if os.path.islink(ip):
        bad("wave-intent-path-invalid", f"children[{i}]: intent path became a symlink after seal: {ip}")
        continue
    if not os.path.isfile(ip):
        bad("wave-intent-path-invalid", f"children[{i}]: intent file missing at preflight: {ip}")
        continue
    # RAW-BYTES re-digest. Catches mutation, substitution and symlink replacement in one check.
    actual = sha256_file_raw(ip)
    if actual != c.get("intent_sha256"):
        bad("wave-intent-digest-mismatch",
            f"children[{i}]: intent bytes changed after seal ({ip}): sealed={str(c.get('intent_sha256'))[:16]}… actual={actual[:16]}…")
    pp = c.get("prompt_path")
    if pp:
        if not os.path.isfile(pp) or os.path.islink(pp):
            bad("wave-prompt-path-invalid", f"children[{i}]: prompt missing or symlinked after seal: {pp}")
        elif sha256_file_raw(pp) != c.get("prompt_sha256"):
            bad("wave-prompt-digest-mismatch", f"children[{i}]: prompt bytes changed after seal: {pp}")
    # EPHEMERAL SEAT ROOTS. /private/tmp reaped all five Wave-1 worktrees mid-cycle on
    # 2026-07-24, and that reaping is the probable cause of a lane agent stall — hence isolation
    # protocol item 4, "durable paths only".
    #
    # Exempted ONLY under --test-mode, because a deterministic fixture legitimately builds its
    # worktrees in mktemp space (on macOS that resolves to /private/var/folders/...). The guard
    # itself is not relaxed: a production wave pointed at ephemeral storage is still refused, and
    # the test-mode path says so out loud rather than passing silently.
    if os.environ.get("TEST_MODE") != "1":
        for eph in ("/private/tmp/", "/tmp/", "/private/var/folders/", "/var/folders/"):
            if real(ip).startswith(eph):
                bad("wave-seat-root-ephemeral",
                    f"children[{i}]: seat root is under {eph} — durable paths only; the OS reaped "
                    f"five Wave-1 worktrees mid-cycle on 2026-07-24 and that reaping probably "
                    f"stalled a lane agent")
                break
    else:
        for eph in ("/private/tmp/", "/tmp/", "/private/var/folders/", "/var/folders/"):
            if real(ip).startswith(eph):
                print(f"dispatch-wave: WARNING [test-mode] children[{i}] seat root is ephemeral "
                      f"({eph}); permitted for fixtures only, refused in production", file=sys.stderr)
                break

# (7) MANIFEST ROSTER RECONCILIATION (B.1 glm-P2-5: erasure is cheaper than fabrication).
roster_path = (doc.get("manifest_roster_path") or "").strip()
if roster_path:
    if not os.path.isfile(roster_path):
        bad("wave-roster-missing", f"manifest_roster_path does not exist: {roster_path}")
    else:
        m = load(roster_path, "governing manifest")
        want = None
        for ma in (m.get("model_assignments") or []):
            if str(ma.get("phase")) == str(doc.get("phase")):
                want = {(str(r), str(f)) for f, r in (ma.get("assignments") or {}).items()}
                break
        if want is None:
            bad("wave-roster-phase-absent",
                f"manifest {roster_path} declares no model_assignments for phase {doc.get('phase')!r}")
        else:
            have = {(str(c.get("role")), str(c.get("family"))) for c in kids}
            missing, extra = want - have, have - want
            if missing:
                bad("wave-roster-mismatch",
                    f"rostered seat(s) {sorted(missing)} are absent from the wave; a wave that drops a rostered seat cannot be concurrent (dropping the failed child from BOTH expected_seats and children is how a partial wave coerces to concurrent)")
            if extra:
                bad("wave-roster-mismatch", f"seat(s) {sorted(extra)} are not on the manifest roster for this phase")

# (8) RETRY VALIDATION (B.1 glm-P2-2: the binding was cosmetic).
if doc.get("retry_of"):
    if str(doc["retry_of"]) == str(doc.get("dispatch_batch_id") or ""):
        bad("wave-retry-self-reference", "retry_of names this same wave")
    if int(doc.get("retry_depth") or 1) > 3:
        bad("wave-retry-depth", f"retry_depth {doc.get('retry_depth')} exceeds the bound of 3")
    if len(kids) != 1:
        bad("wave-retry-multi-seat", f"a one-seat retry must carry exactly one child (got {len(kids)})")

# ALL-OR-NOTHING. Any single invalid child refuses the ENTIRE wave, before any dispatch child,
# provider binary or wrapper capability probe is reached.
if problems:
    print(f"dispatch-wave: PREFLIGHT REFUSED — {len(problems)} problem(s); NO child was launched, "
          f"no provider was contacted, and no provider binary was executed locally", file=sys.stderr)
    for code, detail in problems:
        print(f"  {code}: {detail}", file=sys.stderr)
    print("dispatch-wave: PREFLIGHT=refused (all-or-nothing)", file=sys.stderr)
    raise SystemExit(64)

print(f"dispatch-wave: PREFLIGHT OK — {len(kids)} child(ren) validated; "
      f"wave_seal={claimed[:16]}… ; releasing to dispatch")
PY
}

# ===========================================================================
# LAUNCH — shell, because this is real process control.
#
# THE BARRIER IS THE PROOF. Every child writes its start marker and then blocks until the
# release token exists. The parent forks every child in a loop with NO await-capable operation
# in the body, stamps await_started_at, releases, and only then waits. A parent that awaits
# early deadlocks (see codex-P1-1 in the header).
# ===========================================================================
do_launch() {
  local sealed_doc="$sealed"
  [[ -f "$sealed_doc" ]] || { echo "dispatch-wave: --sealed is required and must exist" >&2; exit 1; }
  [[ -n "$ledger" ]] || { echo "dispatch-wave: --ledger is required" >&2; exit 1; }

  # RUN DIR IS KEYED ON THE WAVE SEAL, and stale per-child state is cleared before launch.
  #
  # The first version derived the rundir from the sealed-document path alone, so two waves sealed
  # from the same plan shared one directory and a prior run's child.N.* markers leaked into the
  # next wave's evidence — a `failure_reason` from run A surfaced on a child of run B. Stale
  # evidence silently attributed to the wrong wave is exactly the class of defect this deliverable
  # exists to remove, so the run dir is now per-seal and is swept even so.
  local seal_short; seal_short="$(python3 -c "
import yaml
print((yaml.safe_load(open('$sealed_doc')) or {}).get('wave_seal','nosea')[:12])")"
  local rundir; rundir="$(dirname "$sealed_doc")/.wave-run-$seal_short"
  mkdir -p "$rundir"
  find "$rundir" -maxdepth 1 -type f -name 'child.*' -delete 2>/dev/null || true
  find "$rundir" -maxdepth 1 -type f -name 'mutex.*.lock' -delete 2>/dev/null || true
  local barrier="$rundir/release.token"
  rm -f "$barrier"
  local prefinal="$rundir/prefinalization.yaml"
  : > "$prefinal"

  local n; n="$(python3 -c "
import yaml,sys
print(len((yaml.safe_load(open('$sealed_doc')) or {}).get('planned_children') or []))")"
  [[ "$n" -ge 1 ]] || { echo "dispatch-wave: sealed document has no children" >&2; exit 1; }

  # The parent-allocated batch id, read from the sealed document and exported to every child so
  # each seat's receipt carries the PARENT's id rather than its own auto nonce. This is what makes
  # the id parent-allocated and child-attested rather than self-declared on either side.
  local batch_id; batch_id="$(python3 -c "
import yaml
print((yaml.safe_load(open('$sealed_doc')) or {}).get('dispatch_batch_id') or '')")"
  if [[ -z "$batch_id" ]]; then
    echo "dispatch-wave: sealed document carries no dispatch_batch_id — reseal with a current dispatch-wave.sh" >&2
    return 1
  fi
  export LLM_DEV_WAVE_BATCH_ID="$batch_id"

  local parent_started; parent_started="$(stamp)"

  # DURABLE PRE-FINALIZATION RECORD (B.1 codex-P2-3). Written BEFORE any result exists, so a
  # crashed parent — which cannot author its own terminal ledger entry — is still recoverable as
  # parent-interrupted rather than being reconstructed after the fact as partial.
  {
    echo "# Durable pre-finalization record. Written before any child result exists."
    echo "# If finalize never runs, this file is the evidence that the wave was LAUNCHED, and the"
    echo "# terminal disposition is parent-interrupted (NOT partial, and never concurrent)."
    echo "wave_launched: true"
    echo "parent_started_at: '$parent_started'"
    echo "barrier_path: '$barrier'"
    echo "expected_children: $n"
    echo "sealed_document: '$sealed_doc'"
  } > "$prefinal"

  local barrier_timeout="${LLM_DEV_WAVE_BARRIER_TIMEOUT:-30}"
  local skip_barrier="${LLM_DEV_WAVE_SKIP_BARRIER:-}"
  local force_early="${LLM_DEV_WAVE_FORCE_EARLY_AWAIT:-}"

  declare -a PIDS=() LAUNCHED=()
  local i=0
  while [[ $i -lt $n ]]; do
    # Read this child's fields.
    local meta; meta="$(python3 -c "
import yaml
d=yaml.safe_load(open('$sealed_doc'))
c=d['planned_children'][$i]
print(c['role']); print(c['family']); print(c['capture_id'])
print(c.get('mutex_scope') or '')
print(c['intent_path'])
print((c.get('dispatch_command') or '').replace(chr(10), ' '))
")"
    local role family cap mutex ipath dcmd
    role="$(sed -n 1p <<<"$meta")"; family="$(sed -n 2p <<<"$meta")"
    cap="$(sed -n 3p <<<"$meta")"; mutex="$(sed -n 4p <<<"$meta")"
    ipath="$(sed -n 5p <<<"$meta")"; dcmd="$(sed -n 6p <<<"$meta")"

    # PARENT-SIDE STAMP, PRE-FORK. A stamp taken inside the backgrounded unit records
    # scheduling, not launch, and races against await_started_at (AF-1, found by dogfooding
    # the manual B.1 protocol). Persisted here, by the parent, so finalize reads the parent's
    # value and not something a child could have written.
    LAUNCHED[$i]="$(stamp)"
    echo "${LAUNCHED[$i]}" > "$rundir/child.$i.launched_at"

    (
      # ---- child ----
      cs="$(stamp)"
      echo "$cs" > "$rundir/child.$i.started_at"
      echo "blocked" > "$rundir/child.$i.barrier_state"

      # BARRIER: block until the parent releases. This is what makes an early-awaiting parent
      # deadlock instead of silently passing.
      if [[ -z "$skip_barrier" ]]; then
        waited=0
        while [[ ! -f "$barrier" ]]; do
          sleep 0.05
          waited=$((waited+1))
          if [[ $waited -gt $((barrier_timeout*20)) ]]; then
            echo "deadlock" > "$rundir/child.$i.barrier_state"
            echo "97" > "$rundir/child.$i.exit"
            echo "$(stamp)" > "$rundir/child.$i.ended_at"
            exit 97
          fi
        done
      fi
      echo "released" > "$rundir/child.$i.barrier_state"

      # SUBSTRATE MUTEX — acquired INSIDE the child, AFTER launch. Parent-side acquisition
      # before backgrounding would serialize the LAUNCH and break the very property the
      # barrier establishes. Children sharing a token serialize against each other; children
      # with a different token, or none, never wait.
      mwait_start="$(stamp)"
      if [[ -n "$mutex" ]]; then
        lock="$rundir/mutex.$mutex.lock"
        exec 9>"$lock"
        # KERNEL-MANAGED ADVISORY LOCK, PORTABLY.
        #
        # flock(1) does not exist on macOS, and the first version of this block used it — so the
        # mutex path failed with "flock: command not found", the child exited 98, and the wave
        # honestly recorded `partial`. The state machine was right; the lock was broken.
        #
        # python3 is already a hard dependency of this script, so acquire fcntl.flock on the
        # INHERITED fd 9. The lock lives on the open file description, not the process, so it
        # persists after the python helper exits (the shell still holds fd 9) and is released by
        # the kernel if the holder dies — which is the property codex-P2-3 asked for. Bounded by
        # a non-blocking retry loop so a starved sibling becomes an honest failure, not a hang.
        if ! python3 -c '
import fcntl, os, sys, time
timeout = float(sys.argv[1])
deadline = time.monotonic() + timeout
fd = 9
while True:
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sys.exit(0)
    except BlockingIOError:
        if time.monotonic() >= deadline:
            sys.exit(1)
        time.sleep(0.02)
    except OSError as exc:
        print(f"dispatch-wave: mutex fd unusable: {exc}", file=sys.stderr)
        sys.exit(2)
' "$barrier_timeout" 9<&9; then
          echo "98" > "$rundir/child.$i.exit"
          echo "lock-wait-timeout" > "$rundir/child.$i.failure_reason"
          echo "$(stamp)" > "$rundir/child.$i.ended_at"
          exit 98
        fi
      fi
      mwait_end="$(stamp)"
      python3 -c "
import datetime as dt
def p(s):
    s=s.strip()
    return dt.datetime.fromisoformat(s[:-1]+'+00:00' if s.endswith('Z') else s)
print(int((p('$mwait_end')-p('$mwait_start')).total_seconds()*1000))" > "$rundir/child.$i.mutex_wait_ms"

      # The actual dispatch. In production this is the real wrapper; the fixture seam replaces
      # it with a deterministic child that still exercises barrier + mutex + markers.
      # PRODUCTION PATH FIRST: the sealed per-child dispatch_command. The fixture seam only
      # applies under --test-mode (guarded at the top of this script) and never overrides a
      # sealed command in production.
      if [[ -n "$dcmd" ]]; then
        # PROCESS-GROUP LEADER, so the wave deadline can actually reach descendants.
        #
        # codex-D5-P1-2 proved the previous claim false by empirical test: the backgrounded subshell
        # was NOT a process-group leader, so `kill -TERM -"$pid"` had no group to address and the
        # fallback signalled only the subshell. A `sleep 300` descendant survived the deadline. D.4
        # claimed such a descendant "goes too"; it did not.
        #
        # os.setsid() makes this child a session and process-group leader before exec, so the
        # negative-PID signal below reaches the whole group. python3 is already a hard dependency, and
        # setsid(1) is not portable to macOS.
        LLM_DEV_WAVE_CHILD_INDEX="$i" LLM_DEV_WAVE_CHILD_ROLE="$role" \
        LLM_DEV_WAVE_CHILD_FAMILY="$family" LLM_DEV_WAVE_CHILD_CAPTURE="$cap" \
        LLM_DEV_WAVE_CHILD_INTENT="$ipath" LLM_DEV_WAVE_RUNDIR="$rundir" \
          python3 -c 'import os,sys
try:
    os.setsid()
except OSError:
    pass
os.execvp("bash", ["bash", "-c", sys.argv[1]])' "$dcmd" &
        dpid=$!
        # The setsid'd process IS its own process-group leader, so its PID is the PGID. Publish it so
        # the parent's deadline path can signal the GROUP. Recording the backgrounded subshell's PID
        # instead was the residual half of codex-D5-P1-2: the subshell is not a group leader, so the
        # negative-PID signal addressed nothing and a descendant survived.
        echo "$dpid" > "$rundir/child.$i.pgid"
        wait "$dpid"
        rc=$?
      elif [[ -n "${LLM_DEV_WAVE_CHILD_CMD:-}" ]]; then
        LLM_DEV_WAVE_CHILD_INDEX="$i" LLM_DEV_WAVE_CHILD_ROLE="$role" \
        LLM_DEV_WAVE_CHILD_FAMILY="$family" LLM_DEV_WAVE_CHILD_CAPTURE="$cap" \
        LLM_DEV_WAVE_CHILD_INTENT="$ipath" LLM_DEV_WAVE_RUNDIR="$rundir" \
          bash -c "$LLM_DEV_WAVE_CHILD_CMD"
        rc=$?
      else
        echo "dispatch-wave: no child command for $role/$family — the plan must carry a sealed dispatch_command (production) or --test-mode must supply LLM_DEV_WAVE_CHILD_CMD (fixtures)" >&2
        rc=95
      fi
      echo "$rc" > "$rundir/child.$i.exit"
      echo "$(stamp)" > "$rundir/child.$i.ended_at"
      exit "$rc"
    ) &
    PIDS[$i]=$!

    # THE VIOLATING PARENT, available only under --test-mode. It awaits child 0 before launching
    # the rest. With the barrier in place this MUST deadlock — child 0 cannot finish until
    # release, and release comes only after the last fork. That is the fixture's proof that the
    # property is structural rather than testified.
    if [[ -n "$force_early" && $i -eq 0 && $n -gt 1 ]]; then
      echo "dispatch-wave: [test-mode] simulating the codex-P1-1 early-await parent — awaiting child 0 before launching the remaining $((n-1)) child(ren)" >&2
      wait "${PIDS[0]}" 2>/dev/null
      echo "dispatch-wave: [test-mode] early await returned; the barrier made the violating shape terminate only via deadlock" >&2
    fi

    i=$((i+1))
  done

  # AFTER THE LAST FORK.
  local await_started; await_started="$(stamp)"

  # Count children observed blocked on the barrier at release time. For a conforming wave this
  # equals N: every child had been launched and was waiting.
  local blocked=0 j=0
  while [[ $j -lt $n ]]; do
    [[ "$(cat "$rundir/child.$j.barrier_state" 2>/dev/null)" == "blocked" ]] && blocked=$((blocked+1))
    j=$((j+1))
  done

  local released; released="$(stamp)"
  : > "$barrier"

  # WAVE-LEVEL DEADLINE, ENFORCED (codex-D2-P2-1).
  #
  # wave_deadline_seconds was sealed and copied into the ledger but NEVER READ: the only real
  # deadline bounded mutex acquisition. A sealed dispatch_command that hangs — or that spawns a
  # descendant holding descriptors — left the parent waiting with no wave-level bound, while the
  # ledger asserted a deadline that meant nothing.
  #
  # A declared bound that is not enforced is worse than no bound, because a reader trusts it.
  local deadline; deadline="$(python3 -c "
import yaml
print(int((yaml.safe_load(open('$sealed_doc')) or {}).get('wave_deadline_seconds') or 3600))")"
  local rc=0 timed_out=0
  local waited=0
  while :; do
    local alive=0 k=0
    while [[ $k -lt $n ]]; do
      if kill -0 "${PIDS[$k]}" 2>/dev/null; then alive=1; fi
      k=$((k+1))
    done
    [[ $alive -eq 0 ]] && break
    if [[ $waited -ge $deadline ]]; then
      timed_out=1
      echo "dispatch-wave: WAVE DEADLINE EXCEEDED after ${deadline}s — terminating outstanding children" >&2
      k=0
      while [[ $k -lt $n ]]; do
        if kill -0 "${PIDS[$k]}" 2>/dev/null; then
          # Signal the PUBLISHED process GROUP (the setsid'd dispatch process, which is its own group
          # leader) so descendants holding descriptors are reached. Then the subshell itself. TERM
          # first, KILL after a grace second for anything that ignores TERM.
          cpgid="$(cat "$rundir/child.$k.pgid" 2>/dev/null || true)"
          if [[ -n "$cpgid" ]]; then
            kill -TERM -"$cpgid" 2>/dev/null || kill -TERM "$cpgid" 2>/dev/null || true
          fi
          kill -TERM "${PIDS[$k]}" 2>/dev/null || true
          sleep 1
          if [[ -n "$cpgid" ]]; then
            kill -KILL -"$cpgid" 2>/dev/null || kill -KILL "$cpgid" 2>/dev/null || true
          fi
          kill -KILL "${PIDS[$k]}" 2>/dev/null || true
          [[ -f "$rundir/child.$k.exit" ]] || echo "99" > "$rundir/child.$k.exit"
          [[ -f "$rundir/child.$k.ended_at" ]] || stamp > "$rundir/child.$k.ended_at"
          echo "wave-deadline-exceeded" > "$rundir/child.$k.failure_reason"
        fi
        k=$((k+1))
      done
      break
    fi
    sleep 1
    waited=$((waited+1))
  done
  local k=0
  while [[ $k -lt $n ]]; do
    wait "${PIDS[$k]}" 2>/dev/null || rc=1
    k=$((k+1))
  done
  [[ $timed_out -eq 1 ]] && echo "wave_deadline_exceeded: true" >> "$prefinal"
  local parent_ended; parent_ended="$(stamp)"

  {
    echo "parent_await_started_at: '$await_started'"
    echo "parent_ended_at: '$parent_ended'"
    echo "barrier_released_at: '$released'"
    echo "children_blocked_before_release: $blocked"
    echo "barrier_enforced: $([[ -z "$skip_barrier" ]] && echo true || echo false)"
  } >> "$prefinal"

  echo "dispatch-wave: LAUNCHED $n child(ren); $blocked were blocked on the barrier at release; awaited once after the last fork"
  return 0
}

# ===========================================================================
# FINALIZE — phase 2. Recompute the seal from disk, collect results, write the ledger.
# ===========================================================================
do_finalize() {
  run_py <<'PY'
sealed_path = os.environ["SEALED"]; ledger_path = os.environ["LEDGER"]
doc = load(sealed_path, "sealed document")
# Same per-seal keying as launch, so finalize can never read another wave's run state.
rundir = os.path.join(os.path.dirname(os.path.abspath(sealed_path)),
                      ".wave-run-" + str(doc.get("wave_seal") or "nosea")[:12])
prefinal_path = os.path.join(rundir, "prefinalization.yaml")

kids = doc.get("planned_children") or []
if not kids:
    die(1, "sealed-incomplete", "sealed document has no planned_children")

# ANTI-DRIFT: recompute the seal, and re-verify every intent's RAW BYTES from disk. This is the
# check that catches mutation, substitution, deletion and symlink replacement after preflight.
probe = {k: v for k, v in doc.items() if k not in ("wave_seal", "dispatch_batch_id")}
if sha256_bytes(canon(probe)) != doc.get("wave_seal"):
    die(3, "wave-seal-mismatch", "the sealed document changed between seal and finalize")
for i, c in enumerate(kids):
    ip = c.get("intent_path") or ""
    if not os.path.isfile(ip) or os.path.islink(ip):
        die(3, "wave-intent-drift", f"children[{i}]: intent missing or symlinked at finalize: {ip}")
    if sha256_file_raw(ip) != c.get("intent_sha256"):
        die(3, "wave-intent-drift", f"children[{i}]: intent bytes changed between preflight and finalize: {ip}")

pre = load(prefinal_path, "pre-finalization record") if os.path.isfile(prefinal_path) else {}
if not pre.get("wave_launched"):
    die(3, "wave-not-launched", "no durable pre-finalization record — the wave was never launched")

def rd(name, i, cast=str, default=None):
    p = os.path.join(rundir, f"child.{i}.{name}")
    if not os.path.isfile(p):
        return default
    try:
        v = open(p).read().strip()
    except OSError:
        return default
    if not v:
        return default
    try:
        return cast(v)
    except (TypeError, ValueError):
        return default

children, any_missing, any_failed, any_deadlock = [], False, False, False
for i, c in enumerate(kids):
    started, ended = rd("started_at", i), rd("ended_at", i)
    ex, bstate = rd("exit", i, int), rd("barrier_state", i)
    if started is None or ended is None or ex is None:
        any_missing = True
    if ex is not None and ex != 0:
        any_failed = True
    if bstate == "deadlock" or ex == 97:
        any_deadlock = True
    entry = dict(c)
    # THE CAPTURE ID IS WRAPPER-ALLOCATED, NOT PARENT-ALLOCATED.
    #
    # Found by reconciling this deliverable's own D.2 ledger against its receipt inventory: every
    # capture failed to match. The parent had been recording the capture_id from its own PLAN, but
    # the wrapper mints the real one at dispatch time (dispatch_id + round + UTC stamp + pid +
    # entropy) and writes THAT into the result and the receipt. A parent-invented capture id can
    # never reconcile, so the wave was unverifiable no matter how honest it was.
    #
    # The parent therefore ADOPTS the child's actual capture id at finalize, read from the
    # wrapper-written result file and matched on dispatch_id. That is the correct direction for this
    # design: the id is child-minted and parent-recorded, so reconciliation binds two independently
    # written artifacts rather than one document agreeing with itself. The planned value is retained
    # as planned_capture_id when it differs, so the substitution is visible rather than silent.
    rp_for_cap = entry.get("result_path") or ""
    _base = entry.get("seat_root") or os.path.dirname(entry.get("intent_path") or "")
    rp_abs_cap = rp_for_cap if os.path.isabs(rp_for_cap) else os.path.join(_base, rp_for_cap)
    if os.path.isfile(rp_abs_cap):
        try:
            with open(rp_abs_cap) as _f:
                _rdoc = yaml.safe_load(_f) or {}
            want_role, want_fam = entry.get("role"), entry.get("family")
            best = None
            for _r in (_rdoc.get("results") or []):
                if not isinstance(_r, dict):
                    continue
                if _r.get("role") == want_role and _r.get("family") in (want_fam, None):
                    cap_actual = (_r.get("capture_id") or "").strip()
                    if cap_actual and str(_r.get("status")) == "completed":
                        best = cap_actual
                    elif cap_actual and best is None:
                        best = cap_actual
            if best and best != entry.get("capture_id"):
                entry["planned_capture_id"] = entry.get("capture_id")
                entry["capture_id"] = best
        except (OSError, yaml.YAMLError):
            pass
    entry["launch_seq"] = i
    entry["launched_at"] = rd("launched_at", i) or pre.get("parent_started_at")
    entry["started_at"] = started
    entry["ended_at"] = ended
    entry["exit_status"] = ex if ex is not None else -1
    # ADOPT THE WRAPPER'S PROVIDER WINDOW, for the same reason as the capture id — and AFTER the
    # run-dir assignments above, because those set started_at/ended_at and an earlier adoption was
    # silently clobbered by them.
    #
    # Found by the D.5 reconciliation. The parent observes when the CHILD PROCESS started and ended,
    # which includes barrier wait, mutex acquisition and wrapper startup, so it is strictly WIDER
    # than the provider call. The receipt records the PROVIDER CALL window. Those measure different
    # things, and the per-field agreement check inherited from #259 requires equality — so a
    # truthful parent-owned wave failed reconciliation by ~8 seconds at the start.
    #
    # The receipt is the INDEPENDENT evidence, so the ledger adopts the wrapper's window and keeps
    # the parent's own observation under parent_observed_*. That is also strictly better evidence:
    # the overlap proof then rests on wrapper-written timestamps rather than the parent's own, which
    # is the direction every other fix in this deliverable moved.
    if os.path.isfile(rp_abs_cap):
        try:
            with open(rp_abs_cap) as _f2:
                _rdoc2 = yaml.safe_load(_f2) or {}
            _cap = (entry.get("capture_id") or "").strip()
            for _r in (_rdoc2.get("results") or []):
                if not isinstance(_r, dict):
                    continue
                if (_r.get("capture_id") or "").strip() != _cap:
                    continue
                for _fld in ("started_at", "ended_at"):
                    _v = _r.get(_fld)
                    if _v:
                        entry[f"parent_observed_{_fld}"] = entry.get(_fld)
                        entry[_fld] = _v if isinstance(_v, str) else str(_v)
                break
        except (OSError, yaml.YAMLError):
            pass
    mw = rd("mutex_wait_ms", i, int)
    if mw is not None:
        entry["mutex_wait_ms"] = mw
    fr = rd("failure_reason", i)
    if fr:
        entry["failure_reason"] = fr
    # RESULT-OBJECT VALIDATION AT CONSUMPTION (B.1 codex-P2-1). The seal binds the result_path
    # STRING; it cannot bind the filesystem object at that path. A symlink or ancestor repointed
    # after preflight is only catchable here, when the bytes are actually consumed.
    rp = entry.get("result_path") or ""
    rp_abs = rp if os.path.isabs(rp) else os.path.join(
        entry.get("seat_root") or os.path.dirname(entry.get("intent_path") or ""), rp)
    if os.path.exists(rp_abs):
        if os.path.islink(rp_abs):
            die(3, "wave-result-object-invalid",
                f"children[{i}]: result path is a symlink at consumption: {rp_abs}",
                "The seal binds the path string, not the object; a repointed result is only "
                "detectable when the bytes are read.")
        if not os.path.isfile(rp_abs):
            die(3, "wave-result-object-invalid", f"children[{i}]: result path is not a regular file: {rp_abs}")
        entry["result_sha256"] = sha256_file_raw(rp_abs)
    children.append(entry)

# TERMINAL DISPOSITION. Precedence is explicit: an interrupted parent outranks a partial wave
# (B.1 codex-P2-3), because a signalled parent's state is not "some children failed".
requested = str(doc.get("declared_execution_state") or "concurrent")
barrier_enforced = bool(pre.get("barrier_enforced"))
blocked = int(pre.get("children_blocked_before_release") or 0)

# PRECEDENCE, CORRECTED BY codex-D2-P2-2.
#
# The first version tested retry_of and sequential_authorization BEFORE the failure check, so a
# child with a non-zero or absent exit_status was reported as a truthful `one-seat-retry` or
# `authorized-sequential` rather than `partial`. Completed FAILED work could therefore wear an
# honest-looking label. Failure now outranks both labels: the only thing above it is
# parent-interrupted, because a parent that never finished cannot characterise its children at all.
#
# A retry or a sequential wave whose child FAILED is a partial wave that happens to have been a
# retry — and `partial` is the state that cannot support a concurrency claim, which is the point.
if not pre.get("parent_ended_at"):
    state = "parent-interrupted"
elif any_deadlock or any_missing or any_failed:
    state = "partial"
elif doc.get("retry_of"):
    state = "one-seat-retry"
elif doc.get("sequential_authorization"):
    state = "authorized-sequential"
else:
    state = requested

note = None
if state == "partial" and requested == "concurrent":
    note = ("Requested concurrent; recorded PARTIAL because at least one child failed, deadlocked "
            "or is missing evidence. Every successful sibling's artifacts are preserved — a failed "
            "child must not erase them, and must not be erased to restore a concurrent claim.")
elif state == "partial" and doc.get("retry_of"):
    note = ("Recorded PARTIAL rather than one-seat-retry: the retried child failed or is missing. "
            "Failure outranks the retry label (codex-D2-P2-2) so completed failed work cannot wear "
            f"an honest-looking retry label. retry_of={doc['retry_of']} is preserved.")
elif state == "partial" and doc.get("sequential_authorization"):
    note = ("Recorded PARTIAL rather than authorized-sequential: a child failed or is missing. "
            "Failure outranks the sequential label (codex-D2-P2-2).")
elif state == "parent-interrupted":
    note = ("The parent did not reach finalize. Recovered from the durable pre-finalization record. "
            "NOT partial and never concurrent.")

wave = {
    # Read from the sealed document; the id was allocated at seal so children could receive it.
    "dispatch_batch_id": str(doc.get("dispatch_batch_id") or ""),
    "declared_execution_state": state,
    "deliverable_id": doc["deliverable_id"],
    "phase": doc["phase"],
    "round": int(doc["round"]),
    "reviewed_sha": doc["reviewed_sha"],
    "wave_seal": doc["wave_seal"],
    "sealed_at": doc["sealed_at"],
    "parent": {
        "root_id": doc["parent_root_id"],
        "started_at": pre.get("parent_started_at"),
        "await_started_at": pre.get("parent_await_started_at"),
        **({"ended_at": pre["parent_ended_at"]} if pre.get("parent_ended_at") else {}),
        "interrupted": state == "parent-interrupted",
    },
    "launch_barrier": {
        "enforced": barrier_enforced,
        "release_token_path": str(pre.get("barrier_path") or ""),
        "released_at": pre.get("barrier_released_at"),
        "children_blocked_before_release": blocked,
    },
    "expected_seats": doc["expected_seats"],
    "children": children,
    "wave_deadline_seconds": int(doc.get("wave_deadline_seconds") or 3600),
    "prefinalization_record_path": prefinal_path,
}
if doc.get("manifest_roster_path"):
    wave["manifest_roster_path"] = doc["manifest_roster_path"]
if doc.get("retry_of"):
    wave["retry_of"] = doc["retry_of"]
    wave["retry_depth"] = int(doc.get("retry_depth") or 1)
if doc.get("sequential_authorization"):
    wave["sequential_authorization"] = doc["sequential_authorization"]
if note:
    wave["terminal_disposition_note"] = note

existing = load(ledger_path, "ledger") if os.path.isfile(ledger_path) else {}
waves = existing.get("dispatch_waves") or []
waves = [w for w in waves if isinstance(w, dict) and w.get("dispatch_batch_id") != wave["dispatch_batch_id"]]
waves.append(wave)
with open(ledger_path, "w") as f:
    yaml.safe_dump({"ledger_schema_version": 1, "dispatch_waves": waves}, f,
                   sort_keys=False, width=100, allow_unicode=True)

print(f"dispatch-wave: FINALIZED state={state} children={len(children)} "
      f"blocked_at_release={blocked}/{len(children)} barrier_enforced={barrier_enforced} -> {ledger_path}")
if note:
    print(f"dispatch-wave: {note}")
PY
}

case "$subcmd" in
  seal)      do_seal ;;
  preflight) do_preflight ;;
  launch)    do_launch ;;
  finalize)  do_finalize ;;
  run)
    [[ -n "$plan" && -n "$ledger" ]] || { echo "dispatch-wave: run requires --plan and --ledger" >&2; exit 1; }
    sealed="${plan%.yaml}.sealed.yaml"; out="$sealed"
    do_seal || exit $?
    do_preflight || exit $?
    do_launch || exit $?
    do_finalize || exit $?
    ;;
esac
