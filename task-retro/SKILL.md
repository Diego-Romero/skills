---
name: task-retro
description: After all planned task or epic deliveries are merged and verified, produce one final retrospective using Matt Pocock's analysis and ledger evidence, then preserve evidence and clean up safely. Explicit retrospective-only requests remain analysis-only.
metadata:
  status: draft
---

# Task retro

<!-- Adapted from mattpocock/skills (MIT), revision 5863806dd4e15c63174bee4e7515a4256792ecfa. Post-delivery timing, run/ledger integration and verified cleanup are local additions documented in references/process-basis.md. -->

Use this skill only for an already activated task-driver run or an explicit retrospective request. A generic completed task or merged PR does not activate Factory or require this retro.

Task-driver enters this step once after **all planned deliveries are merged and combined spec verification is complete**. It runs the final retrospective automatically, then cleans up safely. Honor an explicit analysis skip; retain the factual delivery report and cleanup either way. There is no per-ticket retrospective or pre-merge choice. The driver owns review, required approvals and authorized integration before this handoff.

## Establish scope and retain evidence

Receive task/run identifiers, approved spec and execution breakdown, main checkout and task workspaces, review/check reports, exact integration receipts and the agreed endpoint. Reconcile the full breakdown with actual repository/remote state. If a planned delivery is unmerged or integrated verification is incomplete, return that boundary to task-driver; do not treat a partial epic as finished or remove a needed workspace.

A standalone retrospective-only request authorizes analysis and a report, not edits, publishing, merge or removal. It may analyze unfinished work when explicitly requested; label its scope and provisional outcome. A narrower spec-only/review-only lifecycle endpoint returns its own report rather than invoking automatic post-merge cleanup.

Choose one durable report location before cleanup: the caller's artifact directory or repository convention, otherwise `<main checkout>/factory/work/<TASK>/runs/<RUN>/close.md`. Link it from progress. Preserve the spec/approval history, plan revisions, relevant session/reviewer sources, findings/dispositions, checks, merge receipts and measurements outside disposable worktrees. Include all sessions in the run and keep unrelated activity or missing evidence explicit.

## Analyze the finished run

Follow the bundled [Matt retro procedure](references/mattpocock/retro.md), replacing its first writing-for-agents call with our [optimize-for-agents guidance process](../optimize-for-agents/SKILL.md). Preserve Matt's session analysis, environment improvement categories and evidence criteria. Reuse our layout principles, “Refine and activate the agreed guidance” and “Check the result” for relevant agent-facing candidates; load supporting references only as needed. Do not launch a fresh whole-repository audit, worktree, proposal or evaluation for every retro.

Inspect the actual instructions, tools, checks and CI behind a candidate. Mechanical failures belong in deterministic checks, judgment in reviewer standards and root agent guidance chiefly in useful pointers. An empty candidate list is valid.

Present candidates ordered by severity, identifying the observed problem, session/review evidence, proposed change, owning artifact/tool/check and a way to verify improvement. Distinguish measured failures, possible explanations and experiments. Default to recommendations, matching Matt; suggestions do not authorize shared guidance, code, global configuration or model changes.

## Assess efficiency from the ledger

Follow [the ledger contract](../task-driver/references/ledger.md) and [recorder operations](../task-driver/references/ledger-operations.md). Refresh supported usage imports and validate the run before reporting. Use actual phase/wait intervals, model/provider/reasoning observations, reviewer/repair rounds and integration outcomes. Compare useful findings and verified scope as well as consumption.

Do not infer human waits or active reasoning from message gaps, add overlapping session durations to task wall time, or assign a whole session's tokens to one tool. Preserve raw counter semantics, per-source coverage, unassigned usage and the basis of any cost estimate. Unknown counters or prices stay unknown.

State the cutoff. This report includes recorded implementation, review and integration; its own current request and later cleanup may not yet have final runtime usage. Refresh observed totals at closure without inventing final consumption or rewriting history.

## Report once and retain follow-ups

Prepare the final report with delivered behavior and how to try it; PRs and exact merged revisions; combined acceptance/check/review evidence; significant plan changes; remaining issues; time/usage/cost and coverage; and the retrospective candidates. Automatically open its readable browser preview and link the editable source. Present it for the user's review of the finished piece; an agent's report does not establish human acceptance.

Record accepted, rejected, deferred or pending recommendations when the user responds, honoring prior choices. After merge, code or guidance improvements use a separately authorized follow-up and normal checks/review/delivery. Do not reopen or rewrite a merged PR, silently expand the completed epic, or turn every nonblocking suggestion into a cleanup gate. Use existing authorization for an already agreed follow-up when applicable.

## Clean up safely and close the measured run

Reconfirm integration receipts and preserve unique task files, source evidence and the report before removal. Inspect uncommitted/untracked work and concurrent ownership. Preserve clearly task-owned artifacts in the durable run bundle; ask for disposition only when ownership or retention is genuinely unclear.

Remove only this task's safe-to-remove worktrees/branches under repository conventions, from a surviving checkout outside them. Keep main and other tasks intact. Follow documented squash-merge cleanup rules; ancestry alone may not establish preservation. Never force removal over unique work to satisfy cleanup.

Record what was removed or retained and why. A merged task with cleanup pending is not fully cleaned up; merge is not deployment or proof of every live scenario. Return the actual endpoint, verified outcome, report path, limitations and next action.

Task-driver owns progress and workflow events; reviewers return reports rather than editing the driver's state. End the retro/cleanup phase visits, refresh supported imports and reports, then close the existing run against durable outcome evidence. Keep the cutoff and in-flight coverage explicit. Preserve blocked/abandoned runs as well as successful ones. Do not mark a complete run while a required phase or wait remains open.

## Origin and readiness

[Source manifest](references/mattpocock/source.json) and license retain Matt's pinned provenance. [Process basis](references/process-basis.md) documents our guidance substitution, post-merge timing, measurement and cleanup additions. The source is a draft; structural/script tests do not prove a complete live epic delivery.
