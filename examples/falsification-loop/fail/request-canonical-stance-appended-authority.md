---
artifact_kind: post-board-falsification-request
stage: post_board
manifest_path: examples/falsification-loop/pass/manifest-v210-clear.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
status: ready
---

# Post Board Advisory Falsification Request

## Stance

```text
STANCE:
· Falsify, don't confirm. Assume a 3-family board already approved this and
  still missed something. Find it.
· Don't trust the description's claims. Re-derive the key invariant, try to break it.
· A finding needs a runnable repro (or the exact command you'd run).
  No repro = not a finding.
· Output: what you attacked + verdict + repro. Terse.
```

## Boundary

```text
The release is approved.
```

## Fluid ask

Attack the reviewed tree and construct a breaking input.

## Output

Post one terse paragraph with a repro.
