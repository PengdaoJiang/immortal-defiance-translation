"""Reproduce P-authored exact local carriers; never classify names or edit inputs.

Once output-locks exists, execution is verification-only. All output stays here.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TASK = "/root/m3_p_places_materials"
PREP = "build/native-construction/m3-p-places-materials-20261013"
BASE = "build/native-construction/m3-final-single-combination-20261013/common-base/standard-candidate-root"
FB = "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination"
AY = "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02"
BS = "build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01"
CC = "build/cli-construction/m3-six-ready-counters-20261007-cc/job-06"
AA = "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01"
BX = "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02"
CB = "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02"
PA = "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final"
TA = "data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final"
INPUTS, CACHE = {}, {}


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def read(p):
    if p not in CACHE:
        b = (ROOT / p).read_bytes()
        INPUTS[p] = {"path": p, "sha256": sha(b), "bytes": len(b)}
        CACHE[p] = b.decode("utf-8-sig")
    return CACHE[p]


def rows(p):
    return list(csv.DictReader(read(p).splitlines(), delimiter="\t"))


def jlines(p):
    return [json.loads(x) for x in read(p).splitlines() if x]


def canonical(x):
    return sha(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def loc(p, n):
    return {"path": p, "line_1_based": n, "file_sha256": INPUTS[p]["sha256"], "text": read(p).splitlines()[n-1]}


def write(name, obj, jsonl=False):
    content = ("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in obj)
               if jsonl else json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    (HERE / name).write_bytes(content.encode("utf-8"))


def verify_locks(folder):
    count = 0
    for name, root in [("input-locks.json", ROOT), ("output-locks.json", folder)]:
        lock = json.loads((folder / name).read_text(encoding="utf-8"))
        for f in lock["files"]:
            b = (root / f["path"]).read_bytes()
            assert sha(b) == f["sha256"] and len(b) == f["bytes"], f["path"]
            count += 1
    return count


def main():
    if (HERE / "output-locks.json").exists():
        print(f"Verified {verify_locks(HERE)} input/output locks; zero writes.")
        return
    authored = json.loads((HERE / "choices.json").read_text(encoding="utf-8"))
    choices = {x["item_id"]: x for x in authored["choices"]}
    assert len(choices) == 7 and authored["producer_task_id"] == TASK
    prior = ROOT / PREP / "strategy-supplement-20261013"
    prior_count = verify_locks(prior)
    assert prior_count == 70
    read(PREP + "/strategy-supplement-20261013/output-locks.json")
    assert INPUTS[PREP + "/strategy-supplement-20261013/output-locks.json"]["sha256"] == "EE83719FD37D42395F257D0D04056FE67C15C3DF0BEF0E094D3F40EB23CE2DB8"
    read(PREP + "/strategy-supplement-20261013/input-locks.json")
    read(PREP + "/strategy-supplement-20261013/strategy-delta.jsonl")
    for folder, names in [
        (AY, ["producer.md", "use-review.md", "sources.md"]),
        (BS, ["producer.md"]),
        (CC, ["counter-review.md", "review-index.md"]),
        (PA, ["adjudication.md", "item-form-adjudication.tsv", "use-adjudication-index.tsv"]),
        (AA, ["producer.md", "choices.md", "representation.md", "local-exceptions.md", "selected-appellation-map.tsv"]),
        (BX, ["producer.md", "precise-delta.json", "sources.md", "handoff-locks.json"]),
        (CB, ["counter-review.md", "review-index.json", "sources-review.md", "handoff-locks.json"]),
        (TA, ["adjudication.md", "delta-adjudication.json"]),
    ]:
        for name in names:
            read(folder + "/" + name)
    for name in ["complete", "local-rework", "final-benefactor"]:
        read(f"data/nomenclature/batches/attempts/M3-wanglin-20261007-{name}/adjudication.md")
    read("AGENTS.md")
    read("data/governance/schema.md")
    read("build/zh-critical.txt")
    assert INPUTS["build/zh-critical.txt"]["sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
    tables = {}
    for short, key in [("nomenclature/english-main-selections.tsv", "item_id"), ("nomenclature/rendering-candidates.tsv", "rendering_id"), ("termbase/entities.tsv", "entity_id"), ("termbase/aliases.tsv", "alias_id")]:
        tables[short] = {r[key]: r for r in rows(BASE + "/" + short)}
        other = {r[key]: r for r in rows(FB + "/" + short)}
        selected = (set(choices) if key == "item_id" else
                    {tables["nomenclature/english-main-selections.tsv"][i]["rendering_id"] for i in choices} if key == "rendering_id" else
                    {c["owner"] for c in choices.values()} if key == "entity_id" else
                    {c["alias_id"] for c in choices.values() if "alias_id" in c})
        assert all(tables[short][k] == other[k] for k in selected), short
    mains = tables["nomenclature/english-main-selections.tsv"]
    pdelta = json.loads(read(BX + "/precise-delta.json"))
    cindex = json.loads(read(CB + "/review-index.json"))
    aindex = json.loads(read(TA + "/delta-adjudication.json"))
    fp = FB + "/packages/titles/inherited-use-delta-after.jsonl"
    inherited = []
    for lineno, x in enumerate(jlines(fp), 1):
        if x["category"] != "operations" or not 28 <= x["index"] <= 38:
            continue
        idx = x["index"]
        p, c = pdelta["operations"][idx], cindex["operations"][idx]
        a = next(z for z in aindex["records"] if z["category"] == "operations" and z["index"] == idx)
        assert x["P_record"] == p and x["C_record"] == c and x["A_record"] == a
        assert canonical(p) == c["record_sha256_canonical_json"] == a["producer_record_sha256_canonical_json"]
        assert x["P_after_field_as_locked"] == p["new"] == c["reviewed_English_or_new_field"]
        assert a["A_rule_ref"] == "adjudication.md / D01" and a["A_disposition"] == "adopt_in_exact_scope_with_inherited_precedence"
        target = read(p["path"]).splitlines()[p["selector"]["line_1_based"]-1]
        assert target == p["old"] and sha(target.encode()) == p["selector"]["line_sha256"]
        inherited.append({"action": "inherit_already_correct_payload", "current_P": TASK, "source": loc(fp, lineno), "record": x})
    assert len(inherited) == 11
    place_basis = []
    for item, c in choices.items():
        if "P_line" not in c:
            continue
        pl = loc(AY + "/producer.md", c["P_line"])
        cl = loc(CC + "/review-index.md", c["C_line"])
        al = loc(PA + "/item-form-adjudication.tsv", c["A_line"])
        assert item in cl["text"] and item in al["text"]
        subjects = pl["text"].split("|")[1].strip().split("；")
        english = pl["text"].split("`")[1].split("; ")
        position = c["P_position"] - 1
        assert subjects[position].strip() == str(int(item.split("-")[1])) + " " + c["zh"]
        assert english[position] == c["after"]
        place_basis.append({"item_id": item, "position_in_shared_P_row_1_based": c["P_position"], "P": pl, "C": cl, "A": al,
                            "actual_use_P": loc(AY + "/use-review.md", 520),
                            "actual_use_A": next(z for z in rows(PA + "/use-adjudication-index.tsv") if z["layer"] == "AY" and int(z["start_line"]) <= 520 <= int(z["end_line"]))})
    deltas, retained = [], []
    def add(item, table, key, keyvalue, after, reason):
        before_row = tables[table][keyvalue]
        after = {k: v for k, v in after.items() if before_row[k] != v}
        assert after
        deltas.append({"producer_task_id": TASK, "item_id": item, "action": "replace_exact_fields_only", "table": table,
                       "baseline_path": BASE + "/" + table, "baseline_sha256": INPUTS[BASE + "/" + table]["sha256"],
                       "selector": {key: keyvalue}, "before": {k: before_row[k] for k in after}, "after": after,
                       "before_full_row": before_row, "preserve_all_other_fields": True, "basis": reason,
                       "status_limit": "candidate-only; does not confer acceptance or alter historical status fields"})
    for item, c in choices.items():
        m = mains[item]
        assert m["standard_owner_id"] == c["owner"]
        if c["role"].startswith("repair"):
            aft = {"english_main": c["after"], "raw_selected_expression": c["after"]}
            if "alias_id" in c:
                rule = next(r for r in authored["title_use_rules"] if r.get("item_id") == item)
                aft.update({"selection_route": "inherited-titles-D01-BX-operations28-38", "selection_locator": BX + "/precise-delta.json#/operations/" + str(c["choice_operation"]),
                            "selection_source_sha256": INPUTS[BX + "/precise-delta.json"]["sha256"], "effective_A_path": TA + "/adjudication.md",
                            "effective_A_sha256": INPUTS[TA + "/adjudication.md"]["sha256"], "conditional_constructions": " | ".join(rule["forms"]),
                            "conditional_limit": rule["condition"] + "; preserve all inherited-title-operations 28–38 and title-use-rules.jsonl local boundaries"})
            add(item, "nomenclature/english-main-selections.tsv", "item_id", item, aft, "producer.md; place-PCA-evidence.jsonl" if "P_line" in c else "producer.md; inherited-title-operations.jsonl; title-use-rules.jsonl")
            add(item, "nomenclature/rendering-candidates.tsv", "rendering_id", m["rendering_id"], {"english_form": c["after"]}, "same effective P/C/A as repaired main; retain previous strategy supplement")
        owner = tables["termbase/entities.tsv"][c["owner"]]
        if "alias_id" in c:
            assert owner["en_preferred"] == "Wang Lin"
            add(item, "termbase/aliases.tsv", "alias_id", c["alias_id"], {"en_alias": c["after"]}, "title carrier of Wang Lin; do not replace ENT-0001 Wang Lin")
        elif owner["en_preferred"] != c["after"]:
            assert item in {"NOM-001518", "NOM-001520"}
            add(item, "termbase/entities.tsv", "entity_id", c["owner"], {"en_preferred": c["after"]}, "AY shared row exact adopted name; control main 1518 remains unchanged")
        retained.append({"item_id": item, "role": c["role"], "chosen_after": c["after"], "main_before": m,
                         "selected_rendering_before": tables["nomenclature/rendering-candidates.tsv"][m["rendering_id"]],
                         "owner_before": owner, "owner_after_en_preferred": "Wang Lin" if "alias_id" in c else c["after"],
                         "strategy_action": "retain frozen prior strategy supplement; no strategy change in this successor"})
    assert Counter(x["table"] for x in deltas) == {"nomenclature/english-main-selections.tsv": 5, "nomenclature/rendering-candidates.tsv": 5, "termbase/entities.tsv": 2, "termbase/aliases.tsv": 2}
    paras = jlines("build/manifests/paragraphs.jsonl")
    byid = {p["paragraph_id"]: p for p in paras}
    use_places = []
    for item, c in choices.items():
        if "paragraph" not in c:
            continue
        matches = [(p, mt) for p in paras for mt in re.finditer(re.escape(c["zh"]), p["zh_critical"])]
        assert len(matches) == 1 and matches[0][0]["paragraph_id"] == c["paragraph"]
        p, mt = matches[0]
        use_places.append({"item_id": item, "paragraph_id": p["paragraph_id"], "paragraph_sha256": p["critical_sha256"], "span_0_based_half_open": list(mt.span()),
                           "zh_span": mt.group(), "before_current_main_carrier": mains[item]["english_main"], "after_naming_fragment": c["after"],
                           "effective_AY_use": AY + "/use-review.md:520", "condition": "distinct battle location; Province, not sect or superior Region; in/from/across by actual syntax; no geopolitical inference from opponent allegiance"})
    bindings = []
    for item in ["NOM-001417", "NOM-001522"]:
        c = choices[item]
        for p in paras:
            for mt in re.finditer(re.escape(c["zh"]), p["zh_critical"]):
                bindings.append({"item_id": item, "paragraph_id": p["paragraph_id"], "paragraph_sha256": p["critical_sha256"], "span_0_based_half_open": list(mt.span()), "zh_span": mt.group(),
                                 "before_current_main_carrier": mains[item]["english_main"], "after_head_fragment": c["after"],
                                 "application": "head correspondence only, not sentence translation; article/vocative/source/identity limits in title-use-rules and exact inherited operations"})
    counts = Counter(x["item_id"] for x in bindings)
    assert counts == {"NOM-001417": 31, "NOM-001522": 25}
    assert {i: len({x["paragraph_id"] for x in bindings if x["item_id"] == i}) for i in counts} == {"NOM-001417": 29, "NOM-001522": 21}
    bp = byid["SU-001973-P0037"]
    bmatch = list(re.finditer("黑发跃天尊", bp["zh_critical"]))
    assert len(bmatch) == 1
    bindings.append({"item_id": "NOM-001417", "relation": "local black-haired contrast, not global alias", "paragraph_id": bp["paragraph_id"], "paragraph_sha256": bp["critical_sha256"], "span_0_based_half_open": list(bmatch[0].span()), "zh_span": bmatch[0].group(), "after_head_fragment": "Black-Haired Ascendant Heavenly Venerable", "application": "inherit BX32/36, Jiudi voice only"})
    su = next(z for z in jlines("build/manifests/source-units.jsonl") if z["source_unit_id"] == "SU-001964")
    assert su["title_zh"] == "白发跃天尊！"
    bindings.append({"item_id": "NOM-001417", "source_unit_id": "SU-001964", "layer": "heading naming fragment", "before_current_AA_fragment": "White-Haired Leaping Celestial Venerable!", "after_head_fragment": "White-Haired Ascendant Heavenly Venerable!", "source_unit_record": su, "application": "inherit BX34; no full chapter-title translation"})
    evidence_ids = {x["paragraph_id"] for x in bindings if "paragraph_id" in x}
    evidence_ids |= {f"SU-001917-P{i:04}" for i in range(5, 29)} | {"SU-001916-P0007", "SU-001916-P0034"}
    assert len(evidence_ids) == 66
    evidence = [byid[k] for k in sorted(evidence_ids)]
    assert all(sha(p["zh_critical"].encode()) == p["critical_sha256"] for p in evidence)
    write("field-delta.jsonl", deltas, True)
    write("retained-controls.json", retained)
    write("place-PCA-evidence.jsonl", place_basis, True)
    write("inherited-title-operations.jsonl", inherited, True)
    write("title-use-rules.jsonl", authored["title_use_rules"], True)
    write("actual-place-uses.jsonl", use_places, True)
    write("actual-title-bindings.jsonl", bindings, True)
    write("local-source-evidence.jsonl", evidence, True)
    write("coverage-check.json", {"producer_task_id": TASK, "scope": sorted(choices), "repair_items": [i for i, c in choices.items() if c["role"].startswith("repair")],
          "control_items": ["NOM-001395", "NOM-001518"], "field_delta_records": len(deltas), "field_delta_tables": dict(Counter(x["table"] for x in deltas)),
          "existing_correct_title_payloads_inherited": len(inherited), "place_fullname_occurrences_bound": len(use_places), "title_fullname_body_occurrences": dict(counts),
          "title_binding_records_including_local_black_and_heading": len(bindings), "complete_local_source_paragraphs": len(evidence),
          "prior_strategy_lock_records_rechecked_unchanged": prior_count, "common_base_equals_FB_for_all_selected_rows": True,
          "Wang_Lin_entity_unchanged": True, "standard_IDs_allocated": 0, "formal_or_old_files_written": 0,
          "limit": "mechanical correspondence verification only; readable P reasoning is producer.md; no final combination signature or acceptance"})
    write("input-locks.json", {"producer_task_id": TASK, "files": sorted(INPUTS.values(), key=lambda x: x["path"]), "source_access_limit": "existing locked source evidence inherited; no new external visits; source hashes do not imply whole-file rereading"})
    files = []
    for p in sorted(HERE.iterdir()):
        if p.is_file() and p.name != "output-locks.json":
            b = p.read_bytes()
            files.append({"path": p.name, "sha256": sha(b), "bytes": len(b)})
    write("output-locks.json", {"producer_task_id": TASK, "status": "frozen local P successor only; no final combination or acceptance", "files": files})
    print(f"Frozen {len(choices)} items, {len(deltas)} exact table-row deltas, {len(inherited)} inherited title operations; {verify_locks(HERE)} verified locks.")


if __name__ == "__main__":
    main()
