"""Bounded reproducible preparation; never writes outside this directory."""
import copy
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TASK = "/root/m3_p_places_materials"
FB = "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build"
BASE = FB + "/candidate-combination"
EY = "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-04/build"
FN = "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn"
FN1 = FN + "/job-01/build/candidate-root/packages"
FN2 = FN + "/job-02/build"
FD = "build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md"
FS = "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification/REPORT.md"
PACKAGES = {"FORMATIONS": 78, "MATERIALS": 146, "MEASURES": 18, "PLACES": 369, "WANGLIN": 15, "0078": 18}
NEW = {
    "NOM-000175": {
        "english_main": "sea of blood",
        "conditional_forms": [
            {"form": "a sea of blood", "condition": "未定指或新引入所指；不按初现机械决定冠词。"},
            {"form": "the sea of blood", "condition": "所指已建立或当地限定已足，包括有明确所属国土的定指。"}],
        "conditional_limit": "小写描述性检索词头不是可数sea在句中无冠词的许可；限清水国事例。保惨烈意象转为可发动的超自然实况，不定永久地点；不并NOM-000298、其它血系术法或尸山血海/血海深仇成语。",
        "rationale_section": "NOM-000175 血海：`sea of blood`"},
    "NOM-001327": {
        "english_main": "Flamevein Peak",
        "conditional_forms": [
            {"form": "Flamevein Peak", "condition": "NOM-001327规范表层炎脉峰。"},
            {"form": "Mount Flamevein", "condition": "FORM-000483炎脉山表层；同一山，不随机换用地类。", "form_id": "FORM-000483"}],
        "conditional_limit": "同一炎脉山根，毁损或换主人不新增实体；不是火山定论，不混炎栾人名。",
        "rationale_section": "NOM-001327 炎脉峰：`Flamevein Peak`"},
    "NOM-003296": {
        "english_main": "the state of Wu",
        "conditional_forms": [
            {"form": "the state of Wu", "condition": "完整检索主形及需显明政治体类别的实际构式。"},
            {"form": "Wu", "condition": "国别已明确的当地短式，依in/from/across等句法。"}],
        "conditional_limit": "不因皇帝强判Kingdom或Empire，不移入现实吴国史；完整主形不要求每次重复state。",
        "rationale_section": "NOM-003296 吴国：`the state of Wu`"},
    "NOM-003297": {
        "english_main": "the state of Sun",
        "conditional_forms": [
            {"form": "the state of Sun", "condition": "首名或需明政治体类别，以state避免太阳误读。"},
            {"form": "Sun", "condition": "国别已明确的当地短式；不是sun、Grandson或Gongsun。"}],
        "conditional_limit": "按孙国自己的P行第二位置及1596P14定位，不用Wu，不与公孙国尾部子串合并；不因皇帝强判Kingdom或Empire。",
        "rationale_section": "NOM-003297 孙国：`the state of Sun`"},
}
INPUTS = {}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    data = (ROOT / path).read_bytes()
    INPUTS[path] = {"path": path, "sha256": digest(data), "bytes": len(data)}
    return data.decode("utf-8-sig")


def rows(path):
    return list(csv.DictReader(read(path).splitlines(), delimiter="\t"))


def lines(path):
    return [(i, json.loads(s), digest(s.encode("utf-8"))) for i, s in enumerate(read(path).splitlines(), 1) if s]


def jsonbytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def jsonlbytes(records):
    return ("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in records)).encode("utf-8")


def main():
    if (HERE / "output-locks.json").exists():
        lock = json.loads((HERE / "output-locks.json").read_text(encoding="utf-8"))
        for obj in lock["files"]:
            assert digest((HERE / obj["path"]).read_bytes()) == obj["sha256"], obj["path"]
        inp = json.loads((HERE / "input-locks.json").read_text(encoding="utf-8"))
        for obj in inp["files"]:
            assert digest((ROOT / obj["path"]).read_bytes()) == obj["sha256"], obj["path"]
        print(json.dumps({"status": "locked preparation verified; zero writes", "outputs": len(lock["files"]), "inputs": len(inp["files"])}, ensure_ascii=False))
        return

    for p in ["AGENTS.md", "data/governance/schema.md", "docs/workflow/continuation-20260919.md", FB + "/handoff.md", FB + "/reconciliation-report.md", BASE + "/output-locks.json", FD, FS, FN2 + "/correspondence.md", FN2 + "/input-output-locks.json", EY + "/handoff.md", EY + "/representation-report.md", EY + "/input-locks.json", EY + "/output-locks.json", EY + "/four-multiple-expression-boundaries.jsonl", EY + "/boundary-interfaces.json", EY + "/old-owner-comparisons.jsonl", BASE + "/materialization/owner-preparation-sources/FA-preparation-notes.md", BASE + "/materialization/owner-preparation-sources/FA-reading-limits.md", BASE + "/materialization/owner-preparation-sources/FA-transliteration-values.tsv", BASE + "/materialization/owner-preparation-sources/FA-pinyin-evidence.jsonl"]:
        read(p)
    assert INPUTS[BASE + "/output-locks.json"]["sha256"] == "4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB"
    assert INPUTS[FD]["sha256"] == "C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747"
    assert INPUTS[EY + "/output-locks.json"]["sha256"] == "B82698E5B39352D1CAA594FB66C640DD652E0B215F0D76FBDF81454734A51DD8"

    items = {r["item_id"]: r for r in rows("data/nomenclature/items.tsv")}
    forms = rows("data/nomenclature/forms.tsv")
    assert any(r["form_id"] == "FORM-000483" and r["item_id"] == "NOM-001327" for r in forms)
    sels = {r["item_id"]: r for r in rows(BASE + "/nomenclature/english-main-selections.tsv")}
    owner_map = {r["item_id"]: r for r in rows(BASE + "/materialization/owner-id-map.tsv")}
    entities = {r["entity_id"]: r for r in rows(BASE + "/termbase/entities.tsv")}
    terms = {r["term_id"]: r for r in rows(BASE + "/termbase/terms.tsv")}
    ey = {r["item_id"]: (i, r, h) for i, r, h in lines(EY + "/item-representations.jsonl")}
    assert len(ey) == 326
    inherited = []
    members = {}
    for package, expected in PACKAGES.items():
        path = FN1 + "/M3-N2N4-20261011-" + package + "/members.jsonl"
        data = lines(path)
        assert len(data) == expected
        for i, r, h in data:
            item = r["item_id"]
            assert item not in members
            members[item] = r
            inherited.append({
                "item_id": item, "package": r["original_package"], "member_source": {"path": path, "line_1_based": i, "line_sha256": h},
                "disposition": "inherit unchanged effective locked P/A and actual-use payload, subject only to explicit local delta in this preparation",
                "p_source_reference": r["p_source_reference"], "effective_a_references": r["effective_a_references"],
                "fb_current_main_selection_surface": r["fb_current_main_selection_surface"],
                "actual_payload_record_count_not_unique_uses": len(r["aggregate_actual_use_records"]),
                "actual_payload_access": "complete aggregate_actual_use_records and source records at the locked member_source; no payload deletion or blanket renaming authorized",
                "m2_current_item": items[item],
                "representation_producer_task": TASK,
            })
            for ref in r["effective_a_references"]:
                if ref["path"] not in INPUTS:
                    read(ref["path"])
                assert INPUTS[ref["path"]]["sha256"] == ref["sha256"]
            p = r["p_source_reference"]
            if p["resolved_file_path"] not in INPUTS:
                read(p["resolved_file_path"])
            assert INPUTS[p["resolved_file_path"]]["sha256"] == p["sha256"]
    assert len(members) == 644
    for pkg in ["M3-formations-20261007-local-final", "M3-materials-20261007-local-rework", "M3-materials-20261007-final-will", "M3-measures-20261007-local-rework", "M3-measures-20261007-final-986", "M3-wanglin-20261007-local-rework", "M3-wanglin-20261007-final-benefactor"]:
        read("data/nomenclature/batches/attempts/" + pkg + "/adjudication.md")
    for name in ["places-W-use-review.md", "places-AY-use-review.md", "places-BS-use-review-after.md"]:
        read(EY + "/evidence/shared/" + name)

    deltas = []
    for line_no, r, line_hash in lines(FN2 + "/localized-after-delta.jsonl"):
        item = r["item_id"]
        if item not in members:
            continue
        s = sels[item]
        for f, val in r["before"].items():
            assert s[f] == val, (item, f)
        after = copy.deepcopy(NEW.get(item, r["after"]))
        after["raw_selected_expression"] = after["english_main"]
        after["selection_state"] = "producer-prepared representation; pending final combination and independent C/A"
        owner_id = s["standard_owner_id"]
        owner = (entities if owner_id.startswith("ENT-") else terms)[owner_id]
        delta = {
            "item_id": item, "producer_task_id": TASK, "status": "preparation-only; not-final-P-freeze; not-accepted",
            "decision_kind": "new-representative-headword-with-inherited-constructions" if item in NEW else "exact-inheritance-of-adjudicated-FN02-after",
            "fb_carrier": {"path": BASE + "/nomenclature/english-main-selections.tsv", "key": {"item_id": item, "rendering_id": s["rendering_id"], "standard_owner_id": owner_id}},
            "before": {f: s[f] for f in ["english_main", "raw_selected_expression", "conditional_constructions", "conditional_limit", "selection_state"]},
            "after": after,
            "owner_carrier": {"path": BASE + ("/termbase/entities.tsv" if owner_id.startswith("ENT-") else "/termbase/terms.tsv"), "key": owner_id, "field": "en_preferred", "before": owner["en_preferred"], "after": after["english_main"]},
            "fn02_input": {"path": FN2 + "/localized-after-delta.jsonl", "line_1_based": line_no, "line_sha256": line_hash, "record": r},
            "p_source_reference": members[item]["p_source_reference"], "effective_a_references": members[item]["effective_a_references"],
            "propagation": "Update current selection surfaces, matching current REND/owner and conditional payload by item/key, preserving original nested source records. No global string replacement. Allocate any missing standard IDs only at FS/job-01.",
        }
        deltas.append(delta)
    assert len(deltas) == 15, len(deltas)
    after_map = {d["item_id"]: d["after"] for d in deltas}
    owner_confirmations = []
    category_counts = {}
    for item, (line_no, r, line_hash) in ey.items():
        m = owner_map[item]
        oid = m["candidate_standard_id"]
        before = copy.deepcopy((entities if oid.startswith("ENT-") else terms)[oid])
        after = copy.deepcopy(before)
        assert before["category"] == r["carrier_values"]["category"]
        assert before["pinyin"]
        assert items[item]["kind"] == r["current_item_unchanged"]["kind"]
        assert items[item]["zh_form"] == r["current_item_unchanged"]["zh_form"]
        assert before["category"] == items[item]["kind"]
        if item in after_map:
            after["en_preferred"] = after_map[item]["english_main"]
        assert after["en_preferred"]
        after["notes"] = "M3准备稿，未接受；" + item + "；类别/字形依当前正式中文；拼音确认承接EY04原值或FA补值，不确定作者定音/姓界；英语及实际用法继承锁P/A并受本任务localized-after-delta约束；不得全局替换同形。"
        owner_confirmations.append({
            "item_id": item, "producer_task_id": TASK, "local_owner_key": r["local_owner_key"],
            "fb_standard_owner_id_unchanged": oid, "carrier_table": m["owner_table"],
            "before": before, "after": after, "current_chinese": items[item],
            "current_forms": [f for f in forms if f["item_id"] == item],
            "ey04_reference": {"path": EY + "/item-representations.jsonl", "line_1_based": line_no, "line_sha256": line_hash},
            "fb_owner_mapping_unchanged": m,
            "representation_basis": {"category": r["category_basis"], "pinyin": "Exact FA supplement already in FB, or exact nonblank EY04 transcription; literary confirmation scope/limits in producer-preparation.md", "old_owner_action": "no unconditional same-form reuse; preserve 44 comparison dispositions", "english": "unchanged effective P/A except exact localized delta"},
        })
        category_counts[before["category"]] = category_counts.get(before["category"], 0) + 1

    wanted = {f"SU-000090-P{i:04d}" for i in range(16, 23)} | {f"SU-001596-P{i:04d}" for i in range(10, 17)} | {f"SU-001813-P{i:04d}" for i in range(1, 5)} | {f"SU-001866-P{i:04d}" for i in range(33, 40)} | {f"SU-001867-P{i:04d}" for i in range(1, 7)} | {"SU-001828-P0032"}
    anchors = []
    paragraph_path = "build/manifests/paragraphs.jsonl"
    for i, r, h in lines(paragraph_path):
        if r["paragraph_id"] in wanted:
            anchors.append({"source_file": paragraph_path, "line_1_based": i, "source_record_line_sha256": h, "paragraph": r})
    assert len(anchors) == len(wanted)
    critical = read("build/zh-critical.txt")
    assert INPUTS["build/zh-critical.txt"]["sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
    assert INPUTS[paragraph_path]["sha256"] == "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204"
    result = {"status": "preparation checks only; no independent literary acceptance", "task_id": TASK, "members": len(members), "package_counts": PACKAGES, "owner_rows": len(owner_confirmations), "owner_categories": category_counts, "localized_object_deltas": len(deltas), "new_headword_decisions": sorted(NEW), "new_standard_ids": 0, "new_external_accesses": 0, "m2_snapshot_given_and_entry_confirmed": "423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53", "m2_chinese_projection_given_and_entry_confirmed": "9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC", "critical_file_sha256": INPUTS["build/zh-critical.txt"]["sha256"], "selected_paragraphs": len(anchors), "full_actual_use_reread_claimed": False}
    outputs = {
        "member-inheritance.jsonl": jsonlbytes(inherited),
        "localized-after-delta.jsonl": jsonlbytes(deltas),
        "owner-confirmations.jsonl": jsonlbytes(owner_confirmations),
        "selected-anchors.jsonl": jsonlbytes(anchors),
        "self-check.json": jsonbytes(result),
        "input-locks.json": jsonbytes({"task_id": TASK, "status": "exact consumed file locks; does not assert reading every byte as literary reasoning", "reused_independent_check": [FD, FS], "files": list(INPUTS.values())}),
    }
    for filename, data in outputs.items():
        (HERE / filename).write_bytes(data)
    lock = {"task_id": TASK, "status": "frozen producer preparation only; no future final candidate approval", "files": []}
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name != "output-locks.json":
            data = path.read_bytes()
            lock["files"].append({"path": path.name, "sha256": digest(data), "bytes": len(data)})
    (HERE / "output-locks.json").write_bytes(jsonbytes(lock))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
