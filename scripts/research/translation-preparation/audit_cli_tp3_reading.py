"""Corroborate TP3 initial reading in CLI public command outputs.

The native-rollout auditor cannot read CLI item.completed/command_execution
events. This adapter reads only public command results and identity/status
events, never reasoning. Exact source display is not literary acceptance.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

import source_read

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "build/translation-preparation"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def visible(value):
    """Expose plain windows and one or more consecutive paragraph JSON objects."""
    if isinstance(value, dict):
        if isinstance(value.get("paragraph_id"), str) and isinstance(value.get("text"), str):
            yield value["paragraph_id"] + " " + value["text"]
        for key in ("paragraphs", "output", "text", "content"):
            if key in value:
                yield from visible(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from visible(item)
    elif isinstance(value, str):
        yield value
        tail = value.lstrip()
        while tail.startswith(("{", "[")):
            try:
                item, end = json.JSONDecoder().raw_decode(tail)
            except ValueError:
                break
            yield from visible(item)
            tail = tail[end:].lstrip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_read.add_source_arguments(parser)
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--batch", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    job, out = args.job.resolve(), args.out.resolve()
    job.relative_to(BUILD.resolve())
    out.relative_to(BUILD.resolve())
    if out.exists():
        raise SystemExit("Refusing to replace an existing audit")
    scope_path = ROOT / "data/research/translation-preparation/tp3-source-scope-v3.json"
    scope = json.loads(scope_path.read_text(encoding="utf-8"))
    try:
        registry, _snapshot = source_read.validate_source_inputs(args.registry, args.snapshot, scope)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    batch = next(b for b in scope["batches"] if b["batch_id"] == args.batch)
    with closing(source_read.connect(registry)) as connection:
        packet = source_read.packet(connection, batch["start"], batch["end"])
    paragraphs = {p["paragraph_id"]: p["text"] for p in packet["paragraphs"]}
    evidence, identities, covered = [], set(), set()
    completed = False
    events_failed = []
    log = job / "stdout.jsonl"
    for line in log.open(encoding="utf-8"):
        event = json.loads(line)
        kind = event.get("type")
        if kind == "thread.started":
            identities.add(event["thread_id"])
        elif kind == "turn.completed":
            completed = True
        elif kind in ("turn.failed", "error"):
            events_failed.append(kind)
        elif kind == "item.completed":
            item = event.get("item", {})
            if item.get("type") != "command_execution":
                continue
            command = item.get("command", "")
            if "source_read.py" not in command or not re.search(r"--(?:window|paragraph)\b", command):
                continue
            output = item.get("aggregated_output", "")
            shown = "\n".join(visible(output))
            found = [pid for pid, text in paragraphs.items() if pid + " " + text in shown]
            covered.update(found)
            evidence.append({"item_id": item.get("id"), "exit_code": item.get("exit_code"),
                             "command_sha256": hashlib.sha256(command.encode()).hexdigest().upper(),
                             "display_matched_ids": found,
                             "display_matched_paragraphs": len(found),
                             "display_matched_characters": sum(len(paragraphs[p]) for p in found),
                             "truncation_marker": bool(re.search(r"truncated output|tokens truncated|tokens omitted", output, re.I))})
    request_path = job / "request.json"
    request = json.loads(request_path.read_text(encoding="utf-8"))
    missing = [pid for pid in paragraphs if pid not in covered]
    result = {"checked_utc": datetime.now(timezone.utc).isoformat(), "batch": batch,
              "job": str(job), "actual_thread_started_ids": sorted(identities),
              "host_record_task_id": request.get("task_id"),
              "requested_model": request.get("requested_model"),
              "requested_effort": request.get("requested_effort"),
              "server_model_independently_verified": False,
              "host_execution_status": request.get("status"), "turn_completed": completed,
              "failure_event_types": events_failed, "source_sha256": scope["source_sha256"],
              "source_scope_sha256": digest(scope_path), "public_log_sha256": digest(log),
              "host_record_sha256": digest(request_path), "audit_helper_sha256": digest(__file__),
              "exact_complete_display": not missing, "displayed_paragraphs": len(covered),
              "displayed_characters": sum(len(paragraphs[p]) for p in covered),
              "missing_or_partial_ids": missing, "reader_command_evidence": evidence,
              "limitation": "Only exact public source text display, identity and execution evidence. Query hits are excluded from initial coverage. This does not judge reading quality, candidate correctness, independent review or formal acceptance."}
    with out.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"audit": str(out), "sha256": digest(out), "batch": args.batch,
                      "paragraphs": len(covered), "expected": len(paragraphs),
                      "missing_count": len(missing), "identities": sorted(identities),
                      "execution_status": request.get("status")}, ensure_ascii=False))
    raise SystemExit(0 if not missing and len(identities) == 1 and completed and not events_failed else 1)


if __name__ == "__main__":
    main()
