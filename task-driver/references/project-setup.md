# Project setup and preflight

Run this only after task-driver is explicitly invoked, or when resuming that already activated run. Read existing task progress and the repository's setup pointers before asking the user to configure anything. Treat the linked project policies and current user choices as the setup contract.

## Resolve the project profile

Resolve the target repository root and read its `factory/agent-factory.md` directly when present, alongside the generally applicable root/scoped instructions. The file existing, being linked or being discovered is not workflow activation. It records repository operating choices, not portable tool/model defaults; a draft records proposals, not new permissions. Keep task-local plans and measurements under the ignored `<main checkout>/factory/work/<TASK>/` root, separate from shared policy.

Find the documented sources for:

- Ticketing system, project/workspace, how to read a ticket and its comments, permitted operations and supported access fallbacks.
- Main checkout, base branch, worktree conventions, runtime/dependency setup and checks needed for the requested endpoint.
- Canonical spec and artifact locations, browser preview and approval/publishing rules.
- Review entry point, additional reviewers/tools, triggers and completion requirements.
- User-selected model/provider/reasoning settings, requested scope and existing applicable authorization.

Read the actual policies behind those pointers. Do not ask the user to restate a documented default or a choice already recorded for this run. Do not invent a model, connector, installation or team-wide convention.

## Complete missing repository setup with the user

When the project profile is absent or inconsistent, inspect the existing guides and configuration first. For authorized repository setup, follow the sibling [setup-factory skill](../../setup-factory/SKILL.md); reuse a complete Factory file instead of running setup on every task. Present the discovered choices, unresolved decisions and access gaps to the maintainer; agree only what is missing. Capture agreed Factory choices under `factory/agent-factory.md` and its linked Factory guides. Preserve ordinary project setup/workflow/review instructions for sessions that did not select Factory; do not add a mandatory task-start pointer to root AGENTS.md. Keep account credentials and personal settings in their existing local homes.

An existing complete profile needs no new setup interview. Resolve conflicting permission statements through their owning policy and applicable user authorization; do not silently expand access. A profile is configured when its choices are recorded, and access is verified only when the relevant read-only operation succeeds.

## Verify only what this task needs

Discover the relevant tools supported by the current harness. Use the first useful read-only operation as the connection check: fetching the actual ticket and comments can establish tracker access and gather context at once. Check CLI authentication or runtime versions when the next phase needs them. A planning-only task does not require a running local stack or an installed optional reviewer.

Distinguish ready, unavailable, authentication-required, unverified and not-needed. Report the observed result; configuration alone is not proof of access. Try documented, authorized fallbacks before asking for pasted material. Do not install tools, change accounts/settings or broaden permissions without applicable authorization. Ask only for a missing decision or access step that affects the next action, while continuing independent work.

## Check record access and preview capability

Resolve the stable main-checkout work root before writing a spec, progress or ledger. When those writes are authorized, verify access with a small reversible write in that ignored root, using a unique temporary file and removing only that probe. Access to a task worktree does not establish access to the main checkout's records.

If the write is denied, report the exact blocked path and obtain a narrow directory grant through the runner. Headless runs need that grant before launch; repeated denied attempts do not establish access. Keep authorized read-only planning moving, but do not relocate canonical records into a disposable worktree. A draft returned in chat remains unpersisted until it is saved at the agreed root.

File access and command permissions are separate. Verify only the repository/base lookups and preview-opening action needed for the requested endpoint; use individual read-only commands when the harness restricts compound commands. If a preview can be saved but the runner cannot open a browser, return its path and record opening as unavailable or unverified. A saved file is neither a verified browser opening nor spec approval. Retain these access results in setup state for resume.

## Retain the setup and reuse it

Keep a short Setup section in [task progress](progress.md): policy source paths, chosen access/review route, relevant workspace/harness identity, verification evidence and unresolved gaps. Keep credentials out; leave unobservable metadata unknown rather than asking the user merely to fill the record. Reuse this state on resume; recheck a connection when its session/account changes or it fails, and reread policies when their relevant content changes. A new conversation does not erase prior choices or authorization.

When the user corrects a recurring project convention, apply the agreed correction to its owning shared setup document and retain its pointer. Keep personal preferences in the appropriate user/local configuration. Surface conflicting policies with their sources instead of silently choosing new permissions or making the user repeat the whole setup.
