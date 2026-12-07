# Recorder operations

Use the scripts relative to the **absolute installed task-driver directory** retained at invocation. Run measurements belong in the main checkout's ignored `factory/work/<TASK>/runs/<RUN>/`, outside disposable task worktrees. `uv run` resolves the script's declared Python dependencies; it does not change the project's dependencies. If unavailable, use a suitable Python environment with those dependencies or record collection as unavailable.

## Initialize once and resume

The examples use `SKILL_DIR`, `RUN_DIR`, `REPO_DIR`, `TASK_ID` and `RUN_ID` as task-specific shell variables set to those actual values. Do not initialize again after compaction or a resumed chat.

```sh
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" init \
  --task-id "$TASK_ID" --run-id "$RUN_ID" --repository "$REPO_DIR" \
  --thread-id "$CODEX_THREAD_ID" --endpoint merged_epic
```

Start collection at the observed boundary. Backfill an earlier start only from a reliable timestamp and disclose any missing earlier phase events. The native current thread ID is available in `CODEX_THREAD_ID`; locate its runtime path through supported thread metadata. Do not scan unrelated transcripts. An existing historical bundle without this database is preserved; use a new run rather than silently rewriting it.

Record effective skill/source revisions, approved spec snapshot, delivery authority and policy in `evidence_recorded` events and progress. Use `--details` JSON for these references; identifiers have typed envelope fields. Use `ci_run_id` for CI identity, never overload `run` or `run_id` with a numeric forge ID.

## Record work as it happens

```sh
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" event \
  --type phase_started --phase-id slice-1-implement-1 --slice-id slice-1 \
  --thread-id "$CODEX_THREAD_ID" --details '{"phase":"implementation"}'
# Implement and verify the assigned slice.
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" event \
  --type phase_ended --phase-id slice-1-implement-1 --slice-id slice-1
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" import-codex \
  --source "$RUNTIME_LOG"
```

Use unique visit IDs for planning, implementation, each review/repair, integration, final verification, retro and cleanup. End one visit and start the next at the observed transition, before beginning its work; do not leave an implementation visit open across a long interruption or silently allocate unknown time to review. When a run is deferred or blocked, record its actual state/reason and explicit waits; a stale running export is not evidence the agent is active. Keep one run across all sequential slices. Visits are explicit intervals, not elapsed time inferred from prose. Without `--phase-id` on import, usage is attributed only when its response-completion timestamp falls in exactly one matching-thread visit; boundaries are half-open `[start,end)`. Requests spanning a boundary may not belong entirely to that phase. Ambiguous usage remains unassigned. Avoid re-importing a request with a different explicit attribution.

Use `plan_updated`, `review_started`, `review_completed`, `repair_completed`, `integration_verified`, `approval_recorded` and `evidence_recorded` for scoped outcomes, stable IDs, revisions and report pointers. Store finding dispositions in the review report and link it. Record actual observed waits with `wait_started`/`wait_ended` and the same `details.wait_id`; their union is reported without inferring active reasoning time. Use `status` for blocked/paused state with a concrete reason. A nonterminal report refresh preserves that state.

Register an explicitly associated reviewer or resumed main thread before importing its separate native source:

```sh
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" register-session \
  --thread-id "$REVIEW_THREAD_ID" --parent-thread-id "$CODEX_THREAD_ID" --role reviewer
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" import-codex --source "$REVIEW_RUNTIME_LOG"
```

Register available reviewer sources at dispatch/completion before final reporting. If their runtime source is unavailable, record that gap explicitly rather than implying the main thread covers their usage. Thread linkage does not infer per-ticket allocation. Codex import uses stable response IDs and per-response `usage`; cumulative session/display counters are not added. Re-importing or copying a log does not add its requests again. Incomplete final JSON is retryable; a changed imported request or malformed middle record requires reconciliation. Older sources lacking per-response records remain explicitly unmeasured.

## External OCR reviews

Run only the configured reviewer with the user's settings. Retain a review phase and the actual output path. Import the completed report, not its group totals as additional usage:

```sh
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" import-ocr \
  --source "$OCR_RESULT" --phase-id slice-1-project-review-1 --slice-id slice-1
```

A supported review wrapper may supply review start/effort in a sibling `review-meta.json`. Otherwise provide an explicit observed `--at` timestamp; do not infer start from file modification time. A later aggregate for the same OCR session supersedes the earlier version without adding it again; a stale/regressing aggregate is rejected for reconciliation. Preserve source input/cache semantics and failed-call coverage as unknown when undocumented. Actual model/provider come from the result, reasoning effort only when reported. Hosted review usage without a supported source stays unavailable.

## Checkpoint and continuation

Refresh the concise [current cursor](progress.md), supported imports and relevant reports at a logical boundary. The default operation only saves its path/hash and returns to the active turn; it does not contact the daemon, end a phase, reset usage or clear context:

```sh
uv run "$SKILL_DIR/scripts/compact_context.py" --run-dir "$RUN_DIR" \
  --request-id slice-1-boundary checkpoint --checkpoint "$PROGRESS_FILE"
# Continue the next authorized step in this same turn.
```

Use a fresh boundary ID after the checkpoint changes; repeating an unchanged saved boundary is idempotent. The calling thread must own the open run. The host's normal context handling remains active. No request is recorded as compacted or automatically resumed merely because a checkpoint was saved.

Forced automatic compaction needs tested compact-and-resume support for the exact host/version, as specified in [work breakdown](work-breakdown.md). The current Codex helper does not provide that continuation capability. Its `thread/compact/start` protocol can replace/end the active turn. The following is only for an explicitly requested manual compaction, with that consequence understood; it is not the default slice-boundary command:

```sh
uv run "$SKILL_DIR/scripts/compact_context.py" --run-dir "$RUN_DIR" \
  --request-id manual-compact-1 request --checkpoint "$PROGRESS_FILE" --allow-turn-end
# When execution resumes, confirm native completion in the same thread:
uv run "$SKILL_DIR/scripts/compact_context.py" --run-dir "$RUN_DIR" \
  --request-id manual-compact-1 confirm --source "$RUNTIME_LOG"
```

`request` without the manual acknowledgement fails before opening a client or writing request evidence. An accepted request is still pending. `confirm` requires a new same-thread native `compacted` record after the saved source/time boundary and deduplicates it; this proves compaction, not automatic continuation. Reconcile pending/ambiguous requests before retrying. Keep the same run/session and import exposed compaction usage once through normal per-response records; cumulative/display snapshots are not another request.

## Report, validate and close

```sh
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" report
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" validate
# After every planned delivery is merged, combined verification, retro and safe cleanup:
uv run "$SKILL_DIR/scripts/task_ledger.py" --run-dir "$RUN_DIR" close \
  --status complete --evidence "$CLOSE_REPORT"
```

Close phase visits and explicit waits first. Abandoned work uses `--status abandoned` with its actual evidence. Refresh imports at review completion, merge, before retro analysis and after cleanup; capture only timestamps inside the run's cutoff after close. The current/in-flight response may arrive later; disclose the cutoff instead of claiming final billing completeness. `report` rebuilds interrupted exports; `validate` checks schema, identity and export integrity. Never hand-edit derived JSON/Markdown to fix measurements.

`ledger.sqlite3` is authoritative. Retain it and source references; `run.json`, `workflow.jsonl`, `usage.jsonl`, `summary.json`, `summary.md` and `export-manifest.json` are reproducible views. The schema fixes typed IDs, UTC timestamps, nullable counters and source semantics; SQLite serializes imports and retains correction history. Keep old pilot bundles unchanged. Storage is local and ignored, not team backup or cross-machine sync.

## Pricing and coverage

No price/model is hardcoded. By default all cost is unpriced. `init --pricing-file` accepts a verified snapshot shaped by the schema's `pricing` definition: currency, source, `as_of`, and model/provider rates per million for uncached input, cache read and output, plus cache inclusion semantics. Preserve that snapshot for historical estimates. Unsupported cache writes or missing counters remain unpriced. Reasoning tokens included in output are not charged again. Priced subtotals disclose unpriced records and are API-equivalent token estimates, not subscription spend or invoices.

The first adapters cover modern Codex and OCR only. Claude/other runtime formats need a verified adapter; keep workflow events and unknown usage until one exists. There is no background watcher: the driver invokes collection at the boundaries above. Phase time is wall time, active reasoning remains unknown, and source coverage never implies every provider call or bill has been captured.
