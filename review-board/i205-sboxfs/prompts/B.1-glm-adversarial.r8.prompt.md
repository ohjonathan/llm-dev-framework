You are the GLM adversarial reviewer for `i205-sboxfs` at phase B.1, **round 8** — a full fresh
strict three-seat board — through the attested Neuralwatt/OpenCode route.

## Review target

Review the contract as it stands at this commit:

```
c94e883731fd3683374d0952618c118da037825d
```

That is the **rev11.5.1** corrected control commit. **Do NOT echo, quote, or repeat that identifier
anywhere in your output.** It appears here only so you know which state you are reviewing. Review
**that** commit — not the current branch tip and not any later worktree.

## Output contract (read first)

Your ONLY output is the final verdict artifact on stdout. **The first three bytes must be `---`
(frontmatter first).** Do not wrap it in a code fence. Do not think aloud, narrate, summarize your
reading, or print any preamble, plan, or tool-chatter. **Do not write, create, or edit any file.**

## Redaction rules (violating these fails the dispatch)

An earlier artifact failed the redaction scan because a bullet began with a word, a colon, and a
value. Do not repeat that.

- Never begin a line, bullet, heading, or table cell with a word followed by a colon and a value.
  Banned shapes include `Signature: …`, `Key: …`, `Token: …`, `Scope: …`, `Cleanup: …`,
  `Residual: …`. Write a sentence — "The signature is …", "Cleanup aborts when …".
- Do not include full hash values, commit identifiers, capture ids, dispatch ids, URLs, absolute
  paths, environment values, or any `key=value` string.
- Do not paste regular expressions, file paths with more than one slash, long function or test
  names, or **any single token longer than 24 characters**.
- Refer to files by short basename or prose label only.
- Do not include an `id` frontmatter field.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/B.1-glm-adversarial.r8.md`.

## Reading allowance

You may silently read exactly these two files, and nothing else:
- `docs/specs/i205-sboxfs-spec.md`
- `manifests/i205-sboxfs.yaml`

Read them without commentary. Do not run shell commands. Do not list directories. Do not open any
other file. **Evidence honesty is mandatory** — claim only what you actually read.

## Fresh, independent attack — no carryover

**Re-attack the contract fresh.** Do **not** carry forward, reuse, or cite as settled any finding or
verdict from rounds 1–7 — **yours or any other seat's**. **Your prior approval does NOT carry over
and must not be restated as a settled conclusion.** There is **no same-round retry**: this is your
one pass.

## Preflight facts (established; do not re-derive)

- Implementation not written. This reviews the contract at a single commit.
- Manifest schema and changed-path scope validation both passed.
- The previous round was **mechanically valid but did not certify**: two seats approved and the peer
  seat raised **two real defects**, both **accepted**. **The current revision is the correction, and
  those two corrections are your primary target.**
- Older overclaims already **withdrawn**: that quiescence could be "proven", and that the capture
  spool was "inaccessible" to the child. **Unlinking removes a name, not reachability.**
- Everything built earlier for an expanded promise — projections, leases, quarantines, reservations,
  write transactions, receipt discriminators, a read-only tool policy — was **rejected and deleted**.

## Adversarial task

Attack the contract. Try to break these claims. Report only what you can substantiate from the two
files you read; if you find nothing, say so plainly and do **not** invent findings.

**The two load-bearing corrections — attack these hardest:**

1. The bounded **raw local-class DECISION** is the **SOLE** exception to sanitized-snapshot
   derivation. The raw snapshot may be read **only** long enough to choose a member of the **CLOSED**
   failure-class enum, and **ONLY that fixed enum value may persist**. **No raw capture byte, no
   generated-root spelling, no path, no excerpt, no diagnostic, and no pre-sanitization hash may
   persist anywhere.** Try to find a path by which raw-derived content still reaches a persisted
   surface — a result field, a receipt, a log, an attestation document, or any hash.
2. The raw-transcript promotion path must consume the **sanitized** snapshot, and that requirement is
   honestly declared as **real product work for the build phase** — **not** as "no behavior change".
   Its **algorithms** are preserved, but for **root-bearing** captures the persisted bytes, hashes,
   and even otherwise-unchanged gate outcomes **intentionally may differ**. Is that coherent,
   complete, and verifiable — or does some surface still promise an invariance it cannot keep?

**And the standing bounds:**

3. The two defined states mean exactly what the contract says and **no more** — neither is treated
   anywhere as proof that all descendants have terminated.
4. The asymmetry holds: a descendant that **keeps** a capture pipe blocks end-of-file and forces a
   fail-closed outcome, while one that **closes** the pipes but keeps a data-or-state path is
   recorded as an unsolved residual.
5. The same-user cross-process descriptor residual is stated **honestly and completely**, and no
   surface still implies the spool is protected.
6. Both spool creation modes are handled — never linked, and unlinked before the child starts — and
   the close-on-exec, non-inheritance, and unchanged-standard-input claims are exact.
7. The temporal rules are sound, cleanup is genuinely best-effort with residue permitted, and the
   producer/verifier marker split carries **no age discriminator**.
8. Only the model-written worker-file and promoted-artifact bytes sit outside the capture sanitizer,
   **all existing artifact acceptance and rejection gates remain unchanged and still apply**, and the
   slice adds **no new** runtime-root-specific sanitizer and **no new** rejection predicate.
9. The fixture contract states and enumerates exactly **seventeen** isolation assertions, with **ten**
   supervisor, **six** local-class, and **four** historical-compatibility items, and the manifest
   agrees. No scope expansion has crept back.

## Required frontmatter

---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 8)

Use sections:
## Attack Surface
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
