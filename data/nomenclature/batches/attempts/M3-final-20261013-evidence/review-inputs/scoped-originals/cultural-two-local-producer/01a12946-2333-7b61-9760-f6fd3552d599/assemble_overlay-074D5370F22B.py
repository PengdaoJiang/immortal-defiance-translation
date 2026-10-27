"""Reproduce the local review payload. Refuses to touch a frozen job."""
from pathlib import Path
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert not (JOB / "handoff-locks.json").exists(), "Frozen: no further writes"
CU = "build/cli-construction/m3-cultural-second-resume-20261007-cu/job-01/"
DD = "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-01/"
BL = "build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02/"
ADJ = "data/nomenclature/batches/attempts/M3-cultural-20261011-local-issues/adjudication.md"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def js(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def write_json(name, data):
    (JOB / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def description(path, raw):
    return {"path": path, "sha256": sha(raw), "bytes": len(raw)}


assert sha((ROOT / (CU + "handoff-locks.json")).read_bytes()) == "4B817D33680DC435145C950AD1FA9FD044A1B7F36CD63E0D9B414871D17D8ED5"
assert sha((ROOT / (DD + "handoff-locks.json")).read_bytes()) == "0BA6288692F7F878108004C74C585C369F31A212204BF6719162C6BF6F31CD19"
cu_handoff = js(CU + "handoff-locks.json")
dd_handoff = js(DD + "handoff-locks.json")
cu_inputs = js(CU + "input-locks.json")
expected = {x["path"]: x["sha256"] for x in cu_inputs["inputs"]}
for prefix, handoff in [(CU, cu_handoff), (DD, dd_handoff)]:
    expected.update({prefix + x["path"]: x["sha256"] for x in handoff["outputs"]})
scan_scope = (
    [CU + x for x in cu_handoff["effective_representation"]["mandatory_current"]]
    + [CU + "item-index.tsv"]
    + cu_handoff["effective_representation"]["mandatory_old_literary_files"]
)
input_paths = list(dict.fromkeys([
    "AGENTS.md", "data/governance/schema.md", ADJ,
    CU + "handoff-locks.json", CU + "input-locks.json",
    DD + "handoff-locks.json", DD + "input-locks.json",
    DD + "review.md", DD + "use-review.md", DD + "item-review.md",
    *scan_scope,
    "build/zh-critical.txt", "build/manifests/paragraphs.jsonl",
    "data/editorial/m2-chinese-nomenclature-snapshot.json",
]))
locked = []
for path in input_paths:
    raw = (ROOT / path).read_bytes()
    if path in expected and path not in ["AGENTS.md", "data/governance/schema.md"]:
        assert sha(raw) == expected[path], path
    locked.append(description(path, raw))

first = (JOB / "stdout.jsonl").open("rb").readline()
event = json.loads(first)
assert event == {"type": "thread.started", "thread_id": "01a12946-2333-7b61-9760-f6fd3552d599"}
identity = {
    "source": "this job stdout.jsonl first thread.started; host-owned file is read-only",
    "event": event,
    "first_event_bytes_sha256": sha(first),
    "first_event_bytes": len(first),
    "mutable_stdout_whole_file_not_locked": True,
}
write_json("identity.json", identity)
write_json("input-locks.json", {
    "producer_task_id": event["thread_id"],
    "upstream_task_ids": [cu_handoff["producer_task_id"], dd_handoff["counter_reviewer_task_id"],
                          "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"],
    "scope": "R1 NOM-000015 and Q1 NOM-000409 only",
    "source_binding": cu_handoff["source_binding"],
    "projection_check": "inherited value, no fresh full-project recomputation",
    "inputs": locked,
    "reading_limit": "Full-file hashes bind bytes; actual reading is recorded in reading-scope.md.",
})

r1_old = "001921P22仍说未能真正成一整体。"
r1_new = (
    "001921P22的“当年的他”回顾过去九十八道神通强合而未能真正凝成一道；"
    "P23“但眼下”转到现时，不算真身可将九道神通融入身体，算上真身则因其奇异，"
    "经压缩凝聚可达三十六道神通。P24以从前散兵无将、如今已有将领但将领尚弱作比，"
    "说明已有实质进展；不能说现时仍全然未融，也不能说现时已将九十八／九十九道神通完美融一。"
    "这里计数的是神通，沿前述术数词形；1910的当时不成、1911的强合非真融与1912的欲学仍各在原时点成立。"
)
specs = [
    ("R1-CU-use43", "R1", "NOM-000015", CU + "use-decisions.md", 43, r1_old, r1_new),
    ("Q1-BL-producer293", "Q1", "NOM-000409", BL + "producer.md", 293, "2033P51", "2033P50"),
    ("Q1-CU-producer46", "Q1", "NOM-000409", CU + "producer.md", 46, "2033P51", "2033P50"),
    ("Q1-CU-index45", "Q1", "NOM-000409", CU + "item-index.tsv", 45, "2033P51", "2033P50"),
]
(JOB / "payload").mkdir(exist_ok=True)
replacements = []
for ident, issue, item, path, number, old_text, new_text in specs:
    raw = (ROOT / path).read_bytes()
    lines = raw.splitlines(keepends=True)
    old = lines[number - 1]
    assert old.count(old_text.encode("utf-8")) == 1
    new = old.replace(old_text.encode("utf-8"), new_text.encode("utf-8"), 1)
    old_path, new_path = f"payload/{ident}.old.txt", f"payload/{ident}.new.txt"
    (JOB / old_path).write_bytes(old)
    (JOB / new_path).write_bytes(new)
    replacements.append({
        "id": ident, "issue": issue, "item_id": item,
        "target_path": path, "target_sha256": sha(raw), "line_number": number,
        "byte_offset": sum(map(len, lines[:number - 1])),
        "old_fragment": old_text, "new_fragment": new_text,
        "old": description(old_path, old), "new": description(new_path, new),
    })
write_json("overlay.json", {
    "producer_task_id": event["thread_id"], "role": "producer", "stage": "M3",
    "status": "proposed_local_successor_awaiting_new_independent_C_A",
    "application": "Virtual whole-line replacement on the exact locked base; do not edit original P/C files. Only the main task may install an adjudicated successor.",
    "precedence": "These four replacements override only their target lines in the CU effective composite. All other CU/BL/BZ conditions, source voices, usage and N2 limits remain mandatory under the CU handoff resolution. The index source paths remain base provenance; resolve them through this overlay.",
    "scan_scope": scan_scope, "index_path": CU + "item-index.tsv",
    "replacements": replacements,
})

windows = {1143: [(1, 6), (9, 10), (20, 20), (27, 27)],
           1910: [(16, 18)], 1911: [(1, 1), (31, 33)], 1912: [(54, 54)],
           1921: [(20, 26)], 1994: [(50, 52)], 2033: [(48, 52)], 2045: [(62, 66)]}
paragraphs = []
with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as handle:
    for line in handle:
        record = json.loads(line)
        unit = int(record["source_unit_id"][3:])
        if unit in windows and any(a <= record["ordinal"] <= b for a, b in windows[unit]):
            paragraphs.append({key: record[key] for key in ["paragraph_id", "zh_critical", "critical_sha256"]})
assert len(paragraphs) == 38
write_json("source-evidence.json", {
    "source_path": "build/manifests/paragraphs.jsonl",
    "source_sha256": cu_handoff["source_binding"]["paragraphs_sha256"],
    "reading_date": "2026-10-11", "scope": "38 directly displayed local paragraphs, not whole-book rereading",
    "paragraphs": paragraphs,
})
print(json.dumps({"created": "local input locks, identity, four old/new line pairs, overlay and 38 source anchors",
                  "input_count": len(locked), "overlay_sha256": sha((JOB / "overlay.json").read_bytes())}))
