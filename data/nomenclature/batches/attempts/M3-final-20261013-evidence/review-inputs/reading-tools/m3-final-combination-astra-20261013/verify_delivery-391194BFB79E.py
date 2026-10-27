"""Bounded location/hash checks only. No semantic generation or formal assembly.

enrich adds deterministic locators to this job's unfrozen draft; check verifies;
freeze writes the final handoff. All writes are confined to this directory.
After handoff exists the program is read-only, regardless of requested mode.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r'.')
HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(name, value):
    assert not (HERE / 'handoff-locks.json').exists(), 'Frozen; read-only'
    target = (HERE / name).resolve()
    assert target.parent == HERE
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def filelock(path, base):
    return {'path': path.relative_to(base).as_posix(),
            'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size}


def run(mode):
    frozen = (HERE / 'handoff-locks.json').exists()
    if frozen:
        mode = 'check'
        for x in read(HERE / 'handoff-locks.json')['outputs']:
            assert sha((HERE / x['path']).read_bytes()) == x['sha256'], x['path']
    inputs = read(HERE / 'input-locks.json')['inputs']
    for x in inputs:
        assert sha((ROOT / x['path']).read_bytes()) == x['sha256'], x['path']
    d = read(HERE / 'precise-delta.json')
    with (HERE / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        event = json.loads(next(f))
    assert event['type'] == 'thread.started' and event['thread_id'] == d['task_id']
    identities = read(HERE / 'identity-events.json')
    assert identities[0]['event'] == event
    assert len({x['event']['thread_id'] for x in identities}) == 4
    expected_handoffs = {
        'P_handoff': '953ED91D5584FF3CACC81D9C1C64253A0409D63BB1B9C7F6DF4C7C63EB3C8311',
        'C_handoff': '1047021531A647A6F7E561BC70544F4C8CA178761CF9468130A9E41305432082',
    }
    selected = set(d['files'].values())
    upstream_outputs = 0
    for key, expected in expected_handoffs.items():
        p = ROOT / d['files'][key]
        assert sha(p.read_bytes()) == expected
        h = read(p)
        for x in h['outputs']:
            out = Path(h['output_base']) / x['path']
            if not out.is_absolute():
                out = ROOT / out
            rel = out.relative_to(ROOT).as_posix()
            if rel in selected:
                assert sha(out.read_bytes()) == x['sha256'], rel
                upstream_outputs += 1
    assert upstream_outputs == 8, upstream_outputs
    interface_handoff = read(ROOT / d['files']['0080_handoff'])
    interface_record = next(x for x in interface_handoff['outputs']
                            if x['path'] == 'item-decisions.jsonl')
    assert sha((ROOT / d['files']['0080_decisions']).read_bytes()) == interface_record['sha256']
    source = {}
    source_lines = (HERE / 'local-source-lock.jsonl').read_text(encoding='utf-8').splitlines()
    for n, line in enumerate(source_lines, 1):
        x = json.loads(line)
        assert x['paragraph_id'] not in source
        source[x['paragraph_id']] = (n, line, x)
        assert sha(x['zh_critical'].encode('utf-8')) == x['critical_sha256']
    assert len(source) == 244
    matched = set()
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            x = json.loads(line)
            if x['paragraph_id'] in source:
                assert x == source[x['paragraph_id']][2]
                matched.add(x['paragraph_id'])
    assert matched == set(source)
    heading = next(json.loads(line) for line in
                   (ROOT / 'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()
                   if json.loads(line)['source_unit_id'] == 'SU-001114')
    assert heading['title_zh'] == '分身之死'
    if mode == 'enrich':
        write('heading-source-lock.json', heading)
    else:
        assert read(HERE / 'heading-source-lock.json') == heading
    files = {k: (ROOT / p).read_text(encoding='utf-8-sig').splitlines()
             for k, p in d['files'].items() if k.startswith(('map', 'review')) or
             k in ['early_map', 'early_review', 'representation', 'exceptions']}
    maps = {}
    for key in ['map6', 'map7', 'map9', 'map10front', 'map12', 'early_map']:
        maps[key] = [(n, json.loads(line)) for n, line in enumerate(files[key], 1)]
    use_count = map_count = text_count = 0
    for g in d['deltas']:
        for s in g['map_selectors']:
            expected = []
            for n in s['lines']:
                line = files[s['file']][n - 1]
                x = json.loads(line)
                for field in s['fields']:
                    assert field in x, (g['review_item'], n, field)
                local_text = (heading['heading_critical'] if x['anchor'].endswith('#heading')
                              else source[x['anchor']][2]['zh_critical'])
                span_start, span_end = x['span_0_based']
                assert local_text[span_start:span_end] == x['surface'], (s['file'], n)
                expected.append({'line': n, 'line_sha256': sha(line.encode('utf-8')),
                                 'candidate_id': x.get('candidate_id'), 'anchor': x['anchor'],
                                 'span_0_based': x['span_0_based'], 'surface': x['surface']})
            if mode == 'enrich':
                s['expected_rows'] = expected
            else:
                assert s['expected_rows'] == expected
            map_count += len(expected)
        for s in g['text_selectors']:
            hits = [(n, line) for n, line in enumerate(files[s['file']], 1)
                    if s['line_contains'] in line]
            assert len(hits) == 1, (g['review_item'], s, hits)
            n, line = hits[0]
            expected = {'line': n, 'line_sha256': sha(line.encode('utf-8'))}
            if mode == 'enrich':
                s['expected_text'] = expected
            else:
                assert s['expected_text'] == expected
            text_count += 1
        for u in g['uses']:
            a = u['anchor']
            if a.endswith('#heading'):
                text = heading['heading_critical']
                loc = {'file': 'heading-source-lock.json', 'field': 'heading_critical',
                       'text_sha256': sha(text.encode('utf-8')),
                       'source_line': heading['source_line_start']}
            else:
                n, line, x = source[a]
                text = x['zh_critical']
                loc = {'file': 'local-source-lock.jsonl', 'line': n, 'field': 'zh_critical',
                       'line_sha256': sha(line.encode('utf-8')),
                       'text_sha256': x['critical_sha256'], 'source_line': x['source_line']}
            starts = [i for i in range(len(text)) if text.startswith(u['surface'], i)]
            assert len(starts) >= u['occurrence'], (a, u['surface'])
            start = starts[u['occurrence'] - 1]
            span = [start, start + len(u['surface'])]
            loc['span_0_based'] = span
            carriers = []
            for key, rows in maps.items():
                for n, x in rows:
                    if x.get('anchor') == a and 'span_0_based' in x:
                        s0, s1 = x['span_0_based']
                        if s0 < span[1] and s1 > span[0]:
                            carriers.append({'file': key, 'line': n, 'candidate_id': x.get('candidate_id'),
                                             'span_0_based': [s0, s1], 'surface': x['surface']})
            if mode == 'enrich':
                u['source_lock'] = loc
                u['map_carriers'] = carriers
            else:
                assert u['source_lock'] == loc and u['map_carriers'] == carriers, a
            use_count += 1
    assert [g['review_item'] for g in d['deltas']] == ['R1', 'R2', 'R3', 'R4', 'R5', 'R6']
    # Exact bounded lexical coverage, not a literary completeness test.
    r2_rows = {n for n, x in maps['map7'] if 'SU-001111' <= x['anchor'][:9] <= 'SU-001122'
               and x['surface'] == '分身'}
    assert r2_rows == set(d['deltas'][1]['map_selectors'][0]['lines'])
    joined = ' '.join(u['english'] for u in d['deltas'][5]['uses'])
    assert joined.count('Wang Lin') == 2
    bind = d['source_binding']
    assert sha((ROOT / 'build/zh-critical.txt').read_bytes()) == bind['critical_text_sha256']
    assert sha((ROOT / 'build/manifests/paragraphs.jsonl').read_bytes()) == bind['paragraphs_sha256']
    snap_path = ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    assert sha(snap_path.read_bytes()) == bind['m2_snapshot_sha256']
    assert read(snap_path)['chinese_projection_sha256'] == bind['chinese_projection_sha256']
    if mode == 'enrich':
        write('precise-delta.json', d)
    report = {'task_id': d['task_id'], 'passed': True, 'direct_inputs_checked': len(inputs),
              'locked_P_C_literary_outputs_checked': upstream_outputs,
              '0080_actual_interface_matches_its_handoff': True,
              'complete_source_paragraphs_equal_to_B571_manifest': len(matched),
              'headings_checked': 1, 'selected_uses': use_count,
              'map_rows_checked': map_count, 'text_selectors_checked': text_count,
              'R2_explicit_clone_rows_in_bounded_map': len(r2_rows),
              'M2_projection_check': 'F0CA read from hash-locked D82B snapshot; no full recomputation',
              'limits': 'Hashes, exact source spans, fields and local coverage only; not C/A, subject, receipt, full M2/M3 assembly or acceptance.'}
    if mode == 'freeze':
        assert d['status'] == 'completed-producer-frozen-unaccepted'
        write('verification.json', report)
        names = ['producer.md', 'precise-delta.json', 'english-evidence.md', 'input-locks.json',
                 'identity-events.json', 'local-source-lock.jsonl', 'heading-source-lock.json',
                 'verification.json', 'verify_delivery.py']
        handoff = {'task_id': d['task_id'], 'status': d['status'],
                   'role': 'bounded literary rework producer continuation',
                   'frozen_at_utc': datetime.now(timezone.utc).isoformat(),
                   'identity_basis': identities[0], 'inherited_draft': d['inherited_draft'],
                   'input_base': str(ROOT), 'inputs': inputs,
                   'output_base': str(HERE), 'outputs': [filelock(HERE / n, HERE) for n in names],
                   'canonical_literary_outputs': ['producer.md', 'precise-delta.json', 'english-evidence.md'],
                   'effective_whole': 'Current delta + aa locked five literary files under delta precedence; as draft is provenance, not an alternative active overlay.',
                   'source_binding': bind, 'next_step': 'Another real task independently reviews this locked P; eligible third task adjudicates. Not accepted.',
                   'self_hash_policy': 'Handoff excludes itself and host-maintained mutable files; hash reported in final response.',
                   'stop_scope': 'M3 only; freeze and stop.'}
        write('handoff-locks.json', handoff)
        print('HANDOFF_SHA256', sha((HERE / 'handoff-locks.json').read_bytes()))
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ['enrich', 'check', 'freeze']
    run(sys.argv[1])
