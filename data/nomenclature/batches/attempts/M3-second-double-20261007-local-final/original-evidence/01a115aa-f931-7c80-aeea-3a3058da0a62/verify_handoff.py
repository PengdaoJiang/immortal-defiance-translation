"""Read-only local checks; --freeze writes only this job's first handoff lock."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
JOB_REL = "build/cli-construction/m3-four-local-closures-20261007-bq/job-03"
TASK_ID = "01a115aa-f931-7c80-aeea-3a3058da0a62"
AH = "build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01"
AY = "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06"
BH = "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02"
A = "data/nomenclature/batches/attempts/M3-persons-20261007-local-issues/adjudication.md"
FIXED = {
    A: "71F936ADECB3057CF2F6187550E9D5DF3FC726B90B3E2E946525443FCE7A26F6",
    AY + "/handoff-locks.json": "9107B054DA09D7BBCAC305B2EB636C5C3C45841BF1FD86612870B053FA67AF2A",
    BH + "/handoff-locks.json": "2C35054E3E87F89A44365B8D79B93DDFAF4FD8F9030BAE9FB43988BA87861180",
}
SELECTED = [
    "AGENTS.md",
    "build/zh-critical.txt",
    "build/manifests/paragraphs.jsonl",
    "build/manifests/source-units.jsonl",
    "data/editorial/m2-chinese-nomenclature-snapshot.json",
    AH + "/producer.md",
    AH + "/decisions.md",
    AY + "/decisions.md",
    AY + "/handoff.md",
    BH + "/counter-review.md",
    BH + "/item-review.md",
    BH + "/use-review.md",
]
OUTPUTS = ["producer.md", "precise-delta.json", "handoff.md", "verify_handoff.py"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def record(path):
    return {"path": path, "sha256": sha((ROOT / path).read_bytes())}


def inspect():
    require(JOB == (ROOT / JOB_REL).resolve(), "Unexpected output directory")
    raw_identity = (JOB / "stdout.jsonl").read_bytes().splitlines()[0]
    identity = json.loads(raw_identity.decode("utf-8-sig"))
    require(identity.get("type") == "thread.started", "Missing actual thread.started")
    require(identity.get("thread_id") == TASK_ID, "Actual task identity mismatch")
    former_ids = [
        "01a1148f-9ada-70f2-a555-f2ba34d7971e",
        "01a1154b-0673-7170-8715-0d3e1aae2915",
        "01a1157b-60bf-79d1-879b-1b2c591e74ea",
        "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
    ]
    require(TASK_ID not in former_ids, "Local P must be a distinct actual task")
    expected = dict(FIXED)
    inherited = {}
    for rel, expected_hash in FIXED.items():
        require(record(rel)["sha256"] == expected_hash, "Direct input changed: " + rel)
        if rel.endswith("handoff-locks.json"):
            previous = read_json(ROOT / rel)
            for entry in previous["inputs"] + previous["outputs"]:
                path, value = entry["path"], entry["sha256"]
                if path in inherited:
                    require(inherited[path] == value, "Conflicting inherited lock: " + path)
                inherited[path] = value
    for rel in SELECTED:
        require(rel in inherited, "Input is not bound by prior P/C: " + rel)
        expected[rel] = inherited[rel]
    inputs = []
    for rel, value in expected.items():
        actual = record(rel)
        require(actual["sha256"] == value, "Selected input changed: " + rel)
        inputs.append(actual)

    delta = read_json(JOB / "precise-delta.json")
    require(len(delta["changes"]) == 1, "Exactly one delta required")
    change = delta["changes"][0]
    require(change["item_id"] == "NOM-003087" and change["issue"] == "R2", "Wrong scope")
    require(change["target_path"] == AH + "/producer.md", "Wrong target")
    target_bytes = (ROOT / change["target_path"]).read_bytes()
    require(sha(target_bytes) == change["target_sha256"], "Delta target hash mismatch")
    target = target_bytes.decode("utf-8-sig")
    old = "my second double、王林's second double／his second double"
    new = "my second double、Wang Lin's second double／his second double"
    require(change["old"] == old and change["new"] == new, "Unexpected literary delta")
    require(change["expected_old_occurrences"] == 1 and target.count(old) == 1,
            "Old anchor is not unique")
    require(change["target_line_1based"] == 97, "Wrong line locator")
    line = target.splitlines()[96]
    require(old in line, "Old anchor absent at line 97")
    require(new == old.replace("王林's", "Wang Lin's", 1), "Change exceeds mixed possessive")

    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig")
    wanted = {f"SU-000988-P{i:04d}" for i in range(1, 33)}
    wanted.update(f"SU-000987-P{i:04d}" for i in [44, 45, 49, 51, 52, 54, 55, 56])
    anchors = []
    seen = set()
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as stream:
        for raw in stream:
            row = json.loads(raw)
            pid = row["paragraph_id"]
            if pid not in wanted:
                continue
            require(pid not in seen, "Duplicate source paragraph ID: " + pid)
            seen.add(pid)
            require(sha(row["zh_critical"].encode("utf-8")) == row["critical_sha256"],
                    "Paragraph text/hash mismatch: " + pid)
            require(row["zh_critical"] in critical, "Paragraph absent from generated critical text: " + pid)
            anchors.append({"paragraph_id": pid, "critical_sha256": row["critical_sha256"]})
    require(seen == wanted, "Missing local evidence anchors")
    titles = []
    with (ROOT / "build/manifests/source-units.jsonl").open(encoding="utf-8-sig") as stream:
        for raw in stream:
            row = json.loads(raw)
            if row["source_unit_id"] in ["SU-000987", "SU-000988"]:
                require(row["heading_critical"] in critical, "Title absent from critical text")
                titles.append({key: row[key] for key in ["source_unit_id", "title_zh", "critical_sha256"]})
    require(len(titles) == 2, "Missing title records")
    for name in OUTPUTS:
        require((JOB / name).is_file(), "Missing local output: " + name)
    return {
        "checked_on": "2026-10-07",
        "scope": "NOM-003087 / R2 local P only",
        "result": "mechanical checks passed; no literary acceptance",
        "identity": {
            "source": JOB_REL + "/stdout.jsonl:first-line",
            "record": identity,
            "first_line_sha256_without_line_ending": sha(raw_identity),
        },
        "inputs": inputs,
        "delta_count": 1,
        "old_occurrence_count": 1,
        "target_line_1based": 97,
        "target_line_sha256_without_line_ending": sha(line.encode("utf-8")),
        "evidence_anchors": anchors,
        "title_anchors": titles,
        "limits": "Only selected local dependencies and exact anchors verified; no full 199-item rereview, formal installation, subject, receipt, C/A or acceptance.",
    }


def create_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def verify_frozen(report):
    lock = read_json(JOB / "handoff-locks.json")
    require(lock["task_id"] == TASK_ID, "Frozen identity mismatch")
    require(lock["identity"] == report["identity"], "Frozen identity evidence changed")
    require(lock["inputs"] == report["inputs"], "Frozen input set changed")
    for entry in lock["outputs"]:
        require(entry["path"].startswith(JOB_REL + "/"), "Output outside job")
        require(record(entry["path"])["sha256"] == entry["sha256"], "Frozen output changed")
    require(read_json(JOB / "verification.json") == report, "Frozen verification differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    lock_path = JOB / "handoff-locks.json"
    report_path = JOB / "verification.json"
    if args.freeze:
        require(not lock_path.exists() and not report_path.exists(), "Refusing to overwrite a prior freeze")
    report = inspect()
    if args.freeze:
        create_json(report_path, report)
        lock = {
            "schema_version": 1,
            "task_id": TASK_ID,
            "status": "frozen local producer proposal for independent bilingual C; not accepted",
            "scope": "NOM-003087 / R2 only",
            "path_base": str(ROOT),
            "identity": report["identity"],
            "inputs": report["inputs"],
            "outputs": [record(JOB_REL + "/" + name) for name in OUTPUTS + ["verification.json"]],
            "consumption": "producer.md in full plus the sole change in precise-delta.json; handoff.md supplies delivery boundaries",
            "review_boundary": "New actual independent bilingual C and eligible distinct A are required; old P/C/A do not pre-approve these bytes.",
            "self_hash": "Not embedded; printed after creation to avoid a circular hash",
        }
        create_json(lock_path, lock)
    if lock_path.exists():
        verify_frozen(report)
        print("FROZEN LOCAL P VERIFIED; NOT ACCEPTED")
        print("handoff-locks.json SHA256 " + sha(lock_path.read_bytes()))
    else:
        print("DRAFT LOCAL CHECKS PASSED; NOT FROZEN")
    print(json.dumps({"inputs": len(report["inputs"]), "paragraph_anchors": len(report["evidence_anchors"]),
                      "title_anchors": len(report["title_anchors"]), "delta_count": 1, "task_id": TASK_ID}))


if __name__ == "__main__":
    main()
