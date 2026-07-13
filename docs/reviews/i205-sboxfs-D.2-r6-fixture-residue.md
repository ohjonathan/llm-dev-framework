---
id: i205-sboxfs-D.2-r6-fixture-residue
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 6 — Fixture Residue Inventory (pre-clean, no process active)

**This is an INVENTORY, not a cleanup.** It records, before anything is removed, exactly what the
Round-6 Codex seat left behind under `examples/`. **CLEANUP HAS NOT YET BEEN PERFORMED.** Nothing has
been deleted, moved, truncated, or modified. Both roots are untracked and present.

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

## Inventory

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

## Path-list digests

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

Every other pin re-derives exactly as well: both inodes, both modes, both birth and modify times, all
entry counts (673/454/1127/117 and 610/414/1024/107), zero symlinks, and both byte totals
(622716 / 2592768 and 563987 / 2326528). **The trees are unchanged since the inventory was taken.**

## Authorized next step — NOT taken here

After this record and the Round-6 failed-gate adjudication are committed, the authorized cleanup is to
remove **only these two exact roots, by their exact names**:

- `examples/.model-routing-opencode-bdxg93_q`
- `examples/.model-routing-opencode-8s6v6x2x`

**No wildcard, no glob, no pattern sweep, and no removal of anything else under `examples/` or
elsewhere.** Round 7 may not be bound until that exact cleanup has happened and the working tree binds
cleanly to the frozen target `2d7442b572525dc001542482ef4d0658b5480a2e`.

## Verdict

Two Codex-attributable fixture roots inventoried pre-clean; both `0700`, symlink-free, inside the
Codex seat window, with no surviving process. **Residue is intact and CLEANUP HAS NOT YET BEEN
PERFORMED.** Inventory only — no verdict, no countability, no gate statement.
