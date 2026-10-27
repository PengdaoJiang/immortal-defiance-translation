"""Read-only checks for the frozen Chinese proposal; no project assembly."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import sys

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def rows(name):
    with (ROOT / "data/nomenclature" / (name + ".tsv")).open(
        encoding="utf-8-sig", newline=""
    ) as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def check():
    locks = read_json(JOB / "input-locks.json")["locks"]
    for lock in locks:
        assert sha(ROOT / lock["path"]) == lock["sha256"], lock["path"]
    delta = read_json(JOB / "precise-chinese-delta.json")
    ident = read_json(JOB / "identity.json")["event"]
    with (JOB / "stdout.jsonl").open(encoding="utf-8") as handle:
        assert ident == json.loads(handle.readline())
    assert ident["thread_id"] == delta["task_id"]
    item_id = delta["item_id"]
    item = next(row for row in rows("items") if row["item_id"] == item_id)
    assert item["notes"] == delta["item_delta"]["old"]
    replacement = dict(item, notes=delta["item_delta"]["new"])
    assert {k for k in item if item[k] != replacement[k]} == {"notes"}
    assert delta["meaning"]["novel_sense"] in replacement["notes"]
    tables = {
        key: [row for row in rows(key) if row["item_id"] == item_id]
        for key in ("forms", "chinese-origins", "name-analysis")
    }
    recorded = read_json(JOB / "local-subject-check.json")
    for label, row in (("old", item), ("proposed", replacement)):
        assert pipeline.nomenclature_item_subject_sha256(
            item_id, "M2", item_owners={item_id: row}, tables=tables
        ) == recorded[label + "_item_m2_subject"]
        assert pipeline.m2_n1_batch_subject_sha256(
            [item_id], item_owners={item_id: row}, tables=tables
        ) == recorded[label + "_singleton_m2_batch_subject"]
    sd = delta["screening_delta"]
    doc = read_json(ROOT / sd["input"]["path"])
    before = sd["before"]
    assert doc["dispositions"][15] == before
    remaining = sd["after_remaining_group"]
    single = sd["proposed_single_member_group"]
    expected = copy.deepcopy(before)
    expected["input_ids"].remove("item:" + item_id)
    expected["item_ids"].remove(item_id)
    expected["local_anchors"].pop(2)
    assert expected == remaining
    for key in ("input_ids", "item_ids"):
        assert sorted(remaining[key] + single[key]) == sorted(before[key])
    assert single["input_ids"] == ["item:" + item_id]
    assert single["identity_change"] is True
    assert single["mode"] == before["mode"] == "no-additional-external"
    assert single["required_claim_ids"] == []
    assert not any(g["group_id"] == single["group_id"] for g in doc["dispositions"])
    for label, group in (
        ("old_n07_record", before),
        ("proposed_remaining_n07_record", remaining),
        ("proposed_single_member_record_without_future_ca", single),
    ):
        assert pipeline.canonical_payload_sha256(group) == recorded[label]
    for group in (remaining, single):
        for ref in group["evidence"]:
            assert sha(ROOT / ref["path"]) == ref["sha256"]
    local = [json.loads(line) for line in (JOB / "local-source.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(local) == 80 and len({p["paragraph_id"] for p in local}) == 80
    wanted = {p["paragraph_id"]: p for p in local}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as handle:
        actual = {p["paragraph_id"]: p for p in map(json.loads, handle) if p["paragraph_id"] in wanted}
    assert wanted == actual
    for lock in single["local_anchors"]:
        text = wanted[lock["anchor"]]["zh_critical"]
        assert pipeline.sha256_text(text) == lock["sha256"]
    for overlay in delta["superseded_consumption"]:
        path = ROOT / overlay["input"]["path"]
        assert sha(path) == overlay["input"]["sha256"]
        selector = overlay["selector"]
        if selector.startswith("/item_records/17/"):
            old = read_json(path)["item_records"][17][selector.rsplit("/", 1)[1]]
        elif selector.startswith("line 58/"):
            old = json.loads(path.read_text(encoding="utf-8").splitlines()[57])[selector.rsplit("/", 1)[1]]
        else:
            old = path.read_text(encoding="utf-8").splitlines()[784]
        assert old == overlay["old"]
    ac = read_json(ROOT / delta["downstream_consumers"][0]["path"])
    assert ac["items"][2]["item_id"] == item_id
    assert ac["items"][2]["notes"] == item["notes"]
    assert ac["origins"][100]["claim_id"] == "ZHOR-006130"
    assert ac["screening_groups"][0] == before
    snapshot = read_json(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    assert snapshot["chinese_projection_sha256"] == recorded["current_project_projection"]
    return {
        "task_id": delta["task_id"], "passed": True,
        "input_files_unchanged": len(locks), "source_paragraphs_exact": len(local),
        "item_fields_changed_in_memory": ["notes"],
        "input_set_preserved": True, "remaining_n07_member_count": len(remaining["item_ids"]),
        "new_semantic_review_members": single["item_ids"],
        "historical_meaning_overlays_checked": len(delta["superseded_consumption"]),
        "standard_local_subjects_recomputed": True,
        "full_project_assembly_or_acceptance": False,
        "project_writes": 0,
    }


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
