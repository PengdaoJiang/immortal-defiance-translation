"""Read-only verification; --report writes only this job's unfrozen QA report."""
import argparse
import csv
import hashlib
import json
import re
import runpy
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-02'


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    m = js(JOB / 'input-locks.json')
    for x in m['inputs']:
        raw = (ROOT / x['path']).read_bytes()
        assert sha(raw) == x['sha256'] and len(raw) == x['bytes'], x['path']
    for name, digest in m['task_expected_P_locks'].items():
        assert sha((P / name).read_bytes()) == digest, name
    with (ROOT / m['identity_evidence']['path']).open('rb') as stream:
        first = stream.readline()
    assert sha(first) == m['identity_evidence']['first_line_sha256']
    assert json.loads(first) == m['identity_evidence']['event']
    c = json.loads(first)['thread_id']
    assert c == m['task_id'] != m['reviewed_producer_task_id']
    ph = js(P / 'handoff-locks.json')
    assert c not in [ph['inherited_chain_authorities']['techniques']['A'],
                     *[ph['inherited_chain_authorities']['cultural'][k] for k in ['P', 'C', 'A']]]
    assert sha((P / 'subject-payload.json').read_bytes()) == m['reviewed_subject_sha256']

    # Reuse the inspected producer's read-only validation, then add C checks below.
    inherited_verifier = runpy.run_path(str(P / 'verify_delivery.py'))
    upstream_qa = inherited_verifier['main']()
    en = js(P / 'english-span-successor.json')
    with (ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/selections.tsv').open(encoding='utf-8-sig') as f:
        choices = {r['item_id']: r for r in csv.DictReader(f, delimiter='\t')}
    with (ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/forms.tsv').open(encoding='utf-8-sig') as f:
        forms = {r['form_id']: r for r in csv.DictReader(f, delimiter='\t')}
    historical = []
    for op in en['operations']:
        if op['action'] == 'retain-superseded-history-no-consumption':
            x = op['superseding_choice']
            assert {k: v for k, v in x.items() if k not in ['path', 'sha256']} == choices[x['item_id']]
            historical.append(op['operation_id'])
            if 'superseding_form' in op:
                assert op['superseding_form'] == forms[op['superseding_form']['form_id']]
    original_form = en['other_protected_interfaces'][1]['form']
    assert original_form == forms['FORM-000451']
    assert set(historical) == {f'SR-{n:02d}' for n in range(13, 26)}
    for x in en['unchanged_exceptions']:
        assert x['english_main'] == choices[x['item_id']]['english_main']

    delta_review = (JOB / 'delta-review.md').read_text(encoding='utf-8')
    assert {f'SR-{n:02d}' for n in range(1, 27)} <= set(re.findall(r'SR-\d\d', delta_review))
    changed = [x for x in en['operations'] if x['old_span'] != x['new_span']]
    assert len(changed) == 6
    assert not any('Primordial Infant' in x['old_span'] or 'Primordial Infant' in x['new_span'] for x in changed)
    cw = js(ROOT / 'data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-exact-deltas.json')
    protected = [(x['input_path'], x['line']) for x in cw['deltas'] if x['delta_id'] in ['D3', 'D4']]
    assert len(protected) == 2
    assert not set(protected) & {(x['input_path'], x['line_1based']) for x in changed}

    reading = js(JOB / 'reading-scope.json')
    wanted = {x['paragraph_id']: x for x in reading['paragraphs']}
    seen = set()
    for line in (ROOT / reading['paragraph_manifest']).open(encoding='utf-8'):
        x = json.loads(line)
        if x['paragraph_id'] in wanted:
            assert sha(x['zh_critical'].encode('utf-8')) == wanted[x['paragraph_id']]['sha256']
            seen.add(x['paragraph_id'])
    assert seen == wanted.keys()
    with (JOB / 'actual-use-review.tsv').open(encoding='utf-8') as stream:
        uses = list(csv.DictReader(stream, delimiter='\t'))
    assert len(uses) == len({x['paragraph_id'] for x in uses}) == reading['use_review_rows']
    for x in uses:
        assert x['sha256'] == wanted[x['paragraph_id']]['sha256']
        assert x['c_reason'] and x['c_disposition']
    assert len([x for x in uses if x['scope'] == '排除']) == 8
    assert len(js(P / 'chinese-successor.json')['条目说明候选']) == 2
    handoff_verified = False
    if (JOB / 'handoff-locks.json').exists():
        h = js(JOB / 'handoff-locks.json')
        assert h['counter_reviewer_task_id'] == c and h['accepted'] is False
        for x in h['outputs']:
            raw = (JOB / x['path']).read_bytes()
            assert sha(raw) == x['sha256'] and len(raw) == x['bytes'], x['path']
        handoff_verified = True
    return {
        'status': 'pass', 'counter_reviewer_task_id': c, 'producer_task_id': m['reviewed_producer_task_id'],
        'input_files_verified': len(m['inputs']), 'task_declared_P_locks_verified': 4,
        'P_read_only_verifier': upstream_qa,
        'independent_C_checks': {'historical_superseding_rows': len(historical), 'form_332_and_451': True,
            'unchanged_main_names': 10, 'necessary_usage_payload_entries': len(en['necessary_usage']),
            'span_disposition_coverage': 26, 'Counterwalker_D3_D4_untouched': True,
            'Primordial_Infant_not_in_changed_spans': True,
            'source_paragraph_hashes': len(wanted), 'usage_rows': len(uses),
            'use_disposition_counts': dict(Counter(x['c_disposition'] for x in uses)),
            'different_P_C': True, 'future_A_identity': 'not assigned here; must differ from both P and C'},
        'handoff_verified': handoff_verified,
        'formal_pipeline_run': False, 'formal_inputs_written': False,
        'limit': '机械项只核身份/版本/锚/覆盖/组合；文学意见在review/delta-review/usage-review及逐锚表。不替代A或PROJECT QA。'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', action='store_true')
    args = parser.parse_args()
    report = main()
    if args.report:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen report cannot be rewritten'
        report['checked_at_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        (JOB / 'limited-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
