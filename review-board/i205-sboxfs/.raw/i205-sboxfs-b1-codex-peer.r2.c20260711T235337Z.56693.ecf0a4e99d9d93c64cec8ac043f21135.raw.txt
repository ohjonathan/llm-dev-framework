---
id: i205-sboxfs-B.1-codex-peer-r2
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Codex Peer Review (Round 2)

## Scope Checked

- Static inspection only. The shell could not start because the configured code-mode host executable was missing.
- The requested Git status, diff, schema, and changed-path-scope commands could not run. No direct-run result is claimed.
- The corrected contract supplied with the review request was checked for classifier precedence, structural matching, cleanup ownership, signal handling, sanitization order, child-created files, and Phase 0 scope.
- The stated classifier order and classify-raw-bind-then-sanitize sequence are internally coherent. The local-CLI collision remains first, and the sandbox class precedes HTTP, authentication, timeout, and generic-output classes as required.
- The manifest assertions, exact allowlist entries, and implementation-file consumers could not be independently verified from the inaccessible tree.

## Issues Found

1. The child-created-file ownership proof remains race-prone.

   An absence snapshot does not establish exclusive ownership. Another actor can create a file or symlink after the snapshot but before dispatch; the registered pathname can then cause cleanup to delete a file the wrapper did not create. A dangling symlink is also considered absent by a shell `-e` test unless existence uses `-L` or equivalent lstat semantics.

   A pre-existing expected artifact has the opposite failure. It is deliberately not registered, but the same pathname is still passed through `--artifact-path`. The child can truncate or overwrite it with unsanitized bytes. A wrapper signal can then leave those bytes behind because cleanup neither owns nor deletes the path. The same problem applies to a pre-existing F38 sibling.

   Scrubbing and then reopening an F38 source by pathname also permits a symlink or inode swap between scanning and promotion, allowing unsanitized bytes to be hashed, promoted, or attested while the preserved source changes underneath the wrapper.

   The contract needs a private per-attempt artifact namespace or equivalent exclusive reservation, lstat/no-follow handling, stable file identity or quarantined bytes for all downstream consumers, and atomic sanitized promotion. Acceptance fixtures should cover post-snapshot creation, dangling symlinks, overwritten pre-existing files, and pathname replacement after scrubbing.

2. The wrapper-only signal fixture does not prove safe mid-attempt cleanup.

   Bash may defer a trapped signal while waiting for a synchronous foreground child until that child exits. A fixture can therefore observe status 129, 130, or 143 only after the child finishes naturally, without proving prompt trap execution. Conversely, if the handler exits while the child remains alive, the child can recreate a provisionally owned file after the one-shot cleanup and strand unsanitized bytes.

   The wrapper must track the child or its process group, stop it, reap it, and only then remove provisionally owned paths. The fixture should keep the child blocked, signal the wrapper, require bounded termination with the specified status, attempt a post-signal write, and verify that neither descendants nor fresh files survive.

3. The structural classifier still cannot distinguish a byte-identical upstream imitation.

   An upstream multiline response can place its HTTP or JSON envelope on one line and an exact accepted local-diagnostic line on the next. The same-line near-miss rule does not apply, while HTTP markers elsewhere are intentionally lower precedence. Python `re` anchoring validates the line’s shape but cannot establish its provenance.

   The contract must either add independent provenance or explicitly bound the rule by accepting that an upstream body reproducing the local diagnostic byte-for-byte is indistinguishable and will receive the sandbox class.

## Verdict

Request changes

The corrected ordering and sanitization sequence are coherent, but the pathname freshness model and wrapper-only signal handling do not yet close the child-created-file leak surface.
