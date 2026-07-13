---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 2)

## Attack Surface

I read only the spec and the manifest. I attacked the seven claims in turn — the
canonical order against its three collision rules; the whole-line anchored
grammar against a genuine denial, leading prose, trailing prose, and an embedded
envelope; the near-miss controls; the single cleanup owner and the window where
provisional ownership spans child launch through consumption; the ordering of
classifying raw then binding then sanitizing; the multi-spelling scrub with its
marker backstop; and the child-created file surface spanning the worker-file and
sibling-recovery paths. For each I tried to build a counterexample from the two
files alone.

## Issues Found

No substantiated defect found. The spec withstands each attack as written.

For the canonical order and collision rules, the root-cause class is the sole
class matched anywhere in the capture and sits first; the sandbox class sits
second; every HTTP, auth, timeout, and output class sits below. The three rules
partition cleanly — a root-cause marker anywhere with the sandbox line yields the
root-cause class; a genuine denial with HTTP or auth markers on other lines
yields the sandbox class; a same-line envelope fails the anchors and keeps its
existing class. The envelope case never produces a matching denial line for the
first rule to combine with, so no contradiction is reachable.

For the anchored grammar, the observed denial matches the optional label, the
open call, the absolute path with its slash boundaries, and the optional
trailing errno phrase. Leading prose breaks the start anchor, trailing prose
breaks the end anchor, and an embedded envelope breaks both. A trailing
permission-denied phrase is an allowed local variant and still claims the class.

For the near-miss controls, a different file fails the path tail; a bare open
call never reaches the parenthesized path; an adjacent directory name fails the
slash boundary before the log segment; a backup suffix breaks the closing-paren
expectation; cross-line tokens cannot combine because no pattern spans a
newline; stdout prose is off-stream; and an stderr envelope or plain stderr
prose fails the anchors. All eight resolve to the catch-all output class per the
manifest's counted assertion.

For the cleanup owner, exactly one owner is installed early at script scope and
no later site installs or clears a competing trap. Both locks are registered on
acquire and unregistered on release, so cleanup unlinks whatever is still held.
The signal handlers exit with the conventional statuses, which runs the single
EXIT cleanup. The destructive guard refuses any path whose basename does not
match the template the wrapper created. I attacked the window — registration
precedes child launch, so a signal mid-attempt finds the child's file already
registered and unlinks it; a placeholder registered before the file exists is not
deleted because cleanup only removes paths that exist at cleanup time; on the
success path the path is de-registered once scrubbed and consumed; and a
pre-existing path was never registered and is never removed.

For the classify-then-sanitize ordering, the classifier reads the raw ephemeral
stderr to produce a bound class label — a fixed enum member carrying no path —
and every downstream consumer named in the spec reads only sanitized bytes. The
raw ephemeral files live inside the runtime root, not on a durable surface, and
are unlinked by cleanup on any exit. The atomic move to the canonical capture
path is a write to a temp file followed by a replace, so a durable path is never
observed half-written. After a signal the canonical path has either not been
written or already holds sanitized bytes.

For the multi-spelling scrub, five needles are replaced longest-first — the
realpath, lexical, JSON-escaped, and file-URI forms, then the bare marker — and
the wrapper then asserts the marker is absent and fails the dispatch closed if
it is not. The acceptance scan re-checks every persisted surface for each
capture's marker and requires zero on the normal and early-exit paths alike. I
could not find a leakage spelling that survives the four path forms without
leaving the bare marker, because the marker's prefix is not a word a model
echoes independently and its characters survive standard percent-encoding
intact.

For the child-created file surface, the verdict the child writes directly to the
expected output path and any sibling the recovery path promotes are both scrubbed
and marker-asserted before shape validation, hashing, promotion, provenance
recording, the evidence cap, and attestation — including the sibling that is
preserved rather than promoted. Only paths the pre-dispatch snapshot proves
absent are registered as owned, and cleanup removes a registered path only if it
exists at cleanup time, so a file that already existed is never registered and
never deleted. The manifest's regression guards pin the hash of the sanitized
bytes and the behavior of never deleting a pre-existing file, matching the stated
ordering.

## Verdict

Approve
