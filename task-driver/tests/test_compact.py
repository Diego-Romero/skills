"""Native request acceptance and observed completion are separate durable states."""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import compact_context as compact
import task_ledger as ledger


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.run = self.root / 'run'
        self.checkpoint = self.root / 'progress.md'
        self.checkpoint.write_text('Approved spec: spec.md. Completed slice A; next: verify slice B.')
        self.source = self.root / 'runtime.jsonl'
        self.source.write_text(json.dumps({'type': 'session_meta', 'payload': {'id': 'main'}}) + '\n')
        ledger.initialize(self.run, 'task', 'run', Path(__file__).resolve().parents[2], 'main', '2026-01-01T00:00:00Z')
        source = self.source
        class Client:
            version = 'test'
            calls = []
            def call(self, method, params):
                self.calls.append(method)
                if method == 'thread/read':
                    return {'thread': {'id': 'main', 'path': str(source)}}
                return {}
            def close(self): pass
        self.client = Client
        self.env = patch.dict(os.environ, {'CODEX_THREAD_ID': 'main'})
        self.env.start()

    def manual_request(self, *args):
        return compact.request(*args, allow_turn_end=True)

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_accepted_request_stays_pending_until_native_completion(self):
        result = self.manual_request(self.run, 'boundary-a', self.checkpoint, 'main', self.client)
        self.assertFalse(result['confirmed'])
        self.assertFalse(compact.confirm(self.run, 'boundary-a', self.source)['confirmed'])
        stamp = ledger.now()
        with self.source.open('a') as f:
            f.write(json.dumps({'type': 'compacted', 'timestamp': stamp, 'payload': {'compaction_response_id': 'response-c'}}) + '\n')
        result = compact.confirm(self.run, 'boundary-a', self.source)
        self.assertTrue(result['confirmed'])
        self.assertTrue(compact.confirm(self.run, 'boundary-a', self.source)['confirmed'])
        with ledger.database(self.run) as db:
            events = ledger.rows(db, 'events')
        self.assertEqual(sum(e['event_type'] == 'compaction_confirmed' for e in events), 1)
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_cannot_compact_another_thread_or_repeat_request(self):
        with self.assertRaisesRegex(ValueError, 'calling'):
            self.manual_request(self.run, 'a', self.checkpoint, 'other', self.client)
        self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)
        with self.assertRaisesRegex(ValueError, 'already saved'):
            self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)

    def test_sequential_completions_without_response_ids_are_distinct(self):
        for request_id in ('a', 'b'):
            self.manual_request(self.run, request_id, self.checkpoint, 'main', self.client)
            with self.source.open('a') as handle:
                handle.write(json.dumps({'type': 'compacted', 'timestamp': ledger.now(), 'payload': {}}) + '\n')
            self.assertTrue(compact.confirm(self.run, request_id, self.source)['confirmed'])
            self.assertTrue(compact.confirm(self.run, request_id, self.source)['confirmed'])
        with ledger.database(self.run) as db:
            events = ledger.rows(db, 'events')
        self.assertEqual(sum(e['event_type'] == 'compaction_confirmed' for e in events), 2)
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_missing_checkpoint_prevents_native_operation(self):
        self.checkpoint.unlink()
        with self.assertRaisesRegex(ValueError, 'checkpoint'):
            self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)
        self.assertEqual(self.client.calls, [])

    def test_unrelated_source_cannot_confirm_a_compaction(self):
        self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)
        self.source.write_text(json.dumps({'type': 'session_meta', 'payload': {'id': 'other'}}) + '\n')
        with self.assertRaisesRegex(ValueError, 'another thread'):
            compact.confirm(self.run, 'a', self.source)

    def test_pending_request_prevents_another_compaction_on_same_thread(self):
        self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)
        with self.assertRaisesRegex(ValueError, 'pending compaction'):
            self.manual_request(self.run, 'b', self.checkpoint, 'main', self.client)
        self.assertEqual(self.client.calls.count('thread/compact/start'), 1)

    def test_explicit_native_rejection_is_failed_not_pending(self):
        class Rejected(self.client):
            def call(self, method, params):
                if method == 'thread/compact/start':
                    raise compact.NativeRejected('native request rejected (-32601)')
                return super().call(method, params)
        with self.assertRaises(compact.NativeRejected):
            self.manual_request(self.run, 'rejected', self.checkpoint, 'main', Rejected)
        self.assertEqual(compact.confirm(self.run, 'rejected', self.source)['status'], 'failed')
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_unguarded_request_cannot_dispatch_or_record_a_native_operation(self):
        with self.assertRaisesRegex(ValueError, 'end the active turn'):
            compact.request(self.run, 'automatic', self.checkpoint, 'main', self.client)
        self.assertEqual(self.client.calls, [])
        self.assertIsNone(compact.current_request(self.run, 'automatic'))
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_default_checkpoint_returns_to_the_next_step_without_native_calls(self):
        with patch.object(compact.subprocess, 'run', side_effect=AssertionError('must not contact a host')):
            result = compact.checkpoint(self.run, 'a', self.checkpoint, 'main')
        self.assertEqual(result['status'], 'checkpoint_only')
        self.assertTrue(result['continue_work'])
        self.assertFalse(result['compaction_requested'])
        self.assertFalse(result['automatic_resume_verified'])
        marker = self.root / 'next-step.txt'
        marker.write_text('next authorized step executed after checkpoint')
        self.assertTrue(marker.is_file())
        with ledger.database(self.run) as db:
            events = ledger.rows(db, 'events')
        self.assertEqual(sum(e['event_type'] == 'checkpoint_saved' for e in events), 1)
        self.assertFalse(any(e['event_type'].startswith('compaction_') for e in events))
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_repeated_checkpoint_is_idempotent_but_changed_evidence_needs_new_id(self):
        first = compact.checkpoint(self.run, 'a', self.checkpoint, 'main')
        self.assertEqual(compact.checkpoint(self.run, 'a', self.checkpoint, 'main'), first)
        self.checkpoint.write_text('Updated cursor: completed B; next C.')
        with self.assertRaisesRegex(ValueError, 'different evidence'):
            compact.checkpoint(self.run, 'a', self.checkpoint, 'main')
        second = compact.checkpoint(self.run, 'b', self.checkpoint, 'main')
        self.assertNotEqual(first['checkpoint']['sha256'], second['checkpoint']['sha256'])
        self.assertTrue(ledger.validate_directory(self.run)['valid'])

    def test_checkpoint_cannot_write_for_another_thread_or_closed_run(self):
        with self.assertRaisesRegex(ValueError, 'calling'):
            compact.checkpoint(self.run, 'a', self.checkpoint, 'other')
        with ledger.database(self.run) as db:
            run = ledger.run_record(db)
            run.update(status='complete', ended_at=ledger.now())
            ledger.put_state(db, 'run', run)
        with self.assertRaisesRegex(ValueError, 'closed run'):
            compact.checkpoint(self.run, 'b', self.checkpoint, 'main')

    def test_native_completion_followed_by_task_complete_is_not_automatic_resume(self):
        self.manual_request(self.run, 'a', self.checkpoint, 'main', self.client)
        with self.source.open('a') as handle:
            handle.write(json.dumps({'type': 'compacted', 'timestamp': ledger.now(), 'payload': {}}) + '\n')
            handle.write(json.dumps({'type': 'event_msg', 'timestamp': ledger.now(), 'payload': {'type': 'task_complete'}}) + '\n')
        result = compact.confirm(self.run, 'a', self.source)
        self.assertTrue(result['confirmed'])
        self.assertFalse(result['automatic_resume_verified'])


if __name__ == '__main__':
    unittest.main()
