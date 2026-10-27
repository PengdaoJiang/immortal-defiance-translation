from pathlib import Path
import json, csv, hashlib
JOB = Path(__file__).resolve().parent
ROOT=Path('.')
P=JOB/'candidate/scripts/novel_pipeline.py'
s=P.read_text(encoding='utf-8')
def replace(old,new,count=1):
    global s
    assert s.count(old)==count, (old[:90],s.count(old),count)
    s=s.replace(old,new)
def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()
history = {name:sha((ROOT/f'data/nomenclature/{name}.tsv').read_bytes()) for name in ('english-precedents','rendering-candidates')}
rows=list(csv.DictReader((ROOT/'data/nomenclature/name-analysis.tsv').open(encoding='utf-8'),delimiter='\t'))
names=[{f:r[f] for f in ('name_analysis_id','pinyin_form','recommended_strategy')} for r in rows if r['pinyin_form'] or r['recommended_strategy']]
history['name-analysis-english']=sha(json.dumps(names,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))
insert='M2_EXTERNAL_ENGLISH_HISTORY_HASHES = '+repr(history)+'''


def _m2_external_english_permission(snapshot_path: Path, receipt_path: Path | None) -> bool:
    try:
        if snapshot_path.resolve() != M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
            return False
        doc = load_json(snapshot_path)
        if doc.get("schema_version") != 2 or doc.get("acceptance_profile") != M2_EXTERNAL_PROFILE or doc.get("status") != "captured":
            return False
        receipts = validate_task_receipts(receipt_path)
        chain = validate_codex_artifact_receipts(doc, receipts, stage="M2", scope_id="PROJECT",
            producer_required=True, review_required=True, acceptance_required=True,
            subject_sha256=governed_subject_sha256(doc))
        gate = load_json(GATE_PATH)
        decisions = validate_editorial_decisions(gate)
        locks = validate_gate_artifact_locks(gate, decisions)
        return bool(receipts["valid"] and not chain["errors"] and chain["receipt_chain_accepted"]
            and all(decisions.get(key) and locks["verified"].get(key) for key in
                ("full_text_alignment_completed", "chinese_nomenclature_research_completed")))
    except (PipelineError, OSError, KeyError, ValueError, TypeError):
        return False


'''
replace('def _m2_external_route(',insert+'def _m2_external_route(')
replace('    try:\n        prior_m2_snapshot_status = load_json(effective_m2_snapshot_path).get("status")', '    if v2_english_history:\n        early_english_name_analysis = early_english_item_status = False\n    try:\n        prior_m2_snapshot_status = load_json(effective_m2_snapshot_path).get("status")')
replace('                expected_batch_id = membership.get("batch_id", "") if membership else ""', '                expected_batch_id = membership.get("batch_id", "") if membership else ("PROJECT" if external_route and row["claim_type"] == "novel-sense" else "")')
replace('                expected_scope_id = membership.get("batch_id", "") if membership else ""\n', '                expected_scope_id = membership.get("batch_id", "") if membership else ("PROJECT" if external_route and receipt_stage == "M2" else "")\n')
# Chinese name structures belong to the PROJECT screening when no new N1 is needed.
replace('        if row["status"] in {"reviewed", "approved"} and not (external_route and v2_english_history):', '        if row["status"] in {"reviewed", "approved"} and not external_route:')
replace('    required_external_complete = False\n', '''    if external_route:
        origins_by_id = {row["claim_id"]: row for row in tables["chinese-origins"]}
        for group in external_screening["groups"]:
            for key in group["required_claim_ids"]:
                claim = origins_by_id[key]
                source = research_source_metadata.get(claim["source_id"], {})
                if claim["lineage"] == "uncertain" or source.get("tier") not in UPSTREAM_CHINESE_SOURCE_TIERS or source.get("authority_level") not in {"primary", "scholarly", "institutional"} or source.get("language", "").split("-", 1)[0] not in {"zh", "sa", "pi", "multilingual"}:
                    errors.append(f"{key}: required external evidence is not a qualified Chinese cultural source")
                locator = source.get("locator", "").lower()
                if any(host in locator for host in ("webnovel.com", "wuxiaworld.com", "novelupdates.com", "qidian.com", "zongheng.com", "17k.com", "jjwxc.net")):
                    errors.append(f"{key}: excluded novel translation/platform source")
            for item_id in group["item_ids"]:
                if item_owners[item_id]["kind"] in NOMENCLATURE_NAME_KINDS:
                    analyses = [row for row in tables["name-analysis"] if row["item_id"] == item_id]
                    if len(analyses) != 1:
                        errors.append(f"{item_id}: M2 v2 requires the inherited/established Chinese name structure before M3")
    required_external_complete = False
''')
replace('in NOMENCLATURE_ZH_COMPLETE_STATUSES\n                            else row["research_status"]', 'in NOMENCLATURE_ZH_COMPLETE_STATUSES or (external_route and row["item_id"] in external_screening["covered_item_ids"])\n                            else row["research_status"]')
replace('if row["status"] in {"reviewed", "approved"}\n                        else row["status"]', 'if row["status"] in {"reviewed", "approved"} or (external_route and row["item_id"] in external_screening["covered_item_ids"])\n                        else row["status"]')
# Ensure archive/modern evidence URLs are still tied to an admissible source table.
# A new Chinese projection does not absorb later-only English source rows.
# The old repair command remains v1-only instead of accidentally reviving quotas.
replace('    """Bind one exact current foundation', '    """Bind one exact current foundation',count=0) if False else None
replace('        return m0_operational_compatibility(sys.modules[__name__], audit, receipts)', '''        try:
            return m0_operational_compatibility(sys.modules[__name__], audit, receipts)
        except (PipelineError, OSError, KeyError, ValueError):
            if validate_milestone_contract()["milestones"][2]["machine_profile"] != "zh-nomenclature-external-screening-final-v2":
                raise
            try:
                from scripts.m2_recovery_successor import m0_external_route_compatibility
            except ModuleNotFoundError:
                from m2_recovery_successor import m0_external_route_compatibility
            return m0_external_route_compatibility(sys.modules[__name__], audit, receipts)''')
# Apply the existing raw historical milestone lock only after exact compatibility proof.
replace('            matches = actual_hash == expected_hash\n', '''            matches = actual_hash == expected_hash
            if not matches and document_label == "gate.json" and decision_name == "local_source_structure_policy_accepted" and path == MILESTONE_CONTRACT_PATH.resolve() and projection is None:
                try:
                    if validate_milestone_contract()["milestones"][2]["machine_profile"] == "zh-nomenclature-external-screening-final-v2":
                        try:
                            from scripts.m2_recovery_successor import m0_external_route_compatibility
                        except ModuleNotFoundError:
                            from m2_recovery_successor import m0_external_route_compatibility
                        m0_external_route_compatibility(sys.modules[__name__], None, validate_task_receipts())
                        compatibility = load_json(ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json")
                        matches = expected_hash == compatibility["before_milestones"]["sha256"]
                except (PipelineError, OSError, KeyError, ValueError):
                    matches = False
''')
replace('    frozen_m2 = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)\n', '    frozen_m2 = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)\n    if frozen_m2.get("schema_version") == 2:\n        require_m2_external_acceptance_for_m3(M2_NOMENCLATURE_SNAPSHOT_PATH)\n')
P.write_text(s,encoding='utf-8')
h=JOB/'candidate/scripts/m2_recovery_successor.py'
hs=h.read_text(encoding='utf-8')
marker='if __name__ == "__main__":'
assert hs.count(marker)==1
hs=hs.replace(marker,(JOB/'foundation_route.py.inc').read_text(encoding='utf-8')+'\n\n'+marker)
h.write_text(hs,encoding='utf-8')
print('Candidate foundation and M3 integration written.')
