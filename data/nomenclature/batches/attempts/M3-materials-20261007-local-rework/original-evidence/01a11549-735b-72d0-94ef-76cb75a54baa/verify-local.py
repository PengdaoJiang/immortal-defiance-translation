"""Finite, read-only source/delta QA; not a project validator or installer.

Only --write-report writes, and only qa.json in this unfrozen job.
"""
import hashlib
import json
from pathlib import Path
import sys

JOB = Path(__file__).resolve().parent
ROOT = Path('.')


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    delta = read_json(JOB / 'precise-delta.json')
    locks = read_json(JOB / 'input-locks.json')
    identity = read_json(JOB / 'identity-evidence.json')
    reading = read_json(JOB / 'source-read-scope.json')
    producer = ROOT / delta['baseline_directory']
    checks = []
    for x in locks['inputs']:
        actual = digest((ROOT / x['path']).read_bytes())
        assert actual == x['sha256'], x['path']
        checks.append({'path': x['path'], 'sha256': actual, 'match': True})
    assert digest((producer / 'handoff-locks.json').read_bytes()) == delta['baseline_handoff_sha256']
    snapshot = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == delta['source_binding']['chinese_projection_sha256']
    # This compares the accepted snapshot field; it does not recompute a new projection.
    for x in (identity[k] for k in ['current', 'stopped_rework', 'original_producer', 'original_counter']):
        line = (ROOT / x['host_path']).open(encoding='utf-8-sig').readline().rstrip('\r\n')
        assert json.loads(line) == x['event']
        assert digest(line.encode('utf-8')) == x['event_utf8_no_newline_sha256']
    assert identity['current']['event']['thread_id'] == delta['task_id']
    assert len({identity[k]['event']['thread_id'] for k in ['current', 'stopped_rework', 'original_producer', 'original_counter']}) == 4

    replacements = delta['effective_replacements'] + delta['history_retirements']
    by_file = {}
    for x in replacements:
        raw = (producer / x['file']).read_bytes()
        text = raw.decode('utf-8')
        assert digest(raw) == x['file_sha256'], x['id']
        a, b = x['span_unicode_0based_half_open']
        ba, bb = x['span_utf8_bytes_0based_half_open']
        assert text[a:b] == x['old'] and raw[ba:bb] == x['old'].encode('utf-8'), x['id']
        assert text.count(x['old']) == 1 and text.count('\n', 0, a) + 1 == x['line'], x['id']
        assert digest(x['old'].encode('utf-8')) == x['old_sha256']
        assert x['new'].strip() and x['new'] != x['old']
        by_file.setdefault(x['file'], []).append(x)
    for name, values in by_file.items():
        spans = sorted(x['span_unicode_0based_half_open'] for x in values)
        assert all(b <= c for (_, b), (c, _) in zip(spans, spans[1:])), name
    effective = {}
    for name in ['choices.md', 'usage-map.md', 'handoff.md']:
        text = (producer / name).read_bytes().decode('utf-8')
        for x in sorted((x for x in delta['effective_replacements'] if x['file'] == name), key=lambda x: x['span_unicode_0based_half_open'][0], reverse=True):
            a, b = x['span_unicode_0based_half_open']
            text = text[:a] + x['new'] + text[b:]
        effective[name] = text

    def table_values(text, prefix):
        return {line.split('|')[1]: line.split('|')[2] for line in text.splitlines() if line.startswith('|' + prefix)}

    original = (producer / 'choices.md').read_text(encoding='utf-8')
    for prefix, count in [('NOM-', 146), ('FORM-', 9)]:
        before, after = table_values(original, prefix), table_values(effective['choices.md'], prefix)
        assert len(before) == count and before == after, prefix
    for bad in ['不能与珠上露水并物', '不归天逆露水。F3', '修辞未严重到榨尽', '1119–1120陀森来源', 'Pill强口服', 'pill未证吞服', '111摘要“孙中毒”不等孙饮茶', '化灵草和三尸线虫草的旧摘要有局部误导']:
        assert all(bad not in text for text in effective.values()), bad
    assert {x['issue'] for x in delta['relations']} == {'R1', 'R2', 'R3', 'C1', 'C2'}
    expected_paragraphs = {x['anchor']: x for x in reading['paragraphs']}
    paragraph_checks = 0
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines():
        p = json.loads(line)
        if p['paragraph_id'] in expected_paragraphs:
            assert digest(p['zh_critical'].encode('utf-8')) == expected_paragraphs[p['paragraph_id']]['zh_critical_utf8_sha256']
            paragraph_checks += 1
    assert paragraph_checks == len(expected_paragraphs) == reading['local_new_read_unique_paragraphs']
    for group in delta['relations']:
        for e in group['english']:
            assert e['text'].strip() and e['voice'].strip()
            assert all(a in expected_paragraphs for a in e['anchors']), e
    legacy = []
    counter = ROOT / 'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01'
    for base in [producer, counter]:
        manifest = read_json(base / 'handoff-locks.json')
        for x in manifest['outputs']:
            actual = digest((base / x['path']).read_bytes())
            assert actual == x['sha256'], (base, x['path'])
        legacy.append({'directory': base.relative_to(ROOT).as_posix(), 'output_hashes_checked': len(manifest['outputs']), 'all_match': True})
    report = {
        'task_id': delta['task_id'], 'status': 'finite_mechanical_checks_pass_not_literary_acceptance',
        'input_checks': checks, 'identity_first_events_match': True,
        'exact_replacements': len(delta['effective_replacements']), 'history_retirements': len(delta['history_retirements']),
        'all_old_spans_unique_exact_nonoverlapping': True, 'main_choices_unchanged': 146, 'forms_unchanged': 9,
        'english_relations': sum(len(x['english']) for x in delta['relations']), 'relation_anchors_within_actual_read_scope': True,
        'read_paragraphs_verified': paragraph_checks, 'legacy_output_checks': legacy,
        'effective_in_memory_text_sha256': {k: digest(v.encode('utf-8')) for k, v in effective.items()},
        'materialized_replacement_files': False, 'source_files_written': 0,
        'projection_check': 'F0CA compared with locked accepted D82B snapshot field; no new projection or M2/M3 assembly',
        'literary_meaning_decided_by': delta['task_id'], 'formal_acceptance': False
    }
    if '--write-report' in sys.argv:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job: report must not be overwritten.'
        (JOB / 'qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'input_checks'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
