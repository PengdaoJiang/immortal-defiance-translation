"""Read only the frozen three-item physical interface, not full literary QA."""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

reads = {}
def read(path):
    path = ROOT / path if isinstance(path, str) else path
    raw = path.read_bytes()
    reads[path.relative_to(ROOT).as_posix()] = {"path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    return raw

def doc(path): return json.loads(read(path))
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def sha(raw): return hashlib.sha256(raw).hexdigest().upper()
def check_ref(ref, storage=None):
    raw = read(storage or ref["path"])
    assert sha(raw) == ref["sha256"], ref
    return raw

base = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-candidate-20261022"
annotation = doc(HERE / "attachment-metadata.json")
bindings = doc(base / "prepared-package-bindings.json")
mapping = doc(base / "archive-mapping.json")
for name, digest in {"handoff.md": "C7B0FE27BA394DF459D534AAE09EA7EAA72E6B4113E75D3603188978EDA38AAC",
    "output-locks.json": "494B21FA96155B64D11AFF4DFECA4F4280DCB1CCB6985CC18F9DDCB9C47465CD",
    "prepared-package-bindings.json": "84F8C7C110608AA6DA40D3C4EB4D50AF8A9D204EAD5589C6F2693AD7C6C6BB3B"}.items():
    assert sha(read(base / name)) == digest
check_ref(annotation, annotation["candidate_local_path"])
changed, unchanged, old_attachments, new_attachments, declared_asset_paths = set(), 0, set(), set(), set()
def logical(ref): return ref.get("formal_target_path") or ref.get("path")
for package in bindings["packages"]:
    new = json.loads(check_ref({"path": package["candidate_path"], "sha256": package["sha256"]}))
    old = json.loads(check_ref(package["exact_predecessor_P"]))
    a = {r["item_id"]: r for r in old["item_records"]}
    b = {r["item_id"]: r for r in new["item_records"]}
    assert a.keys() == b.keys()
    local_changed = {key for key in a if a[key] != b[key]}
    assert local_changed == set(package["changed_items"])
    changed.update(local_changed)
    unchanged += len(a) - len(local_changed)
    old_attachments.update((logical(ref), ref["sha256"]) for ref in old["attachments"])
    new_attachments.update((logical(ref), ref["sha256"]) for ref in new["attachments"])
    assert any(logical(ref) == annotation["formal_target_path"] and ref["sha256"] == annotation["sha256"] for ref in new["attachments"])
    for item in local_changed:
        declared_asset_paths.add(b[item]["actual_uses"]["additional_current_source_asset"])
assert changed == set(annotation["changed_item_ids"]) and unchanged == 682

physical_changes = {}
for path in sorted((base / "candidate-root/data").rglob("*")):
    if not path.is_file(): continue
    rel = path.relative_to(base / "candidate-root").as_posix()
    before, after = read(rel), read(path)
    if before != after:
        a, b = rows(before), rows(after)
        key = next(iter(a[0]))
        a, b = {r[key]: r for r in a}, {r[key]: r for r in b}
        differences = {identifier: [field for field in b[identifier] if identifier not in a or a[identifier][field] != b[identifier][field]]
            for identifier in a.keys() | b.keys() if a.get(identifier) != b.get(identifier)}
        physical_changes[rel] = differences
assert set(physical_changes) == {"data/termbase/entities.tsv", "data/nomenclature/rendering-candidates.tsv"}
assert physical_changes["data/termbase/entities.tsv"] == {"ENT-1361": ["en_preferred"], "ENT-1362": ["en_preferred"]}
assert set(physical_changes["data/nomenclature/rendering-candidates.tsv"]) == {"REND-006437", "REND-006438", "REND-007021", "REND-007022"}

storage = {entry["formal_target_path"]: entry["candidate_local_path"] for entry in mapping["entries"]}
asset_checks, keys, anchors = [], set(), set()
for delta in annotation["asset_deltas"]:
    before, after = delta["before"], delta["after"]
    assert (before["path"], before["sha256"]) in old_attachments
    assert (after["path"], after["sha256"]) in new_attachments
    a, b = check_ref(before), check_ref(after, storage[after["path"]])
    old = [json.loads(line) for line in a.splitlines() if line.strip()]
    new = [json.loads(line) for line in b.splitlines() if line.strip()]
    if Path(before["path"]).name == "additional-current-use-projections.jsonl":
        assert b.startswith(a) and after["path"] in declared_asset_paths
        for row in new[len(old):]:
            assert set(row["linked_item_ids"]) <= changed and row["current_projection"]["item_id"] in row["linked_item_ids"]
            assert row["source_key_sha256"] == row["association"]["source_key_sha256"]
            assert row["linked_item_ids"] == row["association"]["linked_item_ids"]
            keys.add(row["source_key_sha256"])
            anchors.add(row["current_projection"]["source_anchor"])
        result = {"old_rows": len(old), "new_rows": len(new), "old_byte_prefix_preserved": True}
    else:
        arows, brows = {r["item_id"]: r for r in old}, {r["item_id"]: r for r in new}
        assert arows.keys() == brows.keys()
        diff = {key for key in arows if arows[key] != brows[key]}
        assert diff == {"NOM-002791", "NOM-002792"}
        result = {"rows": len(old), "changed_item_ids": sorted(diff)}
    asset_checks.append({"before": before, "after": after, **result})
assert keys == set(annotation["changed_use_source_keys"]) and len(anchors) == 6

pilot = json.loads(check_ref(annotation["pilot"]))
style = json.loads(check_ref(annotation["style"]))
ids = [control[field] for control in [pilot, style] for field in
       ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
read("data/governance/task-receipts.tsv")
receipt_report = p._pipeline_governance.validate_selected_task_receipts(ids, workspace_root=ROOT)
assert receipt_report["valid"], receipt_report["errors"]
for control, scope in [(pilot, "PROJECT-M4-PILOT"), (style, "PROJECT-M4-STYLE")]:
    errors = p.validate_receipt_chain(receipt_report,
        producer_receipt_id=control["producer_receipt_id"], review_receipt_id=control["review_receipt_id"],
        adjudication_receipt_id=control["adjudication_receipt_id"], stage="M4", scope_id=scope,
        dossier_path=control["dossier_path"], subject_sha256=p.governed_subject_sha256(control))
    assert not errors, errors
for rid in ids:
    row = receipt_report["by_id"][rid]
    check_ref({"path": row["output_path"], "sha256": row["output_sha256"]})
for control, field, path in [
    (pilot, "nomenclature_manifest_sha256", "data/nomenclature/manifest.json"),
    (pilot, "style_guide_sha256", "docs/editorial/translation-style-guide.md"),
    (style, "pilot_approval_sha256", "data/editorial/pilot-approval.json"),
    (style, "nomenclature_manifest_sha256", "data/nomenclature/manifest.json"),
    (style, "termbase_manifest_sha256", "data/termbase/corpus-manifest.json"),
    (style, "style_guide_sha256", "docs/editorial/translation-style-guide.md"),
    (style, "taste_profile_sha256", "docs/editorial/taste-profile.md")]:
    check_ref({"path": path, "sha256": control[field]})
assert pilot["source_critical_sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
assert anchors.isdisjoint({anchor for sample in pilot["samples"] for anchor in sample["source_paragraph_ids"]})
gate = doc(p.GATE_PATH)
assert all(gate["editorial_decisions"][key] is True for key in ["english_naming_system_approved", "pilot_translation_approved", "style_guide_frozen"])
read("scripts/novel_pipeline.py")
assert reads["scripts/novel_pipeline.py"]["sha256"] == "48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546"
result = {"scope": "physical interface only; prepared Ps remain unsigned, no new C/A or registry is fabricated",
    "changed_item_ids": sorted(changed), "unchanged_item_records": unchanged,
    "candidate_files": 15, "same_byte_files": 13, "physical_changes": physical_changes,
    "asset_checks": asset_checks, "added_source_keys": sorted(keys), "actual_M4_selected_receipts_valid": ids,
    "pilot_style_content_bindings": "3/5 unchanged; source critical inherited exact", "reads": list(reads.values())}
(HERE / "actual-payload-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({key: value for key, value in result.items() if key not in {"reads", "asset_checks", "physical_changes"}}, ensure_ascii=True))
