"""Read-only check of current snapshot, exact registry slice and NAME helper.

Only three exact raw rows are exposed to the unmodified standard validator.
This is neither a full registry validation nor a PROJECT/public guard.
"""
import copy
import io
import json
import sys
from pathlib import Path
from unittest import mock

from verify_inputs import JOB, REPO, digest, record, write_new

sys.path.insert(0, str(JOB / "candidate"))
from scripts import novel_pipeline as p


class ExactReceiptReadView:
    def __init__(self, source, content):
        self.source, self.content = source, content
        self.name = source.name + "[three-exact-current-rows-only]"

    def open(self, mode, **kwargs):
        assert mode == "r"
        return io.StringIO(self.content)

    def resolve(self):
        return self.source.resolve()


def main():
    input_locks = json.loads((JOB / "input-locks.json").read_text(encoding="utf-8"))
    for item in input_locks["files"]:
        assert record(REPO / item["path"]) == item
    snapshot_path = REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    registry_path = REPO / "data/governance/task-receipts.tsv"
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    ids = [snapshot[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    assert ids == ["RCP-20261015-7004", "RCP-20261015-7005", "RCP-20261015-7006"]
    raw = registry_path.read_text(encoding="utf-8").splitlines(keepends=True)
    selected = [raw[0]] + [line for line in raw[1:] if line.split("\t", 1)[0] in ids]
    assert len(raw) - 1 == 3402 and len(selected) == 4
    view = ExactReceiptReadView(registry_path, "".join(selected))
    with mock.patch.object(p, "ROOT", REPO):
        receipts = p.validate_task_receipts(view)
    assert receipts["valid"], receipts["errors"]
    assert receipts["receipt_count"] == 3 and receipts["accepted_chains"] == 1
    subject = p.governed_subject_sha256(snapshot)
    assert subject == "052621B0DDB91F8A07424DD29C538AA868494348A83EF33D6EDEA3184FB4D6D4"
    chain = p.validate_codex_artifact_receipts(snapshot, receipts, stage="M2", scope_id="PROJECT",
        producer_required=True, review_required=True, acceptance_required=True, subject_sha256=subject)
    assert chain["receipt_chain_accepted"] and not chain["errors"], chain
    tasks = [receipts["by_id"][key]["task_id"] for key in ids]
    assert len(set(tasks)) == 3
    assert tasks[2] == "01a13f46-5e10-70f1-bfe7-bc38a42c3308"
    p_row = receipts["by_id"][ids[0]]
    producer = json.loads((REPO / p_row["output_path"]).read_text(encoding="utf-8"))
    assert producer["task_id"] == tasks[0]
    assert producer["input_manifest"]["sha256"] == p_row["input_sha256"]
    with mock.patch.object(p, "ROOT", REPO):
        manifest_path = p._m2_locked_reference(producer["input_manifest"])
        output_locks_path = p._m2_locked_reference(producer["candidate_output_locks"])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    locks = json.loads(output_locks_path.read_text(encoding="utf-8"))
    assert isinstance(producer["candidate_root"], str) and set(locks) == {"files"}
    assert manifest["actual_producer_not_signed_here"] is True
    assert manifest["prepared_by_mechanical_task"] != producer["task_id"]
    for field in ("subject_sha256", "chinese_projection_sha256", "screening_sha256"):
        expected = subject if field == "subject_sha256" else snapshot[field]
        assert manifest[field] == producer[field] == expected
    name_path = producer["candidate_root"] + "/nomenclature/name-analysis.tsv"
    screen_path = producer["candidate_root"] + "/nomenclature/input-dispositions.json"
    name_refs = [entry for entry in manifest["candidate_files"] if entry["path"] == name_path]
    lock_refs = [entry for entry in locks["files"] if entry["path"] == name_path]
    screen_refs = [entry for entry in manifest["candidate_files"] if entry["path"] == screen_path]
    assert len(name_refs) == len(lock_refs) == len(screen_refs) == 1
    assert name_refs[0] == {key: lock_refs[0][key] for key in ("path", "sha256")}
    assert lock_refs[0]["bytes"] == (REPO / name_path).stat().st_size
    assert screen_refs[0]["sha256"] == snapshot["screening_sha256"]
    assert screen_refs[0]["path"].startswith("build/native-construction/m3-final-combination-astra-20261013/canglong-2146-m2-final-binding-v2/")
    with mock.patch.object(p, "ROOT", REPO):
        historical_path = p._m2_locked_reference(name_refs[0])
        screening_path = p._m2_locked_reference(screen_refs[0])
    current_path = REPO / "data/nomenclature/name-analysis.tsv"
    current = p._read_exact_tsv_rows(current_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="current actual NAME")
    historical = p._read_exact_tsv_rows(historical_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="accepted exact NAME")
    before = copy.deepcopy(current)
    with mock.patch.multiple(p, ROOT=REPO, M2_NOMENCLATURE_SNAPSHOT_PATH=snapshot_path):
        actual = p._m2_external_accepted_name_view(current, snapshot_path=snapshot_path, receipts=receipts)
    assert current == before
    assert len(actual) == len(historical) == len(current) == 1299
    by_id = {row["name_analysis_id"]: row for row in historical}
    assert len(by_id) == 1299
    for row, now in zip(actual, current, strict=True):
        old = by_id[row["name_analysis_id"]]
        expected = {**now, **{field: old[field] for field in ("pinyin_form", "recommended_strategy", "status")}}
        assert row == expected
    changed_fields = {}
    for now in current:
        for key in now:
            if now[key] != by_id[now["name_analysis_id"]][key]:
                changed_fields[key] = changed_fields.get(key, 0) + 1
    for item in input_locks["files"]:
        assert record(REPO / item["path"]) == item
    result = {"technical_task_id": input_locks["technical_task_id"],
        "formal_snapshot_used": True, "formal_registry_source_used": True,
        "full_registry_validated": False, "registry_total_rows": len(raw) - 1, "registry_rows_validated": 3,
        "receipt_validity_computed_by_standard_validator": True, "receipt_errors": receipts["errors"],
        "accepted_chain_checked": ids, "distinct_real_task_ids": tasks,
        "subject_sha256": subject, "projection_sha256": snapshot["chinese_projection_sha256"],
        "screening_sha256": snapshot["screening_sha256"], "screening_source": record(screening_path),
        "actual_name_rows_checked": len(actual), "current_vs_signed_name_field_differences": changed_fields,
        "current_name_input_unchanged": current == before, "current_name_file": record(current_path),
        "canonical_manifest": record(manifest_path), "output_locks": record(output_locks_path),
        "signed_name_witness": record(historical_path), "all_input_locks_unchanged_after": True,
        "whole_project_guard_run": False, "registry_file_written": False, "installation_run": False,
        "old_FBE_failure": "Inherited from frozen producer observation; not rerun."}
    write_new("current-binding-observation.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
