"""Exercise accounting and recovery outcomes with isolated measurement evidence."""

import concurrent.futures
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import task_ledger as ledger

START = "2026-01-01T00:00:00Z"


def at(second):
    return f"2026-01-01T00:00:{second:02d}Z"


def request(response, second, count=100, thread="main", cached=0):
    return {"timestamp": at(second), "type": "token_usage_record", "payload": {
        "thread_id": thread, "session_id": "shared-session", "turn_id": "turn",
        "response_id": response, "usage": {"input_tokens": count, "cached_input_tokens": cached,
        "cache_write_input_tokens": 0, "output_tokens": 10, "reasoning_output_tokens": 3, "total_tokens": count + 10},
        "thread_token_usage": {"total_tokens": 999999}}}


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.run = self.root / "run"
        self.repo = Path(__file__).resolve().parents[2]
        ledger.initialize(self.run, "task", "run", self.repo, "main", START)

    def tearDown(self):
        self.tmp.cleanup()

    def source(self, records, name="runtime.jsonl"):
        path = self.root / name
        header = [{"type": "session_meta", "payload": {"id": "main", "model_provider": "test-provider"}},
                  {"type": "turn_context", "payload": {"model": "test-model", "effort": "medium"}}]
        path.write_text("".join(json.dumps(r) + "\n" for r in header + records))
        return path

    def event(self, kind, second, **kwargs):
        with ledger.database(self.run) as db:
            return ledger.add_event(db, kind, at=at(second), **kwargs)

    def result(self, second=30):
        with ledger.database(self.run) as db:
            return ledger.summary(db, at(second))

    def review(self, count=200, status="complete"):
        p = self.root / "review.json"
        p.write_text(json.dumps({"status": status, "session_id": "ocr-id", "llm": {"provider": "review-provider", "model": "review-model"},
            "summary": {"input_tokens": count, "output_tokens": 20, "total_tokens": count + 20},
            "manifest": {"input": {"resolved_base": "base", "resolved_head": "head"}, "elapsed_ms": 2500}}))
        return p

    def test_request_identity_deduplicates_reimport_and_copied_log(self):
        p = self.source([request("response-1", 1)])
        self.assertEqual(ledger.import_codex(self.run, p), 1)
        self.assertEqual(ledger.import_codex(self.run, p), 0)
        copy = self.root / "copied.jsonl";shutil.copyfile(p, copy)
        self.assertEqual(ledger.import_codex(self.run, copy), 0)
        self.assertEqual(self.result()["by_source"]["codex_request"]["counters"]["total_tokens"], 110)
        self.assertTrue(ledger.validate_directory(self.run)["valid"])

    def test_cumulative_reset_is_not_used_as_additive_usage(self):
        a, b = request("a", 1, 40), request("b", 2, 60)
        a["payload"]["thread_token_usage"]["total_tokens"] = 200
        b["payload"]["thread_token_usage"]["total_tokens"] = 50
        ledger.import_codex(self.run, self.source([a, b]))
        self.assertEqual(self.result()["by_source"]["codex_request"]["counters"]["total_tokens"], 120)

    def test_empty_and_legacy_sources_are_explicitly_unmeasured(self):
        ledger.import_codex(self.run, self.source([]))
        r = self.result();self.assertEqual(r["unique_usage_records"], 0)
        self.assertIsNone(r["priced_subtotals"])
        self.assertTrue(any("no supported" in w for w in r["warnings"]))

    def test_incomplete_runtime_tail_is_retryable(self):
        p = self.source([request("a", 1)])
        with p.open("a") as f:f.write('{"type":')
        self.assertEqual(ledger.import_codex(self.run, p), 1)
        p = self.source([request("a", 1), request("b", 2)])
        self.assertEqual(ledger.import_codex(self.run, p), 1)
        self.assertEqual(self.result()["unique_usage_records"], 2)

    def test_source_rewrite_fails_instead_of_silently_reusing_old_value(self):
        p = self.source([request("a", 1)])
        ledger.import_codex(self.run, p)
        self.source([request("a", 1, 999)])
        with self.assertRaisesRegex(ValueError, "source record changed"):
            ledger.import_codex(self.run, p)
        self.assertEqual(self.result()["unique_usage_records"], 1)

    def test_run_bounds_preserve_closed_status(self):
        p = self.source([request("a", 1), request("b", 4)])
        with ledger.database(self.run) as db:
            run = ledger.run_record(db);run.update(status="complete", ended_at=at(2));ledger.put_state(db, "run", run)
        self.assertEqual(ledger.import_codex(self.run, p), 1)
        self.assertEqual(self.result()["status"], "complete")
        self.assertEqual(self.result()["wall_seconds"], 2)

    def test_same_chat_phases_reconcile_with_unassigned_usage(self):
        self.event("phase_started", 0, phase_id="build", thread_id="main")
        self.event("phase_ended", 2, phase_id="build")
        self.event("phase_started", 2, phase_id="review", thread_id="main")
        self.event("phase_ended", 4, phase_id="review")
        ledger.import_codex(self.run, self.source([request("a", 1), request("b", 3), request("c", 5)]))
        r = self.result();self.assertEqual(r["phases"]["build"]["usage_records"], 1)
        self.assertEqual(r["phases"]["review"]["usage_records"], 1)
        self.assertEqual(r["unattributed_usage_records"], 1)
        self.assertEqual(r["by_session_or_thread"]["main"]["records"], 3)

    def test_overlapping_waits_use_union_not_sum(self):
        self.event("wait_started", 1, details={"wait_id": "CI"})
        self.event("wait_started", 3, details={"wait_id": "review"})
        self.event("wait_ended", 5, details={"wait_id": "CI"})
        self.event("wait_ended", 7, details={"wait_id": "review"})
        r = self.result();self.assertEqual(r["recorded_wait_union_seconds"], 6)
        self.assertIsNone(r["active_reasoning_seconds"])

    def test_child_thread_is_explicit_and_request_ids_are_not_added_twice(self):
        with ledger.database(self.run) as db:
            sessions = ledger.get_state(db, "sessions");sessions["child"] = {"parent_thread_id": "main", "role": "reviewer"};ledger.put_state(db, "sessions", sessions)
        ledger.import_codex(self.run, self.source([request("main-response", 1)]))
        ledger.import_codex(self.run, self.source([request("child-response", 2, thread="child")], "child.jsonl"))
        r = self.result();self.assertEqual(r["unique_usage_records"], 2)
        self.assertEqual(len(r["by_session_or_thread"]), 2)

    def test_ocr_aggregate_supersedes_instead_of_adding_again(self):
        self.event("phase_started", 0, phase_id="review")
        p = self.review(200, "partial")
        self.assertEqual(ledger.import_ocr(self.run, p, "review", at=at(1)), 1)
        self.assertEqual(ledger.import_ocr(self.run, p, "review", at=at(1)), 0)
        self.review(300)
        self.assertEqual(ledger.import_ocr(self.run, p, "review", at=at(2)), 1)
        r = self.result();self.assertEqual(r["unique_usage_records"], 1)
        self.assertEqual(r["usage_observations_including_superseded"], 2)
        self.assertEqual(r["by_source"]["ocr_aggregate"]["counters"]["total_tokens"], 320)
        self.assertIsNone(r["priced_subtotals"])

    def test_schema_rejects_wrong_id_types_and_naive_timestamps(self):
        with ledger.database(self.run) as db:record = ledger.run_record(db)
        record["run_id"] = 123
        with self.assertRaises(ValueError):ledger.validate_record(record)
        record["run_id"] = "run";record["started_at"] = "2026-01-01T00:00:00"
        with self.assertRaises(ValueError):ledger.validate_record(record)
        with self.assertRaisesRegex(ValueError, "ci_run_id"):
            self.event("evidence_recorded", 1, details={"run": 123})

    def test_database_recovers_interrupted_exports(self):
        ledger.import_codex(self.run, self.source([request("a", 1)]))
        (self.run / "usage.jsonl").write_text('{"broken":')
        with self.assertRaises(ValueError):ledger.validate_directory(self.run)
        ledger.export(self.run)
        self.assertTrue(ledger.validate_directory(self.run)["valid"])
        self.event("evidence_recorded", 2)
        with self.assertRaisesRegex(ValueError, "database changed"):
            ledger.validate_directory(self.run)

    def test_two_importers_are_transactional(self):
        p = self.source([request("a", 1)])
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: ledger.import_codex(self.run, p), range(2)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(self.result()["unique_usage_records"], 1)
        self.assertTrue(ledger.validate_directory(self.run)["valid"])

    def test_verified_price_snapshot_does_not_double_charge_cache_or_reasoning(self):
        with ledger.database(self.run) as db:
            run = ledger.run_record(db);run["pricing_snapshot"] = {"currency": "USD", "source": "test-rate-fixture", "as_of": START,
                "models": [{"provider": "test-provider", "model": "test-model", "input_per_million": "1", "cache_read_per_million": "0.1", "output_per_million": "2", "cache_read_semantics": "included_in_input"}]};ledger.put_state(db, "run", run)
        ledger.import_codex(self.run, self.source([request("a", 1, cached=80)]))
        r = self.result();self.assertEqual(r["priced_subtotals"]["USD"], "0.000048")
        self.assertEqual(r["priced_records"], 1)

    def test_inconsistent_request_counters_are_rejected_atomically(self):
        broken = request("bad", 1)
        broken["payload"]["usage"]["cached_input_tokens"] = 200
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            ledger.import_codex(self.run, self.source([request("valid", 1), broken]))
        self.assertEqual(self.result()["unique_usage_records"], 0)

    def test_stale_ocr_does_not_replace_terminal_totals(self):
        self.event("phase_started", 0, phase_id="review")
        ledger.import_ocr(self.run, self.review(500), "review", at=at(20))
        with self.assertRaisesRegex(ValueError, "regressed"):
            ledger.import_ocr(self.run, self.review(200, "partial"), "review", at=at(10))
        self.assertEqual(self.result()["by_source"]["ocr_aggregate"]["counters"]["total_tokens"], 520)

    def test_phase_boundary_is_half_open_for_all_import_routes(self):
        self.event("phase_started", 0, phase_id="a")
        self.event("phase_ended", 10, phase_id="a")
        self.event("phase_started", 10, phase_id="b")
        self.event("phase_ended", 20, phase_id="b")
        source = self.source([request("boundary", 10)])
        self.assertEqual(ledger.import_codex(self.run, source, "a"), 0)
        self.assertEqual(ledger.import_codex(self.run, source, "b"), 1)
        self.assertEqual(self.result()["phases"]["b"]["usage_records"], 1)

    def test_future_event_does_not_commit_unreportable_state(self):
        from datetime import datetime, timedelta, timezone
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "future"):
            with ledger.database(self.run) as db:
                ledger.add_event(db, "phase_started", at=future, phase_id="future")
        ledger.export(self.run)
        self.assertTrue(ledger.validate_directory(self.run)["valid"])
        self.assertEqual(self.result()["open_phase_visits"], [])

    def test_copied_native_compaction_is_one_observation(self):
        record = {"type": "compacted", "timestamp": at(2), "payload": {"compaction_response_id": "compact-a"}}
        source = self.source([request("a", 1), record])
        ledger.import_codex(self.run, source)
        copy = self.root / "copy.jsonl";shutil.copyfile(source, copy)
        ledger.import_codex(self.run, copy)
        with ledger.database(self.run) as db:
            observed = [e for e in ledger.rows(db, "events") if e["details"].get("kind") == "runtime_compaction_observed"]
        self.assertEqual(len(observed), 1)


if __name__ == "__main__":
    unittest.main()
