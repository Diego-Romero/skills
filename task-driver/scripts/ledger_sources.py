"""Read measurement evidence without copying conversations or credentials."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COUNTERS = (
    "input_tokens", "cached_input_tokens", "cache_write_input_tokens",
    "output_tokens", "reasoning_output_tokens", "total_tokens",
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return stamp.astimezone(timezone.utc)


def timestamp(value):
    return utc(value).isoformat().replace("+00:00", "Z")


def counts(raw):
    if not isinstance(raw, dict):
        raise ValueError("usage counters must be an object")
    result = {key: raw.get(key) for key in COUNTERS}
    for key, value in result.items():
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError(f"invalid nonnegative integer counter: {key}")
    return result


def codex_records(path):
    """Only request-delta records are additive; display/cumulative counters are not."""
    path = Path(path).resolve()
    metadata, settings, warnings, rows, compactions = {}, {}, [], [], []
    with path.open("rb") as handle:
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                if not line.endswith(b"\n") and not handle.read(1):
                    warnings.append(f"incomplete source tail at line {number}; retry import later")
                    break
                raise ValueError(f"invalid source JSON at line {number}") from None
            if not isinstance(row, dict):
                raise ValueError(f"source record must be an object at line {number}")
            kind, payload = row.get("type"), row.get("payload", {})
            if not isinstance(payload, dict):
                continue
            if kind == "session_meta":
                metadata = {key: payload.get(key) for key in ("id", "session_id", "model_provider")}
            elif kind == "turn_context":
                settings = {
                    "model": payload.get("model"),
                    "reasoning_effort": payload.get("reasoning_effort", payload.get("effort")),
                }
            elif kind == "compacted":
                compactions.append({"timestamp": timestamp(row["timestamp"]), "source_line": number,
                                    "response_id": payload.get("compaction_response_id"), "source_thread": metadata.get("id")})
            elif kind == "token_usage_record":
                response = payload.get("response_id")
                thread = payload.get("thread_id") or metadata.get("id")
                if not response or not thread:
                    raise ValueError(f"request identity missing at line {number}")
                counters = counts(payload.get("usage", {}))
                evidence = {
                    "timestamp": timestamp(row["timestamp"]), "response_id": response,
                    "thread_id": thread, "session_id": payload.get("session_id") or metadata.get("session_id") or thread,
                    "turn_id": payload.get("turn_id"), "usage": counters,
                    "model": settings.get("model"), "provider": metadata.get("model_provider"),
                    "reasoning_effort": settings.get("reasoning_effort"),
                }
                rows.append({
                    "record_key": "codex:" + response, "source_kind": "codex_request",
                    "timestamp_basis": "runtime_response_completed",
                    "timestamp": evidence["timestamp"], "thread_id": thread,
                    "session_id": evidence["session_id"], "turn_id": evidence["turn_id"],
                    "model": evidence["model"], "provider": evidence["provider"],
                    "reasoning_effort": evidence["reasoning_effort"], "review_effort": None,
                    "counters": counters, "semantics": "request_delta",
                    "cache_read_semantics": "included_in_input", "duration_seconds": None,
                    "review_status": None, "review_id": None, "target": None,
                    "source": {"path": str(path), "line": number, "sha256": digest(evidence)},
                    "evidence": evidence,
                })
    if not rows:
        warnings.append("no supported per-response usage records; legacy display counters are not imported as requests")
    return rows, warnings, compactions


def ocr_record(path):
    """One versioned aggregate per OCR session; never add its groups again."""
    path = Path(path).resolve()
    data = json.loads(path.read_text())
    manifest, summary = data.get("manifest", {}), data.get("summary", {})
    identity = data.get("session_id") or manifest.get("run_id")
    if not identity:
        raise ValueError("OCR result has no stable session/run identifier")
    llm, execution = data.get("llm", {}), manifest.get("execution", {})
    raw = {
        "input_tokens": summary.get("input_tokens"), "output_tokens": summary.get("output_tokens"),
        "cached_input_tokens": summary.get("cache_read_tokens"),
        "cache_write_input_tokens": summary.get("cache_write_tokens"),
        "reasoning_output_tokens": summary.get("reasoning_output_tokens"), "total_tokens": summary.get("total_tokens"),
    }
    counters = counts(raw)
    target = {key: manifest.get("input", {}).get(key) for key in ("resolved_base", "resolved_head")}
    coverage = manifest.get("coverage", {})
    # Preserve only coverage counts, never reviewer comments or source code.
    coverage_counts = {key: len(value) if isinstance(value, list) else value
                       for key, value in coverage.items() if isinstance(value, (list, int))}
    evidence = {
        "session_id": identity, "counters": counters, "status": data.get("status") or manifest.get("terminal_state"),
        "provider": llm.get("provider") or execution.get("provider"),
        "model": llm.get("model") or execution.get("model"), "target": target,
        "elapsed_ms": manifest.get("elapsed_ms"), "coverage_counts": coverage_counts,
    }
    meta_path = path.parent / "review-meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    stamp = None
    if meta.get("created_at"):
        stamp = datetime.strptime(meta["created_at"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
    elapsed = manifest.get("elapsed_ms")
    if elapsed is not None and (type(elapsed) not in (int, float) or elapsed < 0):
        raise ValueError("invalid OCR elapsed_ms")
    return {
        "record_key": "ocr:" + identity, "source_kind": "ocr_aggregate", "timestamp": stamp,
        "timestamp_basis": "wrapper_review_started" if stamp else "explicit_observation",
        "thread_id": None, "session_id": identity, "turn_id": None,
        "model": evidence["model"], "provider": evidence["provider"],
        "reasoning_effort": execution.get("reasoning_effort"), "review_effort": meta.get("effort") or execution.get("effort"),
        "counters": counters, "semantics": "review_aggregate_snapshot",
        "cache_read_semantics": "unknown", "duration_seconds": elapsed / 1000 if elapsed is not None else None,
        "review_status": evidence["status"], "review_id": identity, "target": target,
        "source": {"path": str(path), "line": None, "sha256": digest(evidence)}, "evidence": evidence,
    }
