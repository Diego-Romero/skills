# Task progress and recovery

Keep the current recovery cursor in `<main checkout>/factory/work/<TASK>/progress.md`. The driver is its single writer; reviewers/workers return linked reports. Transfer ownership explicitly on a handoff. Use [the ledger](ledger.md) for measurements and the canonical spec for requirements; do not maintain competing copies here.

## One current cursor, linked history

Keep one concise current-state section. Replace stale status, blocker and next-action statements when evidence changes instead of appending another “current” section below them. Before shortening an existing long progress file, preserve its complete prior content in the task's ignored history folder, and link that archive. Keep subsequent chronological decisions/corrections in linked history or workflow events; preserve their evidence and approval scope.

Use this shape as an editable starting point:

```text
# Task: <identifier>
Updated: <observed timestamp>
Run / owner thread: <existing IDs and ledger location>
Status / agreed endpoint: <current state; what remains>
Approved spec / breakdown: <canonical path and exact approval snapshot>
Workspace / branch / base / head: <actual values; uncommitted work>
Setup / source: <effective policy snapshot and real installed skill path>
Current slice / next action: <one concrete ready step>
Acceptance evidence: <spec section/report with requirement-level states>
Pending decisions / blockers: <affected scope, request and independent work>
Active handles: <CI/reviewer IDs, targets, completion/coverage>
History / reports: <durable paths; earlier decisions remain available>
```

Record exact approvals and limits, selected/skipped phases, preserved constraints and gaps. Keep detailed findings, tool output and acceptance tables in their owning reports/spec rather than pasting them into the cursor. Prefer direct paths and the next relevant evidence over reloading every historical log.

## Refresh and resume

Refresh after a logical slice, meaningful scope/state change, review/repair, integration or handoff, and before any compaction request. A status question does not reset the task, run, approvals or endpoint. Record phase/wait events at observed boundaries as work happens, not as a reconstruction of the narrative.

On recovery, reconcile the cursor with actual files, Git history and current remote handles; outdated prose does not override newer evidence. Resume the earliest incomplete authorized step without replaying completed work or asking for another generic go-ahead. Verify the whole agreed endpoint before marking done; retain waiting, blocked and abandoned work with its actual cutoff.

Retain the cursor, history, spec/approval snapshots, reports and measurements through safe worktree cleanup. Never copy credentials or unrelated conversations into recovery state.
