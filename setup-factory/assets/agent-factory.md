# Agents Factory

Status: draft. Replace the prompts below with discovered facts and maintainer-agreed choices. Unresolved proposals grant no new authority.

## Activation

This profile applies only after the user invokes a Factory skill, or an explicitly invoked skill deliberately delegates the corresponding Factory stage. The invoked skill resolves `<repository-root>/factory/agent-factory.md` directly. Repository presence, root working directory and discovery links do not activate it. General project instructions and forge controls still apply; this profile does not govern other agents' sessions or authorize additional lifecycle stages.

## Context sources

- Requirements and discussions: <locations and supported access routes>.
- Tracker: <system and permitted operations, or explicitly none>.
- Domain language and decisions: <owning guides>.

## Architecture and patterns

Read [the architecture overview](architecture.md) for system structure and boundaries. Read applicable scoped instructions and the guides linked there for the area being changed. Keep detailed patterns near their code.

## Execution

- Workspace/base/branch conventions and dependency setup: <owning instructions>.
- Skills: <supported personal installation/discovery instructions; keep portable bodies in their source>.
- One approved spec and adaptive work breakdown; sequential execution in one chat. Keep a concise current checkpoint and continue under normal host context handling. Force boundary compaction only when same-thread automatic resumption is verified; manual compaction is a separate explicit action.

## Verification

- Relevant local test/check commands and CI requirements: <owning guides>.
- Browser/integration verification and prerequisites where applicable: <guides>.

## Code review

- First: personal code-review's independent Standards/Spec baseline against the approved spec and exact delivery range.
- Then: <repository review adapter/procedure, selected tools and input/brief requirements>.
- Required/advisory reviewers and completion evidence: <agreed choices>.
- Retry limit and failure behavior: <existing documented policy or explicit gap; no invented waiver>.
- Keep review-branch and review-pr-comments separately available when provided. A completed baseline is handed to the project stage rather than rerun.

## Delivery and human involvement

- PR workflow, merge strategy, CI and required approvals: <owning guides>.
- Endpoint and standing authority: <reviewed PR or authorized integration; applicable limits>.
- Human checkpoints: <spec/test-seam approval, material scope decisions and any required approvals>.
- After all authorized deliveries: verify the combined outcome, run one final retro and safe cleanup, and present the finished piece for human review. Improvements discovered afterwards are follow-up proposals.

## Work records and closure

Keep local plans/specs, progress, review reports and `runs/<run-id>/` measurements under `<main checkout>/factory/work/<task-id>/`. Root `.gitignore` contains `/factory/work/`; shared Factory policy and architecture stay trackable. Reuse the stable absolute work root from task worktrees and resumed sessions.

One run follows the whole task/epic through slices and compaction. Use actual phase/wait boundaries, runtime settings and supported token/cost sources; unknowns remain unknown. Preserve evidence through cleanup. Local storage is not backup or automatic team sharing; export selected evidence only when authorized. Existing historical records retain their recorded paths unless explicitly migrated.
