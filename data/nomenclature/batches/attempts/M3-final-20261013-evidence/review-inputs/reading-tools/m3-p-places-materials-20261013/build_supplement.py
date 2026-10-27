"""Join explicit P choices to exact locked keys. No classification or ID allocation.

Only writes generated supplementary artifacts beside this script, never source tables.
An existing output lock changes this command into verification-only mode.
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TASK = "/root/m3_p_places_materials"
PREP = "build/native-construction/m3-p-places-materials-20261013"
LEDGER = "build/native-construction/m3-final-single-combination-20261013/strategy-gap-ledger.tsv"
BASE = "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination"
FN = "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/candidate-root/packages"
AF = "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02"
AX = "build/cli-construction/m3-resume-review-rework-20261007-ax/job-01"
CC = "build/cli-construction/m3-six-ready-counters-20261007-cc/job-06"
ENUM = {"pinyin", "established-term", "semantic-calque", "descriptive-compound", "hybrid", "literary-neologism"}
INPUTS, CACHE = {}, {}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    if path not in CACHE:
        b = (ROOT / path).read_bytes()
        INPUTS[path] = {"path": path, "sha256": sha(b), "bytes": len(b)}
        CACHE[path] = b.decode("utf-8-sig")
    return CACHE[path]


def rows(path):
    return list(csv.DictReader(read(path).splitlines(), delimiter="\t"))


def jlines(path):
    return [json.loads(x) for x in read(path).splitlines() if x]


def write(name, obj, jsonl=False):
    if jsonl:
        content = "".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in obj)
    else:
        content = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    (HERE / name).write_bytes(content.encode("utf-8"))


def locked_file(locator):
    path, n = locator.rsplit(":", 1)
    lines = read(path).splitlines()
    return {"path": path, "line_1_based": int(n), "sha256": INPUTS[path]["sha256"], "text": lines[int(n)-1]}


def verify():
    for lock_name, basedir in [("input-locks.json", ROOT), ("output-locks.json", HERE)]:
        lock = json.loads((HERE / lock_name).read_text(encoding="utf-8"))
        for f in lock["files"]:
            b = (basedir / f["path"]).read_bytes()
            assert sha(b) == f["sha256"] and len(b) == f["bytes"], f["path"]
    print("Locked supplement verified; zero writes.")


def main():
    if (HERE / "output-locks.json").exists():
        verify()
        return
    authored = json.loads(read(PREP + "/strategy-supplement-20261013/author-selections.json"))
    english = json.loads(read(PREP + "/strategy-supplement-20261013/english-choices.json"))["choices"]
    ledger = [r for r in rows(LEDGER) if r["P_scope"] == "places-materials"]
    assert INPUTS[LEDGER]["sha256"] == "F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323"
    assert len(ledger) == 509
    explicit = {}
    for g in authored["groups"]:
        assert g["strategy"] in ENUM
        for n in g["ids"].split():
            item = f"NOM-{int(n):06}"
            assert item not in explicit
            explicit[item] = g
    assert len(explicit) == 505
    four = {r["item_id"]: r for r in jlines(PREP + "/supplement-rendering-fields-20261013/rendering-fields.jsonl")}
    assert {f"NOM-{n:06}" for n in authored["inherit_earlier_four_heads"]} == set(four)
    assert set(explicit) | set(four) == {r["item_id"] for r in ledger}
    assert not set(explicit) & set(four)
    members = {r["item_id"]: r for r in jlines(PREP + "/member-inheritance.jsonl")}
    assert len(members) == 644
    selections = {r["item_id"]: r for r in rows(BASE + "/nomenclature/english-main-selections.tsv")}
    rend = {r["rendering_id"]: r for r in rows(BASE + "/nomenclature/rendering-candidates.tsv")}
    names = rows(BASE + "/nomenclature/name-analysis.tsv")
    entities = {r["entity_id"]: r for r in rows(BASE + "/termbase/entities.tsv")}
    terms = {r["term_id"]: r for r in rows(BASE + "/termbase/terms.tsv")}
    current_items = {r["item_id"]: r for r in rows("data/nomenclature/items.tsv")}
    rows("data/nomenclature/forms.tsv")
    report_path = PREP + "/strategy-supplement-20261013/supplement.md"
    read(report_path)
    read(PREP + "/strategy-supplement-20261013/isolated-carrier-notices.json")
    for p in ["AGENTS.md", "data/governance/schema.md", PREP + "/producer-preparation.md", PREP + "/localized-after-delta.jsonl", PREP + "/input-locks.json", PREP + "/output-locks.json", PREP + "/supplement-rendering-fields-20261013/supplement.md", PREP + "/supplement-rendering-fields-20261013/input-locks.json", PREP + "/supplement-rendering-fields-20261013/output-locks.json", "build/native-construction/m3-final-single-combination-20261013/current-field-exceptions.tsv", "build/cli-construction/root-m3-entry-witness-20261013/continuation-before-four-p-status.md", "build/native-construction/m3-final-independent-channel-20261013/supplement-continuation-version-drift-20261013/REPORT.md", AF + "/formation-decisions.md", AF + "/formation-forms.tsv", AX + "/counter-review.md", AX + "/item-review.tsv", AX + "/form-review.tsv", CC + "/counter-review.md", CC + "/review-index.md", "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/item-form-adjudication.tsv", "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md", "data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/adjudication.md", "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md"]:
        read(p)
    assert INPUTS[PREP + "/output-locks.json"]["sha256"] == "42C2DE0A0C4020F0A5E89E4A2169D00BCD8C9E0BAF567943560A4249B9F35767"
    assert INPUTS[PREP + "/supplement-rendering-fields-20261013/output-locks.json"]["sha256"] == "8D8862A52A6EF97057FBE8E97AB6121518C39CD58A136D955D295929213B5DDE"
    records = []
    for r in ledger:
        item = r["item_id"]
        assert item in members
        p = members[item]["p_source_reference"]
        p_evidence = locked_file(p["locator"])
        assert p_evidence["sha256"] == p["sha256"]
        for a in members[item]["effective_a_references"]:
            read(a["path"])
            assert INPUTS[a["path"]]["sha256"] == a["sha256"]
        base = {"item_id": item, "package": r["package"], "producer_task_id": TASK, "status": "P strategy supplement; no acceptance", "ledger_before": r, "m2_zh_form": current_items[item]["zh_form"], "m2_sense_and_structure": current_items[item]["notes"], "exact_prior_P": p_evidence, "effective_A_references": members[item]["effective_a_references"], "inherited_actual_use_location": members[item]["member_source"], "conditions": "All effective prior conditions, voices, ambiguities and application limits survive. Strategy does not affirm stale English snapshot values; explicit later choices have priority."}
        if item in four:
            base.update({"action": "inherit already frozen four-head supplement, do not allocate a rendering ID", "before": four[item]["before"], "after": four[item]["after"], "target": four[item]["target"], "english_form_guard": four[item]["english_form_guard"], "earlier_locked_record": four[item]})
        else:
            g = explicit[item]
            assert g["package"] == r["package"]
            rr = rend[r["selected_REND"]]
            assert rr["item_id"] == item and rr["strategy"] == r["selected_REND_strategy"] == ""
            if rr["english_form"] != r["current_english"]:
                inherited = {x["item_id"]: x for x in jlines(PREP + "/localized-after-delta.jsonl")}
                assert item in inherited, (item, rr["english_form"], r["current_english"])
                base["earlier_localized_delta_has_priority_over_FB_snapshot"] = inherited[item]
            base.update({"action": "set selected REND strategy only", "target": {"table": "nomenclature/rendering-candidates.tsv", "selector": {"rendering_id": rr["rendering_id"], "item_id": item}}, "before": {"strategy": ""}, "after": {"strategy": g["strategy"]}, "reason_group": g["group"], "reasoning_ref": report_path, "english_snapshot_guard_not_final_approval": r["current_english"]})
        records.append(base)
    name_delta = []
    superseded = []
    for n in names:
        item = n["item_id"]
        if item not in explicit and item not in four:
            continue
        if n["status"] == "superseded":
            superseded.append(n["name_analysis_id"])
            continue
        strategy = explicit[item]["strategy"] if item in explicit else four[item]["after"]["strategy"]
        name_delta.append({"item_id": item, "producer_task_id": TASK, "target": {"table": "nomenclature/name-analysis.tsv", "selector": {"name_analysis_id": n["name_analysis_id"], "item_id": item}}, "before": {"recommended_strategy": n["recommended_strategy"]}, "after": {"recommended_strategy": strategy}, "untouched": "all other fields including status, Chinese structure, notes, disclosure and review receipt", "reason": "same chosen current English strategy; superseded rows are not revived", "reasoning_ref": report_path})
    assert len(name_delta) == 8 and len(superseded) == 8
    changes, fragments = [], []
    for c in english:
        item = c["item_id"]
        s = selections[item]
        rr = rend[s["rendering_id"]]
        assert s["english_main"] == rr["english_form"] == c["before"]
        targets = [
            {"table": "nomenclature/english-main-selections.tsv", "selector": {"item_id": item}, "before": {"english_main": s["english_main"], "raw_selected_expression": s["raw_selected_expression"]}, "after": {"english_main": c["after"], "raw_selected_expression": c["after"]}},
            {"table": "nomenclature/rendering-candidates.tsv", "selector": {"rendering_id": s["rendering_id"], "item_id": item}, "before": {"english_form": rr["english_form"]}, "after": {"english_form": c["after"]}}
        ]
        owner = s["standard_owner_id"]
        owner_row = entities.get(owner) or terms.get(owner)
        assert owner_row is not None
        owner_kind, owner_key = ("entities", "entity_id") if owner in entities else ("terms", "term_id")
        targets.append({"table": f"termbase/{owner_kind}.tsv", "selector": {owner_key: owner}, "before": {"en_preferred": owner_row["en_preferred"]}, "after": {"en_preferred": c["after"]}})
        if item == "NOM-001294":
            assert rr["strategy"] == "literary-neologism"
            targets[1]["before"]["strategy"] = rr["strategy"]
            targets[1]["after"]["strategy"] = "semantic-calque"
            prose = {
                "semantic_review": "Current local P proposes Five-Element Formation for the five-attribute mother formation, preserving its distinct instances and member formations. Prior P/C/A adopted Five-Phase Formation; this new proposal is not yet independently adjudicated. See strategy-supplement-20261013/supplement.md.",
                "phonology_review": "Five-Element and Formation remain distinguishable spoken groups; the shared prefix relates the Fire and Water member names without counting five fires or waters.",
                "morphology_review": "Five-Element is an attributive compound; Formation is the main head. Rings remains plural in the visual form, and the full United as One and Great constructions retain their Chinese distinctions.",
                "derivatives": "Only the exact forms and conditions listed for NOM-001294 in english-choices.json are proposed. The temporary formation of the five elements is a separate instance; no automatic global root substitution or new entity is licensed.",
                "notes": "New P local choice by /root/m3_p_places_materials: Five-Element Formation, semantic-calque, pending independent C/A. Old Phases text remains unchanged in historical P/C/A, not a concurrent canonical head. Exact old/new fields are locked in this supplement."
            }
            for key, value in prose.items():
                targets[1]["before"][key] = rr[key]
                targets[1]["after"][key] = value
        changes.append({"item_id": item, "producer_task_id": TASK, "disposition": c["disposition"], "status": "P supplement only; current projection not historical rewrite", "targets": targets, "conditional_forms": c["conditional_forms"], "basis": c["basis"], "reasoning_ref": report_path})
        fragments.append({"item_id": item, "producer_task_id": TASK, "target": "current effective lexical head projection only, selected item key", "before": c["before"], "after": c["after"], "historical_records": "retain prior P/C/A quotes and rejected candidates unchanged", "disposition": c["disposition"]})
        for f in c["conditional_forms"]:
            if "before" in f:
                fragments.append({"item_id": item, "producer_task_id": TASK, "target": "current effective conditional construction only", "form_id": f.get("form_id"), "before": f["before"], "after": f["english"], "preserved_condition": f["condition"], "disposition": c["disposition"], "basis": c["basis"]})
    assert len(changes) == 6
    # Exact observed EN04 record-level English fragments. No search-and-replace in prose/history.
    form_members = {r["item_id"]: r for r in jlines(FN + "/M3-N2N4-20261011-FORMATIONS/members.jsonl")}
    record_patches = []
    for c in english:
        if c["item_id"] not in form_members:
            continue
        mapping = {c["before"]: c["after"]}
        mapping.update({f["before"]: f["english"] for f in c["conditional_forms"] if "before" in f})
        for a in form_members[c["item_id"]]["aggregate_actual_use_records"]:
            sr = a["source_record"]
            payload = sr.get("payload", {})
            if sr.get("route") != "EN04" or payload.get("item_id") != c["item_id"]:
                continue
            old = payload.get("english")
            if old not in mapping:
                continue
            record_patches.append({"item_id": c["item_id"], "producer_task_id": TASK, "target": "current effective projection of the cited record; do not edit locked source", "source_path": a["source_path"], "source_line_1_based": a["source_line_1_based"], "source_record_key": a["source_record_key"], "source_record_sha256": sha(json.dumps(sr, ensure_ascii=False, separators=(",", ":")).encode("utf-8")), "form_id": payload.get("form_id"), "anchor": payload.get("anchor"), "field": "source_record.payload.english", "before": old, "after": mapping[old], "preserved_application": payload.get("application"), "application_root_override": "Any old-root quotation within inherited application prose remains historical; its current permitted fragment is exactly the corresponding conditional form in english-choices.json. Do not mutate other prose or scopes."})
    assert record_patches
    fragments.extend(record_patches)
    ranges = [(157,26,31),(233,44,48),(1719,54,57),(1720,23,27),(1721,13,17),(1721,45,49),(1723,1,8)]
    anchors = {f"SU-{unit:06}-P{p:04}" for unit, start, end in ranges for p in range(start,end+1)}
    selected = [p for p in jlines("build/manifests/paragraphs.jsonl") if p["paragraph_id"] in anchors]
    read("build/zh-critical.txt")
    assert INPUTS["build/zh-critical.txt"]["sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
    assert len(selected) == len(anchors) == 38
    # Lock all six original member sources as inherited coverage, not newly read literary counts.
    for pkg in ["FORMATIONS", "MATERIALS", "MEASURES", "PLACES", "WANGLIN", "0078"]:
        read(FN + f"/M3-N2N4-20261011-{pkg}/members.jsonl")
    summary = {"producer_task_id": TASK, "status": "mechanical coverage only; literary choices in supplement.md", "ledger_sha256": INPUTS[LEDGER]["sha256"], "ledger_rows": 509, "new_blank_strategy_rows": 505, "inherited_four_head_rows": 4, "by_package": dict(Counter(r["package"] for r in ledger)), "new_strategy_counts": dict(Counter(g["strategy"] for g in explicit.values())), "name_strategy_deltas": 8, "untouched_superseded_NAME_ids": superseded, "explicit_english_head_changes": 6, "extra_nonblank_strategy_revision": "NOM-001294", "record_level_actual_fragments": len(record_patches), "local_current_chinese_paragraphs": len(selected), "full_original_P_scope": 644, "formal_files_written": [], "IDs_allocated": [], "final_combination_confirmed": False, "remaining": "Exact final combination must return to same P. Five isolated carrier/root notices are not executable changes here."}
    write("strategy-delta.jsonl", records, True)
    write("name-strategy-delta.jsonl", name_delta, True)
    write("english-main-delta.jsonl", changes, True)
    write("actual-use-fragment-delta.jsonl", fragments, True)
    write("local-chinese-evidence.jsonl", selected, True)
    write("coverage-check.json", summary)
    read(PREP + "/strategy-supplement-20261013/build_supplement.py")
    write("input-locks.json", {"producer_task_id": TASK, "meaning": "Exact consumed byte sources; not a claim of literary rereading every locked file. Prior snapshot drift uses the supplied witness and independent report.", "files": sorted(INPUTS.values(), key=lambda x: x["path"])})
    files = []
    for p in sorted(HERE.iterdir()):
        if p.is_file() and p.name != "output-locks.json":
            b = p.read_bytes()
            files.append({"path": p.name, "sha256": sha(b), "bytes": len(b)})
    write("output-locks.json", {"producer_task_id": TASK, "status": "frozen supplement bytes only, not future final P or acceptance", "files": files})
    verify()
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
