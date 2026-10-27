"""Read-only R2 counter-review checks; prints JSON and never writes files."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
JOB_REL = "build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-02"
P_REL = "build/cli-construction/m3-four-local-closures-20261007-bq/job-03"
P_LOCK = "0095DB520B08151C97B42BF73C22EFCA9505B30F46AD83D4B05C99AF068BD32F"
TASK = "01a115c1-c2af-7643-935c-9c004d7aa7ff"
P_TASK = "01a115aa-f931-7c80-aeea-3a3058da0a62"
AH = "build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01"
AY = "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06"
BH = "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02"
OUTPUTS = ["counter-review.md", "handoff.md", "verify_handoff.py", "limited-qa.json"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def record(rel):
    path = (ROOT / rel).resolve()
    require(path.is_relative_to(ROOT.resolve()), "Path outside repository: " + rel)
    return {"path": rel, "sha256": digest(path.read_bytes())}


def identity(rel, task):
    with (ROOT / rel / "stdout.jsonl").open("rb") as stream:
        raw = stream.readline().rstrip(b"\r\n")
    event = json.loads(raw.decode("utf-8-sig"))
    require(event.get("type") == "thread.started", "First record is not thread.started")
    require(event.get("thread_id") == task, "Actual task identity mismatch")
    return {"source": rel + "/stdout.jsonl:first-line", "record": event,
            "first_line_sha256_without_line_ending": digest(raw)}


def inspect():
    require(JOB == (ROOT / JOB_REL).resolve(), "Unexpected job directory")
    current_identity = identity(JOB_REL, TASK)
    producer_identity = identity(P_REL, P_TASK)
    require(TASK not in {P_TASK, "01a1148f-9ada-70f2-a555-f2ba34d7971e",
                        "01a1154b-0673-7170-8715-0d3e1aae2915",
                        "01a1157b-60bf-79d1-879b-1b2c591e74ea",
                        "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"}, "C identity is not distinct")
    p_lock_rel = P_REL + "/handoff-locks.json"
    require(record(p_lock_rel)["sha256"] == P_LOCK, "Assigned P handoff changed")
    p_lock = read_json(ROOT / p_lock_rel)
    require(p_lock["task_id"] == P_TASK and p_lock["identity"] == producer_identity,
            "P lock and actual identity differ")
    inputs = [record(p_lock_rel)]
    expected = {p_lock_rel: P_LOCK}
    for entry in p_lock["inputs"] + p_lock["outputs"]:
        rel, value = entry["path"], entry["sha256"]
        require(rel not in expected or expected[rel] == value, "Conflicting P lock")
        actual = record(rel)
        require(actual["sha256"] == value, "P input/output changed: " + rel)
        if rel not in expected:
            inputs.append(actual)
        expected[rel] = value
    # Read only the inherited manifests, not their whole 199-item payloads.
    inherited = {}
    for rel in [AY + "/handoff-locks.json", BH + "/handoff-locks.json"]:
        prior = read_json(ROOT / rel)
        for entry in prior["inputs"] + prior["outputs"]:
            path, value = entry["path"], entry["sha256"]
            require(path not in inherited or inherited[path] == value, "Conflicting inherited reference")
            inherited[path] = value
    for rel in [AH + "/producer.md", AH + "/decisions.md", AY + "/decisions.md",
                AY + "/handoff.md", BH + "/counter-review.md", BH + "/item-review.md",
                BH + "/use-review.md"]:
        require(inherited[rel] == expected[rel], "Selected prior-chain binding differs")
    inputs.append(record("data/governance/schema.md"))

    delta = read_json(ROOT / P_REL / "precise-delta.json")
    require(len(delta["changes"]) == 1, "Expected a single R2 delta")
    change = delta["changes"][0]
    require(change["item_id"] == "NOM-003087" and change["issue"] == "R2", "Wrong issue")
    require(change["target_path"] == AH + "/producer.md", "Wrong target")
    require(change["target_sha256"] == expected[change["target_path"]], "Wrong target version")
    target = (ROOT / change["target_path"]).read_text(encoding="utf-8-sig")
    old = "my second double、王林's second double／his second double"
    new = "my second double、Wang Lin's second double／his second double"
    require(change["old"] == old and change["new"] == new, "Unexpected actual examples")
    require(change["expected_old_occurrences"] == 1 and target.count(old) == 1, "Old is not unique")
    require(change["target_line_1based"] == 97, "Wrong line number")
    lines = target.splitlines()
    require(old in lines[96] and target.count(new) == 0, "Unexpected old/new locations")
    proposed = target.replace(old, new, 1)
    modified_lines = [i for i, (a, b) in enumerate(zip(lines, proposed.splitlines()), 1) if a != b]
    require(modified_lines == [97], "Changes beyond line 97")
    require(new == old.replace("王林's", "Wang Lin's", 1), "Change exceeds name possessive")
    require(proposed.count(old) == 0 and proposed.count(new) == 1, "In-memory delta mismatch")

    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig")
    wanted = {f"SU-000987-P{i:04d}" for i in range(44, 57)}
    wanted.update(f"SU-000988-P{i:04d}" for i in range(1, 37))
    seen, anchors = set(), []
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as stream:
        for raw in stream:
            row = json.loads(raw)
            pid = row["paragraph_id"]
            if pid not in wanted:
                continue
            require(pid not in seen, "Duplicate paragraph anchor")
            require(digest(row["zh_critical"].encode("utf-8")) == row["critical_sha256"], "Paragraph hash mismatch")
            require(row["zh_critical"] in critical, "Paragraph absent from generated critical text")
            seen.add(pid)
            anchors.append({"paragraph_id": pid, "critical_sha256": row["critical_sha256"]})
    require(seen == wanted and len(anchors) == 49, "Missing local reading anchors")
    titles = []
    with (ROOT / "build/manifests/source-units.jsonl").open(encoding="utf-8-sig") as stream:
        for raw in stream:
            row = json.loads(raw)
            if row["source_unit_id"] in ["SU-000987", "SU-000988"]:
                require(row["heading_critical"] in critical, "Title absent from critical text")
                titles.append({key: row[key] for key in ["source_unit_id", "title_zh", "heading_critical", "critical_sha256"]})
    require(len(titles) == 2, "Missing source-unit title")
    return {
        "checked_on": "2026-10-07", "scope": "M3 / NOM-003087 / R2 independent bilingual C only",
        "result": "finite mechanical checks passed; literary recommendation is in counter-review.md; not accepted",
        "identity": current_identity, "producer_identity": producer_identity,
        "inputs": inputs,
        "delta": {"count": 1, "old_occurrence_count": 1, "new_occurrences_before": 0,
                  "new_occurrences_after_in_memory": 1, "modified_lines_1based": modified_lines,
                  "target_path": change["target_path"], "target_sha256": change["target_sha256"],
                  "old": old, "new": new, "actual_target_line_before": lines[96],
                  "actual_target_line_after_in_memory": proposed.splitlines()[96], "written_to_target": False},
        "read_windows": [{"first": "SU-000987-P0044", "last": "SU-000987-P0056", "count": 13},
                         {"first": "SU-000988-P0001", "last": "SU-000988-P0036", "count": 36}],
        "paragraph_anchors": anchors, "title_anchors": titles,
        "limits": "Hashes and anchors do not establish literary acceptance or automated proof of reading; no full 199-item review, formal installation, source edit, receipt or A."
    }


def verify_frozen(report):
    path = JOB / "handoff-locks.json"
    if not path.exists():
        return
    lock = read_json(path)
    require(lock["task_id"] == TASK and lock["identity"] == report["identity"], "Frozen C identity mismatch")
    require(lock["inputs"] == report["inputs"], "Frozen inputs changed")
    require(lock["producer_identity"] == report["producer_identity"], "Frozen P identity changed")
    require({x["path"] for x in lock["outputs"]} == {JOB_REL + "/" + name for name in OUTPUTS}, "Unexpected output set")
    for entry in lock["outputs"]:
        require(record(entry["path"])["sha256"] == entry["sha256"], "Frozen C output changed")
    require(read_json(JOB / "limited-qa.json") == report, "Frozen QA differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    report = inspect()
    verify_frozen(report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
