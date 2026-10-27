"""Finite local C verification; never installs, edits upstream or decides meaning.

--write emits only local reports before handoff-locks.json exists.
Default checks files read-only, including any frozen local report.
"""
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-06'
OLDP = ROOT / 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01'
OLDC = ROOT / 'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01'
ME = '01a11560-6498-7403-a37a-5575b89a66c0'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def write(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job: no writes.'
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def main():
    checked = {}

    def check(path, expected, role):
        raw = path.read_bytes()
        actual = sha(raw)
        assert actual == expected, (str(path), expected, actual)
        key = path.relative_to(ROOT).as_posix()
        if key in checked:
            assert checked[key]['sha256'] == actual
        else:
            checked[key] = {'path': key, 'sha256': actual, 'bytes': len(raw), 'reason': role}

    supplied = {
        'handoff-locks.json': '9832374639820D447F9AB10C646C4BEFA8D3225445DA05F19F53BF174784F860',
        'producer.md': 'BB306143D55817CAB6D4185C03E932AA42FEC4FB0326F2E1925C764B71D99F4B',
        'precise-delta.json': '32E0BEB6E71DB9EE1DA5257EAE642BE70D49EB35745D5CF734D17516A99A4FA0',
    }
    for name, expected in supplied.items():
        check(P / name, expected, 'direct P; host-specified locked input')
    ph = read(P / 'handoff-locks.json')
    for x in ph['outputs']:
        check(P / x['path'], x['sha256'], 'direct P locked output')
    for x in read(P / 'input-locks.json')['inputs']:
        check(ROOT / x['path'], x['sha256'], 'direct P input dependency; hashing is not literary rereading')
    legacy = []
    for base in (OLDP, OLDC):
        manifest = read(base / 'handoff-locks.json')
        for x in manifest['outputs']:
            check(base / x['path'], x['sha256'], 'old P/C output dependency; original read scope retained')
        legacy.append({'directory': base.relative_to(ROOT).as_posix(), 'output_hashes_checked': len(manifest['outputs'])})

    identities = []
    for base in (JOB, P, OLDP, OLDC):
        with (base / 'stdout.jsonl').open('rb') as f:
            first = f.readline().rstrip(b'\r\n')
        event = json.loads(first.decode('utf-8-sig'))
        assert event['type'] == 'thread.started'
        identities.append({'host_path': (base / 'stdout.jsonl').relative_to(ROOT).as_posix(),
                           'record_position': 1, 'event': event,
                           'event_utf8_no_newline_sha256': sha(first), 'whole_host_file_locked': False})
    assert [x['event']['thread_id'] for x in identities] == [
        ME, '01a11549-735b-72d0-94ef-76cb75a54baa',
        '01a11480-8322-7002-baa8-c97771439947', '01a114af-17bf-72f3-b6a1-9550f4447bc4']
    assert ME != '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'

    delta = read(P / 'precise-delta.json')
    span_checks = []
    by_file = {}
    for typ in ('effective_replacements', 'history_retirements'):
        for x in delta[typ]:
            raw = (OLDP / x['file']).read_bytes()
            txt = raw.decode('utf-8')
            a, b = x['span_unicode_0based_half_open']
            ba, bb = x['span_utf8_bytes_0based_half_open']
            assert sha(raw) == x['file_sha256']
            assert txt[a:b] == x['old'] and raw[ba:bb] == x['old'].encode('utf-8')
            assert txt.count(x['old']) == 1
            assert txt[:a].count('\n') + 1 == x['line']
            assert sha(x['old'].encode('utf-8')) == x['old_sha256']
            by_file.setdefault(x['file'], []).append((a, b))
            span_checks.append({'id': x['id'], 'kind': typ, 'file': x['file'], 'line': x['line'],
                                'unique_exact_old_span': True, 'new_utf8_sha256': sha(x['new'].encode('utf-8'))})
    for name, spans in by_file.items():
        spans.sort()
        assert all(b <= c for (_, b), (c, _) in zip(spans, spans[1:])), name
    assert Counter(x['kind'] for x in span_checks) == {'effective_replacements': 10, 'history_retirements': 4}

    composites = {}
    for name in ('choices.md', 'usage-map.md', 'handoff.md'):
        txt = (OLDP / name).read_bytes().decode('utf-8')
        for x in sorted((x for x in delta['effective_replacements'] if x['file'] == name),
                        key=lambda x: x['span_unicode_0based_half_open'][0], reverse=True):
            a, b = x['span_unicode_0based_half_open']
            txt = txt[:a] + x['new'] + txt[b:]
        composites[name] = txt
    original = (OLDP / 'choices.md').read_text(encoding='utf-8')
    for prefix, count in (('NOM-', 146), ('FORM-', 9)):
        def values(txt):
            return {l.split('|')[1]: l.split('|')[2] for l in txt.splitlines() if l.startswith('|' + prefix)}
        assert len(values(original)) == count
        assert values(original) == values(composites['choices.md'])
    for removed in ('不能与珠上露水并物', '不归天逆露水。F3', '修辞未严重到榨尽',
                    '1119–1120陀森来源', 'Pill强口服', 'pill未证吞服',
                    '111摘要“孙中毒”不等孙饮茶', '化灵草和三尸线虫草的旧摘要有局部误导'):
        assert all(removed not in txt for txt in composites.values()), removed
    assert all('阴魂被逼献气' not in txt for txt in composites.values())

    pscope = read(P / 'source-read-scope.json')
    wanted = {x['anchor']: x for x in pscope['paragraphs']}
    paragraph_locks = []
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        p = json.loads(line)
        if p['paragraph_id'] in wanted:
            h = sha(p['zh_critical'].encode('utf-8'))
            assert h == wanted[p['paragraph_id']]['zh_critical_utf8_sha256']
            paragraph_locks.append({'anchor': p['paragraph_id'], 'zh_critical_utf8_sha256': h})
    assert len(paragraph_locks) == len(wanted) == 279
    snap = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256'] == delta['source_binding']['chinese_projection_sha256']

    opinions = read(JOB / 'review-opinions.json')
    assert opinions['task_id'] == ME
    out = io.StringIO(newline='')
    writer = csv.writer(out, delimiter='\t', lineterminator='\n')
    writer.writerow(('relation_id', 'delta_json_pointer', 'anchors', 'producer_english',
                     'producer_english_utf8_sha256', 'C_opinion', 'C_reason'))
    rows = []
    for i, group in enumerate(delta['relations']):
        issue = group['issue']
        assert len(opinions[issue]) == len(group['english'])
        for j, e in enumerate(group['english']):
            assert all(a in wanted for a in e['anchors'])
            rid = f'{issue}-{j + 1:02d}'
            # This disposition is manually authored in review-opinions.json, not inferred from the source.
            disposition = 'local-rework-recommended' if rid == 'R3-09' else 'supported-in-locked-local-context'
            reason = opinions[issue][j]
            assert reason.startswith('局部返修' if rid == 'R3-09' else '支持')
            row = (rid, f'/relations/{i}/english/{j}', '|'.join(e['anchors']), e['text'],
                   sha(e['text'].encode('utf-8')), disposition, reason)
            writer.writerow(row)
            rows.append(row)
    assert len(rows) == 37
    report = {
        'task_id': ME, 'role': 'counter-reviewer', 'stage': 'M3',
        'result': 'pass for finite mechanical checks; one literary local rework remains',
        'input_files_checked_unique': len(checked), 'direct_P_handoff_matches_host': True,
        'identity_events_match': True, 'span_checks': span_checks,
        'no_span_overlap': True, 'old_errors_removed_in_effective_composite': True,
        'history_text_not_rewritten': True, 'main_choices_unchanged': 146, 'forms_unchanged': 9,
        'source_paragraph_hashes_checked': 279, 'reviewed_english_relations': 37,
        'C_opinion_counts': {'supported-in-locked-local-context': 36, 'local-rework-recommended': 1},
        'legacy_output_checks': legacy,
        'composite_memory_sha256': {k: sha(v.encode('utf-8')) for k, v in composites.items()},
        'M2_binding_check': 'D82B file and F0CA snapshot field compared; projection not recomputed',
        'upstream_files_written': 0, 'formal_assembly_or_acceptance': False,
        'no_future_subject_or_R4_approval': True
    }
    if '--write' in sys.argv:
        assert not (JOB / 'handoff-locks.json').exists()
        write('input-locks.json', {'task_id': ME, 'inputs': list(checked.values()),
                                 'reviewed_payload': {'path': (P / 'precise-delta.json').relative_to(ROOT).as_posix(),
                                                      'sha256': supplied['precise-delta.json']},
                                 'source_binding': delta['source_binding'],
                                 'scope_notice': 'Hash inventory is not a claim of literary reading of all file contents; reading-notes.md declares actual reading.'})
        write('identity-evidence.json', {'task_id': ME, 'identity_source': 'own first thread.started only', 'events': identities})
        write('source-read-scope.json', {'task_id': ME, 'actual_unique_paragraphs_read': 279,
                                       'ranges': pscope['local_new_read_ranges'], 'paragraphs': paragraph_locks,
                                       'source_binding': delta['source_binding'],
                                       'reading_responsibility': 'C actually displayed and read these complete paragraphs in five natural batches, recorded in reading-notes.md; no additional paragraphs or whole-book reread claimed.'})
        (JOB / 'relation-opinions.tsv').write_text(out.getvalue(), encoding='utf-8', newline='\n')
        write('qa.json', report)
    else:
        if (JOB / 'relation-opinions.tsv').exists():
            assert (JOB / 'relation-opinions.tsv').read_bytes() == out.getvalue().encode('utf-8')
        if (JOB / 'handoff-locks.json').exists():
            for x in read(JOB / 'handoff-locks.json')['outputs']:
                assert sha((JOB / x['path']).read_bytes()) == x['sha256'], x['path']
    print(json.dumps({k: v for k, v in report.items() if k not in ('span_checks',)}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
