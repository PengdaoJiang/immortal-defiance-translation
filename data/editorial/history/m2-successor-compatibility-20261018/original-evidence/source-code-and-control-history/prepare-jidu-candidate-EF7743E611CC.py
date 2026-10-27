"""Prepare the already-adjudicated three Chinese values via the standard pipeline.

This is mechanical preparation in build/, not literary production or installation.
The actual P must confirm the resulting exact files before any new receipt exists.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

OUT = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/jidu-m2-candidate-v1"
CANDIDATE = OUT / "candidate-root"
P_DIR = "build/native-construction/m3-final-four-repairs-c-20261018/cultural-transfer-correction/jidu-chinese-carryover-20261018"
A_DIR = "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/jidu-chinese-carryover-20261018"
CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
OLD_M2 = "4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418"
PRIOR = ROOT / f"data/editorial/history/m2-chinese-nomenclature-snapshot-{OLD_M2}.json"
REQUIRED = {
    "scripts/novel_pipeline.py": "6F9F9631B5DE21E82640CA39B7ED47008205486572547C5E0B889891C59FF2A0",
    "data/governance/task-receipts.tsv": "BD351A6B65189A4A4894EAEA2FC52B55F189F9096E5D9600A6EEFDD1B1F5699A",
    "data/editorial/m2-chinese-nomenclature-snapshot.json": OLD_M2,
    "data/nomenclature/name-analysis.tsv": "9A3B6FF79EAA47A01F9CA30B66A42B59AE2365D9162598802C3CB883481BF290",
    "data/nomenclature/items.tsv": "F78F8B0977C000CD198A5904BFC1239EBBC43617B88EF6B1CC9408C3ED268364",
    f"{P_DIR}/exact-chinese-field-delta.jsonl": "64ACB857837404C717D043162BB07F1AE7E2111CA4AE52438982277652544358",
    f"{A_DIR}/adjudication.md": "D54142A5245899EE1456911C3C8B589EBE570890527DA4BB7169EF74A14FFDEC",
    "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/ketu-m2-project-id-reservation.json": "BEE41ABECD0C60B3F0FC180B20F93CED38EC7B69C0043D3A84CA31F6F253D700",
}


def file_sha(path: Path) -> str:
    return p.sha256_bytes(path.read_bytes())


def ref(path: Path) -> dict:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": file_sha(path)}


def table(path: Path, name: str) -> list[dict[str, str]]:
    return p._read_exact_tsv_rows(path, p.NOMENCLATURE_TABLE_SCHEMAS[name], label=name)


def main() -> None:
    if OUT.exists():
        raise p.PipelineError("Use a fresh candidate version; do not overwrite a prepared handoff")
    for name, expected in REQUIRED.items():
        if file_sha(ROOT / name) != expected:
            raise p.PipelineError(f"Preparation input drift: {name}")
    if file_sha(PRIOR) != OLD_M2:
        raise p.PipelineError("Exact captured M2 predecessor archive is required")
    originals = {path: path.read_bytes() for path in p._m2_successor_formal_paths()}
    receipts = p.validate_task_receipts()
    if not receipts["valid"]:
        raise p.PipelineError("Actual predecessor registry is invalid")
    official = p._read_exact_tsv_rows(p.TASK_RECEIPTS_PATH, p.TASK_RECEIPT_HEADER, label="official receipts")
    reserved = {"RCP-20261018-7401", "RCP-20261018-7402", "RCP-20261018-7403"}
    if reserved & set(receipts["by_id"]):
        raise p.PipelineError("Reserved ID is already registered")
    old_snapshot = p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    old_p = receipts["by_id"][old_snapshot["producer_receipt_id"]]
    old_c = receipts["by_id"][old_snapshot["review_receipt_id"]]
    old_a = receipts["by_id"][old_snapshot["adjudication_receipt_id"]]
    c_doc, a_doc = p.load_json(ROOT / old_c["output_path"]), p.load_json(ROOT / old_a["output_path"])
    manifest = p.load_json(p.NOMENCLATURE_MANIFEST_PATH)
    screen_path = p._m2_locked_reference(manifest["screening_evidence"])
    screen = p.load_json(screen_path)
    groups = screen["dispositions"]
    group_by_id = {group["group_id"]: group for group in groups}
    c_by_id = {row["group_id"]: row for row in c_doc["group_reviews"]}
    a_by_id = {row["group_id"]: row for row in a_doc["group_adjudications"]}
    if len(groups) != 2156 or len(group_by_id) != 2156 or set(c_by_id) != set(a_by_id) or len(c_by_id) != 1566:
        raise p.PipelineError("Existing group or actual reviewed-set mismatch")
    inheritance = []
    for index, group in enumerate(groups):
        gid = group["group_id"]
        digest = p.canonical_payload_sha256(group)
        c, a = c_by_id.get(gid), a_by_id.get(gid)
        if c is not None:
            if (c["record_sha256"] != digest or a["record_sha256"] != digest
                    or c.get("checked_input_ids", group["input_ids"]) != a.get("checked_input_ids", group["input_ids"])):
                raise p.PipelineError(f"Old effective checked-group drift: {gid}")
        inheritance.append({"group_id": gid, "current_record_sha256": digest,
            "screening_pointer": f"/dispositions/{index}", "current_complete_record": group,
            "old_C_record": c, "old_A_record": a,
            "old_actual_checked_input_ids": None if c is None else c.get("checked_input_ids", group["input_ids"]),
            "record_unchanged": True,
            "responsibility": "Existing judgment and complete limits available for explicit inheritance; no new reading or signature."})
    tables = {name: table(p.NOMENCLATURE_DIR / f"{name}.tsv", name) for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    current_names = copy.deepcopy(tables["name-analysis"])
    witness = p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts)
    if [r["name_analysis_id"] for r in current_names] != [r["name_analysis_id"] for r in witness]:
        raise p.PipelineError("NAME witness order differs")
    tables["name-analysis"] = [{**now, **{field: old[field] for field in p.M2_NAME_ENGLISH_FIELDS}}
        for now, old in zip(current_names, witness, strict=True)]
    delta_path = ROOT / P_DIR / "exact-chinese-field-delta.jsonl"
    deltas = [json.loads(line) for line in delta_path.read_text(encoding="utf-8").splitlines() if line]
    if len(deltas) != 3:
        raise p.PipelineError("Only the exact three adjudicated operations are authorized")
    for delta in deltas:
        name = Path(delta["table"]).stem
        found = [row for row in tables[name] if all(row[k] == v for k, v in delta["row_key"].items())]
        if len(found) != 1 or found[0][delta["field"]] != delta["before"]:
            raise p.PipelineError("Adjudicated operation before-value mismatch")
        found[0][delta["field"]] = delta["after"]
    responsibilities = []
    for name, field, old_id, new_id, expected in (
        ("chinese-origins", "evidence_receipt_id", "RCP-20261015-7004", "RCP-20261018-7401", 13),
        ("name-analysis", "review_receipt_id", "RCP-20261015-7005", "RCP-20261018-7402", 106),
    ):
        rows = [row for row in tables[name] if row[field] == old_id]
        if len(rows) != expected:
            raise p.PipelineError(f"Expected responsibility count differs: {name}")
        for row in rows:
            before = copy.deepcopy(row)
            row[field] = new_id
            responsibilities.append({"table": name, "field": field, "before": before,
                "after": copy.deepcopy(row), "status": "Proposed responsibility inheritance; IDs reserved, no receipt yet."})
    installed_names = p._m2_successor_name_splice(current_names, witness, tables["name-analysis"])
    name_1276_before = next(r for r in current_names if r["name_analysis_id"] == "NAME-001276")
    name_1276_after = next(r for r in installed_names if r["name_analysis_id"] == "NAME-001276")
    if name_1276_before != name_1276_after:
        raise p.PipelineError("NAME-001276 must remain completely unchanged")
    payloads = {}
    predecessor_refs = []
    for path, raw in originals.items():
        backup = OUT / "before" / path.relative_to(ROOT)
        payloads[backup] = raw
        predecessor_refs.append({"formal_path": path.relative_to(ROOT).as_posix(),
            "path": backup.relative_to(ROOT).as_posix(), "sha256": p.sha256_bytes(raw)})
    for name in p.NOMENCLATURE_TABLE_SCHEMAS:
        path = CANDIDATE / "nomenclature" / f"{name}.tsv"
        payloads[path] = (p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS[name], tables[name]).encode("utf-8")
            if name in {"items", "name-analysis", "chinese-origins"}
            else (p.NOMENCLATURE_DIR / f"{name}.tsv").read_bytes())
    payloads[CANDIDATE / "nomenclature/n0-inventory-coverage.tsv"] = p.N0_INVENTORY_COVERAGE_PATH.read_bytes()
    payloads[CANDIDATE / "research/sources.tsv"] = p.RESEARCH_SOURCES_PATH.read_bytes()
    closures = p._m2_successor_closure_ids(official, originals)
    proposed_registry = copy.deepcopy(official)
    for row in proposed_registry:
        if row["receipt_id"] in closures:
            row["status"] = "stale"
            row["notes"] += " | Candidate-only dependency closure for the exact Ketu Chinese successor; original literary judgment and full limits retained. Not installed."
    payloads[CANDIDATE / "task-receipts.tsv"] = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, proposed_registry).encode("utf-8")
    p._atomic_replace_file_set(payloads)
    screen["prior_snapshot"] = ref(PRIOR)
    new_screen_path = CANDIDATE / "nomenclature/input-dispositions.json"
    p.write_json(new_screen_path, screen)
    manifest["screening_evidence"] = ref(new_screen_path)
    p.write_json(CANDIDATE / "nomenclature/manifest.json", manifest)
    p.write_jsonl(OUT / "PROJECT-old-C-A-exact-inheritance-map.jsonl", inheritance)
    p.write_jsonl(OUT / "PROJECT-119-complete-current-responsibility-records.jsonl", responsibilities)
    p.write_json(OUT / "PROJECT-registry-lifecycle-only.json", {"formal_unchanged": True,
        "closed_receipt_ids_in_diagnostic_candidate_only": sorted(closures), "new_receipts": [],
        "candidate_registry": ref(CANDIDATE / "task-receipts.tsv")})
    _, _, _, _, corpus, critical = p._current_corpus_for_assembly()
    if critical != CRITICAL:
        raise p.PipelineError("Critical corpus differs")
    report = p.validate_nomenclature(corpus, critical, nomenclature_dir=CANDIDATE / "nomenclature",
        research_sources_path=CANDIDATE / "research/sources.tsv", receipt_path=CANDIDATE / "task-receipts.tsv",
        coverage_path=CANDIDATE / "nomenclature/n0-inventory-coverage.tsv", _chinese_only=True,
        _m2_successor_candidate=True)
    p.write_json(OUT / "standard-Chinese-validation-full-report.json", report)
    subject_doc = p.m2_nomenclature_snapshot_document(report, critical)
    subject = p.m2_nomenclature_snapshot_subject_sha256(report, critical)
    p.write_json(OUT / "PROJECT-subject-payload.json", subject_doc)
    signed_paths = [CANDIDATE / "nomenclature/manifest.json", new_screen_path,
        CANDIDATE / "nomenclature/n0-inventory-coverage.tsv", CANDIDATE / "research/sources.tsv",
        *(CANDIDATE / f"nomenclature/{name}.tsv" for name in p.NOMENCLATURE_TABLE_SCHEMAS)]
    candidate_refs = [ref(path) for path in signed_paths]
    dependencies = [ref(ROOT / row["output_path"]) for row in (old_p, old_c, old_a)]
    dependencies += [ref(ROOT / name) for name in REQUIRED if name not in {e["path"] for e in dependencies}]
    input_manifest = {"schema_version": 2, "stage": "M2", "scope_id": "PROJECT",
        "prepared_by_mechanical_task": "/root", "actual_producer_not_signed_here": True,
        "source_critical_sha256": critical, "subject_sha256": subject,
        "chinese_projection_sha256": report["chinese_projection_sha256"],
        "screening_sha256": report["external_screening"]["screening_sha256"],
        "candidate_files": candidate_refs, "actual_existing_P_C_A_dependencies": dependencies,
        "accepted_successor": {"preserved_name_english_fields": list(p.M2_NAME_ENGLISH_FIELDS),
            "predecessor_files": predecessor_refs},
        "complete_group_inheritance": ref(OUT / "PROJECT-old-C-A-exact-inheritance-map.jsonl"),
        "complete_responsibility_inheritance": ref(OUT / "PROJECT-119-complete-current-responsibility-records.jsonl"),
        "preparation_script": ref(Path(__file__)),
        "registry_excluded_from_self_signature": "Final registry will include only actual P/C/A outputs; no circular pre-signing."}
    p.write_json(OUT / "PROJECT-input-manifest.json", input_manifest)
    if any(path.read_bytes() != raw for path, raw in originals.items()):
        raise p.PipelineError("Formal state changed during preparation")
    unchanged_groups = p.load_json(new_screen_path)["dispositions"] == p.load_json(screen_path)["dispositions"]
    check = {"mechanical_preparation_only": True, "formal_install": False, "new_receipts_issued": 0,
        "subject_sha256": subject, "chinese_projection_sha256": report["chinese_projection_sha256"],
        "screening_sha256": report["external_screening"]["screening_sha256"],
        "input_count": report["external_screening"]["input_total"], "all_group_records_unchanged": unchanged_groups,
        "groups": len(groups), "actual_old_C_A_checked_groups": len(c_by_id),
        "name_rows": len(current_names), "name_1276_whole_row_unchanged_after_splice": True,
        "responsibility_rows": len(responsibilities), "chinese_operations": 3,
        "old_chain_rows_closed_in_diagnostic_candidate_only": len(closures),
        "standard_valid": report["valid"], "screening_valid": report["external_screening"].get("valid"),
        "standard_errors": report["errors"], "standard_error_count": len(report["errors"]),
        "formal_paths_unchanged": len(originals), "dry_run_performed": False}
    p.write_json(OUT / "mechanical-check.json", check)
    output_paths = [*signed_paths, OUT / "PROJECT-input-manifest.json", OUT / "PROJECT-subject-payload.json",
        OUT / "PROJECT-old-C-A-exact-inheritance-map.jsonl", OUT / "PROJECT-119-complete-current-responsibility-records.jsonl",
        OUT / "PROJECT-registry-lifecycle-only.json", OUT / "standard-Chinese-validation-full-report.json",
        OUT / "mechanical-check.json"]
    p.write_json(OUT / "output-locks.json", {"prepared_by_mechanical_task": "/root",
        "status": "Exact mechanical candidate awaiting actual literary P confirmation and independent C/A",
        "subject_sha256": subject, "files": [ref(path) for path in output_paths]})
    print(json.dumps({key: value for key, value in check.items() if key != "standard_errors"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
