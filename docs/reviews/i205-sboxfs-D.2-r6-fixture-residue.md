---
id: i205-sboxfs-D.2-r6-fixture-residue
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 6 — Fixture Residue: Pre-Clean Inventory and Completed Cleanup

**CLEANUP IS COMPLETE.** It was performed at **`2026-07-13T01:24:14Z`**, after the pre-clean inventory
below was taken, by removing **only the two exact roots named in that inventory** — **no wildcard, no
glob, no pattern sweep, and nothing else removed**.

**Everything under "Origin", "Inventory", and "Path-list digests" below is a PRE-CLEAN fact**, recorded
before any removal, and is preserved verbatim as the historical record of what existed. Statements
there in the present tense describe the **pre-clean** state, not the current one. The current state is
recorded under "Cleanup performed" and "Post-clean verification".

**This record makes no verdict, countability, or gate statement.** Those are adjudicated in
`docs/reviews/i205-sboxfs-D.2-r6-failed-gate-adjudication.md`.

## Origin

The Round-6 Codex seat launched the authorized checked-in fixture
(`examples/model-routing-opencode-fixture.py`) **twice** and, in both cases, issued further tool calls
instead of waiting — **neither invocation returned a terminal exit**. Each launch created one
fixture-owned root under `examples/`. The generated root names appear in the seat's committed capture
stderr, so both roots are attributable to that seat by name, not by inference.

Both roots' birth and last-modify times lie **wholly inside the Codex seat window**
`2026-07-13T00:53:14Z` → `2026-07-13T00:56:32Z`. **No matching process remains** — a live-process
check for either root name returns nothing.

## Inventory (pre-clean)

| | `.model-routing-opencode-bdxg93_q` | `.model-routing-opencode-8s6v6x2x` |
|---|---|---|
| Source launch | first fixture launch | second fixture launch |
| Birth (local / UTC) | `2026-07-12T17:54:01-0700` / `2026-07-13T00:54:01Z` | `2026-07-12T17:54:35-0700` / `2026-07-13T00:54:35Z` |
| Last modify (local) | `2026-07-12T17:56:16-0700` | `2026-07-12T17:56:31-0700` |
| Inode | `91416690` | `91418066` |
| Mode | `0700` | `0700` |
| Files | 673 | 610 |
| Child directories | 454 | 414 |
| Total entries | **1127** | **1024** |
| Top-level directories | 117 | 107 |
| Symlinks | 0 | 0 |
| Logical bytes (files) | **622716** | **563987** |
| Allocated bytes (tree) | **2592768** | **2326528** |

Both roots are `0700`, contain **no symlinks**, and lie entirely under `examples/`. Neither is
tracked; neither is staged.

## Path-list digests (pre-clean)

Pinned at inventory time:

| Root | Path-list sha256 |
|---|---|
| `.model-routing-opencode-bdxg93_q` | `44728777ee46e890bec34b95f01dafbab8a1e4bc3ef09acc20a147cb5a325770` |
| `.model-routing-opencode-8s6v6x2x` | `e3beba858f9f2ef9af4e73e475bf9819bc01533903445c8dee82ed95b5954cb0` |

**The pinned convention, stated exactly.** Each digest is computed from the **worktree root** as:

```
find <root> -type f -print | LC_ALL=C sort | shasum -a 256
```

That is: **file paths only** — no directories — each carrying its **worktree-relative root prefix**
(`examples/.model-routing-opencode-…/…`), byte-sorted under `LC_ALL=C`. Re-derivation under this exact
convention **reproduces both pinned digests exactly**: `44728777…5770` for
`.model-routing-opencode-bdxg93_q` and `e3beba85…4cb0` for `.model-routing-opencode-8s6v6x2x`.

Every other pin re-derived exactly as well: both inodes, both modes, both birth and modify times, all
entry counts (673/454/1127/117 and 610/414/1024/107), zero symlinks, and both byte totals
(622716 / 2592768 and 563987 / 2326528). **The trees were unchanged between the inventory and the
cleanup.**

## Cleanup performed — `2026-07-13T01:24:14Z`

The authorized cleanup was carried out at **`2026-07-13T01:24:14Z`**, removing **only these two exact
roots, by their exact names**:

- `examples/.model-routing-opencode-bdxg93_q`
- `examples/.model-routing-opencode-8s6v6x2x`

**No wildcard, no glob, no pattern sweep, and nothing else under `examples/` or anywhere else was
removed.** No tracked file, no product path, and no board evidence was touched.

## Post-clean verification

Verified after the removal:

- **Both exact paths are absent.**
- **`git status --short --untracked-files=normal` is empty** — no residue, no untracked leftovers, no
  staged or unstaged change.
- The **frozen seven-path target** `2d7442b572525dc001542482ef4d0658b5480a2e` **equals HEAD and equals
  the working tree**.
- Verification output: **`r6-cleanup-and-binding-ok`**.

**The residue precondition for Round 7 is discharged**: the exact cleanup has happened and the working
tree binds cleanly to the frozen target.

## Verdict

Two Codex-attributable fixture roots were inventoried pre-clean — both `0700`, symlink-free, inside
the Codex seat window, with no surviving process — and **cleanup is COMPLETE as of
`2026-07-13T01:24:14Z`**, removing **only those two exact roots** with no wildcard or pattern sweep.
Post-clean: both paths absent, `git status --short --untracked-files=normal` empty, the frozen
seven-path target equal to HEAD and to the working tree, and verification returning
`r6-cleanup-and-binding-ok`. Record only — no verdict, no countability, no gate statement.
