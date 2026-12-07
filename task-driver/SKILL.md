---
name: task-driver
description: Drive a task or epic from shared understanding and an approved spec through adaptive work breakdown, implementation, review and closure. Execute sequentially in the same chat with context checkpoints and a shared ledger. Start only when explicitly requested.
metadata:
  status: draft
---

# Task driver

<!-- Adapted from mattpocock/skills (MIT), revision 5863806dd4e15c63174bee4e7515a4256792ecfa. Local coordination changes are documented in references/process-basis.md. -->

Drive the requested task or epic to an agreed outcome through one task-driver entry point. Activate only when the user selects task-driver or another explicitly invoked skill deliberately delegates this workflow. Working in a repository, discovering its Factory folder or receiving a generic coding request does not activate it. Apply this lifecycle only to the selected run and its scoped handoffs; other agents keep their ordinary project workflow. Execute planned logical slices sequentially in the same chat, saving durable checkpoints and preserving automatic continuation through [work breakdown and sequential execution](references/work-breakdown.md). Larger scope alone does not trigger implementation subagents or new sessions. No separate epic-driver skill is needed.

When invoked as a delegated worker, read that reference and the assigned handoff first. Reuse the exact approved spec and setup, perform only the assigned slice, and return evidence to the coordinator. Do not restart whole-request planning, recursively delegate the whole spec, or enter whole-request retro/closure.

Use the execution environment and settings selected by the user. Assess difficulties from the task and actual attempts; discuss a different model or reasoning setting when useful, without changing it automatically.

Planning and implementation belong to this coordinator; there are no separate task-plan or execute-task wrappers. Reuse the bundled Matt Pocock procedures below instead of inventing replacements. Read [the process basis](references/process-basis.md) for their provenance and the small integration changes. Load only the source needed for the current step, including its supporting references when directed.

Retain the absolute real path of this skill directory before changing workspace. Resolve its sibling skills and bundled references relative to that source directory, not the target repository or a user-level symlink parent. Sibling code-review may be loaded directly from its SKILL.md even when the repository owns the registered command of that name.

The bundled sources are reference files, not installed slash commands. Within this explicitly requested workflow, read and follow their procedural bodies. Resolve their Skill-tool calls through the linked sources below; use the current harness's supported skill-loading and delegation mechanisms. Their original invocation metadata is retained for provenance, not to register additional commands. Project-relative paths refer to the target task repository, not the bundled source directory.

## Establish the task and repository context

After activation, resolve the target repository root and read `<repository-root>/factory/agent-factory.md` directly when present. Do not depend on, add or require a root AGENTS.md link to activate or discover it. It owns the repository's selected context, architecture, test, review, tracker, delivery and human-checkpoint choices; detailed procedures stay in its linked guides. Honor its adoption status: a draft does not grant proposed authority or replace active requirements. Retain its path/content snapshot and the effective run policy in progress. If absent, use the existing preflight discovery without inventing a Factory policy or blocking otherwise authorized work.

Accept a task or epic reference, an existing spec, or work described by the caller. Read the root `AGENTS.md`, relevant scoped instructions and the README before asking for information the repository already provides.

Before task investigation, follow [project setup and preflight](references/project-setup.md). Load the repository's actual tracker, workspace, spec, runtime and review policies; reuse documented defaults and recorded user choices. Verify only the access needed for the requested endpoint using read-only operations, and retain the setup route, evidence and gaps in task progress so resumed sessions do not repeat the setup interview.

Resolve [delivery policy](references/delivery-policy.md) at kickoff: agree the spec, endpoint and standing authority for the run, then drive the approved work autonomously. Repository requirements and narrower caller instructions still apply. Reuse existing merge authority; obtain missing authority once against the concrete delivery scope, rather than adding a prompt for every PR. Required approvals remain binding.

Keep this setup work to identifying the task, workspace and relevant repository pointers. Investigate task-specific evidence during the discussion below; do not prepare a separate context dossier before it starts. Resolve the repository's tracker, label and document conventions here rather than assuming Matt's setup command is installed.

Keep Factory-specific setup and lifecycle instructions in `factory/agent-factory.md` and its owning guides. Root/scoped AGENTS.md retain generally applicable project instructions; do not turn this opt-in workflow into their default. An incomplete setup guide does not by itself block unrelated work. Obtain agreement before changing shared repository guidance.

Use the full lifecycle by default. Honor explicit requests to skip a phase, such as review or retro, and record the skip and its effect on completion evidence. A skipped phase cannot satisfy required checks or protections. Keep an existing approved spec when it remains applicable rather than asking for it again.

Check the procedures and selected downstream skills needed for the requested endpoint before creating a task worktree or starting implementation. Code-review and the combined task-retro (retro plus closure) are authored drafts; their full runtime behavior still needs verification. Record unavailable later phases and proceed through the earlier authorized phases whose procedures are ready; stop at an unavailable boundary without inventing its procedure or claiming the full lifecycle complete. An explicitly requested spec-only endpoint needs only the planning procedures and applicable repository access.

## Prepare or reuse an isolated workspace

Locate the task's existing worktree and branch first. Reuse them when present, preserving work already done. Follow repository naming and setup conventions.

For new top-level work, fetch the latest remote base branch and create the task branch/worktree from that fetched revision. Delegated slices use their recorded integration base and workspace under the work-breakdown procedure; they do not independently branch from main. Use the documented base, or `origin/main` when none is specified. Do not pull over local work, reset a resumed branch, or use another task's worktree. Report a failed fetch or unclear base before branching.

Suggest a branch name using repository conventions. Without a convention, suggest `task/<key-or-short-slug>`; use Conventional Commits for commit messages. Honor a name supplied by the user. A branch name and a commit-message convention are separate choices.

Check the required runtime, dependency setup and local checks. Record what the baseline actually proves. An existing failure that prevents meaningful verification needs a decision before dependent work proceeds.

## Record measurements and progress

Keep plans, task state, review reports and run measurements in `<main checkout>/factory/work/<KEY>/`. For a task without a tracker key, choose a stable short identifier. Resolve this stable absolute work root once and reuse it from task worktrees and resumed sessions; do not keep the only copy in a disposable worktree. Add `/factory/work/` to the root `.gitignore` and verify that new records are ignored and none are already tracked before writing them. Never stage this directory, including with force-add. Preserve existing runs at their recorded paths until an explicit migration is verified. Shared Factory policy, glossary and ADR changes belong in tracked files and the normal review process.

Verify record access through [preflight](references/project-setup.md#check-record-access-and-preview-capability) before writing. A permission denial blocks persistence at that path; obtain a narrow grant rather than silently changing the canonical work root.

Follow [the ledger measurement contract](references/ledger.md) and [recorder operations](references/ledger-operations.md). Initialize one versioned run; record phase visits, slice IDs, plan revisions, explicit waits, review/repair and integration evidence as work happens. Import supported runtime usage at phase/checkpoint/review boundaries and before final reporting; do not estimate tokens yourself. The bundled recorder supports current Codex per-response records and OCR aggregates. Unsupported harnesses, missing counters and unverified prices stay unknown.

For decomposed work, retain a parent run and explicit slice/task and worker/reviewer relationships, including plan revisions, waits and integration checkpoints. Preserve actual settings and usage evidence; never assume worker or OCR usage is included in the parent counters.

Keep recovery state separately as [task progress](references/progress.md). The driver owns `progress.md` and workflow events; workers write reports and a recorder owns imported usage. Preserve history, give resumed sessions the existing run identifier, and reconcile progress with actual files, commits and remote state. Keep measurements outside the worktree so cleanup preserves them.

## Gather context and develop shared understanding

Default to Matt's [grill-with-docs](references/mattpocock/skills/engineering/grill-with-docs/procedure.md) approach: load and follow both [grilling](references/mattpocock/skills/productivity/grilling/procedure.md) and [domain-modeling](references/mattpocock/skills/engineering/domain-modeling/procedure.md) in the main conversation.

Preserve grilling's decision tree, question rounds, recommendations, factual lookups and shared-understanding confirmation. Gather context as those decisions require: inspect relevant code, tests, contracts, designs, ticket discussions, terminology and architectural decisions. Follow useful pointers into coupled codebases and supplied references. Report unavailable evidence that affects the discussion. Do not substitute a fixed interview cap or a shorter custom checklist for the source procedure.

Follow domain-modeling throughout that discussion. Use the repository's existing glossary and ADR conventions; update resolved terminology as it crystallizes, test relationships against concrete scenarios and the code, and offer ADRs under the source's criteria. Keep the glossary focused on domain language. Capture shared documentation in the task's reviewed changes so teammates and future agents can use it; the spec and private run ledger serve different purposes.

## Produce and approve the spec

After shared understanding is confirmed, load and follow [to-spec](references/mattpocock/skills/engineering/to-spec/procedure.md). Synthesize the conversation and code understanding using its template; do not begin another interview. Retain its user stories, implementation decisions, testing decisions, exclusions and notes. Agree on the public testing seams with the user, as the source requires, and carry that agreement into implementation. In those existing testing decisions, map material acceptance requirements to the evidence needed: unit/component, actual-app browser, real-service/worker and CI/deployment where applicable. Retain explicit proved, fixture-only, pending, blocked or not-applicable states with revision/report pointers; test counts alone do not close requirements. For reference migrations, compare the original entry surfaces, composition and navigation before final review, not only the presence of similar components.

For work that benefits from decomposition, follow [work breakdown](references/work-breakdown.md) and the bundled to-tickets procedure. Include the proposed slices, acceptance criteria, blockers and review/integration boundaries in an Execution breakdown section of the same spec. Agree the breakdown during spec review; implementation evidence can later refine execution within the approved scope.

Produce one canonical spec, normally a local draft at `factory/work/<KEY>/spec.md`, with the work breakdown in that same document. Keep planning artifacts uncommitted. If an externally canonical spec is explicitly selected and publishing is authorized, retain its reference and approved snapshot locally instead of maintaining competing specs. Report when a local draft is not shared. Do not create a second mandatory implementation-plan document. Apply tracker labels only according to the repository's configured vocabulary and authorization.

Automatically open the drafted spec in the user's browser for review, and refresh the preview after revisions. For a local Markdown spec, use an available local browser preview or generate a simple local HTML rendering beside the `.md` file; keep the Markdown as the canonical, editable source. For a tracker-hosted spec, open its rendered page. Include a clickable source path or page link and distinguish a saved preview from a verified browser opening. If browser access is unavailable, provide the preview link and report that it was not opened. Opening the preview is not spec approval.

Present the concrete spec and obtain approval before implementation. Record its canonical path or issue reference, exact revision or content snapshot, and the approval scope in progress. A local snapshot for provenance is not a separately maintained spec. If approval requires changes, update the spec and preserve its approval history. Existing approval remains valid for the unchanged scope and test seams.

Once the concrete spec is approved, record its exact approved revision and immediately start the next planned implementation step. The current chat owns coordination and executes each planned slice sequentially; checkpoint between logical tasks and preserve automatic continuation under the [work-breakdown contract](references/work-breakdown.md). An implementation worker is an explicit exception, not the default for larger work. That approval is the implementation go-ahead for the agreed scope; do not ask for another confirmation to continue. An explicitly requested spec-only endpoint still ends at spec approval. A missing future closure definition does not block authorized implementation or review.

The normal upstream publishing step follows the user's existing authorization. Invoking this coordinator does not itself authorize external messages or tracker mutations. Keep the draft reviewable locally when publishing is not authorized.

## Implement the approved spec

Load and follow [implement](references/mattpocock/skills/engineering/implement/procedure.md), passing the approved spec reference and the task worktree. Its TDD call resolves to the bundled [tdd](references/mattpocock/skills/engineering/tdd/procedure.md) procedure and its supporting test and mocking references. When TDD calls for interface-design vocabulary, load [codebase-design](references/mattpocock/skills/engineering/codebase-design/procedure.md) as a reference, not as another mandatory design session.

Use Matt's implementation and verification approach in the designated implementation session: the current chat for the planned slices, or an explicitly agreed bounded worker. Follow [work breakdown](references/work-breakdown.md) for same-chat execution, boundary compaction, adaptive planning and review/integration checkpoints. Do not automatically create another layer of implementation workers. Reuse the agreed test seams; return a materially changed seam to the user rather than silently changing the test agreement. Include shared glossary and ADR changes in verification and review.

Upstream implement ends with code-review and a commit. Route that review call to the local [code-review coordinator](../code-review/SKILL.md) exactly once at the agreed delivery boundary. A delegated implementation-only assignment returns its checked branch to the owner; it does not independently create a PR or close the whole request. Grouped tickets retain pending batch review explicitly. In the full lifecycle it creates a reviewable local commit for Matt's baseline, handles its accepted findings, then pushes/creates or reuses the draft PR and runs the configured project/user process. This adapts the original final-commit order so HEAD-based and hosted reviewers see the actual implementation. The loop makes verified repair commits as needed; do not add another upstream review within an already completed stage or make a duplicate final commit merely to follow the original sequence. The same ordered stages can recur for another delivery batch or changed target as required. A local review-only request can use a complete captured patch without publishing. An explicitly skipped review remains a recorded skip, not a pass; a full-lifecycle PR/commit handoff is still required before closure.

Use implementation discoveries to update the spec's execution breakdown and remaining dependencies, with the evidence and revision history preserved. Reordering, regrouping and implementation detail changes within approved requirements need no new scope approval. A discovery that changes agreed behavior, scope, public contracts or test seams returns to the discussion and spec; pause affected work and refresh approval and verification evidence before continuing.

## Coordinate review and close the task

Load [code-review](../code-review/SKILL.md) at the review boundary. It first runs Matt's Standards/Spec baseline, then the selected project/user review process when configured. Supply the approved spec, actual changes including any uncommitted work, checks, review-route pointers and unresolved issues. It presents verified findings and proposed dispositions from each stage, then the designated implementation owner automatically repairs confirmed high/medium findings within approved scope and refreshes verification/push/review evidence as required. Return scope/design decisions to the user; preserve each stage's history and actual reviewed ranges.

Keep project-provided `review-branch` and `review-pr-comments` as separate skills: after the Matt baseline, the review coordinator reuses them for the project's branch assessment and PR feedback respectively. Do not remove or collapse those entry points, or repeat already completed work within a stage.

After each delivery batch's required reviews and repairs, verify current head/base, checks, dispositions and required approvals against the actual candidate. Merge through the repository's strategy when existing authority covers it, verify the merge receipt/result and record `integration_verified`. An accepted request is not a completed merge. If authority or a required control is missing, retain the prepared delivery and report the concrete blocker; continue independent authorized work. A review-only endpoint returns its findings.

Continue the remaining logical slices sequentially, updating the approved execution breakdown from evidence and checkpointing between tasks. When every planned delivery has been merged, verify the combined spec behavior and integrated checks. Only then enter [task-retro](../task-retro/SKILL.md) once for the whole piece, without a separate continue prompt. It produces the final delivery/efficiency retrospective and safely cleans up; there is no pre-merge retrospective choice and no separate close-task skill. Honor an explicit retro skip while retaining factual delivery evidence and cleanup. Improvements discovered after merge become follow-up proposals; do not rewrite completed PRs. A pending review, unmerged slice or blocked integration cannot be labelled whole-request completion.

Each separate skill receives the task/run identifier, worktree, artifact directory, relevant prior outputs and applicable authorization. It returns its result, evidence paths, unresolved decisions and next action to the driver rather than starting another phase itself. Review and retro can be explicitly skipped subject to binding repository checks; closure still has to verify the agreed endpoint.

Keep implementation and repairs with the current slice's designated implementation owner. Execute one logical slice at a time in the same chat; delegate factual lookups and independent review through their selected procedures. Save short current checkpoints at logical boundaries. Force native compaction only with verified same-thread automatic continuation; otherwise keep working under the host's normal context handling. Use implementation subagents or separate sessions only when explicitly requested or agreed, with one coordinator and durable recovery. Keep briefs and reports in files and pass absolute paths. Return a report path and a short result instead of pasting session history.

Record planning, implementation, review, retro and closure visits even though planning and implementation are internal coordinator steps. Preserve worker relationships, waits and rework across repeated visits; the ledger does not require a separate skill for each measurement boundary. Reading a procedure alone does not create an agent or isolate context; delegated work needs an explicit brief and write ownership.

Advance when the phase's completion condition is met, or when the caller explicitly skipped it and no binding check depends on it. Route a changed design or scope back to planning, scoped repairs to execution, and changed code through the selected review process. Refresh evidence affected by later changes.

## Decisions and communication

The user approves the concrete spec and establishes the run's delivery authority. Reuse standing authority for in-scope PR/review/merge actions without repeated prompts. Spec approval alone does not supply missing merge authority. Present one final report and retrospective after all planned work is merged; human acceptance of the finished piece remains distinct from automated review and merge evidence.

Use the conversation, repository rules and harness permissions to establish what is authorized. Discuss unresolved permissions at the relevant action; do not add repeated approval prompts for work already authorized. Continue routine implementation and repair without asking whether to continue.

The requested normal full lifecycle includes its task-branch commits/pushes, creating/reusing the task PR and requesting designated reviewers when included in the selected workflow. Honor narrower/local-only endpoints. Remote messages, publication of local review findings, thread resolutions and other actions outside that selected scope need their applicable authorization; the code-review skill returns drafts when it is absent. None of these actions grants merge authorization.

If attempts stop producing new evidence or progress, summarize the blocker and what was tried, then discuss a changed approach or execution settings with the user. Preserve completed work. Do not treat every failure as a model-capability problem.

Keep the user informed of the current phase, meaningful findings and decisions needed. Answer status questions in commentary and resume ready authorized work; neither a milestone nor a passing test count replaces the agreed endpoint. Follow the [continuation and blocker rules](references/work-breakdown.md) rather than ending the turn with unfinished work that can proceed. If invoked by a parent coordinator, return phase/status, evidence and required decisions to that caller. This does not authorize messages to external services or people.

## Completion

The normal whole-request endpoint is a verified merge, a completed retro when included, and safe workspace cleanup. For decomposed work, verify the combined spec behavior and applicable integrated checks/review; completed ticket reports alone do not establish completion. A bounded worker returns at its assigned slice endpoint without whole-request closure. Follow any different endpoint explicitly agreed with the caller, such as a reviewed PR awaiting merge, and report that state accurately.

Verify the merge result before cleanup. Remove only this task's worktree and branch after ensuring unique files are preserved. Never force removal of a worktree that contains uncommitted or untracked work. Retain the run measurements, progress and reports.

Return the actual outcome, relevant commit/PR evidence, verification results, skipped phases, remaining limitations and follow-ups. Include available run/phase/session measurements with their coverage and cost basis. Mark progress done only when the agreed endpoint is verified; retain blocked and abandoned runs in measurement history too. A paused or blocked run returns its reason and next action.

## Autonomous delivery policy

Follow [delivery policy](references/delivery-policy.md) for standing delivery authority, automated PR review and the final human review entry point. Record repository overrides and the effective policy in progress. These authoring changes do not themselves create product PRs or grant authority for another task.

## Origin

Coordination and measurement are based on the user's task-driver requirements. Planning and implementation reuse pinned Matt Pocock sources under the MIT license. Their unchanged files, license and hashes are bundled under `references/mattpocock/`; [the process basis](references/process-basis.md) lists the integration adaptations. Code-review is a project-aware authored draft with Matt's baseline first and configured project review second; the combined task-retro (retro and closure) is also an authored draft. This draft is not shipped or tested end to end.
