# Task retro

## What it does

After all planned deliveries are merged and combined spec verification passes, produces one final retrospective and outcome report, then preserves evidence and cleans up safely. It uses Matt Pocock's analysis, actual session/review evidence and the ledger. Explicit analysis skips retain the factual final report and cleanup.

## When to reach for it

Task-driver enters once at the end of the whole task/epic. A standalone retrospective-only request remains analysis-only, including when the requested work is unfinished. No separate close-task skill is needed.

## Common questions

**Why after merge?** This assesses the whole delivered piece. Guidance or code improvements discovered here are follow-up proposals; it does not rewrite merged PRs or automatically expand scope.

**Does it use our documentation process?** It replaces Matt's writing-for-agents dependency with the relevant layout, refinement and verification parts of [optimize-for-agents](../optimize-for-agents/SKILL.md). It does not launch another whole-repository audit by default.

**What does the ledger add?** Observed phase/wait time, actual runtime settings, supported usage/cost, retries and outcomes. The report discloses missing data and its cutoff, including its own in-flight work; observations are separate from explanations and efficiency experiments.

**What survives cleanup?** Approved spec history, progress, reports, review/session references, measurements and unique task files under ignored `factory/work/<task-id>/`. Never remove a workspace still needed for unmerged work or force cleanup over unique files.

## It's working if

Every planned integration and combined verification has evidence before the final retro, recommendations cite observed issues, the final report states the delivered outcome and measurement limits, and cleanup retains the history. Local tests are not proof of a completed live merge/retro loop.
