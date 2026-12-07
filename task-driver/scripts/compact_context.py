#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema>=4.20,<5", "websocket-client>=1.8,<2"]
# ///
"""Save a checkpoint without ending the turn; explicitly requested manual compaction is separate."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import websocket

import task_ledger as ledger
from ledger_sources import codex_records, utc


class NativeRejected(ValueError):
    """A definite protocol rejection, distinct from an ambiguous transport failure."""


class Daemon:
    def __init__(self):
        result = subprocess.run(["codex", "app-server", "daemon", "version"], capture_output=True, text=True, timeout=10)
        if result.returncode:
            raise ValueError("existing Codex daemon unavailable; no server was started")
        info = json.loads(result.stdout)
        self.version = info.get("appServerVersion")
        endpoint = info.get("socketPath")
        if info.get("status") != "running" or not endpoint:
            raise ValueError("existing Codex daemon has no running control socket")
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            sock.connect(endpoint)
            self.ws = websocket.create_connection("ws://localhost/", socket=sock, timeout=10)
        except BaseException:
            sock.close()
            raise
        self.sequence = 0
        self.call("initialize", {"clientInfo": {"name": "task-driver-compaction", "version": "1"}, "capabilities": {"experimentalApi": True}})
        self.ws.send(json.dumps({"method": "initialized", "params": {}}))

    def call(self, method, params):
        self.sequence += 1
        identity = self.sequence
        self.ws.send(json.dumps({"id": identity, "method": method, "params": params}))
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            response = json.loads(self.ws.recv())
            if response.get("id") == identity:
                if response.get("error"):
                    raise NativeRejected(f"native request rejected ({response['error'].get('code', 'unknown')})")
                return response.get("result")
        raise TimeoutError("native request receipt not observed")

    def close(self):
        self.ws.close()


def current_request(directory, request_id):
    with ledger.database(directory) as db:
        return next((e for e in ledger.rows(db, "events") if e["event_id"] == "compact:" + request_id), None)


def confirm(directory, request_id, source):
    request = current_request(directory, request_id)
    if not request:
        raise ValueError("no saved compaction request; cannot infer one from runtime history")
    with ledger.database(directory) as db:
        if any(e["event_type"] == "compaction_failed" and e["details"].get("request_id") == request_id for e in ledger.rows(db, "events")):
            return {"status": "failed", "request_id": request_id, "confirmed": False}
    # Verify the source belongs to the requested thread before reading its compaction evidence.
    with Path(source).open() as handle:
        header = json.loads(handle.readline())
    if header.get("type") != "session_meta" or header.get("payload", {}).get("id") != request["thread_id"]:
        raise ValueError("runtime source belongs to another thread")
    _, _, observed = codex_records(source)
    latest = next((item for item in observed if utc(item["timestamp"]) >= utc(request["timestamp"])
                   and item["source_line"] > request["details"]["source_line_before"]), None)
    if not latest:
        return {"status": "requested", "request_id": request_id, "confirmed": False}
    occurrence = (latest.get("source_thread"), latest.get("response_id") or latest["timestamp"])
    with ledger.database(directory) as db:
        if any(e["event_type"] == "compaction_confirmed"
               and (e["details"].get("source_thread"), e["details"].get("response_id") or e["details"].get("timestamp")) == occurrence
               and e["details"].get("request_id") != request_id for e in ledger.rows(db, "events")):
            raise ValueError("native completion is already associated with another request")
        ledger.add_event(db, "compaction_confirmed", at=latest["timestamp"], event_id="compact-confirmed:" + request_id,
                         thread_id=request["thread_id"], details={"request_id": request_id, "source": str(Path(source).resolve()),
                         "basis": "new native compacted record in the same thread after the saved request", **latest})
    ledger.import_codex(directory, source)
    return {"status": "confirmed", "request_id": request_id, "confirmed": True,
            "automatic_resume_verified": False, "evidence": latest}


def checkpoint_context(directory, checkpoint, thread_id):
    if not thread_id or thread_id != os.environ.get("CODEX_THREAD_ID"):
        raise ValueError("only the calling CODEX_THREAD_ID can own this boundary")
    with ledger.database(directory) as db:
        run = ledger.run_record(db)
    if thread_id != run["primary_thread_id"]:
        raise ValueError("calling thread does not own this run")
    if run["status"] in ledger.TERMINAL:
        raise ValueError("cannot checkpoint or compact a closed run")
    checkpoint = Path(checkpoint).resolve()
    if not checkpoint.is_file() or not checkpoint.read_text().strip():
        raise ValueError("save a nonempty recovery checkpoint before recording the boundary")
    return checkpoint


def save_checkpoint(db, request_id, checkpoint, thread_id):
    details = {"path": str(checkpoint), "sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest()}
    identity = "checkpoint:" + request_id
    existing = next((e for e in ledger.rows(db, "events") if e["event_id"] == identity), None)
    if existing:
        if existing["details"] != details or existing["thread_id"] != thread_id:
            raise ValueError("checkpoint boundary already saved with different evidence; use a new boundary ID")
        return existing
    return ledger.add_event(db, "checkpoint_saved", event_id=identity, thread_id=thread_id, details=details)


def checkpoint(directory, request_id, checkpoint_path, thread_id):
    """Default boundary operation: persist evidence and let this turn continue."""
    path = checkpoint_context(directory, checkpoint_path, thread_id)
    with ledger.database(directory) as db:
        saved = save_checkpoint(db, request_id, path, thread_id)
    ledger.export(directory)
    return {"status": "checkpoint_only", "request_id": request_id, "checkpoint": saved["details"],
            "compaction_requested": False, "automatic_resume_verified": False, "continue_work": True,
            "next_action": "Continue the next authorized step in this turn; use the host's normal context handling."}


def request(directory, request_id, checkpoint, thread_id, client_factory=Daemon, *, allow_turn_end=False):
    if not allow_turn_end:
        raise ValueError("native compaction can end the active turn without resuming work; use checkpoint, "
                         "or --allow-turn-end only for explicitly requested manual compaction")
    checkpoint = checkpoint_context(directory, checkpoint, thread_id)
    if current_request(directory, request_id):
        raise ValueError("request already saved; confirm it instead of submitting again")
    client = client_factory()
    try:
        metadata = client.call("thread/read", {"threadId": thread_id, "includeTurns": False})["thread"]
        if metadata.get("id") != thread_id:
            raise ValueError("daemon returned another thread")
        source = Path(metadata["path"]).resolve()
        with source.open("rb") as handle:
            source_line_before = sum(1 for _ in handle)
        with ledger.database(directory) as db:
            events = ledger.rows(db, "events")
            settled = {e["details"].get("request_id") for e in events if e["event_type"] in {"compaction_confirmed", "compaction_failed"}}
            if any(e["event_type"] == "compaction_requested" and e["thread_id"] == thread_id
                   and e["details"].get("request_id") not in settled for e in events):
                raise ValueError("thread already has a pending compaction; confirm or reconcile it first")
            save_checkpoint(db, request_id, checkpoint, thread_id)
            ledger.add_event(db, "compaction_requested", event_id="compact:" + request_id, thread_id=thread_id,
                             details={"request_id": request_id, "checkpoint": str(checkpoint), "source": str(source),
                                      "source_line_before": source_line_before, "daemon_version": client.version})
        ledger.export(directory)  # durable state before a native operation can end the active turn
        client.call("thread/compact/start", {"threadId": thread_id})
        # Acceptance is deliberately not a completed-compaction event.
        return {"status": "requested", "request_id": request_id, "confirmed": False, "source": str(source)}
    except NativeRejected as error:
        if current_request(directory, request_id):
            with ledger.database(directory) as db:
                ledger.add_event(db, "compaction_failed", event_id="compact-failed:" + request_id, thread_id=thread_id,
                                 details={"request_id": request_id, "basis": "explicit native protocol rejection", "error": str(error)})
            ledger.export(directory)
        raise
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--request-id", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("checkpoint", help="save the boundary without dispatching native compaction")
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--thread-id", default=os.environ.get("CODEX_THREAD_ID"))
    p = sub.add_parser("request")
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--thread-id", default=os.environ.get("CODEX_THREAD_ID"))
    p.add_argument("--allow-turn-end", action="store_true", help="acknowledge an explicitly requested manual compaction may end this turn")
    p = sub.add_parser("confirm")
    p.add_argument("--source", required=True)
    args = parser.parse_args()
    if args.command == "checkpoint":
        result = checkpoint(args.run_dir, args.request_id, args.checkpoint, args.thread_id)
    elif args.command == "request":
        result = request(args.run_dir, args.request_id, args.checkpoint, args.thread_id, allow_turn_end=args.allow_turn_end)
    else:
        result = confirm(args.run_dir, args.request_id, args.source)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TimeoutError, websocket.WebSocketException, subprocess.SubprocessError) as error:
        print(f"compact: {error}; inspect the saved request before retrying", file=sys.stderr)
        raise SystemExit(2)
