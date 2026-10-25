"""Private exact three-consumer change. Do not write a live source or candidate."""
from __future__ import annotations
import ast
import difflib
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
CODE = ROOT / "scripts/novel_pipeline.py"
BASE = "45570D78B3BCAFADBC0532CFB8F4D1B0A795745710EFA99C34D98F60B56E24B4"


def sha(value):
    return hashlib.sha256(value).hexdigest().upper()


def build():
    raw = CODE.read_bytes()
    assert sha(raw) == BASE
    before = raw.decode("utf-8").replace("\r\n", "\n")
    after = before
    old = '''            if parent_key in scope_refs:
                scope_refs.add(key)
'''
    new = '''            if parent_key in scope_refs:
                scope_refs.add(key)
            else:
                # An A may directly lock an attachment also present in the
                # producer output manifest that C already locked. Only that
                # exact declared P/C path, not arbitrary A evidence, is scope.
                for scope_key in tuple(scope_refs):
                    try:
                        output_lock = json.loads(locked_texts[scope_key])
                    except (ValueError, TypeError):
                        continue
                    if (not isinstance(output_lock, dict)
                            or output_lock.get("producer_task_id", output_lock.get("task_id")) != producer_task
                            or not isinstance(output_lock.get("outputs"), list)):
                        continue
                    entries = [entry for entry in output_lock["outputs"]
                               if isinstance(entry, dict) and entry.get("path") == ref["path"]]
                    if len(entries) == 1 and entries[0].get("sha256") == ref["sha256"]:
                        scope_refs.add(key)
                        break
'''
    assert after.count(old) == 1
    after = after.replace(old, new, 1)
    old = '''        if member["name_analysis_ids"] != item_name_ids:
            errors.append(f"{gid}/{item_id}: inherited name-analysis membership differs")
'''
    new = '''        declared_names = member["name_analysis_ids"]
        if (isinstance(declared_names, list)
                and all(isinstance(name_id, str) for name_id in declared_names)):
            extra_names = set(declared_names) - set(item_name_ids)
            proposed_names = {row["name_analysis_id"]: row for row in names_by_item[item_id]
                              if row["status"] == "proposed"}
            if (extra_names and extra_names <= set(proposed_names)
                    and declared_names == sorted(set(item_name_ids) | extra_names)):
                try:
                    # Candidate receipts may already close the old PROJECT.
                    # Read only the genuinely current formal snapshot/chain;
                    # never restore an old registry row to an active status.
                    snapshot = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
                    current_project_ids = [snapshot[field] for field in
                           ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
                    current_receipts = _pipeline_governance.validate_selected_task_receipts(
                        current_project_ids, receipt_path=TASK_RECEIPTS_PATH, workspace_root=ROOT)
                    historical_names = _m2_external_name_witness(
                        snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=current_receipts)
                    by_name = {row["name_analysis_id"]: row for row in historical_names}
                    unchanged_fields = set(NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]) - set(M2_NAME_ENGLISH_FIELDS)
                    if (len(by_name) != len(historical_names) or any(
                            name_id not in by_name
                            or by_name[name_id]["status"] not in {"proposed", "reviewed", "approved"}
                            or any(proposed_names[name_id][field] != by_name[name_id][field]
                                   for field in unchanged_fields)
                            for name_id in extra_names)):
                        raise PipelineError("proposed NAME relation differs from the exact accepted M2 witness")
                    item_name_ids = sorted(set(item_name_ids) | extra_names)
                except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
                    errors.append(f"{gid}/{item_id}: inherited NAME witness: {exc}")
        if declared_names != item_name_ids:
            errors.append(f"{gid}/{item_id}: inherited name-analysis membership differs")
'''
    assert after.count(old) == 1
    after = after.replace(old, new, 1)
    old = '''            for token in tokens:
                if not re.search(r"(?<!" + boundary + ")" + re.escape(token) + r"(?!" + boundary + ")", selected):
                    raise PipelineError("member is absent from the exact reviewed scope")
'''
    new = '''            for token in tokens:
                # CJK is continuous text. This is exact literal navigation,
                # not a machine verdict on word boundaries or referent identity.
                cjk_literal = "original_member_token" in scope and re.search(
                    r"[\\u3400-\\u4DBF\\u4E00-\\u9FFF\\uF900-\\uFAFF]", token)
                found = token in selected if cjk_literal else re.search(
                    r"(?<!" + boundary + ")" + re.escape(token) + r"(?!" + boundary + ")", selected)
                if not found:
                    raise PipelineError("member is absent from the exact reviewed scope")
'''
    assert after.count(old) == 1
    after = after.replace(old, new, 1)
    ast.parse(after)
    changed = [left.name for left, right in zip(ast.parse(before).body, ast.parse(after).body, strict=True)
               if ast.dump(left) != ast.dump(right) and isinstance(left, (ast.FunctionDef, ast.AsyncFunctionDef))]
    assert changed == ["_validate_m2_external_inherited_chain"]
    return before, after


def diff():
    before, after = build()
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))


if __name__ == "__main__":
    before, after = build()
    print(json.dumps({"base_raw":BASE, "base_LF":sha(before.encode()),
        "candidate_LF":sha(after.encode()), "patch":diff()},ensure_ascii=False))
