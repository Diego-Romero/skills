# Task driver

## What it does

Drives a task or epic through context gathering, one approved spec with an adaptive execution breakdown, sequential implementation in the same chat, independent review and authorized PR delivery. After all deliveries are merged and the combined behavior verified, it runs one final task-retro and safe cleanup, then presents the finished piece for human review.

Planning and implementation follow the pinned Matt Pocock procedures. Logical slices are sized for useful review; neither one huge epic PR nor one PR per tiny task is required. Concise checkpoints preserve recovery state. The default boundary command keeps this turn running; the pilot's forced native compaction ended execution. Automatic use needs verified compact-and-resume support, while an explicitly requested manual compaction still needs its own completion receipt.

## When to reach for it

Invoke task-driver explicitly for work you want driven to an agreed endpoint. It accepts a task/epic reference, an existing spec or a description. Limited planning-only or reviewed-PR endpoints remain valid. User/repository settings choose tools and models.

## Common questions

**How is it activated?** Select task-driver explicitly, or deliberately delegate it from another invoked skill. The skill reads `<repository-root>/factory/agent-factory.md` by fixed path. No root instruction hook is required, and other sessions retain the ordinary project workflow. A scoped helper invocation selects only that stage.

**Where is setup?** Read the target repository's `factory/agent-factory.md`, root/scoped instructions and relevant owning guides. Use [setup-factory](setup-factory.md) for missing operating choices rather than repeating setup each task. Shared architecture lives in `factory/architecture.md`; detailed patterns remain near their code.

**What does approval do?** Approval of the concrete spec and test seams immediately starts implementation in scope. Merge requires applicable standing authority and actual review/CI/forge controls; spec approval alone does not grant it.

**How does review work?** The sibling [code-review](code-review.md) coordinator runs Matt's independent Standards/Spec baseline first, then the configured project route, preserving review-branch and review-pr-comments. Scope and reviewed revisions are explicit. Required reviews must complete; bot silence or green CI is not a replacement.

**How do personal skills work in a repo?** Retain the real installed task-driver source directory and load sibling procedures by explicit absolute paths. The repository owns its review adapter and team entrypoints. Do not recursively invoke an ambiguous command or repeat a completed baseline.

**What happens after a status question?** Answer briefly in commentary, then continue ready authorized work toward the same endpoint. Stop for an actual blocker with no independent work, a required user decision, an explicit pause or the verified endpoint—not a passing test batch alone.

**Where are records?** Keep spec/plans, progress, reviews and `runs/<run-id>/` under the main checkout's ignored `factory/work/<task-id>/`. Shared Factory policy and architecture remain committed. Preserve the same work root/run from worktrees and resumed chats, and leave historical bundles at their recorded paths unless explicitly migrating them.

**What does a headless runner need?** Grant writes to the resolved main checkout's `factory/work/` root before launch; access to the task worktree alone may not cover it. Create that ignored directory during authorized setup if needed, then pass Claude Code `--add-dir /absolute/main-checkout/factory/work`. File access does not grant command permissions: also allow the needed read-only Git lookups and the preview-opening action when supported. If access is denied, report the blocked path and retain the canonical record location. A runner without browser access can return a saved HTML preview link, with opening explicitly unverified. See [preflight](../task-driver/references/project-setup.md#check-record-access-and-preview-capability).

**What is measured?** The transactional recorder supports modern Codex requests and OCR aggregates, with deduplicated imports, phase/wait intervals and explicit coverage. Missing counters/prices and unsupported sources stay unknown; wall time is not active reasoning. See [ledger](../task-driver/references/ledger.md) and [recorder operations](../task-driver/references/ledger-operations.md).

## It's working if

Setup choices survive resume, approved work advances without repeated go-aheads, scoped reviews and authorized integrations have exact evidence, combined verification precedes one final retro, and local history survives cleanup. Structural/accounting tests do not establish a complete live epic delivery. These are local development skills, not a published plugin release.
