---
id: i205-sboxfs-B.3-canonical-verdict-r1
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: superseded
---

# B.3 Canonical Verdict — i205-sboxfs (Round 1, SUPERSEDED)

> **SUPERSEDED.** This round-1 consolidation adjudicated the precedence finding
> (CX-3) as charter-bound and rejected it. The maintainer subsequently ACCEPTED
> that finding and corrected the canonical contract: `local-cli-error` retains
> first position and `sandbox-filesystem-denied` is second. This document is
> retained only as audit evidence. The normative consolidation is the round-2
> B.3, written against the corrected contract and the round-2 board.

## Board cardinality

Three counted non-author families, all external, all wrapper-dispatched with
receipts appended to `review-board/i205-sboxfs/lifecycle-receipts.yaml`:

| Family | Role | CLI / model | Result | Verdict |
|---|---|---|---|---|
| codex | peer | codex / auto | completed | Request changes |
| gemini | alignment | AGY / auto | completed | Approve |
| glm | adversarial | OpenCode / `glm-5.2`, attested `neuralwatt-opencode-glm-5-2-v1` | completed | Approve |

The Claude author family holds no counted seat.

## Evidence caveat (recorded, non-blocking)

The codex leg declared `evidence_cap: direct-run` but reported that its shell
could not start (`codex-code-mode-host` missing from its Homebrew Caskroom
path), so it did not successfully execute the schema, changed-path-scope,
branch-status, or diff commands. Its review is therefore **static-inspection in
substance**. The orchestrator re-ran those four commands directly; all pass.
This does not invalidate the codex findings — they are specification-level and
were derived from reading the spec and the existing wrapper — but the codex
verdict must not be cited as direct-run command evidence.

## Consolidated disposition

Codex preserved seven findings. Gemini and GLM approved with no defect. The
codex findings are adjudicated as follows.

### Accepted — spec must change before Phase C

**CX-1 — R2 does not name its regex engine.** Accepted. The classifier is the
inline Python (`re`) block in the wrapper, not `grep -E`; `[^\n]*` is
well-defined there. The spec must say so explicitly rather than leave the engine
implied.

**CX-2 — R2 has real false positives beyond the three named near misses.**
Accepted, and the strongest finding on the board. The pattern as written matches:

- `.../notopencode/log/opencode.log` — the segment is matched as a substring of
  a longer directory name;
- `.../opencode/log/opencode.log.bak` — a different file whose name is a prefix
  extension;
- a JSON-escaped `opencode\/log\/opencode.log` evades it entirely (opposite
  failure mode);
- an upstream HTTP error body that merely quotes the path is swallowed.

R2 gains: a left boundary (`^` or `/`), a right boundary (the match may not be
followed by a further path/name character), JSON-escape normalization before
matching, and a per-line upstream-envelope guard (a line that also carries a
bare 4xx/5xx status token, a `"error"` key, or a `{"` JSON-object opener is
treated as upstream, not sandbox).

**CX-4 — R4 needs a composable cleanup contract, not just lifecycle outcomes.**
Accepted. The wrapper installs `EXIT` traps for the result-file lock and the
receipt-inventory lock and then clears them with `trap - EXIT`. A naive runtime-
root trap is either erased by those clears or overwrites the lock cleanup. The
spec must require a single script-scope cleanup function composed into every
trap site, idempotent, covering `EXIT`, `INT`, `TERM`, and `HUP`.

**CX-5 — R6 needs one authoritative sanitization boundary, and the scrub can
destroy the signature.** Accepted, including the sharp sub-finding: if the
runtime root's own path ended in `/opencode`, substituting it would rewrite
`.../opencode/log/opencode.log` into `<marker>/log/opencode.log`, which no
longer matches R2. The spec must pin a root template that cannot end in
`opencode`, and acceptance must classify an actual post-scrub capture rather
than testing scrub and classification independently.

**CX-6 — literal full-path replacement does not prove non-persistence.**
Accepted, and materially correct on macOS: `mktemp -d` under `/tmp` yields
`/tmp/...` while the kernel resolves the same directory as `/private/tmp/...`,
so a child that prints its resolved path defeats a literal substitution of the
unresolved one. The wrapper must scrub both the literal root and its resolved
realpath, longest-first. Proof of non-persistence must be a **sentinel scan**:
the unique random component of the root name is scanned for across every
persisted surface, not merely asserted.

**CX-7 — acceptance must assert exact behavior, not merely verifier success.**
Accepted. The fixture must assert the exact class for each positive, near-miss,
boundary, escaped-path, upstream-envelope, and mixed-marker capture, and must
assert that the verifier's `OPENCODE_FAILURE_CLASSES` actually contains the new
member.

### Rejected — charter-bound

**CX-3 — reorder `local-cli-error` ahead of `sandbox-filesystem-denied`.**
Rejected as out of the slice's authority. The Phase 0 implementation charter
fixes the classifier order with `sandbox-filesystem-denied` at position 1 and
explicitly requires that "a collision containing local/HTTP/auth markers
resolve to `sandbox-filesystem-denied`". Reordering would contradict the
charter this slice was routed to implement.

The substance of the concern is nevertheless addressed: codex's own example
places the SQLite marker and the log-denial marker on **different lines**, and
R2 is now explicitly line-oriented with a per-line upstream-envelope guard, so
the new class is claimed only by a line that is itself a local open-denial
diagnostic. The rationale is that a process denied its own log file failed
before it could reach a meaningful database state, so the denial is the earlier
and more actionable fact. The mixed-marker fixture case codex asks for is
mandatory and is added (`sandbox-fs-collision`).

If the maintainer wants the precedence itself revisited, that is a charter
change and belongs to the Meta Orchestrator, not to this slice.

### Noted — non-blocking

GLM's grounding note (the spec lists "logs" as a protected surface but describes
no self-logging vector; the isolation fixture asserts path-absence on result and
receipt rows specifically) is subsumed by the accepted sentinel-scan
requirement, which now covers every persisted surface explicitly.

## Required spec changes before Phase C

1. R2: name the Python `re` engine; add left/right path boundaries; normalize
   JSON escapes; add the per-line upstream-envelope guard; make matching
   line-oriented.
2. R3: retain the charter order; state the line-oriented reconciliation.
3. R4: state the single composed, idempotent, script-scope cleanup contract over
   `EXIT`/`INT`/`TERM`/`HUP`.
4. R6: single authoritative scrub boundary before classification; scrub literal
   root **and** realpath, longest-first; root template guaranteed never to end in
   `opencode`; sentinel-based non-persistence proof.
5. Acceptance: add the boundary, escaped-path, upstream-envelope, mixed-marker,
   post-scrub-classification, retry-reuse, cross-capture-isolation, cleanup, and
   sentinel-scan cases; assert the verifier enum membership directly.

## Verdict

Request changes

Blocking on the accepted codex findings. The spec is revised to satisfy them,
then Phase C implements the revised spec.
