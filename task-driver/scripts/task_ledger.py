#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema>=4.20,<5"]
# ///
"""Record task evidence transactionally; JSON/Markdown exports are rebuildable views."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
import re
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import uuid

from jsonschema import Draft202012Validator, FormatChecker

from ledger_sources import COUNTERS, codex_records, digest, ocr_record, timestamp, utc

SCHEMA = Path(__file__).resolve().parents[1] / "references/ledger.schema.json"
CHECKER = FormatChecker()
_validator = None
TERMINAL = {"complete", "abandoned"}
EVENTS = {
    "run_started", "status_changed", "phase_started", "phase_ended", "wait_started", "wait_ended",
    "checkpoint_saved", "compaction_requested", "compaction_confirmed", "compaction_failed", "compaction_unavailable",
    "plan_updated", "review_started", "review_completed", "repair_completed", "integration_verified",
    "approval_recorded", "session_registered", "run_closed", "evidence_recorded",
}


def now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_record(record):
    global _validator
    if _validator is None:
        schema = json.loads(SCHEMA.read_text())
        Draft202012Validator.check_schema(schema)
        _validator = Draft202012Validator(schema, format_checker=CHECKER)
    error = next(_validator.iter_errors(record), None)
    if error:
        location = ".".join(map(str, error.absolute_path)) or "record"
        # Avoid echoing arbitrary payloads or credentials in validation errors.
        raise ValueError(f"invalid ledger field: {location} ({error.validator})")
    if record.get("record_type") == "usage" and record["semantics"] == "request_delta":
        c = record["counters"]
        for part, whole in [("cached_input_tokens", "input_tokens"), ("reasoning_output_tokens", "output_tokens")]:
            if c[part] is not None and c[whole] is not None and c[part] > c[whole]:
                raise ValueError(f"inconsistent request counters: {part} exceeds {whole}")
        if all(c[k] is not None for k in ["input_tokens", "output_tokens", "total_tokens"]):
            if c["total_tokens"] != c["input_tokens"] + c["output_tokens"]:
                raise ValueError("inconsistent request total_tokens")


@CHECKER.checks("date-time", raises=ValueError)
def valid_timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
        return False
    utc(value)
    return True


def atomic_write(path, content):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix=".ledger-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def json_text(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


@contextmanager
def database(directory, create=False):
    directory = Path(directory).resolve()
    if create:
        directory.mkdir(parents=True, exist_ok=True)
    db_path = directory / "ledger.sqlite3"
    if not create and not db_path.exists():
        raise ValueError("run has no versioned ledger; initialize a new run rather than rewriting a legacy bundle")
    connection = sqlite3.connect(db_path, timeout=30)
    try:
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        connection.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, data TEXT NOT NULL)")
        connection.execute("CREATE TABLE IF NOT EXISTS usage (id TEXT PRIMARY KEY, record_key TEXT NOT NULL, revision INTEGER NOT NULL, data TEXT NOT NULL, UNIQUE(record_key, revision))")
        connection.execute("CREATE TABLE IF NOT EXISTS positions (path TEXT, line INTEGER, fingerprint TEXT NOT NULL, PRIMARY KEY(path,line))")
        connection.execute("CREATE TABLE IF NOT EXISTS warnings (id TEXT PRIMARY KEY, message TEXT NOT NULL)")
        connection.commit()
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_state(db, key):
    row = db.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
    return json.loads(row[0]) if row else None


def put_state(db, key, value):
    db.execute("INSERT INTO state VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(value, sort_keys=True)))


def run_record(db):
    run = get_state(db, "run")
    if not run:
        raise ValueError("run is not initialized")
    validate_record(run)
    return run


def warn(db, message):
    db.execute("INSERT OR IGNORE INTO warnings VALUES (?,?)", (digest(message), message))


def rows(db, table):
    if table not in {"events", "usage"}:
        raise ValueError("unknown stream")
    return [json.loads(row[0]) for row in db.execute(f"SELECT data FROM {table} ORDER BY rowid")]


def active_usage(db):
    all_rows = rows(db, "usage")
    superseded = {row["supersedes"] for row in all_rows if row["supersedes"]}
    return [row for row in all_rows if row["usage_id"] not in superseded]


def add_event(db, kind, at=None, event_id=None, phase_id=None, slice_id=None, thread_id=None, session_id=None, details=None):
    run = run_record(db)
    if kind not in EVENTS:
        raise ValueError("unknown event type")
    detail = details or {}
    if any(key in detail for key in ["run", "run_id", "task_id", "session_id", "thread_id"]):
        raise ValueError("identity fields belong in the event envelope; use ci_run_id for CI identity")
    stamp = timestamp(at or now())
    if utc(stamp) > utc(now()):
        raise ValueError("workflow event is in the future; record an observed boundary")
    if utc(stamp) < utc(run["started_at"]):
        raise ValueError("event predates run start")
    if run["ended_at"] and utc(stamp) > utc(run["ended_at"]):
        raise ValueError("event exceeds the closed run cutoff")
    if kind.startswith("phase_") and not phase_id:
        raise ValueError("phase events require phase_visit_id")
    if kind.startswith("wait_") and not isinstance(detail.get("wait_id"), str):
        raise ValueError("wait events require details.wait_id")
    record = {
        "record_type": "event", "schema_version": 1, "event_id": event_id or str(uuid.uuid4()),
        "task_id": run["task_id"], "run_id": run["run_id"], "timestamp": stamp, "recorded_at": now(),
        "event_type": kind, "phase_visit_id": phase_id, "slice_id": slice_id,
        "thread_id": thread_id, "session_id": session_id, "details": detail,
    }
    validate_record(record)
    existing = db.execute("SELECT data FROM events WHERE id=?", (record["event_id"],)).fetchone()
    if existing:
        old = json.loads(existing[0])
        if {k: v for k, v in old.items() if k != "recorded_at"} != {k: v for k, v in record.items() if k != "recorded_at"}:
            raise ValueError("event identity reused for different evidence")
        return old
    previous = rows(db, "events")
    if kind == "phase_started" and any(e["event_type"] == kind and e["phase_visit_id"] == phase_id for e in previous):
        raise ValueError("phase_visit_id is already started; use another visit for rework")
    if kind == "phase_ended" and not any(e["event_type"] == "phase_started" and e["phase_visit_id"] == phase_id for e in previous):
        raise ValueError("phase end has no matching start")
    if kind == "phase_ended" and any(e["event_type"] == kind and e["phase_visit_id"] == phase_id for e in previous):
        raise ValueError("phase visit already ended")
    if kind == "phase_ended" and any(e["event_type"] == "phase_started" and e["phase_visit_id"] == phase_id and utc(e["timestamp"]) > utc(stamp) for e in previous):
        raise ValueError("phase end precedes its start")
    if kind == "wait_started" and any(e["event_type"] == kind and e["details"].get("wait_id") == detail["wait_id"] for e in previous):
        raise ValueError("wait_id already started; use another wait identifier")
    if kind == "wait_ended" and not any(e["event_type"] == "wait_started" and e["details"].get("wait_id") == detail["wait_id"] for e in previous):
        raise ValueError("wait end has no matching start")
    if kind == "wait_ended" and any(e["event_type"] == kind and e["details"].get("wait_id") == detail["wait_id"] for e in previous):
        raise ValueError("wait already ended")
    if kind == "wait_ended" and any(e["event_type"] == "wait_started" and e["details"].get("wait_id") == detail["wait_id"] and utc(e["timestamp"]) > utc(stamp) for e in previous):
        raise ValueError("wait end precedes its start")
    db.execute("INSERT INTO events VALUES (?,?)", (record["event_id"], json.dumps(record, sort_keys=True)))
    return record


def initialize(directory, task_id, run_id, repository, thread_id, started_at=None, endpoint="merged_epic", pricing=None):
    directory = Path(directory)
    if directory.exists() and any((directory / name).exists() for name in ["metadata.json", "workflow.jsonl", "usage-snapshots.jsonl"]) and not (directory / "ledger.sqlite3").exists():
        raise ValueError("legacy run exists; preserve it and initialize a new versioned run")
    revision = subprocess.run(["git", "-C", str(repository), "rev-parse", "HEAD"], capture_output=True, text=True)
    if revision.returncode:
        raise ValueError("repository HEAD cannot be resolved")
    run = {
        "record_type": "run", "schema_version": 1, "task_id": task_id, "run_id": run_id,
        "repository": str(Path(repository).resolve()), "repository_revision": revision.stdout.strip(),
        "started_at": timestamp(started_at or now()), "ended_at": None, "status": "running",
        "endpoint": endpoint, "primary_thread_id": thread_id, "pricing_snapshot": pricing,
    }
    validate_record(run)
    with database(directory, create=True) as db:
        if get_state(db, "run"):
            raise ValueError("run already initialized; resume its existing identifiers")
        put_state(db, "run", run)
        put_state(db, "sessions", {thread_id: {"parent_thread_id": None, "role": "main"}})
        add_event(db, "run_started", at=run["started_at"], thread_id=thread_id)
    return export(directory)


def import_codex(directory, source, phase_id=None, slice_id=None):
    candidates, warnings, compactions = codex_records(source)
    imported = 0
    with database(directory) as db:
        run = run_record(db)
        sessions = get_state(db, "sessions")
        phase = None
        if phase_id:
            phase = phase_intervals(rows(db, "events"), run["ended_at"] or now()).get(phase_id)
            if not phase:
                raise ValueError("unknown phase_visit_id")
        for message in warnings:
            warn(db, str(Path(source).resolve()) + ": " + message)
        for row in candidates:
            if row["thread_id"] not in sessions:
                raise ValueError("unregistered thread; explicitly link reviewer/worker to this run first")
            if utc(row["timestamp"]) < utc(run["started_at"]) or (run["ended_at"] and utc(row["timestamp"]) > utc(run["ended_at"])):
                continue
            if phase_id:
                if not (phase[0] <= utc(row["timestamp"]) < phase[1]):
                    continue
            imported += insert_usage(db, row, phase_id, slice_id)
        for item in compactions:
            if utc(item["timestamp"]) < utc(run["started_at"]) or (run["ended_at"] and utc(item["timestamp"]) > utc(run["ended_at"])):
                continue
            # Observed runtime compactions do not prove proactive boundary compaction.
            identity = "runtime-compaction:" + digest([item.get("source_thread"), item.get("response_id") or item["timestamp"]])
            if not db.execute("SELECT 1 FROM events WHERE id=?", (identity,)).fetchone():
                add_event(db, "evidence_recorded", at=item["timestamp"], event_id=identity,
                          details={"kind": "runtime_compaction_observed", "source": str(Path(source).resolve()), **item})
    export(directory)
    return imported


def insert_usage(db, candidate, phase_id=None, slice_id=None):
    run = run_record(db)
    source = candidate["source"]
    if source["line"] is not None:
        old = db.execute("SELECT fingerprint FROM positions WHERE path=? AND line=?", (source["path"], source["line"])).fetchone()
        if old and old[0] != source["sha256"]:
            raise ValueError("previously imported source record changed; reconciliation required")
    previous = [r for r in rows(db, "usage") if r["record_key"] == candidate["record_key"]]
    # Source locators and import time are not request identity: a copied log must deduplicate too.
    semantic = {k: v for k, v in candidate.items() if k not in {"source"}}
    usage_id = digest(semantic)
    if any(r["usage_id"] == usage_id for r in previous):
        prior = next(r for r in previous if r["usage_id"] == usage_id)
        if phase_id is not None and prior["phase_visit_id"] != phase_id:
            raise ValueError("request already imported with different phase attribution; retain original assignment")
        if slice_id is not None and prior["slice_id"] != slice_id:
            raise ValueError("request already imported with different slice attribution; retain original assignment")
        if source["line"] is not None:
            db.execute("INSERT OR IGNORE INTO positions VALUES (?,?,?)", (source["path"], source["line"], source["sha256"]))
        return 0
    if previous and candidate["source_kind"] != "ocr_aggregate":
        raise ValueError("request identity has conflicting usage or settings")
    if previous:
        prior = previous[-1]
        if any(prior["counters"][key] is not None and (candidate["counters"][key] is None or candidate["counters"][key] < prior["counters"][key]) for key in COUNTERS):
            raise ValueError("OCR aggregate regressed; reconcile stale/corrected source instead of replacing totals")
        if prior["review_status"] in {"complete", "completed"} and candidate["review_status"] not in {"complete", "completed"}:
            raise ValueError("OCR terminal report cannot be superseded by a partial report")
        if prior["timestamp"] and candidate["timestamp"] and utc(candidate["timestamp"]) < utc(prior["timestamp"]):
            raise ValueError("OCR observation predates the retained aggregate")
    record = {
        "record_type": "usage", "schema_version": 1, "task_id": run["task_id"], "run_id": run["run_id"],
        "usage_id": usage_id, "revision": len(previous) + 1,
        "supersedes": previous[-1]["usage_id"] if previous else None,
        "observed_at": now(), "phase_visit_id": phase_id, "slice_id": slice_id, **candidate,
    }
    validate_record(record)
    db.execute("INSERT INTO usage VALUES (?,?,?,?)", (usage_id, record["record_key"], record["revision"], json.dumps(record, sort_keys=True)))
    if source["line"] is not None:
        db.execute("INSERT OR IGNORE INTO positions VALUES (?,?,?)", (source["path"], source["line"], source["sha256"]))
    return 1


def import_ocr(directory, source, phase_id, slice_id=None, at=None):
    candidate = ocr_record(source)
    with database(directory) as db:
        run = run_record(db)
        phase = phase_intervals(rows(db, "events"), run["ended_at"] or now()).get(phase_id)
        if not phase:
            raise ValueError("OCR import needs an existing review phase for explicit attribution")
        # The wrapper records review start; an explicit observed time is required otherwise.
        candidate["timestamp"] = timestamp(at) if at else candidate["timestamp"]
        if at:
            candidate["timestamp_basis"] = "explicit_observation"
        if not candidate["timestamp"]:
            raise ValueError("OCR has no source time; provide an explicit observed --at and retain its basis")
        stamp = utc(candidate["timestamp"])
        if not phase[0] <= stamp < phase[1]:
            raise ValueError("OCR observation is outside its declared phase")
        if stamp < utc(run["started_at"]) or (run["ended_at"] and stamp > utc(run["ended_at"])):
            raise ValueError("OCR observation is outside the run")
        imported = insert_usage(db, candidate, phase_id, slice_id)
        warn(db, "OCR aggregate coverage/cache semantics and failed-call accounting depend on the source report; no per-group totals are added")
    export(directory)
    return imported


def phase_intervals(events, cutoff):
    result, ends = {}, {}
    for e in events:
        if e["event_type"] == "phase_started":
            result[e["phase_visit_id"]] = [utc(e["timestamp"]), utc(cutoff), e]
        elif e["event_type"] == "phase_ended":
            ends[e["phase_visit_id"]] = utc(e["timestamp"])
    for key in result:
        if key in ends:
            result[key][1] = ends[key]
        if result[key][1] < result[key][0]:
            raise ValueError("phase end precedes phase start")
    return result


def union_seconds(intervals):
    merged = []
    for start, end in sorted(intervals):
        if end < start:
            raise ValueError("interval end precedes its start")
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return sum((end - start).total_seconds() for start, end in merged)


def cost_for(row, pricing):
    if not pricing:
        return None
    rate = next((r for r in pricing["models"] if r["provider"] == row["provider"] and r["model"] == row["model"]), None)
    c = row["counters"]
    if not rate or any(c[k] is None for k in ["input_tokens", "output_tokens", "cached_input_tokens"]) or c["cache_write_input_tokens"] != 0:
        return None
    semantics = row["cache_read_semantics"]
    if semantics == "unknown":
        semantics = rate.get("cache_read_semantics", "unknown")
    if semantics not in {"included_in_input", "separate_from_input"}:
        return None
    uncached = c["input_tokens"] - c["cached_input_tokens"] if semantics == "included_in_input" else c["input_tokens"]
    if uncached < 0:
        return None
    amount = sum(Decimal(n) * Decimal(rate[k]) / Decimal(1000000) for n, k in [
        (uncached, "input_per_million"), (c["cached_input_tokens"], "cache_read_per_million"), (c["output_tokens"], "output_per_million")])
    return {"amount": str(amount), "currency": pricing["currency"], "basis": "token_price_estimate", "source": pricing["source"], "as_of": pricing["as_of"]}


def summary(db, generated_at=None):
    run = run_record(db)
    generated_at = generated_at or now()
    cutoff = min(utc(generated_at), utc(run["ended_at"])) if run["ended_at"] else utc(generated_at)
    if cutoff < utc(run["started_at"]):
        raise ValueError("report cutoff precedes run start")
    events, usage = rows(db, "events"), active_usage(db)
    phases = phase_intervals(events, cutoff.isoformat())
    groups = {key: {"wall_seconds": (end - start).total_seconds(), "usage_records": 0, "recorded_tokens": 0, "unknown_token_records": 0, "priced_subtotals": {}, "unpriced_records": 0, "attribution_basis": "request completion timestamp in an explicitly recorded phase; request start may be unknown"}
              for key, (start, end, _) in phases.items()}
    by_source, by_model, by_session, unassigned, priced, unpriced = {}, {}, {}, 0, [], 0
    for row in usage:
        cost = cost_for(row, run["pricing_snapshot"])
        for index, key in [(by_source, row["source_kind"]), (by_model, f'{row["provider"] or "unknown"}/{row["model"] or "unknown"}'), (by_session, row["thread_id"] or "external:" + row["session_id"])]:
            bucket = index.setdefault(key, {"records": 0, "counters": {k: 0 for k in COUNTERS}, "unknown_counters": {k: 0 for k in COUNTERS}})
            bucket["records"] += 1
            bucket.setdefault("priced_subtotals", {})
            bucket.setdefault("unpriced_records", 0)
            if cost:
                currency = cost["currency"]
                bucket["priced_subtotals"][currency] = str(Decimal(bucket["priced_subtotals"].get(currency, "0")) + Decimal(cost["amount"]))
            else:
                bucket["unpriced_records"] += 1
            for counter in COUNTERS:
                if row["counters"][counter] is None:
                    bucket["unknown_counters"][counter] += 1
                else:
                    bucket["counters"][counter] += row["counters"][counter]
        phase = row["phase_visit_id"]
        if not phase and row["timestamp"]:
            matches = [key for key, (start, end, e) in phases.items()
                       if start <= utc(row["timestamp"]) < end and (e["thread_id"] is None or e["thread_id"] == row["thread_id"])]
            phase = matches[0] if len(matches) == 1 else None
        if phase in groups:
            groups[phase]["usage_records"] += 1
            if cost:
                currency = cost["currency"]
                groups[phase]["priced_subtotals"][currency] = str(Decimal(groups[phase]["priced_subtotals"].get(currency, "0")) + Decimal(cost["amount"]))
            else:
                groups[phase]["unpriced_records"] += 1
            if row["counters"]["total_tokens"] is None:
                groups[phase]["unknown_token_records"] += 1
            else:
                groups[phase]["recorded_tokens"] += row["counters"]["total_tokens"]
        else:
            unassigned += 1
        if cost:
            priced.append(cost)
        else:
            unpriced += 1
    waits, intervals = {}, []
    for e in sorted(events, key=lambda row: utc(row["timestamp"])):
        if e["event_type"] == "wait_started":
            waits[e["details"]["wait_id"]] = utc(e["timestamp"])
        elif e["event_type"] == "wait_ended":
            key = e["details"]["wait_id"]
            if key in waits:
                intervals.append((waits.pop(key), utc(e["timestamp"])))
    intervals.extend((start, cutoff) for start in waits.values())
    costs = {}
    for cost in priced:
        costs[cost["currency"]] = str(Decimal(costs.get(cost["currency"], "0")) + Decimal(cost["amount"]))
    return {
        "run_id": run["run_id"], "task_id": run["task_id"], "status": run["status"], "endpoint": run["endpoint"],
        "generated_at": generated_at, "started_at": run["started_at"], "ended_at": run["ended_at"],
        "wall_seconds": (cutoff - utc(run["started_at"])).total_seconds(), "recorded_wait_union_seconds": union_seconds(intervals),
        "open_wait_ids": sorted(waits),
        "open_phase_visits": sorted(set(phases) - {e["phase_visit_id"] for e in events if e["event_type"] == "phase_ended"}),
        "active_reasoning_seconds": None, "events": len(events), "unique_usage_records": len(usage),
        "usage_observations_including_superseded": len(rows(db, "usage")), "by_source": by_source, "by_model": by_model,
        "by_session_or_thread": by_session, "session_relationships": get_state(db, "sessions"),
        "phases": groups, "unattributed_usage_records": unassigned,
        "priced_subtotals": costs or None, "priced_records": len(priced), "unpriced_records": unpriced,
        "price_basis": "token-priced estimate, not billed or subscription spend" if priced else "unavailable: no complete verified pricing basis",
        "usage_source_cutoffs": {key: max((r["timestamp"] for r in usage if r["source_kind"] == key and r["timestamp"]), default=None) for key in by_source},
        "warnings": [r[0] for r in db.execute("SELECT message FROM warnings ORDER BY id")],
        "coverage": ["only explicitly imported sources and recorded workflow intervals", "in-flight requests and unregistered/unsupported sources may be absent", "missing counters/prices remain unknown; numeric subtotals retain unknown coverage", "phase attribution uses recorded completion boundaries, not measured active reasoning", "OCR aggregate input/cache/failed-call coverage remains source-dependent"],
    }


def export(directory):
    directory = Path(directory)
    # Read and export while holding the same database write lock, avoiding interleaved generations.
    with database(directory) as db:
        run, events, usage = run_record(db), rows(db, "events"), rows(db, "usage")
        report = summary(db)
        content = {
            "run.json": json_text(run), "workflow.jsonl": "".join(json.dumps(r, sort_keys=True) + "\n" for r in events),
            "usage.jsonl": "".join(json.dumps(r, sort_keys=True) + "\n" for r in usage), "summary.json": json_text(report),
        }
        lines = ["# Task ledger", "", f'Run: `{run["run_id"]}` · Task: `{run["task_id"]}` · Status: **{run["status"]}**', "",
                 f'Wall time: {report["wall_seconds"]:.1f}s; explicit wait union: {report["recorded_wait_union_seconds"]:.1f}s. Active reasoning time: unknown.',
                 "", "| Source | Unique records | Recorded total tokens | Unknown total-token records |", "| --- | ---: | ---: | ---: |"]
        for key, value in report["by_source"].items():
            lines.append(f'| {key} | {value["records"]} | {value["counters"]["total_tokens"]} | {value["unknown_counters"]["total_tokens"]} |')
        lines += ["", "Cost: " + (json.dumps(report["priced_subtotals"]) + " (priced subtotal only)" if report["priced_subtotals"] else "unknown/unpriced"),
                  f'Priced records: {report["priced_records"]}; unpriced: {report["unpriced_records"]}.', "", "## Phase visits", "",
                  "| Visit | Wall seconds | Usage records | Recorded tokens |", "| --- | ---: | ---: | ---: |"]
        for key, value in report["phases"].items():
            lines.append(f'| {key} | {value["wall_seconds"]:.1f} | {value["usage_records"]} | {value["recorded_tokens"]} |')
        lines += ["", f'Unattributed usage records: {report["unattributed_usage_records"]}.', "", "## Coverage", ""]
        lines += ["- " + item for item in report["coverage"] + report["warnings"]]
        content["summary.md"] = "\n".join(lines) + "\n"
        for name, value in content.items():
            atomic_write(directory / name, value)
        snapshot_hash = digest([run, events, usage, report["warnings"], get_state(db, "sessions")])
        atomic_write(directory / "export-manifest.json", json_text({"generated_at": report["generated_at"], "snapshot_sha256": snapshot_hash, "files": {name: hashlib.sha256(value.encode()).hexdigest() for name, value in content.items()}}))
    return report


def validate_directory(directory):
    with database(directory) as db:
        run = run_record(db)
        events, usage = rows(db, "events"), rows(db, "usage")
        for record in events + usage:
            validate_record(record)
            if record["run_id"] != run["run_id"] or record["task_id"] != run["task_id"]:
                raise ValueError("record belongs to another run/task")
        report = summary(db)
        snapshot_hash = digest([run, events, usage, report["warnings"], get_state(db, "sessions")])
    manifest = json.loads((Path(directory) / "export-manifest.json").read_text())
    if manifest.get("snapshot_sha256") != snapshot_hash:
        raise ValueError("database changed after the export; rebuild with report")
    for name, expected in manifest["files"].items():
        if hashlib.sha256((Path(directory) / name).read_bytes()).hexdigest() != expected:
            raise ValueError("derived export is interrupted/stale; rebuild with report")
    return {"valid": True, "events": len(events), "usage_observations": len(usage)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init");p.add_argument("--task-id", required=True);p.add_argument("--run-id", required=True);p.add_argument("--repository", required=True);p.add_argument("--thread-id", default=os.environ.get("CODEX_THREAD_ID"));p.add_argument("--started-at");p.add_argument("--endpoint", default="merged_epic");p.add_argument("--pricing-file")
    p = sub.add_parser("event");p.add_argument("--type", required=True, choices=sorted(EVENTS));p.add_argument("--at");p.add_argument("--event-id");p.add_argument("--phase-id");p.add_argument("--slice-id");p.add_argument("--thread-id");p.add_argument("--session-id");p.add_argument("--details", default="{}")
    p = sub.add_parser("register-session");p.add_argument("--thread-id", required=True);p.add_argument("--parent-thread-id");p.add_argument("--role", choices=["reviewer", "worker", "main"], required=True)
    p = sub.add_parser("import-codex");p.add_argument("--source", required=True);p.add_argument("--phase-id");p.add_argument("--slice-id")
    p = sub.add_parser("import-ocr");p.add_argument("--source", required=True);p.add_argument("--phase-id", required=True);p.add_argument("--slice-id");p.add_argument("--at")
    p = sub.add_parser("close");p.add_argument("--status", choices=["complete", "abandoned"], required=True);p.add_argument("--at");p.add_argument("--evidence", required=True)
    p = sub.add_parser("status");p.add_argument("--status", choices=["running", "blocked", "paused"], required=True);p.add_argument("--reason", required=True)
    sub.add_parser("report");sub.add_parser("validate")
    args = parser.parse_args()
    if args.command == "init":
        pricing = json.loads(Path(args.pricing_file).read_text()) if args.pricing_file else None
        if not args.thread_id:
            raise ValueError("explicit thread identity required")
        output = initialize(args.run_dir, args.task_id, args.run_id, args.repository, args.thread_id, args.started_at, args.endpoint, pricing)
    elif args.command == "event":
        with database(args.run_dir) as db:
            output = add_event(db, args.type, args.at, args.event_id, args.phase_id, args.slice_id, args.thread_id, args.session_id, json.loads(args.details))
        export(args.run_dir)
    elif args.command == "register-session":
        with database(args.run_dir) as db:
            sessions = get_state(db, "sessions")
            if args.parent_thread_id and args.parent_thread_id not in sessions:
                raise ValueError("unknown parent thread")
            entry = {"parent_thread_id": args.parent_thread_id, "role": args.role}
            if args.thread_id in sessions and sessions[args.thread_id] != entry:
                raise ValueError("session identity already has another parent/role")
            sessions[args.thread_id] = entry;put_state(db, "sessions", sessions)
            output = add_event(db, "session_registered", thread_id=args.thread_id, details=entry)
        export(args.run_dir)
    elif args.command == "import-codex":
        output = {"new_usage_records": import_codex(args.run_dir, args.source, args.phase_id, args.slice_id)}
    elif args.command == "import-ocr":
        output = {"new_usage_records": import_ocr(args.run_dir, args.source, args.phase_id, args.slice_id, args.at)}
    elif args.command == "close":
        with database(args.run_dir) as db:
            run = run_record(db)
            if run["status"] in TERMINAL:
                raise ValueError("run is already closed")
            stamp = timestamp(args.at or now())
            if any(utc(e["timestamp"]) > utc(stamp) for e in rows(db, "events")) or any(r["timestamp"] and utc(r["timestamp"]) > utc(stamp) for r in active_usage(db)):
                raise ValueError("close cutoff excludes already recorded evidence")
            if not Path(args.evidence).is_file():
                raise ValueError("close evidence must be a durable existing report")
            report = summary(db, stamp)
            if args.status == "complete" and (report["open_phase_visits"] or report["open_wait_ids"]):
                raise ValueError("end open phase visits and waits before marking the run complete")
            add_event(db, "run_closed", at=stamp, details={"status": args.status, "evidence": str(Path(args.evidence).resolve())})
            run.update(status=args.status, ended_at=stamp);validate_record(run);put_state(db, "run", run)
        output = export(args.run_dir)
    elif args.command == "status":
        with database(args.run_dir) as db:
            run = run_record(db)
            if run["status"] in TERMINAL:
                raise ValueError("closed run needs a deliberate new run, not a status reset")
            add_event(db, "status_changed", details={"status": args.status, "reason": args.reason});run["status"] = args.status;put_state(db, "run", run)
        output = export(args.run_dir)
    elif args.command == "report":
        output = export(args.run_dir)
    else:
        output = validate_directory(args.run_dir)
    print(json.dumps(output, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        print(f"ledger: {error}", file=sys.stderr)
        raise SystemExit(2)
