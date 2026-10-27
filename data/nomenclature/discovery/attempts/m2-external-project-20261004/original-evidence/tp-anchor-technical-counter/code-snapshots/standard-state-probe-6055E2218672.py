"""Invoke existing read-only validators; never run build/assembly or write gates."""
import json
from pathlib import Path
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

previous = json.loads((JOB / 'probe-results.json').read_text(encoding='utf-8'))['read_locks']
config = p.load_config()
p.validate_baseline_manifest(config)
_, source_text, lines, source_stats = p.read_and_validate_baseline(config)
records, patch_log = p.apply_patches(lines, config)
corpus = p.segment_corpus(records, lines, config)
critical = '\r\n'.join(row.text for row in records) + '\r\n'
audit = p.build_audit(source_stats, critical.encode('utf-8'), critical, corpus, patch_log)
receipts = p.validate_task_receipts()
foundation = p.resolve_m0_foundation_chain(audit, receipts)
alignment = p.validate_chinese_alignment(corpus)
nomenclature = p.validate_nomenclature(corpus, audit['critical']['sha256'], _chinese_only=True)
snapshot = p.validate_m2_nomenclature_snapshot(nomenclature, audit['critical']['sha256'])
gate = p.load_json(p.GATE_PATH)
decisions = p.validate_editorial_decisions(gate)
locks = p.validate_gate_artifact_locks(gate, decisions)
screening = nomenclature['external_screening']
result = {
    'critical_sha256': audit['critical']['sha256'],
    'receipt_validation': {key: receipts[key] for key in ['valid', 'receipt_count', 'accepted_chains', 'errors']},
    'M0_foundation_chain': foundation,
    'M1_alignment': {key: alignment[key] for key in ['valid', 'complete_for_translation', 'final_scope_count', 'scope_total', 'errors']},
    'M2_nomenclature': {key: nomenclature[key] for key in ['valid', 'acceptance_profile', 'chinese_research_complete', 'errors']},
    'M2_external_screening': {key: screening[key] for key in ['valid', 'complete', 'input_total', 'disposed_inputs', 'input_census_sha256', 'errors']},
    'M2_snapshot': {key: snapshot.get(key) for key in ['valid', 'complete', 'has_work', 'status', 'errors']},
    'editorial_decisions': decisions,
    'gate_artifact_locks': locks,
    'build_is_fresh': p.build_is_fresh(config),
}
after = {path: p.sha256_bytes((ROOT / path).read_bytes()) for path in previous}
result['checked_inputs_unchanged'] = after == previous
assert result['checked_inputs_unchanged']
errors = result['M2_nomenclature'].pop('errors')
result['M2_nomenclature'].update(error_count=len(errors), errors_first_12=errors[:12],
    errors_canonical_sha256=p.canonical_payload_sha256(errors))
result['gate_artifact_locks'] = {key: locks[key] for key in ['verified', 'states']}
(JOB / 'standard-state-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
