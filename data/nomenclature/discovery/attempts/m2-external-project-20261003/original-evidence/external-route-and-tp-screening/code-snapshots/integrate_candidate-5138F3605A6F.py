from pathlib import Path
import json, hashlib, difflib
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = JOB / 'candidate/scripts/novel_pipeline.py'
s = P.read_text(encoding='utf-8')

def replace(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old), count)
    s = s.replace(old,new)

replace('def validate_nomenclature(\n', (JOB / 'external_route.py.inc').read_text(encoding='utf-8') + '\n\n\ndef validate_nomenclature(\n')
replace('    m2_snapshot_path: Path | None = None,\n) -> dict[str, Any]:\n    """Validate Chinese provenance', '    m2_snapshot_path: Path | None = None,\n    _chinese_only: bool = False,\n) -> dict[str, Any]:\n    """Validate Chinese provenance')
replace('    manifest = load_json(effective_manifest_path)\n    allowed_manifest_keys', '    manifest = load_json(effective_manifest_path)\n    external_route = _m2_external_route(manifest)\n    allowed_manifest_keys')
replace('    if set(manifest) != allowed_manifest_keys:\n', '    if external_route:\n        allowed_manifest_keys |= {"acceptance_profile", "screening_evidence"}\n    if set(manifest) != allowed_manifest_keys:\n')
replace('    if manifest.get("schema_version") != 1:\n        errors.append("data/nomenclature/manifest.json: schema_version must be 1")', '    if manifest.get("schema_version") != 1 and not external_route:\n        errors.append("data/nomenclature/manifest.json: unsupported version/profile")')
# Version 2 audits the M2 view independently from preserved historical English.
replace('    early_english_name_analysis = any(\n', '''    v2_english_history = False
    if external_route:
        history_hashes = M2_EXTERNAL_ENGLISH_HISTORY_HASHES
        for name in ("english-precedents", "rendering-candidates"):
            rows = tables[name]
            if rows and sha256_bytes((effective_nomenclature_dir / f"{name}.tsv").read_bytes()) != history_hashes[name]:
                if not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path):
                    errors.append("M2 v2 forbids new English candidates before formal M1/M2 acceptance")
        english_names = [{field: row[field] for field in ("name_analysis_id", "pinyin_form", "recommended_strategy")} for row in tables["name-analysis"] if row["pinyin_form"] or row["recommended_strategy"]]
        if english_names and canonical_payload_sha256(english_names) != history_hashes["name-analysis-english"]:
            if not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path):
                errors.append("M2 v2 forbids new English name-analysis candidates")
        v2_english_history = _chinese_only or not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path)
        if v2_english_history:
            tables["english-precedents"] = []
            tables["rendering-candidates"] = []
            tables["dossiers"] = [row for row in tables["dossiers"] if row["stage"] != "M3"]
    early_english_name_analysis = any(
''')
replace('    del origin_owners, precedent_owners, rendering_owners, name_analysis_owners\n', '''    del origin_owners, precedent_owners, rendering_owners, name_analysis_owners
    external_screening = None
    if external_route:
        screening_anchors = {p.paragraph_id: p.zh_critical for p in [*corpus.paratext_paragraphs, *corpus.paragraphs]}
        screening_anchors.update({f"{v.volume_id}#heading": v.heading_critical for v in corpus.volumes})
        screening_anchors.update({f"{u.source_unit_id}#heading": u.heading_critical for u in corpus.units})
        external_screening = validate_m2_external_screening(manifest, critical_sha256,
            item_owners=item_owners, tables=tables, context_anchors=screening_anchors)
        errors.extend(external_screening["errors"])
''')
replace('    if manifest.get("chinese_research_complete"):\n        missing = sorted(active_item_ids - set(m2_rows_by_item))', '    if manifest.get("chinese_research_complete"):\n        dossier_required = external_screening["required_item_ids"] if external_route else active_item_ids\n        missing = sorted(dossier_required - set(m2_rows_by_item))')
# Existing N1 chain and artifacts still validate for every actual active package.
# Missing dossiers only waive the old all-items quota; no required source is waived.
replace('    if required_seed_forms is None:\n        seed_obligations.extend(', '    if required_seed_forms is None and not external_route:\n        seed_obligations.extend(')
replace('    else:\n        seed_obligations.extend(\n', '    elif required_seed_forms is not None:\n        seed_obligations.extend(\n')
replace('        if row["status"] in {"reviewed", "approved"}:\n            reviewed_name_analyses', '        if row["status"] in {"reviewed", "approved"} and not (external_route and v2_english_history):\n            reviewed_name_analyses')
replace('    errors.extend(inventory_coverage["errors"])\n    warnings.extend(inventory_coverage["warnings"])', '    if not external_route:\n        errors.extend(inventory_coverage["errors"])\n        warnings.extend(inventory_coverage["warnings"])')
replace('    chinese_complete = bool(\n        not errors', '''    required_external_complete = False
    if external_route:
        required_external_complete = bool(external_screening["complete"] and all(
            accepted_chinese_dossiers[key] == 1 and supported_upstream_origins[key] >= 1
            for key in external_screening["required_item_ids"]))
        chinese_rows_complete = bool(active_items) and external_screening["complete"] and required_external_complete
        external_screening["external_satisfied_inputs"] = sum(len(g["input_ids"]) for g in external_screening["groups"]
            if g["mode"] in {"reuse", "new-research"} and all(accepted_chinese_dossiers[key] == 1 and supported_upstream_origins[key] >= 1 for key in g["item_ids"]))
        if not required_external_complete:
            errors.append("M2 v2 required external research lacks current independent N1 evidence")
    chinese_complete = bool(
        not errors''')
replace('        and inventory_coverage["complete"]\n    )\n    english_rows_complete', '        and (external_screening["complete"] if external_route else inventory_coverage["complete"])\n    )\n    english_rows_complete')
replace('    if manifest.get("inventory_frozen") and not inventory_coverage["complete"]:', '    if not external_route and manifest.get("inventory_frozen") and not inventory_coverage["complete"]:')
replace('    chinese_projection_sha256 = sha256_text(\n', '''    if external_route:
        chinese_projection["schema_version"] = 2
        chinese_projection["acceptance_profile"] = M2_EXTERNAL_PROFILE
        chinese_projection["manifest"]["acceptance_profile"] = M2_EXTERNAL_PROFILE
        chinese_projection.pop("n0_inventory_coverage_sha256")
        chinese_projection.pop("seed_obligations")
        chinese_projection["external_screening"] = {
            "input_census_sha256": external_screening["input_census_sha256"],
            "screening_sha256": external_screening["screening_sha256"],
            "groups": external_screening["groups"],
        }
    chinese_projection_sha256 = sha256_text(
''')
replace('        "valid": not errors,\n        "inventory_frozen":', '''        "valid": not errors,
        **({"acceptance_profile": M2_EXTERNAL_PROFILE, "external_screening": external_screening,
            "required_external_research_complete": required_external_complete,
            "historical_n0": {"valid": inventory_coverage["valid"], "complete": inventory_coverage["complete"], "errors": inventory_coverage["errors"], "warnings": inventory_coverage["warnings"]}} if external_route else {}),
        "inventory_frozen":''')
replace('        "english_work_started": bool(\n            tables["english-precedents"]', '        "english_work_started": bool(\n            not v2_english_history and (tables["english-precedents"]')
replace('            or bool(m3_rows_by_item)\n        ),', '            or bool(m3_rows_by_item))\n        ),')
# Snapshot version is explicit and remains governed by the existing PROJECT chain.
replace('    if set(document) != expected_keys:\n        errors.append("m2-chinese-nomenclature-snapshot.json keys mismatch")', '''    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    if external_route:
        expected_keys |= {"acceptance_profile", "input_count", "tp_count", "screening_sha256"}
    if set(document) != expected_keys:
        errors.append("m2-chinese-nomenclature-snapshot.json keys mismatch")''')
replace('    if document.get("schema_version") != 1:\n        errors.append("M2 snapshot schema_version must be 1")', '    if document.get("schema_version") != (2 if external_route else 1):\n        errors.append("M2 snapshot schema/profile differs from the current route")')
replace('        expected_scope_count = int(\n            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)\n        )', '''        expected_scope_count = 0 if external_route else int(
            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)
        )
        if external_route:
            screening = nomenclature_report["external_screening"]
            if document.get("acceptance_profile") != M2_EXTERNAL_PROFILE or document.get("input_count") != screening["input_total"] or document.get("tp_count") != M2_EXTERNAL_TP_COUNT or document.get("screening_sha256") != screening["screening_sha256"]:
                errors.append("M2 v2 snapshot input/profile/screening binding differs")
            errors.extend(validate_m2_external_project_artifacts(nomenclature_report, receipts, document))''')
replace('    return {\n        "schema_version": 1,\n        "status": "captured",\n        "source_critical_sha256": critical_sha256,\n        "chinese_projection_sha256": nomenclature_report.get(', '''    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    return {
        "schema_version": 2 if external_route else 1,
        **({"acceptance_profile": M2_EXTERNAL_PROFILE,
            "input_count": nomenclature_report["external_screening"]["input_total"],
            "tp_count": M2_EXTERNAL_TP_COUNT,
            "screening_sha256": nomenclature_report["external_screening"]["screening_sha256"]} if external_route else {}),
        "status": "captured",
        "source_critical_sha256": critical_sha256,
        "chinese_projection_sha256": nomenclature_report.get(''')
replace('        "scope_count": int(\n            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)\n        ),', '        "scope_count": 0 if external_route else int(\n            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)\n        ),')
replace('    coverage = nomenclature_report.get("inventory_coverage", {})\n    if (', '''    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    coverage = nomenclature_report.get("external_screening" if external_route else "inventory_coverage", {})
    if (''', count=2)
replace('    if milestone["machine_profile"]', '    if milestone["machine_profile"]', count=0) if False else None
replace('        if milestone["machine_profile"] != expected_machine_profiles[milestone_id]:', '        v2_m2 = milestone_id == "M2" and milestone["machine_profile"] == "zh-nomenclature-external-screening-final-v2" and milestone["progress_profile"] == "nomenclature-input-dispositions-v2"\n        if not v2_m2 and milestone["machine_profile"] != expected_machine_profiles[milestone_id]:')
replace('        if milestone["progress_profile"] != expected_progress_profiles[milestone_id]:', '        if not v2_m2 and milestone["progress_profile"] != expected_progress_profiles[milestone_id]:')
replace('    coverage = nomenclature.get("inventory_coverage", {})\n    rows["M2"]', '''    external_route = nomenclature.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    profile_matches = (definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2") == external_route
    coverage = nomenclature.get("external_screening" if external_route else "inventory_coverage", {})
    rows["M2"]''')
replace('            "whole_corpus_inventory_complete": bool(coverage.get("complete")),', '            "route_profile_matches": profile_matches,\n            ("all_input_dispositions_complete" if external_route else "whole_corpus_inventory_complete"): bool(coverage.get("complete")),')
replace('            "current": int(coverage.get("final_scope_count", 0)),\n            "total": int(coverage.get("scope_total", 0)),\n            "unit": "N0 inventory scopes",', '''            "current": int(coverage.get("disposed_inputs" if external_route else "final_scope_count", 0)),
            "total": int(coverage.get("input_total" if external_route else "scope_total", 0)),
            "unit": "M2 locked input dispositions" if external_route else "N0 inventory scopes",
            **({"external_required": coverage.get("external_required_inputs", 0),
                "external_satisfied": coverage.get("external_satisfied_inputs", 0),
                "project_screening_accepted": bool(audit.get("m2_nomenclature_snapshot", {}).get("complete"))} if external_route else {}),''')
replace('            coverage.get("reviewed_scope_count", 0)\n            or audit.get', '            coverage.get("disposed_inputs" if external_route else "reviewed_scope_count", 0)\n            or audit.get')
replace('    snapshot = load_json(m2_snapshot_path)\n    if snapshot.get("status") != "captured":', '''    snapshot = load_json(m2_snapshot_path)
    if snapshot.get("schema_version") == 2:
        require_m2_external_acceptance_for_m3(m2_snapshot_path)
    if snapshot.get("status") != "captured":''')
replace('    """Replay every exact M2 N0/N1 artifact before receipts become official."""\n', '    """Replay every exact M2 N0/N1 artifact before receipts become official."""\n    if _m2_external_route(load_json(NOMENCLATURE_MANIFEST_PATH)):\n        return _preflight_m2_external_receipts(receipt_path, project=False)\n')
replace('    """Bind a PROJECT receipt chain to the final Chinese-only snapshot subject."""\n', '    """Bind a PROJECT receipt chain to the final Chinese-only snapshot subject."""\n    if _m2_external_route(load_json(NOMENCLATURE_MANIFEST_PATH)):\n        return _preflight_m2_external_receipts(receipt_path, project=True)\n')
replace('    effective_manifest_path = manifest_path or (nomenclature_dir / "manifest.json")\n    effective_coverage_path = coverage_path or (', '''    effective_manifest_path = manifest_path or (nomenclature_dir / "manifest.json")
    if _m2_external_route(load_json(effective_manifest_path)):
        return assemble_m2_external_ledgers(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
            manifest_path=effective_manifest_path, research_sources_path=research_sources_path,
            receipt_path=receipt_path, coverage_path=coverage_path)
    effective_coverage_path = coverage_path or (''')
P.write_text(s,encoding='utf-8')

mil = JOB / 'candidate/data/editorial/milestones.json'
d=json.loads(mil.read_text(encoding='utf-8'))
m=next(x for x in d['milestones'] if x['milestone_id']=='M2')
m.update(title_zh='中文书外依据筛选与挂接（既有条目＋TP）', machine_profile='zh-nomenclature-external-screening-final-v2', progress_profile='nomenclature-input-dispositions-v2')
m['deliverables'] += ['data/nomenclature/input-dispositions.json']
m['exit_criteria'] = [
    '继承完成的TP书内准备；对锁定既有正式条目、修复候选和真实新增及427条TP材料全部作有据需求处置，不另开全书N0或逐TP批准链。',
    '复用与新增书外中文结论均附来源、访问日期、本书采用义和限制，经有效独立N1包链接受；无需额外外源是有据有限结论，不声称穷尽检索。',
    '历史退出项保留真实去向；旧N0和旧恢复诊断照存，不能冒称旧2093/3298义务完成。',
    '全部处置由新PROJECT三任务链反审与裁定；漏输入、结构伪造、自审、文本或来源漂移、未齐必要外源与英语候选不得通过。',
    '正式v2中文投影与snapshot有效锁定后M2才可接受；M1独立通过后M3消费该投影。定义迁移和测试夹具不产生实际文学通过。']
mil.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Candidate integration written.')
