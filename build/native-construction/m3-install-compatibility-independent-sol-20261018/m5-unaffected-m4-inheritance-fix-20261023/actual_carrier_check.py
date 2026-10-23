"""Run the three changed helper blocks on frozen real payloads, without PCA fiction."""
from pathlib import Path
import ast
import csv
import hashlib
import io
import json
import re
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path[:0] = [str(HERE), str(ROOT)]
from repair_candidate import candidate_source
from scripts import novel_pipeline as p
reads = {}
def read(path):
    path = ROOT / path if isinstance(path, str) else path
    raw = path.read_bytes()
    reads[path.relative_to(ROOT).as_posix()] = {"path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    return raw
def locked(ref):
    raw = read(ref["path"])
    assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"], ref
    return raw
_, _, source = candidate_source()
function = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == "_m3_unaffected_m4_inputs")
unique = next(node for node in function.body if isinstance(node, ast.FunctionDef) and node.name == "unique")
item_block = next(node for node in ast.walk(function) if isinstance(node, ast.For)
                  and ast.unparse(node.iter) == "old_records.keys() & changed")
record_block = next(node for node in ast.walk(function) if isinstance(node, ast.For)
                    and ast.unparse(node.iter) == "new_rows[len(old_rows):]")
carrier_block = next(node for node in function.body if isinstance(node, ast.For)
                     and ast.unparse(node.iter) == "carrier_deltas.items()")
def run(node, env): exec(compile(ast.Module(body=[node], type_ignores=[]), "exact-changed-helper-block", "exec"), env)

old_dir = HERE.parent / "m5-unaffected-m4-inheritance-20261022"
metadata = json.loads(read(old_dir / "attachment-metadata.json"))
pilot = json.loads(locked(metadata["pilot"]))
new_dir = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-attachment-successor-20261023"
old_bindings = json.loads(read(ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-candidate-20261022/prepared-package-bindings.json"))
new_lock = json.loads(read(new_dir / "output-locks.json"))
env = {"PipelineError": p.PipelineError, "re": re, "json": json, "locked": locked, "Any": object,
       "changed": set(metadata["changed_item_ids"]), "use_keys": set(metadata["changed_use_source_keys"]),
       "actual_added_keys": set(), "selected_additional_assets": set(), "expected_asset_pairs": set(),
       "item_added_keys": {}, "carrier_deltas": {}, "item_added_records": {}, "added_keys": set(),
       "pilot_anchors": {anchor for sample in pilot["samples"] for anchor in sample["source_paragraph_ids"]}}
run(unique, env)
for package in old_bindings["packages"]:
    new_path = new_dir / f"{package['batch_id']}.producer.json"
    raw = read(new_path)
    # The small successor remains mechanically unsigned; no receipt is made.
    entries = new_lock.get("files", new_lock.get("outputs", []))
    refs = [ref for ref in entries if ref.get("path") == new_path.relative_to(ROOT).as_posix()]
    assert len(refs) == 1 and refs[0]["sha256"] == hashlib.sha256(raw).hexdigest().upper()
    old, new = json.loads(locked(package["exact_predecessor_P"])), json.loads(raw)
    assert any(ref == metadata for ref in new["attachments"])
    env["old_records"] = {row["item_id"]: row for row in old["item_records"]}
    env["new_records"] = {row["item_id"]: row for row in new["item_records"]}
    run(item_block, env)

items = list(csv.DictReader(io.StringIO(read("data/nomenclature/items.tsv").decode("utf-8-sig")), delimiter="\t"))
env["items"] = {row["item_id"]: row for row in items}
for delta in metadata["asset_deltas"]:
    if Path(delta["before"]["path"]).name != "additional-current-use-projections.jsonl": continue
    old, new = locked(delta["before"]), locked(delta["after"])
    env["old_rows"] = [json.loads(line) for line in old.splitlines() if line.strip()]
    env["new_rows"] = [json.loads(line) for line in new.splitlines() if line.strip()]
    # Source-anchor hashes were independently checked in the locked review.
    # This run tests exact item/association and conditional payload bindings only.
    env["paragraph_hashes"] = {row["current_projection"]["source_anchor"]:
        row["current_projection"]["source_critical_sha256"] for row in env["new_rows"][len(env["old_rows"]):]}
    run(record_block, env)
run(carrier_block, env)
assert set(env["carrier_deltas"]) == {"NOM-002792", "NOM-000045"}
assert env["actual_added_keys"] == env["added_keys"] == env["use_keys"]
result = {"scope": "Exact changed blocks only; no new P/C/A, source scan, full helper acceptance or assembler",
          "per_item_new_keys": {key: sorted(value) for key, value in env["item_added_keys"].items()},
          "closed_actual_use_domains": True, "association_matches_exact_items": True,
          "actual_conditional_carriers_passed": sorted(env["carrier_deltas"]), "reads": list(reads.values())}
(HERE / "actual-carrier-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({key: value for key, value in result.items() if key != "reads"}))
