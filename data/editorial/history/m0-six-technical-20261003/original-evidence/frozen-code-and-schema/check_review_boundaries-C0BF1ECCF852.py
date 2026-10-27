"""Independent dependency/provenance closure and real source-boundary checks."""
from pathlib import Path
import copy
import hashlib
import json
import sys
import time
from unittest import mock

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
sys.path.insert(0, str(JOB / 'isolated'))
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as recovery

started = time.monotonic()
audit = p.load_json(p.ROOT / 'build/reports/source-audit.json')
receipts = p.validate_task_receipts()
assert receipts['valid']
evidence = p.load_json(p.M0_OPERATIONAL_COMPATIBILITY_PATH)
successor = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
original_open = Path.open

def record_reads(operation):
    observed = set()
    def spy(path, *args, **kwargs):
        mode = args[0] if args else kwargs.get('mode', 'r')
        if 'r' in mode:
            observed.add(path.resolve())
        return original_open(path, *args, **kwargs)
    with mock.patch.object(Path, 'open', spy):
        operation()
    return observed

compat_reads = record_reads(lambda: recovery.m0_operational_compatibility(p, audit, receipts))
fingerprint_reads = record_reads(lambda: p.build_input_fingerprint(p.load_config()))
not_fingerprinted = sorted(str(item.relative_to(p.ROOT)) for item in compat_reads - fingerprint_reads)
assert not not_fingerprinted, not_fingerprinted
assert (p.ROOT / 'scripts/m2_recovery_successor.py').resolve() in fingerprint_reads

provenance_cases = []
for receipt_id in successor['m0_authority']['receipt_ids'][1:]:
    for column in p.TASK_RECEIPT_HEADER:
        changed = copy.deepcopy(receipts)
        changed['by_id'][receipt_id][column] += ' deliberate-review-drift'
        result = p.resolve_m0_foundation_chain(audit, changed)
        assert not result['valid'], (receipt_id, column)
        provenance_cases.append({'receipt_id': receipt_id, 'column': column, 'rejected': True})

# Keep one corpus tree. Store only the five formal source inputs needed for a
# read-only overlay; never replace isolated candidate files or their new build.
formal = JOB / 'formal-inputs'
formal.mkdir(exist_ok=False)
overlay = {}
formal_locks = []
for relative in ('data/editorial/patches.json', 'data/editorial/issues.tsv',
                 'data/editorial/issue-scopes.tsv', 'data/alignment/zh-review.tsv',
                 'data/editorial/translation-volume-plan.tsv'):
    source = ROOT / relative
    raw = source.read_bytes()
    target = formal / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as handle:
        handle.write(raw)
    overlay[(p.ROOT / relative).resolve()] = target
    formal_locks.append({'origin': str(source), 'path': relative, 'length': len(raw),
                         'sha256': hashlib.sha256(raw).hexdigest().upper()})

def overlay_open(path, *args, **kwargs):
    mode = args[0] if args else kwargs.get('mode', 'r')
    if path.resolve() in overlay:
        assert 'r' in mode and '+' not in mode
        path = overlay[path.resolve()]
    return original_open(path, *args, **kwargs)

controls = []
with mock.patch.object(Path, 'open', overlay_open):
    *_, corpus, critical = p._current_corpus_for_assembly()
    assert critical == 'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'
    report = p.validate_nomenclature(corpus, critical)
    prior = p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)
    required = prior['current_invalid_report']
    actual_report = {'must_be_invalid': report['valid'] is False,
                     'item_count': report['item_count'],
                     'chinese_projection_sha256': report['chinese_projection_sha256'],
                     'error_count': len(report['errors']),
                     'sorted_errors_sha256': p.sha256_text('\n'.join(sorted(report['errors'])))}
    assert actual_report == required, actual_report
    state = p._resolve_m2_repair_prestate(report, critical, corpus=corpus,
        accidental_prewrite_recovery_manifest=p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    controls.append({'case': 'formal-source-full-recovery', 'valid': True,
                     'critical_sha256': critical, 'registry_rows': len(state['receipts']['by_id']),
                     'historical_report': actual_report, 'literary_acceptance': False,
                     'audit_none_real_source_read': True})
    for label, mutate in (
        ('same-count-different-diagnostic', lambda value: value['errors'].__setitem__(0, value['errors'][0] + ' drift')),
        ('different-chinese-projection', lambda value: value.__setitem__('chinese_projection_sha256', '0' * 64)),
    ):
        changed = copy.deepcopy(report)
        mutate(changed)
        try:
            p._resolve_m2_repair_prestate(changed, critical, corpus=corpus,
                accidental_prewrite_recovery_manifest=p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        except p.PipelineError as exc:
            assert 'validation failure set has drifted' in str(exc), str(exc)
            controls.append({'case': label, 'rejected': True, 'error': str(exc)})
        else:
            raise AssertionError(label)
    changed_receipts = copy.deepcopy(receipts)
    stale_id = prior['m1_relock_authority']['stale_predecessor_receipt_ids'][0]
    changed_receipts['by_id'][stale_id]['status'] = 'completed'
    with mock.patch.object(p, 'validate_task_receipts', return_value=changed_receipts):
        try:
            p._resolve_m2_repair_prestate(report, critical, corpus=corpus,
                accidental_prewrite_recovery_manifest=p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        except p.PipelineError as exc:
            assert 'stale lifecycle set has drifted' in str(exc), str(exc)
            controls.append({'case': 'one-of-42-stale-revived', 'rejected': True, 'error': str(exc)})
        else:
            raise AssertionError('stale lifecycle was revived')

*_, corpus, critical = p._current_corpus_for_assembly()
assert critical == 'E8066FE8CEAB63F68418CFA6E1A2B81471E96A919ABB5B190F71E4FA793C214D'
report = p.validate_nomenclature(corpus, critical)
try:
    p._resolve_m2_repair_prestate(report, critical, corpus=corpus,
        accidental_prewrite_recovery_manifest=p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
except p.PipelineError as exc:
    assert 'critical transition has drifted' in str(exc), str(exc)
    controls.append({'case': 'candidate-source-full-recovery', 'rejected': True,
                     'critical_sha256': critical, 'error': str(exc),
                     'audit_none_real_source_read': True})
else:
    raise AssertionError('changed source consumed the old recovery boundary')

raw = recovery.restore_registry_bytes(p.TASK_RECEIPTS_PATH.read_bytes(), successor['registry_transition'])
restored = {'row_count': len(raw.splitlines()) - 1, 'length': len(raw), 'sha256': p.sha256_bytes(raw)}
assert restored == {'row_count': 1734, 'length': 838209,
                    'sha256': '5D6D8E30C737084B96F8631F0B9C49CFEC0EB34681C38F0539C4DA5745F77109'}
protected = json.loads((JOB / 'isolation-inputs.json').read_text(encoding='utf-8'))['protected_inputs']
assert all(p.sha256_bytes(Path(row['path']).read_bytes()) == row['sha256'] for row in protected)
summary = {'compatibility_read_paths': sorted(str(item.relative_to(p.ROOT)) for item in compat_reads),
           'not_fingerprinted': not_fingerprinted, 'reviewer_adjudicator_provenance_cases': provenance_cases,
           'formal_source_input_locks': formal_locks, 'source_controls': controls,
           'restored_registry': restored, 'protected_inputs_unchanged': True,
           'seconds': round(time.monotonic() - started, 3)}
with (JOB / 'independent-boundaries.json').open('x', encoding='utf-8', newline='\n') as handle:
    json.dump(summary, handle, ensure_ascii=False, indent=2)
print(json.dumps({'compatibility_read_paths': len(compat_reads), 'not_fingerprinted': not_fingerprinted,
                  'provenance_cases_rejected': len(provenance_cases), 'source_controls': controls,
                  'restored_registry': restored, 'protected_inputs_unchanged': True,
                  'seconds': summary['seconds']}, ensure_ascii=False))
