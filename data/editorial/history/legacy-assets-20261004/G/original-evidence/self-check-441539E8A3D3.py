"""Read-only checks of G edits and the observed pipeline's hash boundaries.

Prints JSON only. No baseline read, table write, pipeline import, or acceptance.
Run with python -B self-check.py. The host may save stdout in this job.
"""
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def main() -> None:
    corrected = json.loads((JOB / "corrected-edits.json").read_text(encoding="utf-8"))
    producer_path = ROOT / corrected["reviewed_edits"]["path"]
    producer_bytes = producer_path.read_bytes()
    assert sha(producer_bytes) == corrected["reviewed_edits"]["sha256"]
    producer = json.loads(producer_bytes)
    proposal = corrected["reviewed_proposal"]
    assert sha((ROOT / proposal["path"]).read_bytes()) == proposal["sha256"]
    scope = json.loads((ROOT / "data/cli-construction/legacy-assets-20261004.scope.json").read_text(encoding="utf-8"))
    scope_g = next(group for group in scope["groups"] if group["id"] == "G")["assets"]
    assert [(a["path"], a["sha256"], a["rows"]) for a in scope_g] == [(a["path"], a["sha256"], a["rows"]) for a in corrected["inputs"]]
    original, changed, indexes = {}, {}, {}
    inputs = []
    for item in corrected["inputs"]:
        path = item["path"]
        raw = (ROOT / corrected["snapshot_root"] / path).read_bytes()
        assert sha(raw) == item["sha256"]
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t")
        rows = list(reader)
        assert reader.fieldnames == item["headers"]
        assert len(rows) == item["rows"]
        key = item["headers"][0]
        assert len({row[key] for row in rows}) == len(rows)
        original[path] = rows
        changed[path] = copy.deepcopy(rows)
        indexes[path] = {row[key]: row for row in changed[path]}
        inputs.append({"path": path, "rows": len(rows), "snapshot_sha256": sha(raw), "live_same_as_snapshot": sha((ROOT / path).read_bytes()) == sha(raw)})
    assert len(producer["edits"]) == len(corrected["edits"]) == 21
    cells, touched, group_results = set(), set(), []
    expected_modified = {"G02", "G07", "G13"}
    for before, edit in zip(producer["edits"], corrected["edits"], strict=True):
        for key in ("path", "input_sha256", "field", "old", "row_ids"):
            assert before[key] == edit[key]
        assert edit["verdict"] == ("modify" if edit["group_id"] in expected_modified else "accept")
        if edit["verdict"] == "accept":
            assert edit["new"] == before["new"]
        assert edit["old"] != edit["new"]
        for row_id in edit["row_ids"]:
            target = (edit["path"], row_id, edit["field"])
            assert target not in cells
            cells.add(target)
            touched.add(target[:2])
            row = indexes[edit["path"]][row_id]
            assert row[edit["field"]] == edit["old"]
            row[edit["field"]] = edit["new"]
        group_results.append({"group_id": edit["group_id"], "verdict": edit["verdict"], "matched_old_cells": len(edit["row_ids"])})
    assert len(cells) == 1514 and len(touched) == 1513
    actual_changed = set()
    for item in corrected["inputs"]:
        path, key = item["path"], item["headers"][0]
        for before, after in zip(original[path], changed[path], strict=True):
            for field in item["headers"]:
                if before[field] != after[field]:
                    actual_changed.add((path, before[key], field))
    assert actual_changed == cells
    assert all(field in {"notes", "description"} for _, _, field in cells)
    assert {rid for path, rid, field in cells if field == "description"} == {"ENT-0002", "ENT-0003"}
    assert original["data/termbase/relations.tsv"] == changed["data/termbase/relations.tsv"]
    assert original["data/termbase/candidates.tsv"] == changed["data/termbase/candidates.tsv"]
    assert len({r["definition_or_scope"] for r in original["data/termbase/terms.tsv"]}) == 760
    descriptions = Counter(r["description"] for r in original["data/termbase/entities.tsv"])
    assert descriptions["Major character"] == 2
    assert sum(count for value, count in descriptions.items() if value != "Major character") == 741
    term5 = indexes["data/termbase/terms.tsv"]["TERM-0005"]
    variant = indexes["data/termbase/term-variants.tsv"]["TERMVAR-0001"]
    link11 = indexes["data/termbase/candidate-links.tsv"]["CLINK-0011"]
    assert term5["zh"] == "凝气" and variant["zh_variant"] == "凝气期"
    assert variant["term_id"] == link11["canonical_id"] == "TERM-0005"
    assert variant["relation_type"] == "explicit-realm-form"
    pipeline_ref = corrected["consumer_disposition"]["observed_pipeline"]
    pipeline_bytes = (ROOT / pipeline_ref["path"]).read_bytes()
    assert sha(pipeline_bytes) == pipeline_ref["sha256"], "Pipeline changed: recheck technical locations before claiming this run"
    source = pipeline_bytes.decode("utf-8")
    parsed = ast.parse(source)
    names = {"sha256_bytes", "sha256_text", "canonical_payload_sha256", "governed_subject_payload", "m3_item_promotion_projection", "nomenclature_item_subject_sha256"}
    selected = []
    for node in parsed.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            selected.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBJECT_EXCLUDED_KEYS" for t in node.targets):
            selected.append(node)
    module = ast.Module(body=[ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0), *selected], type_ignores=[])
    namespace = {"hashlib": hashlib, "json": json}
    exec(compile(ast.fix_missing_locations(module), pipeline_ref["path"], "exec"), namespace)
    subject = namespace["nomenclature_item_subject_sha256"]
    item_id = "NOM-999999"
    items = {item_id: {"item_id": item_id, "zh_form": "核验词", "canonical_owner_id": "TERM-9999"}}
    tables = {key: [] for key in ("forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates")}
    owner = {"term_id": "TERM-9999", "zh": "核验词", "notes": "before", "en_preferred": "synthetic-output-a"}
    tb = {"terms": [owner], "candidates": [{"candidate_id": "TEST-9999", "zh": "核验词", "en_working": "synthetic-history-a"}]}
    def digest(stage: str, termbase: dict) -> str:
        return subject(item_id, stage, item_owners=items, tables=tables, termbase_tables=termbase)
    notes_changed = copy.deepcopy(tb)
    notes_changed["terms"][0]["notes"] = "after"
    output_changed = copy.deepcopy(tb)
    output_changed["terms"][0]["en_preferred"] = "synthetic-output-b"
    history_changed = copy.deepcopy(tb)
    history_changed["candidates"][0]["en_working"] = "synthetic-history-b"
    probes = {
        "M2_ignores_termbase_notes": digest("M2", tb) == digest("M2", notes_changed),
        "M3_locks_owner_notes": digest("M3", tb) != digest("M3", notes_changed),
        "M3_locks_current_owner_english_output": digest("M3", tb) != digest("M3", output_changed),
        "current_M3_still_locks_legacy_candidate_english": digest("M3", tb) != digest("M3", history_changed),
    }
    assert all(probes.values())
    removed_chars = sum((len(e["old"]) - len(e["new"])) * len(e["row_ids"]) for e in corrected["edits"])
    print(json.dumps({
        "status": "passed-read-only-review-checks",
        "inputs": inputs,
        "groups": group_results,
        "counts": {"rows": 1731, "cells": len(cells), "touched_rows": len(touched), "net_characters_removed_if_all_applied": removed_chars, "definitions_preserved": 760, "non_generic_descriptions_preserved": 741},
        "pipeline_sha256": sha(pipeline_bytes),
        "synthetic_current_code_hash_probes": probes,
        "limits": ["No baseline or novel text read.", "No production or test-suite execution; no candidate code patch implemented.", "No assertion of literary acceptance or English approval.", "All proposed differences applied in memory only; no TSV serialization or formal write."]
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
