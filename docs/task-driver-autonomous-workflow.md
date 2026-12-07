# Task-driver: driving an epic

One task-driver owns the whole epic. We agree the outcome and spec first; the goal is autonomous delivery followed by your review of the finished piece.

```mermaid
flowchart LR
    A[Gather context] --> B[Draft spec and plan]
    B --> C[Agree scope]
    C --> D[Same-chat sequential execution]
    D --> E[Review and deliver]
    E --> F[All merged: verify whole epic]
    F --> G[One retro and cleanup]
    G --> H[Your final review]
```

1. **Gather context.** Read the epic, discussions, repository instructions, relevant code and existing decisions. Ask about gaps that matter.
2. **Draft the spec and plan.** Capture the intended behavior and tests. Divide the work into verifiable slices, with dependencies and small, coherent PR/review ranges suited to the configured reviewer, inside the same spec.
3. **Execute.** Implement logical tasks sequentially in the same chat. After each task, refresh the short current checkpoint with evidence links and the next action, then continue. Use the host's normal context handling; force compaction only with verified automatic continuation. A written summary alone does not clear context.
4. **Adapt.** Update the remaining plan as implementation teaches us more. Changes to agreed behavior or scope come back to you.
5. **Deliver.** Run automated reviews, using the repository's configured local/PR review process, fix findings and integrate under the agreed repository policy. Then verify the whole epic and present its final walkthrough and retrospective.

```mermaid
flowchart LR
    A[Next ready slice] --> B[Implement and verify]
    B --> R[Review and merge at delivery boundary]
    R --> C[Checkpoint, update plan and continue]
    C -- More work --> A
```

**Review scope:** keep each PR focused on one coherent behavior and its necessary tests. Preview the actual review range; many small commits against the same base can still be a large review. Pass the relevant acceptance criteria, approved decisions, repository constraints and testing evidence through that reviewer's supported inputs. Run review at delivery boundaries rather than after every tiny edit.

**Ledger throughout:** link the epic, same-chat task phases and reviewers; retain observed time, models, usage, cost basis, retries and outcomes. The driver imports modern Codex requests and OCR aggregates at workflow boundaries; records are validated and deduplicated. Missing counters, unsupported sources and unverified prices remain unknown.

**Local history:** keep plans, checkpoints, reviews and ledgers in `<main checkout>/factory/work/<task-id>/`, ignored by Git and retained after worktree cleanup. Shared repository instructions live in committed `factory/agent-factory.md`.

**Current status:** the pilot validated real native compaction but exposed that manual requests can end the active turn. The default now checkpoints and continues; forced automatic compact-and-resume remains unverified. Codex/OCR accounting and recovery have isolated tests; the complete autonomous delivery path still needs a live pilot. Required approvals and real blockers remain applicable.
