"""Small actual-owner fixtures and exact existing NAME/REND branch checks.

No full nomenclature validation, guard, source build or assembly. Fixtures are
temporary TSVs below this private directory; signed bytes remain untouched.
"""
from __future__ import annotations
import ast
from collections import Counter
import copy
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import types

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base

BASE_SHA = "2799AB9A732A754378FE1B8BFDCEBF3AF1F143FADC5AAAC49FD1B645AC310EA2"
inputs: set[Path] = set()
def read(path):
    inputs.add(path.resolve())
    return path.read_bytes()
def load(path):
    return json.loads(read(path))
def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))


def main():
    source_path = ROOT / "scripts/novel_pipeline.py"
    raw = read(source_path)
    assert base.sha256_bytes(raw) == BASE_SHA
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    old = '                (id_field, zh_field, "pinyin", "category", "en_preferred", "status"),\n'
    new = '                (id_field, zh_field, "category", "en_preferred", "status"),\n'
    assert source.count(old) == 1
    candidate_source = source.replace(old, new)
    source_nodes = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
    candidate_nodes = {node.name: node for node in ast.parse(candidate_source).body if isinstance(node, ast.FunctionDef)}
    assert {name for name in source_nodes if ast.dump(source_nodes[name], include_attributes=False) != ast.dump(candidate_nodes[name], include_attributes=False)} == {"validate_termbase"}
    candidate = types.ModuleType("private_optional_owner_pinyin")
    candidate.__file__ = str(source_path)
    sys.modules[candidate.__name__] = candidate
    exec(compile(candidate_source, str(source_path), "exec"), candidate.__dict__)

    parent = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-new16-m3-install-ready-20261025"
    binding_path = parent / "candidate-bindings.json"
    assert base.sha256_bytes(read(binding_path)) == "748EF1445331A503E9FCF65162CFFE6B7722FE8DBF888AA4A5E34E11D1B38E33"
    bindings = {entry["path"]: entry for entry in load(binding_path)["bindings"]}
    def table(logical):
        ref = bindings[logical]
        data = read(ROOT / ref["storage_path"])
        assert base.sha256_bytes(data) == ref["sha256"]
        return rows(data)
    owner_tables = {name: table(f"data/termbase/{name}.tsv") for name in ("entities", "terms")}
    producer_path = ROOT / "data/nomenclature/batches/attempts/M3-N2N4-M5-NEW16-20261024.producer.json"
    producer_raw = read(producer_path)
    assert base.sha256_bytes(producer_raw) == "8DA42A88F4322A7DA3056CBD71760CFCA3A691D315786242D4997CA585752113"
    producer = json.loads(producer_raw)
    selected = [record for record in producer["item_records"] if record["exact_current_projection"]["canonical_owner"]["pinyin"] == ""]
    assert len(selected) == 8
    mini = {name: [] for name in base.TERMBASE_TABLE_SCHEMAS}
    for record in selected:
        owner = record["exact_current_projection"]["canonical_owner"]
        name, key = ("entities", "entity_id") if "entity_id" in owner else ("terms", "term_id")
        matches = [row for row in owner_tables[name] if row[key] == owner[key]]
        assert matches == [owner]
        assert record["exact_current_projection"]["name_analysis"] == []
        mini[name].append(owner)
    owner_ids = [row.get("entity_id", row.get("term_id")) for name in ("entities", "terms") for row in mini[name]]
    regression_owner = producer["item_records"][0]["exact_current_projection"]["canonical_owner"]
    assert regression_owner["pinyin"] and regression_owner["entity_id"] not in owner_ids
    wanted_units = {row["first_source_unit"] for name in ("entities", "terms") for row in [*mini[name], *([regression_owner] if name == "entities" else [])]}
    units_path = ROOT / "build/manifests/source-units.jsonl"
    paragraph_path = ROOT / "build/manifests/paragraphs.jsonl"
    inputs.update((units_path, paragraph_path))
    units = []
    with units_path.open(encoding="utf-8") as stream:
        for line in stream:
            unit = json.loads(line)
            if unit["source_unit_id"] in wanted_units:
                units.append(base.SourceUnit(**unit))
            if len(units) == len(wanted_units):
                break
    assert len(units) == len(wanted_units)
    records = []
    with paragraph_path.open(encoding="utf-8") as stream:
        for line in stream:
            paragraph = json.loads(line)
            if paragraph["source_unit_id"] in wanted_units:
                records.append(types.SimpleNamespace(source_line=paragraph["source_line"], text=paragraph["zh_critical"]))
            if paragraph["source_unit_id"] > max(wanted_units):
                break
    corpus = types.SimpleNamespace(units=units)
    registry_path = parent / "successor-registry.tsv"
    registry = rows(read(registry_path))
    actual_p = next(row for row in registry if row["output_path"] == producer_path.relative_to(ROOT).as_posix())
    actual_c = next(row for row in registry if row["review_of_receipt_id"] == actual_p["receipt_id"] and row["role"] == "counter-reviewer")
    actual_a = next(row for row in registry if row["review_of_receipt_id"] == actual_c["receipt_id"] and row["role"] == "adjudicator")
    for row in (actual_p, actual_c, actual_a):
        read(ROOT / row["output_path"])
    receipts = base._pipeline_governance.validate_selected_task_receipts({actual_p["receipt_id"], actual_c["receipt_id"], actual_a["receipt_id"]}, registry_path, workspace_root=ROOT)
    assert receipts["valid"]
    assert not base.validate_adjudication_receipt(receipts, adjudication_receipt_id=actual_a["receipt_id"], stage="M3", scope_id=producer["batch_id"], subject_sha256=producer["subject_sha256"])
    protected = [source_path, base.TASK_RECEIPTS_PATH, base.M2_NOMENCLATURE_SNAPSHOT_PATH,
        base.M3_NAMING_SNAPSHOT_PATH, base.PILOT_APPROVAL_PATH, base.STYLE_FREEZE_PATH, base.GATE_PATH]
    before = {path.relative_to(ROOT).as_posix(): base.sha256_bytes(read(path)) for path in protected}
    checks = []
    def good(name, detail=None):
        checks.append({"name": name, "passed": True, **({"detail": detail} if detail is not None else {})})
    def write_fixture(directory, values):
        for name, fields in base.TERMBASE_TABLE_SCHEMAS.items():
            (directory / f"{name}.tsv").write_text(base._tsv_rows_text(fields, values[name]), encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="owner-fixture-", dir=HERE) as temp:
        directory = Path(temp)
        write_fixture(directory, mini)
        original = base.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
        assert len(original["errors"]) == 8 and all("pinyin must not be empty" in error for error in original["errors"])
        good("actual-eight-owner-original-error-class-reproduced", original["errors"])
        actual = candidate.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
        assert actual["valid"] and not actual["errors"] and actual["canonical_owners"] == 8
        good("actual-eight-locked-empty-pinyin-owners-pass-small-termbase", owner_ids)
        for table_name, id_key, zh_key in (("entities", "entity_id", "zh_canonical"), ("terms", "term_id", "zh")):
            for field in (id_key, zh_key, "en_preferred", "status", "category"):
                values = copy.deepcopy(mini)
                values[table_name][0][field] = ""
                write_fixture(directory, values)
                report = candidate.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
                assert not report["valid"] and any(f"{field} must not be empty" in error for error in report["errors"])
                good(f"{table_name}-required-{field}-still-rejected")
        old_only = {name: [] for name in base.TERMBASE_TABLE_SCHEMAS}
        old_only["entities"] = [regression_owner]
        write_fixture(directory, old_only)
        a = base.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
        b = candidate.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
        assert a["valid"] and b["valid"] and a["errors"] == b["errors"]
        good("nonempty-pinyin-owner-old-route-unchanged")
        write_fixture(directory, mini)
        fields = [field for field in base.TERMBASE_TABLE_SCHEMAS["terms"] if field != "pinyin"]
        (directory / "terms.tsv").write_text(base._tsv_rows_text(fields, mini["terms"]), encoding="utf-8")
        schema_check = candidate.validate_termbase({}, corpus, "", [], records, termbase_dir=directory)
        assert not schema_check["valid"] and any("header" in error for error in schema_check["errors"])
        good("pinyin-column-still-required-by-schema")

    # Execute the exact unchanged production NAME/REND branches, not a rewritten
    # imitation and not the complete nomenclature validator or its guards.
    nom = source_nodes["validate_nomenclature"]
    name_loop = next(node for node in ast.walk(nom) if isinstance(node, ast.For) and isinstance(node.iter, ast.Subscript)
        and ast.unparse(node.iter) == "tables['name-analysis']")
    name_branch = next(node for node in name_loop.body if isinstance(node, ast.If)
        and ast.unparse(node.test) == "row['status'] == 'approved'")
    render_branch = next(node for node in ast.walk(nom) if isinstance(node, ast.If)
        and ast.unparse(node.test) == "item is not None and item['kind'] in NOMENCLATURE_NAME_KINDS"
        and any(isinstance(child, ast.Constant) and isinstance(child.value, str)
            and "pinyin rendering must equal" in child.value for child in ast.walk(node)))
    name_code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(name_branch)], type_ignores=[])), str(source_path), "exec")
    render_code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(render_branch)], type_ignores=[])), str(source_path), "exec")
    name_rows = table("data/nomenclature/name-analysis.tsv")
    render_rows = table("data/nomenclature/rendering-candidates.tsv")
    record = producer["item_records"][0]
    name = next(row for row in name_rows if row["item_id"] == record["item_id"] and row["status"] == "approved")
    rendering = next(row for row in render_rows if row["rendering_id"] == record["selected_rendering_id"])
    assert name["recommended_strategy"] == rendering["strategy"] == "pinyin" and rendering["english_form"] == name["pinyin_form"]
    def check_selected(name, rendering):
        env = {**vars(candidate), "row": name, "errors": [], "prefix": "actual-selected-pinyin-fixture",
            "final_name_analyses": Counter(), "final_name_strategy": {}, "final_name_pinyin": {}}
        exec(name_code, env)
        env.update(row=rendering, item=record["exact_current_projection"]["item"])
        exec(render_code, env)
        return env["errors"]
    assert not check_selected(name, rendering)
    good("actual-selected-pinyin-NAME-REND-positive-exact-production-branches")
    assert any("pinyin strategy requires pinyin_form" in error for error in check_selected({**name, "pinyin_form": ""}, rendering))
    good("selected-pinyin-empty-pinyin_form-still-rejected")
    assert any("pinyin rendering must equal" in error for error in check_selected(name, {**rendering, "english_form": "wrong transcription"}))
    good("selected-pinyin-en-mismatch-still-rejected")
    assert any("valid recommended_strategy" in error for error in check_selected({**name, "recommended_strategy": ""}, rendering))
    good("approved-NAME-missing-strategy-still-rejected")
    failure_path = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-new16-m3-standard-install-20261025.json"
    fail_raw = read(failure_path)
    assert base.sha256_bytes(fail_raw) == "3758F52FE92C4CF410B4EAAA63FF53F5D3E213D46F557979BB2CEF61F4D478AF"
    failure = json.loads(fail_raw)
    assert failure["before_files"] == failure["after_files"]
    good("recorded-standard-failure-remains-before-write", len(failure["before_files"]))
    after = {path.relative_to(ROOT).as_posix(): base.sha256_bytes(read(path)) for path in protected}
    assert before == after
    assert base.sha256_bytes(read(producer_path)) == base.sha256_bytes(producer_raw)
    for path in (ROOT / "docs/editorial/termbase-policy.md", ROOT / "data/nomenclature/schema.md", ROOT / "data/governance/schema.md", ROOT / "AGENTS.md"):
        read(path)
    locks = []
    for path in sorted(inputs):
        value = path.read_bytes()
        locks.append({"path": path.relative_to(ROOT).as_posix(), "sha256": base.sha256_bytes(value), "bytes": len(value)})
    print(json.dumps({"results": {"base_raw_sha256": BASE_SHA, "candidate_lf_sha256": base.sha256_bytes(candidate_source.encode()),
        "AST_changed_only": "validate_termbase", "patch_size": "one required-field tuple element removed",
        "selected_NAME_REND_AST_unchanged": True, "checks": checks, "passed": len(checks),
        "actual_PCA": [row["receipt_id"] for row in (actual_p, actual_c, actual_a)],
        "small_source_scope": {"unit_ids": sorted(wanted_units), "paragraph_records": len(records)},
        "protected_before": before, "protected_after": after, "full_QA_guard_source_M1_assemble_capture_runs": 0,
        "formal_files_written": False, "full_candidate_or_stage_QA": False},
        "inputs": {"schema_version": 1, "scope": "exact8 empty owners plus selected pinyin NAME/REND and limited first-source metadata; not full literary reread", "files": locks}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
