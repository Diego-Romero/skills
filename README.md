# Skills

The agent skills I use every day. This collection is in beta.

## Install

These are the planned beta install commands. Pick one route per agent.

### Claude Code

```bash
claude plugin marketplace add Diego-Romero/skills
claude plugin install diego-romero-skills@diego-romero
```

### Other supported agents

```bash
npx skills@latest add Diego-Romero/skills
```

## Skills

### [`optimize-for-agents`](optimize-for-agents/SKILL.md)

“Optimise for agents proposal” is one visual page with a file-tree diff, component and testing cards, and interactive reading plans. Its documentation opens in a side panel or a full-page reader, covering the anatomy of the skill and its outputs, shared testing/CI, and proposed guidance checks. See the [report guide](optimize-for-agents/references/proposal.md) for the input format and export commands.

Make repository-specific knowledge easier for coding agents to find. Start a clean, detached worktree from the latest remote main. Establish the repository's purpose and stack, then delegate audits of its instruction structure, building blocks and variants, terminology, and documented decisions. Prepare editable draft files in the target worktree, review their summaries and proposed layout, then refine and activate the agreed guidance.

Use real tasks afterward to check that the links and routes work. Optional before-and-after evals measure factual retrieval and effort on chosen questions.

### [`record-adr`](record-adr/SKILL.md)

Turn an architectural decision you've made into a short record of what you chose, why, and what it means for the codebase.

## User-invoked local development skills

These skills are maintained here and are not yet in the plugin shipping list. Use one personal development installation route:

```bash
bash scripts/link-skills.sh task-driver code-review task-retro setup-factory optimize-for-agents record-adr
```

This creates personal symlinks for Codex and Claude without overwriting existing installations. Resolve reported collisions first. All Factory coordinators resolve to this collection. Installation is not activation: an explicitly invoked skill reads the target repository's `factory/agent-factory.md` directly; ordinary project sessions retain their defaults. Use the qualified collection command reported by the harness, such as `$diego-romero-skills:code-review` in Codex. Keep repository-specific review adapters and branch/comment helpers in their project; remove superseded coordinator copies only when authorized and after verifying discovery. Verify actual discovery in your harness after linking.

- [`setup-factory`](setup-factory/SKILL.md): agree repository context, architecture/testing pointers, review/delivery choices and ignored local records. [Guide](docs/setup-factory.md).
- [`task-driver`](task-driver/SKILL.md): drive tasks and epics through one approved adaptive spec, same-chat sequential execution, review and authorized delivery. [Guide](docs/task-driver.md).
- [`code-review`](code-review/SKILL.md): independent Matt Standards/Spec baseline, then the repository/user route. Preserve project branch/comment entrypoints and repair confirmed in-scope high/medium findings. [Guide](docs/code-review.md).
- [`task-retro`](task-retro/SKILL.md): one post-all-merges retrospective, final report and safe cleanup. [Guide](docs/task-retro.md).

Repository choices live in `factory/agent-factory.md`, the shared architecture overview in `factory/architecture.md`, and local plans/ledgers/recovery evidence in ignored `factory/work/`. Recorder/compaction checks cover supported Codex/OCR data; a complete autonomous delivery and each runtime's discovery still require live verification. Publishing later follows AGENTS.md's packaging requirements.

## Credits

The structure of this repo and much of the thinking come from [mattpocock/skills](https://github.com/mattpocock/skills), especially `writing-for-agents`, `domain-modeling` and `codebase-design`.

## Contributing

Read [SCOPE.md](./SCOPE.md) first. An issue stays open only if it describes something that went wrong in a real run.

## License

MIT
