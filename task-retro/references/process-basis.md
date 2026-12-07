# Task-retro process basis: retro and closure

<!-- Adapted from mattpocock/skills (MIT), revision 5863806dd4e15c63174bee4e7515a4256792ecfa. Local adaptations are identified below. -->

This documents the source and integration behind the authored [task-retro instructions](../SKILL.md). The user is reviewing that skill directly. This reference does not independently authorize improvements, integration or cleanup.

## Matt's current procedure

Reviewed on 17 November 2026 at [revision 5863806dd4e15c63174bee4e7515a4256792ecfa](https://github.com/mattpocock/skills/tree/5863806dd4e15c63174bee4e7515a4256792ecfa), which matched main during this inspection.

- [retro](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/engineering/retro/SKILL.md) loads writing-for-agents, reads the specified session's primary sources (current session by default), identifies environment improvements and presents candidates ordered by severity.
- Its categories are navigation, automated checks, coding standards, global agent instructions, tool economy, no-op instructions and information access. Preserve their source criteria rather than inventing another general retrospective framework.
- It checks actual repository check commands/CI before proposing guardrails. Mechanical violations belong in deterministic checks; judgment belongs in review standards. Root agent guidance should chiefly point to the relevant detail.
- [writing-for-agents](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/productivity/writing-for-agents/SKILL.md) supplies the writing discipline. Its [skill mechanics reference](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/productivity/writing-for-agents/SKILL-MECHANICS.md) applies when actual skill authoring is involved, not as a mandatory additional retrospective stage.

Matt's default output is proposed improvements. The source does not prescribe a runtime usage collector, a task/run measurement report, automatic edits to all suggested files or a merge/cleanup step.

## Our integration

1. **Run scope and timing:** task-driver enters once after all planned deliveries are merged and combined spec verification is complete. Run the final analysis automatically unless explicitly skipped; there is no pre-merge choice. Standalone retrospective-only requests retain their requested scope and Matt's current-session default.
2. **Measured evidence:** use the [ledger contract](../../task-driver/references/ledger.md) and recorder to support time, usage, cost where derivable and rework observations. Preserve reviewer ranges and identities; unknowns remain unknown.
3. **Interpretation:** distinguish facts, explanations and experiments. Compare scope and verified outcomes before claiming efficiency improvements.
4. **Saved result:** retain one run-linked delivery/retro report with evidence, candidates, decisions and measurement cutoff. The current request and later cleanup may not yet have final runtime usage.
5. **Action boundary:** recommend improvements, matching Matt. After merge, authorized code/guidance changes use a follow-up delivery; completed PRs and historical evidence are not rewritten.
6. **Coordination and closure:** the driver owns authorized per-batch integration and verifies the whole piece before this handoff. This skill verifies receipts, preserves evidence and performs safe cleanup. The recorder retains one run through all slices, merges, retro and cleanup. An explicit analysis skip keeps factual closure obligations. There is no separate close-task entry point.
7. **Our documentation process:** replace Matt retro's writing-for-agents call with [optimize-for-agents](../../optimize-for-agents/SKILL.md). Reuse its layout principles, guidance refinement and discovery verification for task-specific recommendations and approved changes. The linked Deepflow `documentation.html` is a generated pilot snapshot of this process, not a portable runtime dependency or proof that its proposed guidance is active. Do not launch the full audit/new-worktree/proposal/evaluation workflow for every retrospective. The original Matt retro body remains unchanged; this adapter explicitly overrides its first step.

## Source retention and packaging

The user now reads/edits the actual skill, with the former questionnaire retained as design history in scratchpad. The bundled [source manifest](mattpocock/source.json) records pinned URLs and both original and packaged hashes. [retro](mattpocock/retro.md), [writing-for-agents](mattpocock/writing-for-agents.md) and the [license](mattpocock/LICENSE) preserve upstream bytes. The [skill-mechanics reference](mattpocock/SKILL-MECHANICS.md) has one relative backlink changed for its renamed reference file; procedural wording is unchanged. Writing-for-agents and skill-mechanics are now retained for provenance only, not loaded as active dependencies. Our sibling optimize-for-agents skill is the active documentation dependency and must be available when porting this definition.

The original snapshot is retained in the session artifact archive under `upstream/mattpocock-5863806dd4e1-retro/`. Reference files use non-SKILL names to avoid accidental command registration during recursive discovery. The personal source contains the post-merge final step; it is not shipped in the plugin or yet exercised as a complete live epic workflow.

## Closure integration

Task-driver verifies and integrates each reviewed delivery under applicable authority, then verifies combined spec behavior before this handoff. Task-retro rechecks merge receipts, retains the final report/measurement cutoff and performs safe cleanup. An unfinished or unmerged delivery returns to the driver. Preserve unique files, reports, progress and measured evidence outside disposable worktrees; never force removal over uncommitted/untracked work. Follow-up improvements use a new authorized delivery. Structural checks do not establish runtime safety or efficiency.
