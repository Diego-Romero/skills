---
name: setup-factory
description: Establish or update a repository's Agents Factory operating instructions with its maintainer, reusing existing context, architecture, testing, review and delivery guidance. Use when setting up a repo for task-driver or correcting recurring setup gaps.
---

# Set up Agents Factory

Work in the caller's target repository; resolve this skill's assets from its absolute real installation directory. Inspect root/scoped AGENTS.md, existing setup/workflow guides and relevant configuration before asking the maintainer to repeat choices. Reuse a complete existing setup rather than starting another audit.

## Agree the operating choices

Use [the Factory template](assets/agent-factory.md) as an editable outline, not a required new schema. Resolve the maintainer's actual context/access routes, architecture pointers, workspace commands, verification, review, PR delivery, authority and retention choices. A tracker is optional. Record unknowns and proposals as such; draft settings do not grant permissions, waive required review or change personal tools/models.

Keep detailed scoped patterns near their code. Keep the repository-wide architecture overview in `factory/architecture.md`, linked from the Factory file; preserve the existing document's scope when moving it. Update incoming and internal relative links rather than maintaining duplicate architecture documents. For missing architecture knowledge, gather evidence from code and existing decisions; propose substantial codebase preparation through the sibling optimize-for-agents skill instead of inventing architecture or launching a full audit by default.

For reviews, distinguish the personal coordinator's independent Standards/Spec baseline from the selected repository review route. Identify required/advisory reviewers, invocation/input limits, result location, completion and bounded retry/failure handling. A failed required review blocks dependent delivery unless an applicable fallback is already agreed. Preserve separate review-branch and review-pr-comments entrypoints when present.

Establish whether the endpoint is a reviewed PR or an authorized merge, and where humans must decide. Reuse existing run authority; setup alone cannot authorize external actions or bypass enforced controls. Do not prescribe a provider/model.

## Write and check the setup

Write the agreed opt-in choices to `factory/agent-factory.md`, with direct pointers to their owning guides. Factory skills discover this fixed path programmatically after invocation; no root AGENTS.md pointer is required. Keep the Factory lifecycle, installation and invocation-specific review adaptations under `factory/`. Do not add startup instructions, a mandatory coordinator or Factory spec/ledger/retro requirements to root/scoped AGENTS.md or default project workflow/setup/review guides. A neutral optional discovery link is not activation; preserve the ordinary project workflow for other agents. Mark adopted facts separately from unresolved enhancements. Align conflicting guides only within the agreed scope; retain unrelated instructions and user edits.

Add `/factory/work/` to root `.gitignore` and verify it ignores new records while shared Factory files remain trackable. Check for already tracked work records; do not silently untrack or delete them. Plans, progress, reviews and ledger runs live under `<main checkout>/factory/work/<task-id>/`, outside disposable worktrees. Retain historical records at their existing paths unless explicitly migrating them.

Verify local links, applicable documentation checks and two task walkthroughs from the root and a relevant subdirectory/worktree: an ordinary request keeps the project defaults, while an explicitly invoked Factory skill discovers and follows the profile. Documentation reachability checks must recognize the fixed Factory entry point without requiring an always-loaded instruction link. Check actual personal-skill discovery and command collisions rather than assuming installation succeeded. Team checks must still work without another person's personal skills; keep missing optional installation distinct from failed repository validation. Do not embed absolute personal paths in shared policy.

Present the editable Factory file in a readable browser preview when available. Report adopted choices, gaps, verified access/discovery and the next usable endpoint. A configured setup is not proof of a completed autonomous task.
