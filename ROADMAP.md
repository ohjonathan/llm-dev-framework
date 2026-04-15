# Roadmap

This is a proposed trajectory, not a committed schedule. Every version after
v1.0.0 depends on what the LLM review board and real deliverables teach us.
Retrospectives (template `08-retrospective.md`) feed this file; update here
rather than in a separate tracker.

Versioning is bundle-scoped: `llm-dev-vMAJOR.MINOR.PATCH`. Breaking changes
to any template contract or the manifest schema bump the major and move the
bundle to `frameworks/llm-dev-vN+1/`.

---

## v1.0.0 — Unreleased (current)

**Status.** Draft complete; pending LLM review board.

**Scope.** The bundle as it exists on this branch: doctrine, 12 meta-prompt
templates, manifest schema + example + generator spec, playbook, tokens
glossary, worked walkthrough, build-plan archive.

**Exit.** Review board produces canonical verdict (`06-meta-consolidator`);
all preserved blockers fixed; final-approval gate (`07-final-approval-gate`)
run against the bundle itself returns all-yes. Tag `llm-dev-v1.0.0`.

---

## v1.1.0 — Planned

**Trigger.** Review-board fixes landed; we're about to use v1 on a real
deliverable in another project.

**Scope.**

- **Phase-A author meta-prompt.** Today the bundle skips an explicit spec-
  author template (`playbook.md` § "Known limits of v1"). v1.1 ships
  `templates/12-spec-author.md` with the 10-section spec structure +
  diagram-alignment rules from `framework.md`.
- **Review-board rotation policy for 3-family projects.** When only two
  non-author families are available, v1.1 prescribes which lens to drop
  (or how to double-role) rather than leaving it per-deliverable. Adds a
  decision tree to `playbook.md` and a frontmatter field on family
  verdicts marking the lens-selection rationale.
- **Fix-summary template.** Extracts the fix-summary artifact (currently
  implicit between D.3 and D.4) into `templates/13-fix-summary.md` with
  explicit schema: which blockers addressed, how, regression tests added,
  scope-lock unchanged proof.
- **Any review-board blockers from v1.0.0 that are patch-sized.**

**Non-goals.** No manifest-generator implementation (still v2). No schema
changes — v1.1 must remain backward-compatible with `v1.0.0` manifests.

---

## v1.x — Continuous improvements

**Trigger.** Per-deliverable retrospectives.

**Shape.** Each real deliverable produces a retrospective that may
recommend framework updates. Patch-size changes (typo fixes, clarifications,
new halt-catalog entries) ship as `v1.0.1`, `v1.0.2`, … Feature-size changes
that don't break contracts ship as `v1.2.0`, `v1.3.0`, …

**Likely candidates discovered during v1 authoring but deferred:**

- A token-fill validator script (independent of the full generator).
- A lightweight tracker schema example (currently column-named only).
- Per-language scope-lock patterns (Python / TS / Go) as appendices to
  `framework.md`, not as templates.
- Pattern library for common deliverable shapes: new module, schema
  migration, API endpoint, library-wide refactor.

**Caps.** Stop at `v1.9.x`. If we approach `v1.10`, something is wrong —
either a breaking change is overdue (→ v2) or we're over-elaborating v1.

---

## v2.0.0 — Manifest generator

**Trigger.** Hand-composing prompts for a third deliverable is painful
enough to justify a tool.

**Scope.** Implement `manifest/generator-spec.md` as a real tool. Probable
shape: Python + Jinja2, strict templating, unit-tested against
`manifest/example-manifest.yaml`.

**Deliverables.**

- `tools/manifest-generator/` (or separate repo) with CLI entry point.
- Resolves a manifest + token fill into a full prompt suite, tracker rows,
  branch map, and `validation-plan.sh`.
- Enforces the 9 invariants listed in `generator-spec.md` (model-diversity
  rule P3, author-excluded-from-own-review, orphan-token detection, etc.).
- `--dry-run` mode for substitution preview.

**Why this is a major.** The generator changes how workers are dispatched.
Any project currently hand-composing prompts must migrate its workflow (not
its manifest — the manifest schema is preserved). Templates themselves may
also pick up generator-specific frontmatter fields that older orchestrators
won't parse.

**Non-scope for v2.**

- Running LLM dispatches for you (it emits prompts; orchestrator dispatches).
- CI integration.
- Manifest schema changes.

---

## v3.0.0 — Speculative

**Trigger.** We run the framework across **two or more repos** and
friction from per-repo duplication becomes real. Until then, v3 is a
placeholder and should not be planned for.

**Candidate scope (if the trigger fires).**

- **Cross-repo regression-guard library.** Shared test manifest that any
  project using the framework can inherit from (e.g., "no network calls
  in pure modules," "no secrets in committed files").
- **Standardized tracker tool.** Today the tracker is a markdown table;
  at v3 it might be a sqlite file, a CSV, or an API, with a thin CLI to
  read/write phase rows.
- **Multi-project registry.** A single inventory of manifests across
  repos, used by a dashboard or a scheduling agent.
- **First-class prompt-cache coordination.** If LLM infrastructure exposes
  stable cache keys per template, the generator can warm caches ahead of
  dispatch.

**Default stance:** do not build v3. Solve the concrete friction from two
repos before generalizing.

---

## What is explicitly NOT on the roadmap

- **CLAUDE.md / AGENTS.md auto-activation hooks.** The framework is
  tool-agnostic by design (`framework.md` § "Out of scope"). Projects wire
  activation themselves.
- **Model-specific prompt tuning.** Templates are written to be family-
  portable. If a family needs a tweak, that's a project-local overlay, not
  a framework version.
- **CI/CD pipeline integration.** Orchestrator-driven dispatch assumes a
  human or long-lived agent is present. Pipelines can use the bundle but
  integration wiring is project-local.
- **A GUI.** The framework is a text artifact; any GUI belongs to a
  separate product, not this bundle.

---

## Decision log

How decisions land on this roadmap:

1. Review board or retrospective flags a recommendation.
2. The framework maintainer grades it: `patch`, `minor`, `major`,
   `out-of-scope`.
3. `patch` / `minor` items land in v1.x directly; `major` items queue for
   v2 or v3; `out-of-scope` items are documented above under "What is
   explicitly NOT."
4. Changelog entries cite the retrospective or review that drove the
   change.

This file is updated whenever a version is cut, not continuously.
