---
id: i205-sboxfs-D.2-codex-adversarial-r9
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (Round 9)

## Scope Checked

I reviewed frozen target `3849a742477177e721eac0971a94c9e8f36f821f`, not a later tree.

The required binding sequence ran verbatim. The repository resolved exactly to `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`; `git cat-file` reported `commit`; ancestry reported `ANCESTOR-OK`; and the seven-path comparison reported six modified paths plus the newly added `scripts/_lib/opencode_capture.py`. Every target/HEAD/worktree comparison reported `BOUND`.

The active commands each ran exactly once:

```bash
bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh; echo "EXIT-SYNTAX $?"
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml; echo "EXIT-SCHEMA $?"
python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"
```

The observed exits were `EXIT-SYNTAX 0`, `EXIT-SCHEMA 0`, and `EXIT-FIXTURE 0`. The fixture ran in the foreground to a normal terminal exit.

The actual fixture output contained exactly:

- 17 `PASS xdg-isolation:` lines, matching manifest expectation 17.
- 10 `PASS supervisor:` lines, matching expectation 10.
- 6 `PASS local-class:` lines, matching expectation 6.
- 4 `PASS historical-compat:` lines, matching expectation 4.
- Classifier counts of 1 observed positive, 3 further sandbox positives, 1 SQLite-precedence collision, and 9 prescribed near misses, matching the manifest.

The post-run commands ran verbatim. `git diff --check` reported `EXIT-DIFFCHECK 0`. The target and worktree hashes for `scripts/_lib/opencode_capture.py` both remained `c4034f57b192c44c1e080a138e99c32fddbc0e87`.

`git status --short` was not globally clean: it showed current round-9 prompt/raw/result artifacts under `review-board/i205-sboxfs/`. None was a fixture scratch path or one of the seven product paths; the fixture’s temporary tree was absent. I therefore confirm continued product-path binding, but do not claim a globally clean concurrent review-board worktree.

The exact forbidden-path check was:

```bash
git diff --quiet 02436f567a530bbc0fd4f4b96d416facb7b2ab8a 3849a742477177e721eac0971a94c9e8f36f821f -- .github scripts/_lib/route_attestation.py scripts/_lib/strict_p3_core.py scripts/verify-all.sh
```

It exited 0. A commit-scoped forbidden-assignment grep over all seven product paths exited 1 with no matches. The protocol prohibited global discovery outside the bounded paths, so I make no broader path-enumeration claim.

Contract ranges read were `manifests/i205-sboxfs.yaml` lines 1–115 and 190–225, and `docs/specs/i205-sboxfs-spec.md` lines 80–180, 180–260, 260–327, 328–445, 490–530, and 560–710.

Commit-scoped product ranges read through the permitted `git show TARGET:path | sed -n` form were:

- `CHANGELOG.md` lines 1–52.
- `examples/model-routing-neuralwatt-opencode-live-probe.py` lines 45–70, 180–300, and 310–435.
- `examples/model-routing-opencode-fixture.py` lines 330–470, 500–760, 1500–1805, 1798–2168, 2169–2484, 2485–2720, 3875–3925, and 4208–4228.
- `scripts/_lib/opencode_capture.py` lines 60–185, 193–285, 291–382, 387–445, 460–725, 726–823, and 824–900.
- `scripts/dispatch-family-review.sh` lines 2440–2865, 3215–3370, 3380–3470, 3500–3600, 3715–3745, 3890–3990, 4555–4665, 4835–4928, 5118–5325, and 5588–5780.
- `scripts/verify-family-dispatch.sh` lines 370–435, 3420–3465, and 4880–5005.
- `templates/02-phase-dispatch-handoff.md` lines 1340–1475.

Commit-scoped `git grep -n` inspected function/class definitions and the relevant raw/sanitize, XDG/HOME, classifier, fallback, supervisor, cleanup, F36, marker, receipt, and assertion-count symbols only within those seven paths. All substantive searches exited 0; the expected no-match searches for forbidden assignments and `assert_i205` exited 1.

The central R4.8 change is real: OpenCode runs through `opencode_supervised_capture`; the helper binds the local class from its raw snapshot and writes the destination through `write_sanitized`; F36 then hashes, validates, and promotes that sanitized destination. The root-bearing fixture case exercised this path successfully. Capture-bound classification, local precedence, fallback suppression, and marker producer/verifier behavior also matched the contract on the exercised paths.

## Issues Found

1. The exact environment invariant is not enforced by the shipped helper. `opencode_capture.py` accepts arbitrary repeated `--env` values, passes them into `run_supervised`, and applies them after assigning the wrapper-owned data and state homes. A direct helper invocation can therefore set or rebind `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`, and can even replace `XDG_DATA_HOME` or `XDG_STATE_HOME`. The production dispatcher currently supplies only `OPENCODE_CONFIG_CONTENT`, but the helper’s shipped CLI and module API violate the contract’s “must never” boundary. Protected keys need explicit rejection or a narrow allowlist.

2. A caught-signal race permits persistence even when the signal arrives before the first persistence write. The helper checks `not latch["signal"]` once before reading the spool snapshot. It then performs an unbounded-by-size snapshot read, binds the class, and writes the sanitized destinations without rechecking the latch. A signal received during that interval is earlier than the first write, yet stdout/stderr are still persisted. The shell later rejects the status, leaving those capture-derived files behind. This contradicts R5.1’s required no-persistence outcome.

3. Cleanup’s final removal is neither fd-rooted nor identity-checked. `cleanup_runtime_root` validates and purges through an opened root fd, then closes that fd and calls path-based `os.rmdir(root)`. A detached same-UID descendant retaining the XDG path can rename the verified directory and install a different empty directory at the original pathname; cleanup then removes the replacement, reports `removed`, and leaves the actual runtime root under its new name. That is precisely an identity/repopulation ambiguity for which the contract requires abort-and-residue behavior.

4. The sanitizer boundary is incomplete for valid path spellings and helper failures. `_json_escaped` escapes only `/`; it does not perform JSON escaping for quotes, backslashes, control characters, or non-ASCII escaping. A valid absolute temporary parent containing such characters produces serialized root spellings that evade the full-path replacements; sentinel replacement can then leave a partial path while the fail-closed check passes. Separately, the helper has no top-level exception redaction, so filesystem exceptions can print the generated root through Python tracebacks to inherited wrapper stderr. Both paths conflict with the promise that JSON-escaped spellings, supervisor diagnostics, and wrapper logs never expose the generated root.

## Verdict

Request changes

The mandatory sanitized F36 input, classifier ordering, marker validation, and enumerated fixture counts are implemented and pass direct execution. Approval is nevertheless blocked by the unguarded environment override surface, the pre-write signal race, the path-based final cleanup removal, and incomplete redaction of valid JSON/path/error surfaces.
