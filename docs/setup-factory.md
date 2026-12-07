# Setup Factory

## What it does

Establishes repository operating choices in `factory/agent-factory.md`, using existing instructions and a conversation with the maintainer. The profile is read programmatically only after a Factory skill is invoked; ordinary agents keep the project defaults. It links a shared `factory/architecture.md` overview and colocated guides, and configures ignored `factory/work/` records.

## When to reach for it

Use setup-factory for a new consumer or recurring setup gaps. Reuse adequate setup; use optimize-for-agents only when substantial codebase guidance work is needed.

## Common questions

**Does it select tools or grant merge permission?** It records agreed choices and their sources. Unknowns remain explicit; proposals do not override existing requirements or personal settings.

**Does this impose a workflow on everyone?** No. Factory-specific lifecycle/setup/review adaptations stay under `factory/`; root instructions do not require Factory. Installing or discovering the skill is not activation.

**Does every task repeat setup?** No. Task-driver reuses the policy and retained setup evidence.

## It's working if

The driver can find applicable context, architecture, tests, reviews and delivery requirements without repeated setup questions; local records stay ignored and survive cleanup. Verify discovery and an actual task separately from document configuration.
