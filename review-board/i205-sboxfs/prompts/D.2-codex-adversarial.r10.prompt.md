You are the Codex adversarial reviewer for `i205-sboxfs` at phase D.2, **round 10** — a full fresh
strict three-seat implementation board over a **merged** surface. This is an implementation review:
the code is **written and shipped**, and you are reviewing it, not a plan.

## OUTPUT CONTRACT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**Stdout IS the artifact.** The only thing you may emit on stdout is the final verdict document:
YAML frontmatter, then an H1, then the required sections. Nothing before it. Nothing after it.

**Absolutely forbidden on stdout:**

- any preamble, plan, or "I will …" / "I'll …" line;
- any planning, reasoning, or thinking-aloud narration;
- any tool-progress, status, or step-announcement sentence;
- any wait, yield, pause, or "I will now wait for …" sentence;
- any running summary of what you are reading or running, outside the required sections;
- any postscript, sign-off, or commentary after the document;
- any code fence wrapped around the document.

**A prior dispatch of this exact seat was DISCARDED for precisely this reason**: a single sentence
emitted before the opening `---` invalidated an otherwise-valid verdict. Shape validation reads the
**first bytes**. **There is no preamble stripping and no normalization.** **Frontmatter-first is your
output obligation.** There is **no same-round retry**: this is your one pass.

**Run your commands SILENTLY.** Executing the shell commands below is **required** — but narrate none
of it on stdout. Report exactly which commands you ran and the exit codes you observed **only inside
the `## Scope Checked` section of the final document**.

**Do not write, create, or edit any file.**

Artifact path, for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/D.2-codex-adversarial.r10.md`


## THE REPOSITORY — pin it explicitly

```
/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs
```

Every command runs with that repository as the working directory. **Start by proving it:**

```bash
cd /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs && git rev-parse --show-toplevel
```

If the printed toplevel is not exactly that path, **stop and self-downgrade** as described above.

## THE REVIEW TARGET — the frozen merged surface

```
3849a742477177e721eac0971a94c9e8f36f821f
```

The pre-product control base is:

```
02436f567a530bbc0fd4f4b96d416facb7b2ab8a
```

The **seven product paths** under review are exactly:

```
CHANGELOG.md
examples/model-routing-neuralwatt-opencode-live-probe.py
examples/model-routing-opencode-fixture.py
scripts/_lib/opencode_capture.py
scripts/dispatch-family-review.sh
scripts/verify-family-dispatch.sh
templates/02-phase-dispatch-handoff.md
```

## REQUIRED EVIDENCE PROTOCOL — run these, in this order

**Step 1 — bind the target (existence and ancestry).**

```bash
git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f
git merge-base --is-ancestor 3849a742477177e721eac0971a94c9e8f36f821f HEAD && echo ANCESTOR-OK || echo ANCESTOR-FAIL
```

**Step 2 — bounded name-status comparison over the seven product paths.**

```bash
git diff --name-status 02436f567a530bbc0fd4f4b96d416facb7b2ab8a 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md
```

**Step 3 — prove target-to-HEAD and target-to-worktree equality BEFORE any active check.**

```bash
for p in CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md; do
  t=$(git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:$p)
  h=$(git rev-parse HEAD:$p)
  w=$(git hash-object "$p")
  if [ "$t" = "$h" ] && [ "$t" = "$w" ]; then echo "BOUND $p"; else echo "DRIFT $p"; fi
done
```

**If any path reports `DRIFT`, the active checks below would not be measuring the target. Stop and
self-downgrade.**

**Step 4 — bounded commit-scoped source inspection.**

Read source **only** through these two forms, and **only** over the seven permitted product paths:

```bash
git show 3849a742477177e721eac0971a94c9e8f36f821f:<path> | sed -n '<start>,<end>p'
git grep -n <pattern> 3849a742477177e721eac0971a94c9e8f36f821f -- <path>
```

**Prohibited:** discovery, globbing, broad search or listing outside those paths, whole-file dumps,
plain `git show` without a range, and reading any file outside the seven paths for source evidence.
(You may of course read `manifests/i205-sboxfs.yaml` and `docs/specs/i205-sboxfs-spec.md` for the
contract you are checking the code against.)

**Step 5 — active checks. Each runs EXACTLY ONCE, in the foreground, to a terminal exit.**

```bash
bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh; echo "EXIT-SYNTAX $?"
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml; echo "EXIT-SCHEMA $?"
python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"
```

**The fixture takes over two minutes.** Run it **exactly once**, in the **foreground**, and **poll it
to its terminal exit before any further reasoning, command, or verdict**. Allow it at least twenty
minutes. **A timeout, a pending call, or a killed call is not a terminal exit** — if you do not
obtain one, self-downgrade and do not approve. **Report every exit code you actually observed.**

**Step 6 — read-only post-run binding.**

```bash
git diff --check; echo "EXIT-DIFFCHECK $?"
git status --short
git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:scripts/_lib/opencode_capture.py
git hash-object scripts/_lib/opencode_capture.py
```

Confirm the tree is still bound to the target and that your own run left nothing behind.

## YOUR ADVERSARIAL TASK — attack the SHIPPED CODE

Nothing about the outcome of any check is given to you. **Derive it.**

1. **The mandatory sanitized-input requirement — is it REALLY implemented, or only promised?** The
   frozen contract requires that the raw-transcript promotion path (F36) consume the **sanitized**
   post-capture stdout snapshot, and it explicitly states that the pre-implementation code fed that
   path **raw** stdout. That correction was declared to be **real product work**, not a wording
   change. **Go find out what the shipped code actually feeds it.** If F36 still consumes raw
   stdout, the contract's central mandatory requirement is unimplemented — that is a blocker.

2. **The bounded raw local-class decision.** The raw capture snapshot may be read **only** long
   enough to choose a member of the closed failure-class enum, and **only that enum value may
   persist**. No raw capture byte, generated-root spelling, path, excerpt, diagnostic, or
   pre-sanitization hash may reach any persisted surface — result field, receipt, log, attestation
   document, or hash. **Try to find a path by which raw-derived content still persists.**

3. **The classifier.** The sandbox-filesystem class must bind to **this capture's own generated log
   path** — not a generic path shape, not a foreign root. A strong local root-cause class must
   **outrank** it. Either local class must suppress wrapper fallback. **Attack the boundaries.**

4. **Environment scope.** Only the data home and state home may be rebound. The home directory,
   config home, and cache home must **never** be set, cleared, or rebound. **Verify in the code.**

5. **Supervisor and cleanup.** The two defined states and their exact limits; neither may be treated
   anywhere as proof that all descendants terminated. Cleanup is best-effort, identity-checked,
   fd-rooted, no-follow, and may leave residue. **Check the code against those claims.**

6. **Marker validation.** The producer/verifier split and the both-or-neither pair rule.

7. **The fixture's enumeration.** The fixture is claimed to state and enumerate a fixed number of
   isolation, supervisor, local-class, and historical-compatibility assertions, consistent with the
   manifest. **Count them yourself, from the output you actually produced, and compare with the
   manifest's own declared expectations.** Do not take any count on faith — including the manifest's.

8. **Scope discipline.** Did anything land outside the seven product paths, or touch a forbidden
   path?

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value
  (`Signature: …`, `Key: …`, `Token: …`). Write a sentence instead.
- Do not paste API keys, bearer tokens, or environment values.
- **Evidence honesty is mandatory.**

## Fresh, independent review — no carryover

**Judge the shipped tree on its own.** Do **not** carry forward, reuse, or cite as settled any
finding, approval, or verdict from any earlier round — yours or any other seat's. **Nothing from
them counts.** There is **no same-round retry**: this is your one pass.

Required frontmatter:
---
id: i205-sboxfs-D.2-codex-adversarial-r10
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (Round 10)

Use sections:
## Scope Checked
## Issues Found
## Verdict

In `## Scope Checked`, state **exactly which commands you ran**, **the exit codes you observed**,
and **which file ranges you read**, and confirm you reviewed the frozen target rather than a later
tree. If any required command failed or the fixture did not reach a terminal exit, say so there,
label the evidence `static-inspection`, and do **not** approve.

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
