# Autonomous delivery policy

Status: selected skill-owned workflow for the next pilot. Resolve repository overrides and record actual standing authority at kickoff. Reading the policy alone does not grant external permissions.

## Intended operating model

Agree the spec, initial execution breakdown and delivery authority once. Task-driver then owns implementation, verification, PR management, selected reviewer requests, accepted repairs and authorized integration through the whole task or epic. Human review of the delivered piece and process happens afterwards. Automated and required code reviews still run before integration.

Use the user's task-specific scope and instructions, the repository's actual delivery/review requirements and this skill's defaults to resolve the effective policy. Record the sources and any material conflict. For an activated Factory run, resolve its repository choices directly from `factory/agent-factory.md` and the owning guides it selects; no root activation hook or new configuration format is required. Generally applicable project instructions remain binding, without making Factory the ordinary workflow. Respect the forge's enforced approval and branch controls.

## Defaults

| Decision            | Default in the adopted autonomous mode                                                                                                                                                                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Kickoff             | Agree the concrete spec and record standing permission for the normal in-scope delivery actions below. Reuse existing approval; do not request the same authorization again. An explicitly requested spec-only endpoint still stops at planning. |
| Work size           | Implement straightforward work directly. Larger work uses the same driver's Execution breakdown, one logical slice at a time in the same chat, with durable current checkpoints and context handling that preserves continuation; forced compaction requires verified compact-and-resume support.              |
| Plan evolution      | Adjust remaining slices, sequencing, dependencies and implementation details within approved behavior and testing decisions. Preserve plan revisions, reasons and evidence.                                                                      |
| PR grouping         | Use coherent reviewable deliveries, following the policy recorded in the spec. A worker or ticket does not automatically require another PR. Use an integration branch when the selected repository workflow calls for it.                       |
| Commits and PRs     | Commit and push task branches; open or reuse PRs; update their descriptions and ready/draft state as the selected review process needs. Do not ask for routine permission at each step.                                                          |
| Automated review    | Run the code-review coordinator: Matt's Standards/Spec baseline, then the configured local/project/user route. Trigger selected hosted reviews and request designated reviewers through their documented workflow.                               |
| Review repairs      | Verify findings, fix confirmed high/medium defects within scope, rerun affected checks/reviews and push normally. Keep dispositions and unresolved findings visible.                                                                             |
| PR approval         | Record the independent review result and delivery decision. Submit a formal forge approval only through an existing, eligible, authorized reviewer identity after the required evidence is satisfied.                                            |
| Merge               | With standing merge authority for this scope, merge through the configured strategy when applicable CI, review and approval requirements pass for the actual revision. Do not add a per-PR human merge prompt.                                   |
| Closure             | Verify the merge/integration result and combined spec behavior; retain reports and ledger evidence, then clean up only the task's safe-to-remove workspace.                                                                                      |
| Human retrospective | Produce one end-of-piece delivery/retrospective report for the user's review after the agreed endpoint. No routine pre-merge retrospective choice or per-ticket human sign-off in this mode.                                                     |

The adopted policy must distinguish PR management, review requests, publishing review findings, formal approval and merge authority. Tool access alone proves none of them. A narrower endpoint or action scope still applies. Do not create reviewer accounts, switch identities or change permissions to satisfy the policy; use the configured access or report what is missing.

## Reviews and approval evidence

Keep the coding owner separate from independent assessment. A fresh reviewer context does not establish a different model or forge identity. Use user-selected execution settings and the configured reviewer diversity; record the actual identities and any limitations.

For a local OCR route, retain the concise requirements/decisions brief, full spec access for the baseline Spec reviewer, exact compared revisions, tool/model identity when observable, findings and repair receipts. Preflight the input and comparison range using the supported tool mechanism. Publish local findings only when the selected workflow includes it; running OCR is separate from posting its output to a PR. A successful tool launch, green CI or empty comment feed does not establish completed review.

GitHub prohibits authors from approving their own PRs. Running another agent with the same author account does not produce an eligible independent approval. Required reviews must be supplied by the identities and roles the repository accepts; do not substitute an agent's local pass or a PR comment for a required approval. Approval evidence can become stale after later pushes, so reassess the candidate revision before integration. See [GitHub's required-review guidance](https://docs.github.com/en/enterprise-cloud%40latest/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews) and [ruleset review requirements](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

If required human/forge approval cannot be satisfied automatically, retain the prepared delivery and report `awaiting required approval`. Continue independent authorized work where possible. The final report must distinguish implementation complete, review complete and integration blocked; it must not claim the whole agreed delivery finished.

## Interrupt only for a consequential boundary

Use judgment for ordinary implementation choices and evidence-backed plan corrections within the approved scope. Announce meaningful progress without turning status updates into approval requests.

Return to the user when a discovery changes agreed behavior, scope, public contracts or test seams; when a product decision has no authorized answer; or when required access, approval, verification or a configured resource limit blocks delivery. Present the concrete decision and evidence, pause affected work and continue independent work where possible. Repeated failures without new evidence need a changed approach, not unbounded retries. A later human retrospective does not waive these boundaries.

## Ledger and end-of-piece report

Follow the existing [measurement](ledger.md), [progress](progress.md) and [work-breakdown](work-breakdown.md) contracts. One coordinator owns the parent record; slice workers and external reviewers have explicit identities and evidence links. Record phase boundaries, dispatches, waits, attempts, plan changes, PR/review actions, approvals and verified integration outcomes. Preserve actual model/provider/reasoning settings, token/cache counters, reported or derived cost, pricing basis and coverage. Do not count worker or OCR usage again if a parent source already includes it.

Record both the agreed product outcome and the operational endpoint. Merge is not deployment; deployment is not evidence of every user scenario. Missing usage, prices, timing boundaries or attribution remain unknown. The bundled recorder supports modern Codex request records and OCR aggregates; other sources and incomplete capture remain explicitly unavailable. See [recorder operations](ledger-operations.md).

After the whole piece reaches its endpoint, produce a durable close report containing the delivered behavior and how to try it; PRs and exact integration revisions; acceptance, check and review evidence; significant plan changes and reasons; remaining issues or blocked actions; time/usage/cost with coverage; and evidence-backed process improvements. Open its readable preview and link the editable source. This report is the human's review entry point, not fabricated user acceptance.

Prepare the factual report and retrospective without a new pre-merge choice in autonomous mode. Propose changes to shared guidance, tools or process for the user's end-of-piece review unless existing scope already authorizes them. After a merge, a resulting code/guidance change needs its own normal delivery path; do not rewrite the completed PR or retroactively alter its evidence. Preserve the run through cleanup and any follow-up.

## Pilot status

This is the intended sequence for task-driver, code-review handoffs and task-retro; reconcile existing skill definitions before claiming full lifecycle support. No live product PR was created or merged while authoring it. The pilot must verify selected review coverage, real approval/merge controls, combined behavior, compaction recovery and final measurement coverage. A repository can select a guided delivery authority policy; post-merge retro remains the normal whole-piece final step.
