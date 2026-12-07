# Prepare context for a tool reviewer

Use when a selected reviewer has input limits or benefits from focused background context. Discover the current tool's supported inputs, recommended budget and hard cap from its documentation/help, configuration or validated diagnostics. A limit observed in one tool/version is not a universal skill setting.

Use the review tool and existing user/repository configuration selected by the owning workflow. Preserve model/provider, reasoning effort and review depth; do not copy another user's personal settings into the skill or silently switch reviewers. Discover which effective settings the selected tool will actually use and retain them as evidence when observable.

## Keep the approved spec authoritative

Retain the canonical approved spec and its revision/hash. Give the baseline Spec reviewer the full approved content through an accessible snapshot or supported input. A concise tool brief is a derived view for that reviewer, not a new spec or a change to accepted behavior.

Build a brief from the requirements and risks relevant to the selected review. Preserve material acceptance criteria, explicit user decisions that might otherwise look like defects, security/data invariants, exclusions and testing/delivery boundaries. Compress narrative and repeated explanations before removing requirements. Keep must/optional distinctions and disclose any omitted requirements or unreviewed areas.

Retain requirement IDs or source-section references in the brief where useful. Link to the full spec for detail only when that reviewer can actually fetch it. A path outside its checkout, an ignored file or a private issue reference is not access by itself. If only the brief is available, scope that tool's spec coverage accordingly; the independent full-spec review still remains required.

## Assemble and preflight the actual input

Create one concise combined input using the tool's semantics. Determine whether explicit context replaces a default, adds to it, or takes precedence over another flag. Include essential project constraints and task requirements without blindly appending the entire default context and full spec.

Aim for the recommended budget, leaving room for required headers and tool-added material. Measure the complete final payload in the tool's units—characters, bytes or tokens—rather than checking only the spec excerpt or estimating from file size. Use a supported plan/validation mode when it can check acceptance without starting another paid review.

Do not launch with a known oversized payload or truncate it blindly. Shorten it against the source, measure again locally and verify the retained meaning. If material constraints still cannot fit, use a supported attachment/access mechanism or explicitly limited review scope; reconcile a required coverage gap with the caller. An input rejection or size-check failure is not a completed review or a defect finding.

Save the exact input in the durable review bundle. Record the tool/version, input mode, source spec revision/hash, target base/head or patch, recommended/hard limits when known, measured size and units, brief hash, accessible full-source pointer and omissions/coverage. The header can be smaller than this metadata when input space is scarce; keep the complete provenance alongside the file.

Reuse the brief for subsequent rounds while its source and scope remain valid. Refresh it when approved requirements, relevant decisions or review focus change; reconcile target revisions for every invocation. Record actual preparation/rejection/retry events for the ledger, distinguishing local validation failures from launched tool reviews. Do not attribute token use or savings without runtime evidence.

## Keep the actual review range manageable

If the candidate PR or selected comparison is too broad for effective review, divide it into coherent behavior changes with the required tests, contracts and dependency order preserved. Update the execution breakdown and delivery boundaries; do not equate several small commits with several small review ranges. Review each agreed range through the configured process, retain its exact base/head and requirement coverage, and verify the combined behavior. Keep earlier findings and deferred requirements traceable across the split. Adapt the brief to each range rather than sending the entire epic narrative to every review.

## Suggested brief contents

Use only what the selected tool needs, within its budget:

```markdown
# Task review background

Source: <approved spec revision/hash; accessible reference if available>
Target: <base/head or patch identity; can live in adjacent metadata>

Goal and material acceptance criteria:

- <observable requirement, with source ID/section>

Decisions and constraints to preserve:

- <user-approved tradeoff, security invariant, relevant project rule>

Review focus and boundaries:

- <changed behavior and failure modes to inspect>
- <excluded scope, verification status, omitted requirements/access limits>
```

Keep observed results distinct from expected acceptance. Do not turn an implementation's claim or an existing passing test into the definition of what the spec required.
