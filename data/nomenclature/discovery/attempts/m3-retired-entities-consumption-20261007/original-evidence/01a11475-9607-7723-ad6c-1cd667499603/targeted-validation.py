from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(".")
TASK_ID = "01a11475-9607-7723-ad6c-1cd667499603"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as original


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return [dict(row, _line_number=str(i)) for i, row in enumerate(reader, start=2)]


def write_tsv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows([{key: row.get(key, "") for key in fieldnames} for row in rows])


def configure(module) -> None:
    module.ROOT = ROOT
    module.CONFIG_PATH = ROOT / "project.json"
    module.TASK_RECEIPTS_PATH = ROOT / "data/governance/task-receipts.tsv"
    module.TERMBASE_DIR = ROOT / "data/termbase"
    module.TERMBASE_MANIFEST_PATH = module.TERMBASE_DIR / "corpus-manifest.json"
    module.NOMENCLATURE_DIR = ROOT / "data/nomenclature"
    module.NOMENCLATURE_MANIFEST_PATH = module.NOMENCLATURE_DIR / "manifest.json"
    module.N0_INVENTORY_COVERAGE_PATH = module.NOMENCLATURE_DIR / "n0-inventory-coverage.tsv"
    module.M2_SEED_OBLIGATIONS_PATH = module.NOMENCLATURE_DIR / "m2-seed-obligations.tsv"
    module.M2_NOMENCLATURE_SNAPSHOT_PATH = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    module.M3_NAMING_SNAPSHOT_PATH = ROOT / "data/editorial/m3-english-naming-snapshot.json"
    module.RESEARCH_SOURCES_PATH = ROOT / "data/research/sources.tsv"
    module.ISSUE_SCOPES_PATH = ROOT / "data/editorial/issue-scopes.tsv"
    module.GATE_PATH = ROOT / "data/editorial/gate.json"
    module.DELIVERY_GATE_PATH = ROOT / "data/editorial/delivery-gate.json"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    configure(module)
    return module


def load_term_tables(module, directory: Path) -> dict[str, list[dict[str, str]]]:
    errors: list[str] = []
    tables = {
        name: module._load_termbase_table(directory, name, errors)
        for name in module.TERMBASE_TABLE_SCHEMAS
    }
    assert not errors, errors[:8]
    return tables


def copy_termbase(module, destination: Path, candidate_entities: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    replacements = {
        row["entity_id"].encode("utf-8"): line.rstrip(b"\r\n")
        for line in candidate_entities.read_bytes().splitlines(keepends=True)[1:]
        if line.strip()
        for row in [next(
            row for row in read_tsv(candidate_entities)
            if row["entity_id"].encode("utf-8") == line.split(b"\t", 1)[0]
        )]
    }
    source = ROOT / "data/termbase"
    for name in module.TERMBASE_TABLE_SCHEMAS:
        raw = (source / f"{name}.tsv").read_bytes()
        if name == "entities":
            output = []
            for line in raw.splitlines(keepends=True):
                key = line.split(b"\t", 1)[0]
                ending = b"\r\n" if line.endswith(b"\r\n") else b"\n" if line.endswith(b"\n") else b""
                output.append(replacements[key] + ending if key in replacements else line)
            raw = b"".join(output)
        (destination / f"{name}.tsv").write_bytes(raw)


def rewrite_row(path: Path, key_field: str, key_value: str, updates: dict[str, str]) -> None:
    rows = read_tsv(path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        fields = next(csv.reader(handle, delimiter="\t"))
    found = False
    for row in rows:
        if row.get(key_field) == key_value:
            row.update(updates)
            found = True
    assert found, (path.name, key_field, key_value)
    write_tsv(path, fields, rows)


def tsv_fieldnames(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return next(csv.reader(handle, delimiter="\t"))


def main() -> None:
    pipeline_path = ROOT / "scripts/novel_pipeline.py"
    assert digest(pipeline_path.read_bytes()) == "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A"
    candidate_rows = read_tsv(JOB / "candidate-entities.tsv")
    assert {row["entity_id"] for row in candidate_rows} == {
        "ENT-0237", "ENT-0272", "ENT-0348", "ENT-0491", "ENT-0501"
    }
    assert digest((JOB / "candidate-entities.tsv").read_bytes()) == "4DE21D7192E517FD3C8AEEC767EDEFE0C8EE08D23796FF699801A6C05893FC1F"

    original_config = original.load_config()
    _, original_diplomatic, original_lines, _ = original.read_and_validate_baseline(original_config)
    original_records, _ = original.apply_patches(original_lines, original_config)
    original_corpus = original.segment_corpus(original_records, original_lines, original_config)
    original_report = original.validate_termbase(
        original_config, original_corpus, original_diplomatic, original_lines, original_records
    )
    critical_text = "\r\n".join(record.text for record in original_records) + "\r\n"
    critical_sha = hashlib.sha256(critical_text.encode("utf-8")).hexdigest().upper()
    assert critical_sha == digest((ROOT / "build/zh-critical.txt").read_bytes())
    assert critical_sha.startswith("B571")
    expected_baseline_error = "data/termbase/entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899"
    assert original_report["errors"] == [expected_baseline_error], original_report["errors"]

    input_enpr_path = ROOT / "data/nomenclature/english-precedents.tsv"
    original_enpr_rows = read_tsv(input_enpr_path)
    original_enpr = {row["precedent_id"]: row for row in original_enpr_rows}
    candidate_enpr_rows = read_tsv(JOB / "candidate-english-precedents.tsv")
    target_enpr_ids = {"ENPR-000752", "ENPR-000948", "ENPR-001229"}
    assert {row["precedent_id"] for row in candidate_enpr_rows} == target_enpr_ids
    compare_fields = [field for field in tsv_fieldnames(input_enpr_path) if field != "status"]
    for after in candidate_enpr_rows:
        before = original_enpr[after["precedent_id"]]
        assert before["status"] == "verified" and after["status"] == "deprecated"
        assert all(before[field] == after[field] for field in compare_fields), after["precedent_id"]
    assert candidate_enpr_rows[0]["source_id"] == "SRC-M3-LOC-PINYIN"
    assert "deprecated" in original.NOMENCLATURE_PRECEDENT_STATUSES
    excluded_ids = {"ENPR-000815", "ENPR-001196"}
    assert target_enpr_ids.isdisjoint(excluded_ids)
    assert all(original_enpr[item_id]["status"] == "excluded" for item_id in excluded_ids)
    sources = {row["source_id"]: row for row in read_tsv(ROOT / "data/research/sources.tsv")}
    assert "SRC-M3-LOC-PINYIN" in sources

    with tempfile.TemporaryDirectory(prefix="retired-consumption-", dir=JOB) as temp_name:
        temp = Path(temp_name)
        candidate_script = temp / "scripts" / "novel_pipeline.py"
        candidate_script.parent.mkdir(parents=True)
        shutil.copy2(pipeline_path, candidate_script)
        relative_temp = candidate_script.parents[1].relative_to(ROOT).as_posix()
        patch_path = JOB / "candidate.patch"
        subprocess.run(
            ["git", "apply", "--check", f"--directory={relative_temp}", str(patch_path)],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        subprocess.run(
            ["git", "apply", f"--directory={relative_temp}", str(patch_path)],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        candidate = load_module(candidate_script, "retired_consumption_candidate")
        config = candidate.load_config()
        _, diplomatic, lines, _ = candidate.read_and_validate_baseline(config)
        records, _ = candidate.apply_patches(lines, config)
        corpus = candidate.segment_corpus(records, lines, config)
        computed_sha = hashlib.sha256(
            ("\r\n".join(record.text for record in records) + "\r\n").encode("utf-8")
        ).hexdigest().upper()
        assert computed_sha == critical_sha

        termbase_candidate = temp / "termbase-candidate"
        copy_termbase(candidate, termbase_candidate, JOB / "candidate-entities.tsv")
        candidate_report = candidate.validate_termbase(
            config, corpus, diplomatic, lines, records, termbase_dir=termbase_candidate
        )
        assert candidate_report["valid"], candidate_report["errors"]
        assert candidate_report["critical_anchor_errors"] == []
        assert candidate_report["canonical_owners"] == (
            candidate_report["current_canonical_records"]
            + candidate_report["historical_canonical_records"]
        )
        assert candidate_report["historical_canonical_records"] == sum(
            row["status"] == "deprecated"
            for name in candidate.TERMBASE_TABLE_SCHEMAS
            if name in {"entities", "terms"}
            for row in load_term_tables(candidate, termbase_candidate)[name]
        )
        audit_text = candidate.termbase_audit_markdown(candidate_report)
        assert f"Current canonical records: {candidate_report['current_canonical_records']}" in audit_text
        assert f"Deprecated historical records: {candidate_report['historical_canonical_records']}" in audit_text

        unit = next(unit for unit in corpus.units if unit.source_unit_id == "SU-000001")
        drifted_records = [
            replace(record, text=record.text.replace("王林", "某人"))
            if unit.source_line_start <= record.source_line <= unit.source_line_end
            else record
            for record in records
        ]
        assert any(record.text != original_record.text for record, original_record in zip(drifted_records, records))
        drift_report = candidate.validate_termbase(
            config, corpus, diplomatic, lines, drifted_records, termbase_dir=termbase_candidate
        )
        assert not drift_report["valid"]
        assert any("王林" in error and "SU-000001" in error for error in drift_report["critical_anchor_errors"])

        checks = {}
        def run_case(name: str, mutator, expected: str) -> None:
            case_dir = temp / f"case-{name}"
            shutil.copytree(termbase_candidate, case_dir)
            mutator(case_dir)
            report = candidate.validate_termbase(
                config, corpus, diplomatic, lines, records, termbase_dir=case_dir
            )
            joined = "\n".join(report["errors"])
            assert not report["valid"] and expected in joined, (name, report["errors"][:8])
            checks[name] = {"failed_as_required": True, "matched": expected}

        run_case(
            "invalid-entity-id",
            lambda d: rewrite_row(d / "entities.tsv", "entity_id", "ENT-0348", {"entity_id": "ENT-X"}),
            "invalid entity_id 'ENT-X'",
        )
        run_case(
            "invalid-status-enum",
            lambda d: rewrite_row(d / "entities.tsv", "entity_id", "ENT-0348", {"status": "retired"}),
            "unsupported status 'retired'",
        )
        run_case(
            "unknown-retired-first-unit",
            lambda d: rewrite_row(d / "entities.tsv", "entity_id", "ENT-0348", {"first_source_unit": "SU-999999"}),
            "unknown first_source_unit 'SU-999999'",
        )
        def bad_schema(d: Path) -> None:
            p = d / "entities.tsv"
            raw = p.read_bytes()
            p.write_bytes(raw.replace(b"entity_id\t", b"entity_code\t", 1))
        run_case("schema-header", bad_schema, "does not match required schema")
        run_case(
            "unknown-foreign-key",
            lambda d: rewrite_row(d / "aliases.tsv", "alias_id", read_tsv(d / "aliases.tsv")[0]["alias_id"], {"entity_id": "ENT-9999"}),
            "unknown entity_id 'ENT-9999'",
        )

        historical_fk_dir = temp / "case-historical-fk"
        shutil.copytree(termbase_candidate, historical_fk_dir)
        first_alias_id = read_tsv(historical_fk_dir / "aliases.tsv")[0]["alias_id"]
        rewrite_row(historical_fk_dir / "aliases.tsv", "alias_id", first_alias_id, {"entity_id": "ENT-0348"})
        historical_fk_report = candidate.validate_termbase(
            config, corpus, diplomatic, lines, records, termbase_dir=historical_fk_dir
        )
        assert not any("unknown entity_id 'ENT-0348'" in error for error in historical_fk_report["errors"])

        before_tables = load_term_tables(candidate, ROOT / "data/termbase")
        after_tables = load_term_tables(candidate, termbase_candidate)
        items_all = read_tsv(ROOT / "data/nomenclature/items.tsv")
        item_owners = {row["item_id"]: row for row in items_all}
        retired_items = {
            "NOM-000620", "NOM-000683", "NOM-000813", "NOM-001052", "NOM-001082", "NOM-001729"
        }
        target_items = {
            "NOM-000530", "NOM-000682", "NOM-000514", "NOM-000431", "NOM-000969", "NOM-000878"
        }
        old_entity_ids = {row["entity_id"] for row in candidate_rows}
        active_old_owner_hits = [
            row["item_id"] for row in items_all
            if row["research_status"] != "deprecated" and row["canonical_owner_id"] in old_entity_ids
        ]
        assert active_old_owner_hits == []
        retired_projections = {
            item_id: candidate.m3_item_promotion_projection(
                item_id, item_owners=item_owners, termbase_tables=after_tables
            )
            for item_id in sorted(retired_items)
        }
        assert all(not value["owner_id"] and not value["owner_rows"] for value in retired_projections.values())
        target_projections_unchanged = {}
        for item_id in sorted(target_items):
            before = candidate.m3_item_promotion_projection(
                item_id, item_owners=item_owners, termbase_tables=before_tables
            )
            after = candidate.m3_item_promotion_projection(
                item_id, item_owners=item_owners, termbase_tables=after_tables
            )
            target_projections_unchanged[item_id] = before == after
        assert all(target_projections_unchanged.values())

        nomenclature_dir = ROOT / "data/nomenclature"
        nomenclature_tables = {}
        for name in ("forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates"):
            errors = []
            rows = candidate._load_nomenclature_table(name, errors, nomenclature_dir=nomenclature_dir)
            assert not errors, errors
            nomenclature_tables[name] = rows
        all_scope_items = retired_items | target_items
        base_enpr_scope = [row for row in nomenclature_tables["english-precedents"] if row["item_id"] in all_scope_items]
        candidate_enpr_by_id = {row["precedent_id"]: row for row in candidate_enpr_rows}
        after_enpr_scope = [
            {**row, "status": candidate_enpr_by_id[row["precedent_id"]]["status"]}
            if row["precedent_id"] in candidate_enpr_by_id else row
            for row in base_enpr_scope
        ]
        forms_by_scope = [row for row in nomenclature_tables["forms"] if row["item_id"] in target_items]
        expected_forms = {"FORM-000409", "FORM-000423", "FORM-000533", "FORM-000535", "FORM-000536", "FORM-000546", "FORM-000547"}
        assert {row["form_id"] for row in forms_by_scope} == expected_forms
        before_nomenclature_tables = {
            **nomenclature_tables, "english-precedents": base_enpr_scope
        }
        after_nomenclature_tables = {
            **nomenclature_tables, "english-precedents": after_enpr_scope
        }
        source_ids = {
            row["source_id"] for row in base_enpr_scope if row.get("source_id")
        }
        source_metadata = {
            row["source_id"]: row
            for row in read_tsv(ROOT / "data/research/sources.tsv")
            if row["source_id"] in source_ids
        }
        scope_item_owners = {item_id: item_owners[item_id] for item_id in all_scope_items}
        projection_hashes = {}
        for item_id in sorted(all_scope_items):
            m2_before = candidate.nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=scope_item_owners,
                tables=before_nomenclature_tables, research_source_metadata=source_metadata,
                termbase_tables=before_tables,
            )
            m2_after = candidate.nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=scope_item_owners,
                tables=after_nomenclature_tables, research_source_metadata=source_metadata,
                termbase_tables=after_tables,
            )
            m3_before = candidate.nomenclature_item_subject_sha256(
                item_id, "M3", item_owners=scope_item_owners,
                tables=before_nomenclature_tables, research_source_metadata=source_metadata,
                termbase_tables=before_tables,
            )
            m3_after = candidate.nomenclature_item_subject_sha256(
                item_id, "M3", item_owners=scope_item_owners,
                tables=after_nomenclature_tables, research_source_metadata=source_metadata,
                termbase_tables=after_tables,
            )
            projection_hashes[item_id] = {
                "m2_unchanged": m2_before == m2_after,
                "m3_unchanged": m3_before == m3_after,
                "m3_before": m3_before,
                "m3_after": m3_after,
            }
        assert all(result["m2_unchanged"] for result in projection_hashes.values())
        assert all(projection_hashes[item_id]["m3_unchanged"] for item_id in target_items)
        expected_m3_changes = {"NOM-000620", "NOM-000813", "NOM-001082"}
        actual_m3_changes = {
            item_id for item_id, result in projection_hashes.items() if not result["m3_unchanged"]
        }
        assert actual_m3_changes == expected_m3_changes, actual_m3_changes

        enpr_probe_dir = temp / "enpr-schema-probe"
        enpr_probe_dir.mkdir()
        shutil.copy2(JOB / "candidate-english-precedents.tsv", enpr_probe_dir / "english-precedents.tsv")
        enpr_schema_errors: list[str] = []
        validated_enpr_rows = candidate._load_nomenclature_table(
            "english-precedents", enpr_schema_errors, nomenclature_dir=enpr_probe_dir
        )
        assert enpr_schema_errors == [], enpr_schema_errors
        assert {row["precedent_id"] for row in validated_enpr_rows} == target_enpr_ids
        assert all(row["status"] == "deprecated" for row in validated_enpr_rows)
        validator_source = pipeline_path.read_text(encoding="utf-8")
        enpr_loop_start = validator_source.index('for row in tables["english-precedents"]:')
        enpr_loop_end = validator_source.index('for row in tables["rendering-candidates"]:', enpr_loop_start)
        enpr_validator_branch = validator_source[enpr_loop_start:enpr_loop_end]
        assert 'if row["status"] == "verified":' in enpr_validator_branch
        m2_permission = candidate._m2_external_english_permission(
            candidate.M2_NOMENCLATURE_SNAPSHOT_PATH, candidate.TASK_RECEIPTS_PATH
        )

        report = {
            "producer_task_id": TASK_ID,
            "source_critical_sha256": critical_sha,
            "baseline_standard_termbase": {
                "valid": original_report["valid"],
                "foundation_valid": original_report["foundation_valid"],
                "errors": original_report["errors"],
            },
        "candidate_standard_termbase": {
                "valid": candidate_report["valid"],
                "foundation_valid": candidate_report["foundation_valid"],
                "critical_anchor_errors": candidate_report["critical_anchor_errors"],
                "canonical_owners_compat_total": candidate_report["canonical_owners"],
                "current_canonical_records": candidate_report["current_canonical_records"],
            "historical_canonical_records": candidate_report["historical_canonical_records"],
            "audit_distinguishes_history": True,
        },
            "targeted_failure_checks": checks,
            "deprecated_foreign_key_resolves": True,
            "active_misanchor_still_fails": {
                "valid": drift_report["valid"],
                "critical_anchor_errors": drift_report["critical_anchor_errors"],
            },
            "m3_item_promotion_projection": {
                "retired_items_have_no_owner_projection": retired_projections,
                "six_active_target_projections_unchanged": target_projections_unchanged,
                "active_items_referencing_five_retired_entities": active_old_owner_hits,
            },
            "form_projection": {
                "form_ids": sorted(expected_forms),
                "all_six_target_m2_subjects_unchanged": all(
                    projection_hashes[item_id]["m2_unchanged"] for item_id in target_items
                ),
                "all_six_target_m3_subjects_unchanged": all(
                    projection_hashes[item_id]["m3_unchanged"] for item_id in target_items
                ),
                "form_rows": [
                    {"form_id": row["form_id"], "item_id": row["item_id"]}
                    for row in forms_by_scope
                ],
            },
            "english_precedent_verification_probe": {
                "method": "three-row candidate passed standard english-precedents TSV schema loader; verified-only validation guard confirmed in the standard validator source",
                "candidate_schema_errors": enpr_schema_errors,
                "verified_only_guard": 'if row["status"] == "verified":',
                "statuses_after": {row["precedent_id"]: row["status"] for row in validated_enpr_rows},
                "all_other_fields_preserved": True,
                "m2_english_view_permission_helper_result": m2_permission,
                "full_validate_nomenclature_run": False,
                "reason_full_english_view_not_run": "B614 permission helper returned false; task scope forbids reopening M2/closed compatibility work, so the authoritative accepted M2 state was not changed or re-adjudicated",
                "shared_source_preserved": "SRC-M3-LOC-PINYIN" in sources,
                "excluded_rows_not_in_candidate": ["ENPR-000815", "ENPR-001196"],
            },
            "m3_subject_hashes": projection_hashes,
            "full_m3_qa_run": False,
            "formal_tables_installed": False,
            "formal_projection_written": False,
        }
        (JOB / "targeted-validation.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps({
            "source_critical_sha256": critical_sha,
            "baseline_errors": original_report["errors"],
            "candidate_valid": candidate_report["valid"],
            "candidate_current_records": candidate_report["current_canonical_records"],
            "candidate_historical_records": candidate_report["historical_canonical_records"],
            "targeted_failure_checks": checks,
            "deprecated_fk_resolves": True,
            "active_misanchor_still_fails": not drift_report["valid"],
            "six_target_projections_unchanged": all(target_projections_unchanged.values()),
            "m2_projection_unchanged": all(x["m2_unchanged"] for x in projection_hashes.values()),
            "m3_changed_only_for_three_retired_items": sorted(actual_m3_changes),
            "enpr_statuses": {row["precedent_id"]: row["status"] for row in validated_enpr_rows},
            "enpr_permission_helper": m2_permission,
            "full_m3_qa_run": False,
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
