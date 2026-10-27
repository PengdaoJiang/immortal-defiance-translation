"""Inspect the frozen P dry-run evidence without repeating assembly or installing."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m2-authorized-helper-limit-compat-producer-20261007-r/job-01'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
locks = json.loads((PJOB / 'handoff-locks.json').read_bytes())
report_path = PJOB / 'reports/m2-dry-run-report.json'
raw = report_path.read_bytes()
assert sha(raw) == '7A49AB1FB5C94A70D2A1543570C8BF5FBF7A47B5AF80A9DDB973B875E3EB1136'
assert len(raw) == 18081449
d = json.loads(raw)
assert d['task_id'] == locks['producer']['task_id']
assert d['candidate_module_sha256'] == 'F7300FB538C155D726B8F3F18BE54FEB87FCF3199CC8F7D751BD50E5B3C3D6D0'
candidate = ROOT / d['candidate_root']
assert len(d['candidate_root_file_sha256']) == 12
for directory, value in d['candidate_root_file_sha256'].items():
    if isinstance(value, dict):
        for name, digest in value.items():
            assert sha((candidate / directory / name).read_bytes()) == digest
    else:
        assert sha((candidate / directory).read_bytes()) == value
foundation = d['m0_compatibility_result']
assert foundation['valid'] is True and foundation['errors'] == []
assert foundation['binding'] == 'exact-seven-reviewed-legacy-asset-transition-and-three-M3-list-deletions'
for key in ('new_literary_acceptance', 'm1_re_signed', 'receipt_input_rewritten'):
    assert foundation[key] is False
m2 = d['m2_dry_run_result']
for key in ('valid', 'chinese_research_complete', 'dry_run', 'snapshot_complete'):
    assert m2[key] is True
for key in ('formal_acceptance', 'english_naming_complete', 'english_work_started'):
    assert m2[key] is False
assert m2['errors'] == []
assert m2['formal_write_count'] == 12
assert (m2['item_count'], m2['active_item_count']) == (3338, 3318)
assert m2['chinese_projection_sha256'] == locks['locked_subjects']['m2_projection_sha256']
screening = m2['external_screening']
assert screening['valid'] is True and screening['complete'] is True and screening['errors'] == []
assert screening['input_total'] == screening['disposed_inputs'] == 3765
assert screening['external_required_inputs'] == screening['external_satisfied_inputs'] == 1457
assert screening['screening_sha256'] == locks['locked_subjects']['m2_screening_sha256']
manifest = json.loads((candidate / 'nomenclature/manifest.json').read_bytes())
subject = p.m2_nomenclature_snapshot_subject_sha256(m2, manifest['source_critical_sha256'])
assert subject == locks['locked_subjects']['m2_subject_sha256']
before = d['formal_targets_sha256_before']
assert len(before) == 12 and before == d['formal_targets_sha256_after']
assert d['formal_targets_unchanged'] is True
assert before == locks['verification']['formal_targets_sha256_before']
assert before == {path: sha((ROOT / path).read_bytes()) for path in before}
summary = {
    'source_report': report_path.relative_to(ROOT).as_posix(),
    'source_report_sha256': sha(raw), 'source_report_bytes': len(raw),
    'inspection_only_no_assembly_rerun': True,
    'candidate_root_hashes_match': True,
    'm0': {k: foundation[k] for k in ('valid', 'binding', 'current_subject_sha256', 'accepted_historical_subject_sha256', 'new_literary_acceptance', 'm1_re_signed', 'receipt_input_rewritten', 'errors')},
    'm2': {k: m2[k] for k in ('valid', 'chinese_research_complete', 'english_naming_complete', 'english_work_started', 'item_count', 'active_item_count', 'chinese_projection_sha256', 'dry_run', 'formal_acceptance', 'formal_write_count', 'snapshot_complete', 'errors')},
    'screening': {k: screening[k] for k in ('valid', 'complete', 'input_total', 'disposed_inputs', 'external_required_inputs', 'external_satisfied_inputs', 'screening_sha256', 'errors')},
    'source_critical_sha256': manifest['source_critical_sha256'],
    'm2_subject_sha256_recomputed_by_unchanged_pipeline': subject,
    'formal_write_count_meaning': '12 prospective payload destinations; zero files installed by the dry-run',
    'warning_count': len(m2['warnings']), 'existing_warnings_preserved': m2['warnings'],
    'formal_targets_still_unchanged': True,
}
(JOB / 'dry-run-evidence-verification.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: summary[k] for k in ('source_report_bytes', 'candidate_root_hashes_match', 'source_critical_sha256', 'm2_subject_sha256_recomputed_by_unchanged_pipeline', 'warning_count', 'formal_targets_still_unchanged')}, indent=2))
