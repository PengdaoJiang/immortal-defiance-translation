"""Read-only checks for this two-edit delivery; never materializes or installs a base."""
import copy
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def verify():
    inputs = read(JOB / "input-locks.json")
    for item in inputs["inputs"]:
        raw = (ROOT / item["path"]).read_bytes()
        assert sha(raw) == item["sha256"], item["path"]
        assert len(raw) == item["bytes"], item["path"]
    with (JOB / "stdout.jsonl").open(encoding="utf-8-sig") as stream:
        first = json.loads(stream.readline())
    delta = read(JOB / "precise-delta.json")
    assert first == {"type": "thread.started", "thread_id": delta["task_id"]}
    assert len(delta["edits"]) == 2
    relation, syllables = delta["edits"]
    for edit in delta["edits"]:
        assert sha((ROOT / edit["file"]).read_bytes()) == edit["file_sha256"]
    assert relation["selector"]["pointer"] == "/deltas/3/uses/3/referent"
    base = read(ROOT / relation["file"])
    original = base["deltas"][3]["uses"][3]
    assert original["referent"] == relation["old"]
    assert all(original[k] == relation["selector"][k] for k in ("anchor", "surface", "occurrence"))
    matches = [u for group in base["deltas"] for u in group["uses"]
               if all(u.get(k) == relation["selector"][k] for k in ("anchor", "surface", "occurrence"))]
    assert len(matches) == relation["selector"]["expected_match_count"] == 1
    composed = copy.deepcopy(base)
    composed["deltas"][3]["uses"][3]["referent"] = relation["new"]
    assert relation["new"] != relation["old"]
    restored = copy.deepcopy(composed)
    restored["deltas"][3]["uses"][3]["referent"] = relation["old"]
    assert restored == base  # The sole JSON value change; all other fields survive.
    for key in ("english", "voice"):
        assert original[key] == relation["unchanged_assertions"][key]
    source_lock = original["source_lock"]
    assert source_lock["span_0_based"] == relation["unchanged_assertions"]["source_span_0_based_end_exclusive"]
    source_path = (ROOT / relation["file"]).parent / source_lock["file"]
    source_lines = source_path.read_bytes().splitlines()
    source_raw = source_lines[source_lock["line"] - 1]
    assert sha(source_raw) == source_lock["line_sha256"]
    record = json.loads(source_raw)
    assert record["paragraph_id"] == original["anchor"]
    assert record["source_line"] == source_lock["source_line"]
    text = record[source_lock["field"]]
    assert sha(text.encode()) == source_lock["text_sha256"] == relation["unchanged_assertions"]["source_text_sha256"]
    begin, end = source_lock["span_0_based"]
    assert text[begin:end] == original["surface"]
    wanted = {f"SU-001479-P{n:04}" for n in range(3, 10)}
    local = {r["paragraph_id"]: r for raw in source_lines
             if (r := json.loads(raw))["paragraph_id"] in wanted}
    found = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            r = json.loads(line)
            if r["paragraph_id"] in wanted:
                found[r["paragraph_id"]] = r
                if len(found) == len(wanted):
                    break
    assert set(local) == set(found) == wanted
    assert local == found
    old_md = (ROOT / syllables["file"]).read_bytes()
    old_line, new_line = (syllables[k].encode("utf-8") for k in ("old", "new"))
    assert old_md.splitlines()[syllables["selector"]["line_1_based"] - 1] == old_line
    assert old_md.count(old_line) == syllables["selector"]["expected_match_count"] == 1
    assert syllables["new"] == syllables["old"].replace("三音节", "四音节", 1)
    new_md = old_md.replace(old_line, new_line, 1)
    assert new_md.replace(new_line, old_line, 1) == old_md
    snap = read(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    assert base["source_binding"] == inputs["source_binding"]
    assert snap["chinese_projection_sha256"] == inputs["source_binding"]["chinese_projection_sha256"]
    assert snap["source_critical_sha256"] == inputs["source_binding"]["critical_text_sha256"]
    if (JOB / "handoff-locks.json").exists():
        handoff = read(JOB / "handoff-locks.json")
        for item in handoff["outputs"]:
            assert sha((JOB / item["path"]).read_bytes()) == item["sha256"]
    return {
        "task_id": delta["task_id"], "result": "passed",
        "direct_input_files_checked": len(inputs["inputs"]),
        "edit_count": 2, "unique_selector_match_counts": [1, 1],
        "json_changed_pointer": relation["selector"]["pointer"],
        "markdown_change": "producer.md L43 三音节→四音节 only",
        "source_paragraphs_compared": sorted(wanted),
        "source_span": [3, 6], "english_voice_all_other_fields_unchanged": True,
        "composed_markdown_sha256_in_memory": sha(new_md),
        "scope_limit": "有限字节、定位与继承检查；没有重审51条、重算F0CA或执行正式安装/M3验收。"
    }

if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
