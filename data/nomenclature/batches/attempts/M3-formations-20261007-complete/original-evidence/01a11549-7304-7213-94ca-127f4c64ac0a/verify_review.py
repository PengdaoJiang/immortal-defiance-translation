"""Finite read-only input verification; the sole output is this job's QA report."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
PRODUCER = ROOT / "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02"
PRIOR = ROOT / "build/cli-construction/m3-formations-complete-counter-20261007-ar/job-01"
TASK = "01a11549-7304-7213-94ca-127f4c64ac0a"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()]


def read_tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def identity(path):
    with path.open(encoding="utf-8-sig") as handle:
        event = json.loads(next(handle))
    assert event["type"] == "thread.started"
    return event


def main():
    assert Path.cwd().resolve() == JOB
    events = {
        "current_counter": identity(JOB / "stdout.jsonl"),
        "prior_counter": identity(PRIOR / "stdout.jsonl"),
        "producer": identity(PRODUCER / "stdout.jsonl"),
    }
    assert events["current_counter"]["thread_id"] == TASK
    assert events["prior_counter"]["thread_id"] == "01a114c5-6a4e-7e61-ad33-4ae65af0e860"
    assert events["producer"]["thread_id"] == "01a11487-b554-7472-adff-ac8376b8e09c"
    assert len({e["thread_id"] for e in events.values()}) == 3
    inputs = read_json(JOB / "input-locks.json")
    entry = inputs["producer_manifest"]
    assert digest(ROOT / entry["path"]) == entry["sha256"]
    for entry in inputs["read_only_inputs"]:
        assert digest(ROOT / entry["path"]) == entry["sha256"], entry["path"]
    p_lock = read_json(PRODUCER / "handoff-locks.json")
    p_counts = {}
    for group, base in [("repository_input_files", ROOT), ("bounded_input_files", PRODUCER), ("output_files", PRODUCER)]:
        for entry in p_lock[group]:
            assert digest(base / entry["path"]) == entry["sha256"], entry["path"]
        p_counts[group] = len(p_lock[group])

    p_items = {x["item_id"]: x for x in read_tsv(PRODUCER / "formation-renderings.tsv")}
    c_items = read_tsv(JOB / "item-review.tsv")
    assert len(c_items) == len(p_items) == 78
    assert {x["item_id"] for x in c_items} == set(p_items)
    for x in c_items:
        assert x["reviewed_P_english"] == p_items[x["item_id"]]["main_english"]
        assert x["C_reason"] and x["C_opinion_not_acceptance"]
    p_forms = {x["form_id"]: x for x in read_tsv(PRODUCER / "formation-forms.tsv")}
    c_forms = read_tsv(JOB / "form-review.tsv")
    assert len(c_forms) == len(p_forms) == 13
    assert {x["form_id"] for x in c_forms} == set(p_forms)
    for x in c_forms:
        assert x["reviewed_P_english"] == p_forms[x["form_id"]]["english"]
        assert x["item_id"] == p_forms[x["form_id"]]["item_id"]

    source = {x["paragraph_id"]: x["zh_critical"] for x in read_jsonl(ROOT / "build/manifests/paragraphs.jsonl")}
    old_context = read_jsonl(PRIOR / "context-evidence.jsonl")
    old_ids = set()
    for x in old_context:
        assert x["text"] == source[x["anchor"]]
        old_ids.add(x["anchor"])
    assert len(old_context) == len(old_ids) == 989
    context = read_jsonl(JOB / "context-evidence.jsonl")
    current_ids = set()
    for x in context:
        assert x["text"] == source[x["anchor"]]
        current_ids.add(x["anchor"])
    assert len(context) == len(current_ids) == 190
    union = {}
    for path in sorted(JOB.glob("context-resume-*.jsonl")):
        for x in read_jsonl(path):
            assert x["anchor"] not in union or union[x["anchor"]] == x
            union[x["anchor"]] = x
    assert union == {x["anchor"]: x for x in context}
    assert len(current_ids & old_ids) == 150
    assert len(current_ids - old_ids) == 40

    unit_headings = {x["source_unit_id"] + "#heading": x["heading_critical"] for x in read_jsonl(ROOT / "build/manifests/source-units.jsonl")}
    titles = []
    for name in ["located.jsonl", "shorts.jsonl"]:
        for x in read_jsonl(PRODUCER / name):
            if "#heading" in x["anchor"]:
                assert x["text"] == unit_headings[x["anchor"]]
                titles.append(x["anchor"])
    assert len(titles) == len(set(titles)) == 14

    old_lines = (PRIOR / "stdout.jsonl").read_text(encoding="utf-8-sig").splitlines()
    event_locks = []
    for index in [0, 98, 115, 125, 127, 129]:
        event = json.loads(old_lines[index])
        event_locks.append({"zero_based_event_index": index, "utf8_line_sha256_without_newline": hashlib.sha256(old_lines[index].encode("utf-8")).hexdigest().upper(), "type": event["type"], "item_type": event.get("item", {}).get("type")})

    report = {
        "status": "finite mechanical checks passed; no literary acceptance",
        "task_id": TASK,
        "verified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "identity_events": events,
        "read_only_input_locks_verified": len(inputs["read_only_inputs"]),
        "producer_manifest_groups_verified": p_counts,
        "item_opinions": 78,
        "form_opinions": 13,
        "quoted_P_English_equals_frozen_tables": True,
        "prior_counter_context_unique": 989,
        "current_counter_documented_full_paragraphs": 190,
        "current_overlap_prior": 150,
        "current_additional_to_prior": 40,
        "context_matches_B571_paragraph_manifest": True,
        "current_titles": titles,
        "prior_event_locators": event_locks,
        "literary_findings": ["R1", "R2", "C1", "D1", "D2"],
        "literary_findings_origin": "human-readable counter-review.md; not derived or decided by this script",
        "limits": "No M2/M3 assembly, formal mutation, receipt or acceptance. 9194 anchors remain producer reading, 989 remain prior C reading. Hash checking is not rereading or semantic certification.",
    }
    target = JOB / "qa-report.json"
    assert target.parent == JOB
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "input_locks": report["read_only_input_locks_verified"], "P_groups": p_counts, "items": 78, "forms": 13, "current_paragraphs": 190, "prior_paragraphs": 989, "titles": 14}, ensure_ascii=False))


if __name__ == "__main__":
    main()
