"""Read-only validation of this bounded proposal; never installs an overlay."""
from pathlib import Path
import csv
import hashlib
import io
import json
import re

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify():
    inputs = read_json(JOB / "input-locks.json")
    overlay = read_json(JOB / "overlay.json")
    identity = read_json(JOB / "identity.json")
    first = (JOB / "stdout.jsonl").open("rb").readline()
    assert json.loads(first) == identity["event"]
    assert sha(first) == identity["first_event_bytes_sha256"]
    assert identity["event"]["type"] == "thread.started"
    assert overlay["producer_task_id"] == identity["event"]["thread_id"]
    assert overlay["producer_task_id"] not in inputs["upstream_task_ids"]
    producer = (JOB / "producer.md").read_text(encoding="utf-8")
    assert re.findall(r"^subject_sha256: ([A-F0-9]{64})$", producer, re.M) == [sha((JOB / "overlay.json").read_bytes())]
    for entry in inputs["inputs"]:
        raw = (ROOT / entry["path"]).read_bytes()
        assert sha(raw) == entry["sha256"], entry["path"]
        assert len(raw) == entry["bytes"], entry["path"]

    effective = {
        path: (ROOT / path).read_bytes()
        for path in overlay["scan_scope"]
    }
    assert len(overlay["replacements"]) == 4
    assert [x["issue"] for x in overlay["replacements"]] == ["R1", "Q1", "Q1", "Q1"]
    changes = []
    for entry in overlay["replacements"]:
        target = entry["target_path"]
        original = (ROOT / target).read_bytes()
        assert sha(original) == entry["target_sha256"]
        lines = original.splitlines(keepends=True)
        offset = sum(map(len, lines[:entry["line_number"] - 1]))
        assert offset == entry["byte_offset"]
        old = (JOB / entry["old"]["path"]).read_bytes()
        new = (JOB / entry["new"]["path"]).read_bytes()
        for field, raw in [("old", old), ("new", new)]:
            assert sha(raw) == entry[field]["sha256"]
            assert len(raw) == entry[field]["bytes"]
            raw.decode("utf-8")
            assert len(raw.splitlines()) == 1
        assert lines[entry["line_number"] - 1] == old
        assert old.count(entry["old_fragment"].encode("utf-8")) == 1
        assert new == old.replace(
            entry["old_fragment"].encode("utf-8"),
            entry["new_fragment"].encode("utf-8"), 1
        )
        assert old.endswith(b"\n") and new.endswith(b"\n")
        assert old.endswith(b"\r\n") == new.endswith(b"\r\n")
        if entry["issue"] == "Q1":
            assert entry["old_fragment"] == "2033P51"
            assert entry["new_fragment"] == "2033P50"
            assert old.count(b"1994P51") == new.count(b"1994P51") == 1
            assert new == old.replace(b"2033P51", b"2033P50", 1)
        else:
            assert entry["old_fragment"] == "001921P22仍说未能真正成一整体。"
            assert re.findall(rb"[A-Za-z]{2,}", old) == re.findall(rb"[A-Za-z]{2,}", new)
        effective[target] = original[:offset] + new + original[offset + len(old):]
        changes.append({"id": entry["id"], "line_number": entry["line_number"],
                        "old_bytes": len(old), "new_bytes": len(new),
                        "outside_replacement_unchanged": True})

    # Search only the declared active composite, not old C/log/history records.
    for target, raw in effective.items():
        text = raw.decode("utf-8-sig")
        assert not re.search(r"(?:2033P51|002033-P0051|001921P22仍说未能真正成一整体)", text), target
    index_path = overlay["index_path"]
    before = list(csv.DictReader(io.StringIO((ROOT / index_path).read_text(encoding="utf-8-sig")), delimiter="\t"))
    after = list(csv.DictReader(io.StringIO(effective[index_path].decode("utf-8-sig")), delimiter="\t"))
    assert len(before) == len(after) == 206
    changed_fields = []
    for old, new in zip(before, after):
        assert old.keys() == new.keys()
        for field in old:
            if old[field] != new[field]:
                changed_fields.append([old["item_id"], field])
    assert changed_fields == [["NOM-000409", "choice_text"]]

    evidence = read_json(JOB / "source-evidence.json")
    wanted = {x["paragraph_id"]: x for x in evidence["paragraphs"]}
    found = set()
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            pid = record["paragraph_id"]
            if pid in wanted:
                assert wanted[pid]["zh_critical"] == record["zh_critical"]
                assert wanted[pid]["critical_sha256"] == record["critical_sha256"]
                assert sha(record["zh_critical"].encode("utf-8")) == record["critical_sha256"]
                found.add(pid)
    assert found == set(wanted)
    assert len(found) == 38

    frozen = JOB / "handoff-locks.json"
    if frozen.exists():
        for entry in read_json(frozen)["outputs"]:
            raw = (JOB / entry["path"]).read_bytes()
            assert sha(raw) == entry["sha256"]
            assert len(raw) == entry["bytes"]
    return {
        "result": "pass",
        "scope": "read-only byte/identity/anchor/copy checks of R1/Q1 overlay only",
        "inputs_verified": len(inputs["inputs"]),
        "changes": changes,
        "composite_files_scanned": len(effective),
        "index_rows_parsed_mechanically": len(after),
        "index_changed_fields": changed_fields,
        "source_paragraphs_verified": len(found),
        "source_or_upstream_writes": 0,
        "limitations": [
            "No independent literary C or A; no accepted conclusion.",
            "No complete 206-item rereading, external revisit or PROJECT validation.",
            "In-memory successors are checked only; no installation or full-copy output."
        ]
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
