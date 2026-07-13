---
id: i205-sboxfs-B.1-codex-peer
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review

## Scope Checked

- Reviewed the Phase A/Phase 0 contract across the spec, manifest, tracker, OpenCode classifier and dispatch design, failure-class registry, and fixture requirements.
- Evaluated R2, classifier precedence, R4 lifecycle ownership, R6 sanitization ordering, persisted-output boundaries, acceptance coverage, and the stated Phase 0 implementation boundary.
- The four required commands were invoked, but this session could not start the shell because `/opt/homebrew/Caskroom/codex/0.144.0/codex-code-mode-host` was missing. Therefore this review does not claim successful schema, changed-path-scope, branch-status, or diff validation; those checks must be rerun before Phase C relies on the spec.

## Issues Found

1. **R2 is not safe to implement verbatim in the current shell classifier.** The expression `[^\n]*` is engine-dependent. Under POSIX ERE implementations such as `grep -E`, `\n` inside a bracket expression is not a portable newline escape and can behave as an exclusion of the literal character `n`. A legitimate line containing a path such as `/Users/jonathan/.../opencode/log/opencode.log` can therefore become a false negative. R2 must name the regex engine or specify an engine-safe, line-oriented implementation.

2. **R2 has demonstrable false positives beyond the three named near misses.** It has neither path boundaries nor a local-denial predicate. All of these can match while not establishing the intended failure:

   - `filesystem.open /tmp/notopencode/log/opencode.log`
   - `filesystem.open /tmp/opencode/log/opencode.log.bak`
   - `HTTP 400 {"error":"documentation mentions filesystem.open /srv/opencode/log/opencode.log"}`

   The last example is a legitimate upstream error body that the classifier can swallow if it examines a combined capture. A JSON-escaped path such as `opencode\/log\/opencode.log` supplies the opposite failure mode. R2 needs boundary rules and structural evidence of a local filesystem denial, or classification must operate on a provenance-separated local diagnostic stream. Acceptance must include these boundary, escaped-path, and upstream-body cases.

3. **Putting `sandbox-filesystem-denied` first can hide a stronger SQLite or migration fault.** For example:

   `bun:sqlite: database disk image is malformed`  
   `logger: filesystem.open /tmp/R/opencode/log/opencode.log: permission denied`

   The second diagnostic can be a secondary logger failure while the first is the primary local fault. The same collision can occur when output from primary, fallback, or retry attempts is accumulated. Runtime-root uniqueness does not prevent marker co-occurrence, and R2 does not match the unique root anyway. Strong `bun:sqlite` and migration markers should retain precedence, with the new class placed ahead only of generic local-CLI markers; alternatively, R2 must explicitly exclude captures containing the stronger markers. The fixture needs a mixed-marker case asserting the intended class.

4. **R4 needs a composable cleanup contract, not only lifecycle outcomes.** The current result-file and receipt-inventory locks install `EXIT` handlers and later execute `trap - EXIT`. A runtime-root handler installed before them can be erased; one installed after them can overwrite lock cleanup. An `EXIT` trap inside an ordinary function also does not clean up on normal function return. The spec should require either an isolated capture-scoped subshell or an explicit cleanup stack that preserves prior handlers. Ownership must begin before `--version`, sit outside the bounded-retry loop, and be idempotent across normal return, early probe failure, success, exhausted failure, `HUP`, `INT`, `TERM`, and subsequent `EXIT`.

5. **R6 is sound only if sanitization has one authoritative boundary.** The wrapper should collect output ephemerally, scrub the complete capture, classify the scrubbed value, and derive result YAML, receipts, stderr tails, promoted captures, and route-attestation evidence only from that sanitized value. The R2 signature survives replacement only when the designated runtime root ends before `/opencode/log/opencode.log`; replacing a root ending in `/opencode` produces `<redacted:runtime-root>/log/opencode.log`, which no longer matches. Acceptance must classify an actual post-scrub capture rather than testing scrubbing and classification independently.

6. **Literal full-path replacement does not prove that no generated fragment persists.** On macOS the same directory may appear through `/var/...` and `/private/var/...`; JSON-escaped, file-URI, quoted, or basename-only forms can also evade a literal substitution. Generate a unique sentinel in each root and scan for that sentinel across every persisted surface after success, failure, fallback, retry, early exit, and signal handling. The lifecycle fixture should also record the root observed by the version probe and every attempt, prove one root is reused within a capture, prove different captures receive different roots, verify deletion, and confirm both locks remain reacquirable.

7. **The acceptance matrix must assert exact behavior, not merely verifier success.** `OPENCODE_FAILURE_CLASSES` must contain `sandbox-filesystem-denied`, and the fixture must assert the exact class and fallback decision for the positive signature, all named near misses, boundary/upstream cases, mixed SQLite markers, post-scrub classification, retries, cross-capture isolation, cleanup paths, and persisted-byte scans. The implementation remains achievable within the wrapper, `scripts/verify-family-dispatch.sh`, and `examples/model-routing-opencode-fixture.py`; no change to `route_attestation.py`, profiles, receipt schemas, `strict_p3_core`, AGY health code, or `scripts/verify-all.sh` is inherently required. The manifest must explicitly allow those implementation/test files, and changed-path scope must be rerun after Phase C.

## Verdict

Request changes

R2’s engine semantics and false-positive boundary, the unsafe first-match precedence, and the uncomposed trap/sanitization lifecycle are specification-level risks that can produce the wrong failure class, leak runtime-root material, or break existing lock cleanup. Resolve them and make the adversarial cases directly checkable before implementation begins.
