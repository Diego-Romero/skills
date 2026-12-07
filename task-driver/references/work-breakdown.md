# Work breakdown and sequential execution

<!-- Adapted from mattpocock/skills (MIT), revision 5863806dd4e15c63174bee4e7515a4256792ecfa. Same-chat execution, checkpoint/compaction boundaries, adaptive planning, scoped delivery and ledger integration are local adaptations. -->

One task-driver owns the requested task or epic. Execute logical slices sequentially in the same chat and task workspace. Keep coordination, implementation and accepted repairs there; larger scope alone is not a reason to start implementation subagents or new sessions. Independent reviewers still use the selected review procedure.

## Plan slices for useful review

After shared understanding, load [Matt's to-tickets procedure](mattpocock/skills/engineering/to-tickets/procedure.md). Preserve its verifiable vertical slices, wide-refactor guidance, explicit blockers and review of the breakdown. Add an Execution breakdown to the same canonical spec: stable slice/ticket identifiers, outcomes, acceptance criteria, relevant requirements, blockers and review/integration boundaries. Agree it with the spec; do not require another plan document.

Use existing tickets when possible. Tracker creation, editing, linking, labels and closure follow project policy and actual authorization. Keep local drafts under the task artifact directory when writes are unavailable. Updating a local execution plan does not mutate the tracker.

A logical task, commit and PR can have different boundaries. Keep each planned PR focused on a coherent behavior and its necessary code/tests. Avoid accumulating unrelated changes, broad cleanup or large rewrites in one review target. Preserve a working, verifiable slice instead of splitting mechanically by layer or file count. Use the repository's chosen delivery policy and record actual bases and endpoints; do not force the entire epic into one large PR.

During planning and again before review, inspect the actual changed files, added/deleted lines, large file bodies and coupled contracts. Preview the selected review range with the supported tool mechanism. If it is too broad, split the delivery/range before an expensive review. Several small commits still form one large review when the tool compares the full PR against its base. Do not assume compaction of the coding chat reduces a separate reviewer's input.

Resolve the selected review route from repository policy and the user's existing tool configuration, using OCR only when it is selected there. Preserve the configured model, reasoning effort, review effort and other settings unless the user requests a change. Personal settings are not shared skill defaults. Discover that reviewer's current input and scope limits; use observed coverage and project policy rather than inventing a universal PR line-count cap or treating an internal group size as a safe PR size.

## Implement, verify, review and checkpoint

Select the next ready logical slice from the spec. Implement it in this chat using implement/TDD and the agreed test seams. Run appropriate checks and handle accepted repairs. At an agreed delivery boundary, invoke code-review once: Matt's independent baseline, then the configured local/project/PR route. Keep pending batch review explicit when several logical tasks share a PR. Do not mistake a checked commit for a completed review or integration.

Give reviewers the assigned acceptance scope and explicitly deferred requirements alongside the full canonical spec, so future slices are not reported as missing delivery for this batch. Preserve regressions/shared-contract coverage. Prepare the selected reviewer's supported context input using [review-brief guidance](../../code-review/references/review-brief.md): relevant acceptance criteria, approved decisions, applicable repository constraints, changed entry points, verification evidence and explicit exclusions. Retain its source spec revision and the full-spec review coverage. Keep the brief concise, verify actual compared revisions and inspect coverage/warnings before accepting a result. An incremental request may fall back to full-range coverage. Refresh affected evidence after fixes; do not repeat an unchanged review just because a logical task ended.

After a verified delivery merge, reconcile the next delivery's workspace, branch, base and PR before editing. Fetch the selected integration target and, for a new PR delivery, start a fresh task branch from its verified merged revision under repository conventions. Reuse the task worktree only after preserving unique/uncommitted work and recording the branch switch; do not reset it or keep building on a squash-merged branch by assumption. Preserve an explicitly selected integration-branch flow. Reuse only an open PR whose head/base and scope match this delivery; a merged/closed PR is historical evidence, not the next review target. Give the new delivery its own review identity and verified comparison range, then checkpoint those pointers in the same parent run.

Before moving to the next logical task, save a durable checkpoint in progress and linked reports. Retain:

- Task/run/session identifiers, current policy and model/settings when observable, approved requirements snapshot and current plan revision.
- Completed outcomes, branch/worktree/base/head, committed and remaining uncommitted work, and check/review/report pointers.
- Important decisions, applicable approvals, preserved constraints and explicitly deferred requirements.
- Open findings, blockers, active CI/reviewer/tool handles and the exact next action/slice.
- Ledger/event/usage-source pointers and collection gaps; never invent counters or copy credentials.

The checkpoint must let the same chat recover its next action without rereading every tool log. Keep detailed output in files. Reconcile actual files, git state and outstanding review requests after recovery rather than replaying completed work.

## Preserve continuation at logical boundaries

At each completed logical task, refresh the short current checkpoint and continue the next ready authorized step in the same chat. A checkpoint is recovery evidence; it does not reduce context. Let the host manage its normal automatic context compaction while work continues.

Only force boundary compaction when this exact host/version has demonstrated the entire cycle: same-thread native compaction, then execution of the next authorized step without another user message. A successful API receipt, compacted record or reloaded checkpoint alone does not prove continuation. Record the tested surface/version and evidence; recheck after a material runtime change.

The bundled Codex helper defaults to `checkpoint`, which writes evidence without calling the daemon. Its native `thread/compact/start` path can replace/end the active turn and has no verified autonomous continuation path in the pilot. Do not use it automatically at every slice boundary. Use `request --allow-turn-end` only for explicitly requested manual compaction, save evidence first and confirm its native completion when execution resumes. Never create a background continuation sender, a new implementation chat or a synthetic user instruction to conceal that limitation. See [recorder operations](ledger-operations.md).

If forced compaction cannot preserve continuation, retain the checkpoint and proceed under the host's normal context handling. State the limitation once instead of repeatedly asking the user to compact or continue. Keep the same run/chat/workspace. After any actual recovery, reconcile the current cursor and real files/remote handles, then execute the saved next action under existing authority.

## Continue after status and milestones

A status question steers the ongoing task; answer briefly in commentary and resume independent authorized work. A passing test batch, completed slice or review report is a milestone, not permission to replace the agreed endpoint with a partial result. Do not end the turn with a final answer while ready authorized work remains, unless the user asked to pause/stop or selected that narrower endpoint.

When blocked, name the exact dependency, decision or missing authority and its affected requirements. Check whether it can be resolved within approved scope; a missing SDK method is evidence to investigate a supported adapter or scoped fix, not proof the task must become read-only. Preserve genuine security/product boundaries and required real-service verification. Continue independent work, record the blocker and ask only for the consequential missing decision. End with a pending/blocked report when no independent authorized step remains, without marking the whole task complete.

## Adapt from evidence

After a slice or meaningful discovery, adjust the remaining grouping, ordering, dependencies and implementation details within approved behavior and testing decisions. Save the reason, evidence, prior/current plan revisions and affected requirement/ticket identifiers. Refresh the browser preview and affected review brief/evidence without erasing completed history or prior approvals for unchanged requirements.

A change to expected behavior, scope, public contract or agreed test seams returns to the user with the concrete revised spec. Pause affected work until approved; continue independent authorized work where possible. Consequential product decisions remain user decisions.

## Explicit delegation exceptions

Only use an implementation subagent or separate implementation session when explicitly requested or agreed for the run. Give it a bounded assignment, exact approved spec/plan and base, isolated write scope, durable report/recovery paths, identifiers and endpoint. It returns focused evidence and does not recursively schedule the whole epic or close the whole request. The coordinator retains single ownership and the next action. Fresh-context independent reviewers are separate from this implementation exception.

## Ledger and completion

Keep the same parent run and session across logical tasks and compaction. Attribute slices through phase/task identifiers and observed boundaries; do not create new usage totals or reset counters merely because context was compacted. Retain any explicitly delegated session/reviewer relationships. Record plan changes, checks, review/repair rounds, waits, compaction status and verified integration outcomes. External OCR usage is a separate stream unless runtime evidence establishes otherwise. Follow [ledger](ledger.md) and [progress](progress.md); use [recorder operations](ledger-operations.md) at each boundary. Unavailable usage/cost stays unknown.

Before whole-request closure, verify the integrated spec behavior and applicable review/check coverage. Completed slice reports alone do not establish the epic works. Merge each reviewed delivery under the selected policy and applicable authority. After all planned deliveries are merged, verify the combined behavior, then run one task-retro and cleanup. An implementation checkpoint alone does not trigger whole-request retro.
