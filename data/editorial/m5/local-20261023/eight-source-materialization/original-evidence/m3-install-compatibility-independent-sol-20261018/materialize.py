"""Private exact eight-line materialization through standard source functions.

Not a literary producer, receipt issuer, installer, run_build or QA entrypoint.
"""
from pathlib import Path
from dataclasses import asdict
import copy
import csv
import hashlib
import io
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path[:0] = [str(ROOT), str(HERE.parent / "m5-eight-source-install-preparation-20261023")]
from scripts import novel_pipeline as p
from prepare_components import candidate_source

ALLOCATION = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022"
CONFIRMATION = ROOT / "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-author-confirmation-20261022"
BEFORE = ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root"
AFTER = HERE / "candidate-root"
PREPARATION = HERE.parent / "m5-eight-source-install-preparation-20261023"
READS = {}

def sha(raw): return hashlib.sha256(raw).hexdigest().upper()
def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(raw), "bytes": len(raw)}
    return raw
def doc(path): return json.loads(read(path))
def ref(path):
    raw = read(path)
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(raw)}
def save(path, value): p.write_json(path, value)
def tsv(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))

code = read(ROOT / "scripts/novel_pipeline.py")
assert sha(code) == "2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48"
_, _, helpers = candidate_source()
exec(compile(helpers, "frozen-source-components", "exec"), p.__dict__)
config = doc(ROOT / "project.json")
reviewed = doc(ALLOCATION / "patches.append.json")
mapping = doc(ALLOCATION / "allocation-and-append-map.json")
assert sha(read(ALLOCATION / "patches.append.json")) == "BE48635E5075C3423F8C4C84E3BAC37A1AA404B4582DB8F508BC3613CED6F7E2"
for folder in (ALLOCATION, CONFIRMATION):
    lockdoc = doc(folder / "output-locks.json")
    for entry in lockdoc.get("outputs", lockdoc.get("files", [])):
        assert sha(read(ROOT / entry["path"])) == entry["sha256"], entry["path"]
assert sha(read(ALLOCATION / "output-locks.json")) == "93051BDD73131FFDB624BDA4049FFD2C15564477C8244B36CB5401EB5261A5A6"
prior_results = doc(PREPARATION / "bounded-results.json")
prior_inputs = doc(PREPARATION / "test-input-locks.json")
input_by_path = {entry["path"]: entry for entry in prior_inputs["files"]}
old_files, old_bytes = {}, {}
for name, entry in mapping["before"].items():
    path = BEFORE / entry["path"]
    raw = read(path)
    assert sha(raw) == entry["sha256"]
    assert sha(read(ROOT / entry["path"])) == entry["sha256"], "formal source ledger changed"
    old_files[entry["path"]] = ref(path)
    old_bytes[name] = raw
old_review_path = BEFORE / "data/alignment/zh-review.tsv"
assert sha(read(old_review_path)) == "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466"
old_rows = {row["scope_id"]: row for row in tsv(read(old_review_path))}
before_doc = json.loads(old_bytes["patches.json"])
after_doc = copy.deepcopy(before_doc)
after_doc["patches"].extend({**copy.deepcopy(patch), "status": "approved"} for patch in reviewed["patches"])
save(AFTER / "data/editorial/patches.json", after_doc)
assert after_doc["patches"][:433] == before_doc["patches"]
assert {key: value for key, value in after_doc.items() if key != "patches"} == {key: value for key, value in before_doc.items() if key != "patches"}

append_links = tsv(read(ALLOCATION / "issue-scopes.append.tsv"))
new_issue_rows = tsv(read(ALLOCATION / "issues.append.tsv"))
new_typo_rows = tsv(read(ALLOCATION / "typo-candidates.append.tsv"))
unresolved_ids = {row["issue_id"] for row in append_links if row["relation"] == "unresolved-source-condition"}
assert unresolved_ids == {"ISSUE-M5-20261022-L2285"}
for row in new_issue_rows:
    row["status"] = "detected" if row["issue_id"] in unresolved_ids else "approved"
    row["notes"] += " 私有将安装目标；原P编号确认已冻，当前未正式实施或产生M1新接受。"
for row in append_links:
    if row["issue_id"] not in unresolved_ids: row["relation"] = "repair-applied"
    row["notes"] += " 仅定义私有将安装源层；未正式实施，原未决边界不撤销。"
for row in new_typo_rows:
    row["status"] = "patched"
    change = next(change for change in mapping["changes"] if change["typo_candidate_id"] == row["candidate_id"])
    row["next_action"] = f"私有将安装目标 {change['patch_id']}；patched只表示拟执行后的单字／整行修复，当前未正式实施。{change['remaining_limit']}"
for name, rows, header in [("issues.tsv", new_issue_rows, p.ISSUE_HEADER),
                           ("issue-scopes.tsv", append_links, p.ISSUE_SCOPE_HEADER),
                           ("typo-candidates.tsv", new_typo_rows, tuple(old_bytes["typo-candidates.tsv"].decode("utf-8-sig").splitlines()[0].split("\t")))]:
    old = old_bytes[name]
    assert tuple(old.decode("utf-8-sig").splitlines()[0].split("\t")) == tuple(header)
    assert old.endswith(b"\n")
    raw_rows = p._tsv_rows_text(header, rows).split("\n", 1)[1].replace("\n", "\r\n").encode("utf-8")
    p.atomic_write_bytes(AFTER / f"data/editorial/{name}", old + raw_rows)
    assert (AFTER / f"data/editorial/{name}").read_bytes().startswith(old)
with mock.patch.object(p, "ROOT", AFTER):
    assert len(p._source_anchored_patch_delta(before_doc, after_doc, reviewed, config)) == 8

print("Exact four target ledgers prepared; generating old/new source with standard pure functions.", flush=True)
baseline_raw, _, lines, source_stats = p.read_and_validate_baseline(config)
READS[config["source_path"]] = {"path": config["source_path"], "sha256": sha(baseline_raw), "bytes": len(baseline_raw)}
with mock.patch.object(p, "ROOT", BEFORE): old_records, old_log = p.apply_patches(lines, config)
with mock.patch.object(p, "ROOT", AFTER): new_records, new_log = p.apply_patches(lines, config)
old_corpus = p.segment_corpus(old_records, lines, config)
new_corpus = p.segment_corpus(new_records, lines, config)
old_critical = "\r\n".join(record.text for record in old_records) + "\r\n"
new_critical = "\r\n".join(record.text for record in new_records) + "\r\n"
assert sha(old_critical.encode()) == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
assert len(old_records) == len(new_records)
patch_by_line = {patch["source_line"]: patch for patch in reviewed["patches"]}
changed_lines = []
for old, new in zip(old_records, new_records, strict=True):
    assert old.source_line == new.source_line and old.raw == new.raw and old.split_part == new.split_part
    if asdict(old) != asdict(new):
        patch = patch_by_line[new.source_line]
        assert old.text == patch["expected"] and new.text == patch["replacement"][0]
        assert new.patch_ids == old.patch_ids + [patch["patch_id"]]
        changed_lines.append(new.source_line)
assert changed_lines == list(patch_by_line)
p.atomic_write_bytes(HERE / "source/zh-critical.txt", new_critical.encode("utf-8"))
assert [asdict(v) for v in old_corpus.volumes] == [asdict(v) for v in new_corpus.volumes]
assert [asdict(paragraph) for paragraph in old_corpus.paratext_paragraphs] == [asdict(paragraph) for paragraph in new_corpus.paratext_paragraphs]
assert old_corpus.coverage == new_corpus.coverage
assert p.chinese_alignment_batches(old_corpus) == p.chinese_alignment_batches(new_corpus)
old_scopes, new_scopes = p.chinese_alignment_scopes(old_corpus), p.chinese_alignment_scopes(new_corpus)
changed_units = {change["source_unit_id"] for change in mapping["changes"]}
old_paras, new_paras = old_corpus.paragraphs, new_corpus.paragraphs
assert len(old_paras) == len(new_paras)
changed_paragraphs, unchanged_hash = [], hashlib.sha256()
for old, new in zip(old_paras, new_paras, strict=True):
    if asdict(old) == asdict(new):
        unchanged_hash.update(p.canonical_payload_sha256(asdict(old)).encode())
        continue
    assert old.paragraph_id == new.paragraph_id and old.source_line == new.source_line and old.source_unit_id == new.source_unit_id
    patch = patch_by_line[new.source_line]
    assert new.zh_critical == patch["replacement"][0] and old.zh_critical == patch["expected"]
    assert {key: value for key, value in asdict(old).items() if key not in {"zh_critical", "critical_sha256", "patch_ids"}} == {key: value for key, value in asdict(new).items() if key not in {"zh_critical", "critical_sha256", "patch_ids"}}
    changed_paragraphs.append(asdict(new))
assert {row["paragraph_id"] for row in changed_paragraphs} == {change["paragraph_id"] for change in mapping["changes"]}
for old, new in zip(old_corpus.units, new_corpus.units, strict=True):
    if old.source_unit_id not in changed_units: assert asdict(old) == asdict(new)
    else:
        assert {key: value for key, value in asdict(old).items() if key not in {"critical_sha256", "character_count"}} == {key: value for key, value in asdict(new).items() if key not in {"critical_sha256", "character_count"}}
p.write_jsonl(HERE / "source/paragraphs.changed.jsonl", changed_paragraphs)
p.write_jsonl(HERE / "source/source-units.jsonl", (asdict(unit) for unit in new_corpus.units))
p.write_jsonl(HERE / "source/volumes.jsonl", (asdict(volume) for volume in new_corpus.volumes))
save(HERE / "source/coverage.json", new_corpus.coverage)
neighbor_ids = {row["paragraph_id"] for row in doc(ALLOCATION / "source-neighbors.json")["paragraphs"]}
p.write_jsonl(HERE / "source/target-and-neighbors.jsonl", (asdict(paragraph) for paragraph in new_paras if paragraph.paragraph_id in neighbor_ids))
print("Eight lines generated, full mechanical unchanged comparison complete; preparing four M1 inputs/payloads.", flush=True)

new_scopes_by_id = {row["scope_id"]: row for row in new_scopes}
new_rows = copy.deepcopy(old_rows)
patches_by_scope = {}
for change in mapping["changes"]: patches_by_scope.setdefault(change["source_unit_id"], []).append(change)
for scope_id, changes in patches_by_scope.items():
    row = new_rows[scope_id]
    row["source_critical_sha256"] = new_scopes_by_id[scope_id]["source_critical_sha256"]
    if row["review_status"] != "unresolvable":
        unresolved = [change["issue_id"] for change in changes if change["issue_id"] in unresolved_ids]
        row["review_status"] = "unresolvable" if unresolved else "repaired"
        old_ids = row["issue_ids"].split(";") if row["issue_ids"] else []
        row["issue_ids"] = ";".join(dict.fromkeys(old_ids + (unresolved or [change["issue_id"] for change in changes])))
    row["notes"] += " 本私有目标按已裁八源修更新本单元源hash；" + "、".join(change["patch_id"] for change in changes) + "。旧阅读及未变判断沿原P/C/A；原P尚须确认本准确后继，当前未形成新接受。"
assert new_rows["SU-000005"]["review_status"] == "unresolvable"
assert new_rows["SU-000055"]["review_status"] == "unresolvable" and new_rows["SU-000055"]["declared_chapter"] == "64-70"
assert new_rows["SU-000060"]["review_status"] == "unresolvable" and new_rows["SU-000060"]["issue_ids"] == "ISSUE-M5-20261022-L2285"
package_index = []
old_packages = {entry["batch_id"]: entry for entry in prior_results["old_packages"]}
batches = p.chinese_alignment_batches(new_corpus)
for batch in batches:
    batch_id = batch["batch_id"]
    if batch_id not in {change["affected_m1_batch"] for change in mapping["changes"]}: continue
    predecessor = old_packages[batch_id]
    old_p = doc(ROOT / predecessor["producer"]["path"])
    old_input = doc(ROOT / predecessor["canonical_input"])
    assert sha(read(ROOT / predecessor["producer"]["path"])) == predecessor["producer"]["sha256"]
    assert p.chinese_alignment_batch_subject_sha256(batch["scope_ids"], old_rows) == old_p["subject_sha256"]
    with mock.patch.object(p, "ROOT", BEFORE): regenerated_old = p.chinese_alignment_batch_input_manifest(old_corpus, batch)
    assert regenerated_old == old_input
    with mock.patch.object(p, "ROOT", AFTER): manifest = p.chinese_alignment_batch_input_manifest(new_corpus, batch)
    input_path = HERE / f"m1/manifests/{batch_id}.json"
    subject_path = HERE / f"m1/subjects/{batch_id}.json"
    scope_path = HERE / f"m1/prepared/{batch_id}.scope-payload.json"
    save(input_path, manifest)
    subject_payload = [{"scope_id": scope_id, "scope_subject_sha256": p.governed_subject_sha256(new_rows[scope_id], exclude_status=False)} for scope_id in batch["scope_ids"]]
    save(subject_path, subject_payload)
    subject = p.chinese_alignment_batch_subject_sha256(batch["scope_ids"], new_rows)
    assert subject == p.canonical_payload_sha256(subject_payload)
    scope_records = []
    old_record_by_id = {row["scope_id"]: row for row in old_p["scope_records"]}
    for scope_id in batch["scope_ids"]:
        if scope_id not in patches_by_scope:
            scope_records.append(copy.deepcopy(old_record_by_id[scope_id]))
            assert old_record_by_id[scope_id]["scope_subject_sha256"] == p.governed_subject_sha256(new_rows[scope_id], exclude_status=False)
        else:
            row = new_rows[scope_id]
            scope_records.append({"scope_id": scope_id, "scope_subject_sha256": p.governed_subject_sha256(row, exclude_status=False),
                "source_critical_sha256": row["source_critical_sha256"], "review_status": row["review_status"],
                "issue_ids": row["issue_ids"].split(";") if row["issue_ids"] else [], "notes": row["notes"]})
    prepared = {"schema_version": 1, "dossier_type": "m1-alignment-batch", "stage": "M1", "batch_id": batch_id,
        "input_manifest_path": input_path.relative_to(ROOT).as_posix(), "input_manifest_sha256": p.canonical_payload_sha256(manifest),
        "subject_payload_path": subject_path.relative_to(ROOT).as_posix(), "subject_sha256": subject,
        "scope_records": scope_records, "inheritance": {"actual_prior_P": predecessor["producer"],
            "actual_prior_input": ref(ROOT / predecessor["canonical_input"]), "actual_prior_chain_ids": predecessor["old_chain_ids"],
            "new_work": "Mechanical eight-source target only; original literary P must confirm precise outputs, actual C/A must review changes and complete valid inheritance."},
        "candidate_status": "UNSIGNED technical preparation, no producer_task_id, current confirmation or new receipts; not accepted or formally installed"}
    save(scope_path, prepared)
    rows_path = HERE / f"m1/rows/{batch_id}.tsv"
    isolated_rows = [{**new_rows[scope_id], "producer_receipt_id": "", "review_receipt_id": "", "adjudication_receipt_id": "", "dossier_path": "", "updated_at": ""} for scope_id in batch["scope_ids"]]
    p.atomic_write_text(rows_path, p._tsv_rows_text(p.CHINESE_REVIEW_HEADER, isolated_rows))
    package_index.append({"batch_id": batch_id, "canonical_input": ref(input_path), "input_manifest_sha256": prepared["input_manifest_sha256"],
        "subject_payload": ref(subject_path), "subject_sha256": subject, "unsigned_scope_payload": ref(scope_path),
        "blank_governance_rows": ref(rows_path), "changed_scopes": [scope_id for scope_id in batch["scope_ids"] if scope_id in patches_by_scope],
        "unchanged_scope_records": len(batch["scope_ids"]) - sum(scope_id in patches_by_scope for scope_id in batch["scope_ids"])})

for name, entry in mapping["before"].items(): assert sha(read(ROOT / entry["path"])) == entry["sha256"]
assert sha(read(ROOT / "scripts/novel_pipeline.py")) == sha(code)
assert sha(read(ROOT / config["source_path"])) == config["expected_source"]["sha256"]
new_scope_change = [new["scope_id"] for old, new in zip(old_scopes, new_scopes, strict=True) if old != new]
assert set(new_scope_change) == changed_units
result = {"state": "mechanically materialized unsigned private target, not formal application or literary acceptance",
    "before_ledgers": old_files, "candidate_ledgers": {relative: ref(AFTER / relative) for relative in p.M1_ALIGNMENT_INPUT_PATHS},
    "ledger_counts_before": {"patches": 433, "issues": 137, "issue_scopes": 258, "typo_candidates": 54},
    "ledger_counts_after": {"patches": len(after_doc["patches"]), "issues": len(tsv((AFTER / "data/editorial/issues.tsv").read_bytes())),
        "issue_scopes": len(tsv((AFTER / "data/editorial/issue-scopes.tsv").read_bytes())), "typo_candidates": len(tsv((AFTER / "data/editorial/typo-candidates.tsv").read_bytes()))},
    "before_critical_sha256": sha(old_critical.encode()), "after_critical_sha256": sha(new_critical.encode()),
    "baseline": {"path": config["source_path"], "sha256": sha(baseline_raw)}, "changed_source_lines": changed_lines,
    "changed_paragraph_ids": [row["paragraph_id"] for row in changed_paragraphs], "body_paragraphs_before_after": [len(old_paras), len(new_paras)],
    "source_record_counts_before_after": [len(old_records), len(new_records)], "paratext_paragraphs_exactly_equal": True,
    "unchanged_body_paragraph_count": len(old_paras) - len(changed_paragraphs), "unchanged_body_paragraph_fingerprint_sha256": unchanged_hash.hexdigest().upper(),
    "changed_units": sorted(changed_units), "volumes_before_after": [len(old_corpus.volumes), len(new_corpus.volumes)],
    "units_before_after": [len(old_corpus.units), len(new_corpus.units)], "structure_and_topology_coverage_equal": True,
    "m1_partition_exactly_equal": True, "m1_total_batches": len(batches), "m1_packages": package_index,
    "source_generated_outputs": {"critical": ref(HERE / "source/zh-critical.txt"), "changed_paragraphs": ref(HERE / "source/paragraphs.changed.jsonl"),
        "units": ref(HERE / "source/source-units.jsonl"), "volumes": ref(HERE / "source/volumes.jsonl"), "coverage": ref(HERE / "source/coverage.json"),
        "target_and_neighbors": ref(HERE / "source/target-and-neighbors.jsonl")},
    "source_pipeline_calls": ["read_and_validate_baseline", "apply_patches", "segment_corpus", "chinese_alignment_scopes", "chinese_alignment_batches", "chinese_alignment_batch_input_manifest", "chinese_alignment_batch_subject_sha256"],
    "not_done": ["run_build", "full QA", "guard", "standard assemble", "literary signature", "new receipt", "M2/M3 cross-source acceptance", "M5 release", "Git"],
    "formal_source_and_ledgers_unchanged": True}
save(HERE / "materialization-results.json", result)
save(HERE / "generation-input-locks.json", {"scope": "Exact source-only inputs; no live M2/M3 registry/control prestate pinned", "files": sorted(READS.values(), key=lambda entry: entry["path"])})
print(json.dumps({"new_critical": result["after_critical_sha256"], "changed_lines": len(changed_lines), "changed_units": sorted(changed_units), "m1_packages": len(package_index)}), flush=True)
