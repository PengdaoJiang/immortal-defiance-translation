"""Direct private-output checks, not full QA or literary acceptance."""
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

def read(ref):
    raw = (ROOT / ref["path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"], ref
    return raw
def doc(path): return json.loads(path.read_bytes())
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
result = doc(HERE / "materialization-results.json")
allocation = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022"
reviewed, mapping = doc(allocation / "patches.append.json"), doc(allocation / "allocation-and-append-map.json")
old_doc = json.loads(read(result["before_ledgers"]["data/editorial/patches.json"]))
new_doc = json.loads(read(result["candidate_ledgers"]["data/editorial/patches.json"]))
assert {key: value for key, value in old_doc.items() if key != "patches"} == {key: value for key, value in new_doc.items() if key != "patches"}
assert new_doc["patches"][:433] == old_doc["patches"]
assert [{**patch, "status": "proposed"} for patch in new_doc["patches"][433:]] == reviewed["patches"]
assert result["ledger_counts_after"] == {"patches": 441, "issues": 145, "issue_scopes": 266, "typo_candidates": 62}
for logical, before in result["before_ledgers"].items():
    old, new = read(before), read(result["candidate_ledgers"][logical])
    if logical.endswith(".tsv"):
        assert new.startswith(old)
        before_rows, after_rows = rows(old), rows(new)
        assert after_rows[:len(before_rows)] == before_rows and len(after_rows) - len(before_rows) == 8
issues = {row["issue_id"]: row for row in rows(read(result["candidate_ledgers"]["data/editorial/issues.tsv"]))}
links = rows(read(result["candidate_ledgers"]["data/editorial/issue-scopes.tsv"]))
for row in mapping["retained_issue_rows"]: assert issues[row["issue_id"]] == row
assert issues["ISSUE-M5-20261022-L2285"]["status"] == "detected"
assert ("ISSUE-M5-20261022-L2285", "SU-000060", "unresolved-source-condition") in {(row["issue_id"],row["scope_id"],row["relation"]) for row in links}
critical = read(result["source_generated_outputs"]["critical"])
assert hashlib.sha256(critical).hexdigest().upper() == result["after_critical_sha256"]
assert critical.endswith(b"\r\n") and b"\n" not in critical.replace(b"\r\n", b"") and b"\r" not in critical.replace(b"\r\n", b"")
paragraphs = [json.loads(line) for line in read(result["source_generated_outputs"]["changed_paragraphs"]).splitlines()]
assert len(paragraphs) == 8 and {row["paragraph_id"] for row in paragraphs} == set(result["changed_paragraph_ids"])
patch_by_line = {row["source_line"]: row for row in reviewed["patches"]}
for row in paragraphs:
    assert row["zh_critical"] == patch_by_line[row["source_line"]]["replacement"][0]
    assert hashlib.sha256(row["zh_critical"].encode()).hexdigest().upper() == row["critical_sha256"]
units = [json.loads(line) for line in read(result["source_generated_outputs"]["units"]).splitlines()]
assert len(units) == 2079 and result["m1_partition_exactly_equal"]
old_neighbors = doc(allocation / "source-neighbors.json")["paragraphs"]
new_neighbors = [json.loads(line) for line in read(result["source_generated_outputs"]["target_and_neighbors"]).splitlines()]
assert [row["paragraph_id"] for row in old_neighbors] == [row["paragraph_id"] for row in new_neighbors]
assert sum(old != new for old,new in zip(old_neighbors,new_neighbors,strict=True)) == 8

scope_rows = {}
for package in result["m1_packages"]:
    manifest = json.loads(read(package["canonical_input"]))
    prepared = json.loads(read(package["unsigned_scope_payload"]))
    subject = json.loads(read(package["subject_payload"]))
    candidate_rows = rows(read(package["blank_governance_rows"]))
    by_scope = {row["scope_id"]: row for row in candidate_rows}
    assert not prepared.get("producer_task_id") and "current_producer_confirmation" not in prepared
    assert all(not row[field] for row in candidate_rows for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path", "updated_at"))
    assert p.canonical_payload_sha256(manifest) == prepared["input_manifest_sha256"] == package["input_manifest_sha256"]
    assert p.canonical_payload_sha256(subject) == prepared["subject_sha256"] == package["subject_sha256"]
    scopes = [scope["scope_id"] for scope in manifest["scope_inputs"]]
    assert p.chinese_alignment_batch_subject_sha256(scopes, by_scope) == package["subject_sha256"]
    assert [record["scope_id"] for record in prepared["scope_records"]] == scopes
    assert manifest["locked_inputs"] == [{"path": logical, "sha256": result["candidate_ledgers"][logical]["sha256"]} for logical in p.M1_ALIGNMENT_INPUT_PATHS]
    old_p = json.loads(read(prepared["inheritance"]["actual_prior_P"]))
    old_by_scope = {row["scope_id"]: row for row in old_p["scope_records"]}
    for record in prepared["scope_records"]:
        scope_id = record["scope_id"]
        assert record["scope_subject_sha256"] == p.governed_subject_sha256(by_scope[scope_id], exclude_status=False)
        if scope_id not in package["changed_scopes"]: assert record == old_by_scope[scope_id]
    scope_rows.update(by_scope)
assert scope_rows["SU-000005"]["review_status"] == scope_rows["SU-000055"]["review_status"] == scope_rows["SU-000060"]["review_status"] == "unresolvable"
assert scope_rows["SU-000005"]["issue_ids"] == "ISSUE-M1-FOR-F001"
assert scope_rows["SU-000055"]["issue_ids"] == "ISSUE-RANGE-0002" and scope_rows["SU-000055"]["declared_chapter"] == "64-70"
assert scope_rows["SU-000060"]["issue_ids"] == "ISSUE-M5-20261022-L2285"
assert "ISSUE-M1-FOR-TEXT-ACCEPTED" in scope_rows["SU-000047"]["issue_ids"].split(";")
checks = {"scope": "Direct mechanical private-output checks, not acceptance/whole-library QA",
    "old_four_ledger_before_bytes_reused": True, "all_old_records_and_policy_retained": True,
    "eight_patch_payloads_and_assigned_ids_exact": True, "eight_generated_paragraphs_exact": True,
    "target_neighbor_rows": len(new_neighbors), "neighbor_records_changed": 8,
    "m1_canonical_subject_and_blank_governance_packages": len(result["m1_packages"]),
    "unchanged_m1_scope_records_exact": sum(package["unchanged_scope_records"] for package in result["m1_packages"]),
    "all_three_unresolved_boundaries_preserved": True, "formal_acceptance_created": False}
p.write_json(HERE / "direct-checks.json", checks)
print(json.dumps(checks))
