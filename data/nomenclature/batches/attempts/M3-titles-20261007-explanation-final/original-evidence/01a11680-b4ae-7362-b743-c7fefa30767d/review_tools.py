"""Finite local review assembly and read-only input QA; never installs a payload."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import re
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-03'
BX = ROOT / 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
CB = ROOT / 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02'
C_ID = '01a11680-b4ae-7362-b743-c7fefa30767d'
P_ID = '01a1166a-465b-7e30-a6db-e7d0af48238e'
P_LOCK = '1E7107DB99DA103734322E358CA3DB5802D6B21159B5D8E4B828E7762AA0C148'
RANGES = [
    ('SU-001652', 33, 44), ('SU-001763', 35, 50), ('SU-001999', 12, 24),
    ('SU-002042', 35, 44), ('SU-002073', 10, 29), ('SU-002073', 43, 48),
    ('SU-002074', 4, 10), ('SU-002074', 26, 33), ('SU-002075', 1, 15),
    ('SU-002075', 37, 37),
]
TOKENS = {
    'full_place_name_spans_0_based': '仙罡大陆',
    'nine_suns_spans_0_based': '仙罡九阳',
    'jigu_great_title_spans_0_based': '极古大天尊',
    'jigu_dao_title_spans_0_based': '极古道尊',
}
POINTERS = ['/form_completions/0/reason', '/exact_use_priorities/16/reason',
            '/exact_use_priorities/17/reason', '/exact_use_priorities/18/reason', '/operations/21/new']
ASSESSMENTS = [
    ('支持本次实际新值', '总说明分别交代1652前段及同段后文、另两处本段无全称；三处声音各自保留，1999新增进入能力不改为永久九席。',
     ['SU-001652-P0039', 'SU-001652-P0040', 'SU-001652-P0042', 'SU-001763-P0049', 'SU-001999-P0019', 'SU-001999-P0020', 'SU-001999-P0021', 'SU-001999-P0022']),
    ('支持本次实际新值', '紫霞的劝说与王林反驳可在连续上下文分清。P42全称在九阳之后；比较不得变成旁白认证，原感叹和嘲斥层不改。',
     ['SU-001652-P0033', 'SU-001652-P0034', 'SU-001652-P0039', 'SU-001652-P0040', 'SU-001652-P0041', 'SU-001652-P0042', 'SU-001652-P0043']),
    ('支持本次实际新值', 'P49本段无全称。P38玄罗施术，P45–49掌尊对自己神通变成实物惊惧发言；九大天尊后接说明不提前填入Nine Suns，不补完主人的哥哥的断续话。',
     ['SU-001763-P0038', 'SU-001763-P0039', 'SU-001763-P0041', 'SU-001763-P0042', 'SU-001763-P0045', 'SU-001763-P0046', 'SU-001763-P0047', 'SU-001763-P0048', 'SU-001763-P0049']),
    ('支持本次实际新值', 'P19族人认识和当今天下限制确实存在，P20–21承接九人，P22是王林无视皇城禁制的新增能力，既不取消原九阳称名也不新增职号或永久名额。',
     ['SU-001999-P0017', 'SU-001999-P0018', 'SU-001999-P0019', 'SU-001999-P0020', 'SU-001999-P0021', 'SU-001999-P0022']),
    ('支持本次实际新值', '新短语明确禁止把源道尊补成Great Heavenly Venerable，且不暗示删字恢复。2075三人离去、古道另留在场，极古道尊异头和Jigu族脉限定均保，整行其余值未变。',
     ['SU-002042-P0040', 'SU-002073-P0013', 'SU-002073-P0016', 'SU-002074-P0029', 'SU-002074-P0030', 'SU-002075-P0002', 'SU-002075-P0003', 'SU-002075-P0004', 'SU-002075-P0008', 'SU-002075-P0012', 'SU-002075-P0013']),
]
PRODUCTS = ['counter-review.md', 'reading-scope.md', 'dispositions.json',
            'source-evidence.jsonl', 'input-locks.json', 'review_tools.py']


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def lock(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(data), 'bytes': len(data)}


def write_json(name, obj):
    path = (JOB / name).resolve()
    assert path.parent == JOB and name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def first_identity(directory):
    with (directory / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        event = json.loads(next(stream))
    assert event['type'] == 'thread.started'
    return event


def spans(text, token):
    return [[m.start(), m.end()] for m in re.finditer(re.escape(token), text)]


def source_rows():
    selected = {}
    hits = {t: [] for t in ('仙罡九阳', '极古大天尊', '极古道尊')}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if any(row['source_unit_id'] == u and a <= row['ordinal'] <= b for u, a, b in RANGES):
                selected[row['paragraph_id']] = row
            for token in hits:
                s = spans(row['zh_critical'], token)
                if s:
                    hits[token].append({'anchor': row['paragraph_id'], 'spans_0_based': s})
    return selected, hits


def make_evidence(rows, binding):
    critical = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig')
    evidence = []
    for unit, first, last in RANGES:
        group = [rows[f'{unit}-P{i:04}'] for i in range(first, last + 1)]
        block = '\n'.join(row['zh_critical'] for row in group)
        assert critical.count(block) == 1, (unit, first, last)
        start = critical[:critical.index(block)].count('\n') + 1
        for offset, row in enumerate(group):
            entry = {
                'anchor': row['paragraph_id'], 'zh_critical': row['zh_critical'],
                'paragraph_sha256': row['critical_sha256'],
                'source_file': 'build/zh-critical.txt',
                'source_file_sha256': binding['zh_critical_sha256'],
                'manifest_path': 'build/manifests/paragraphs.jsonl',
                'manifest_source_line': row['source_line'],
                'critical_line_1_based': start + offset,
                'continuous_window': f'{unit}-P{first:04}–P{last:04}',
                'reading': 'actually read by this C from current generated source; unique contiguous window matched',
                'reader_task_id': C_ID,
                'limit': 'local five-field review, not all titles or full object history',
            }
            entry.update({key: spans(row['zh_critical'], token) for key, token in TOKENS.items()})
            if row['paragraph_id'] == 'SU-002075-P0037':
                entry['limit'] = 'geographic 极古大地 only; not personal-title evidence'
            evidence.append(entry)
    return evidence


def prepare():
    assert first_identity(JOB)['thread_id'] == C_ID
    assert first_identity(P)['thread_id'] == P_ID
    assert C_ID != P_ID
    assert digest((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    ph = read_json(P / 'handoff-locks.json')
    pm = read_json(P / 'input-locks.json')
    delta = read_json(P / 'precise-delta.json')
    rows, hits = source_rows()
    evidence = make_evidence(rows, ph['current_binding'])
    assert len(evidence) == 108
    (JOB / 'source-evidence.jsonl').write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in evidence), encoding='utf-8', newline='\n')
    records = []
    for op, assessment in zip(delta['operations'], ASSESSMENTS):
        decision, reason, anchors = assessment
        records.append({
            'delta_id': op['id'], 'original_finding_id': op['finding_id'],
            'reviewed_overlay_path': lock(P / 'precise-delta.json')['path'],
            'reviewed_overlay_sha256': lock(P / 'precise-delta.json')['sha256'],
            'target_path': op['path'], 'expected_target_sha256': op['expected_file_sha256'],
            'json_pointer': op['json_pointer'], 'exact_old': op['old'], 'exact_reviewed_new': op['new'],
            'counter_review_recommendation': decision, 'reason_zh': reason,
            'personally_read_evidence': anchors, 'effect_limit': op['effect_limit'],
            'requires_new_producer_bytes': False,
            'authority': 'C recommendation on existing locked bytes only; A disposition still required',
        })
    write_json('dispositions.json', {
        'reviewer_task_id': C_ID, 'role': 'counter-reviewer', 'stage': 'M3',
        'status': 'completed', 'context_policy': 'isolated-context',
        'reviewed_producer_task_id': P_ID, 'reviewed_handoff_sha256': P_LOCK,
        'current_binding': ph['current_binding'], 'scope': 'E01–E05 five explanatory fields only',
        'dispositions': records, 'blocking_findings': [],
        'not_claimed': 'No A, accepted state, future bytes, formal subject, 54-operation complete adjudication or 343-title acceptance',
    })
    files = {entry['path']: dict(entry) for entry in pm['inputs']}
    for entry in ph['outputs'] + [lock(P / 'handoff-locks.json'), lock(ROOT / 'scripts/novel_pipeline.py')]:
        files[entry['path']] = dict(entry)
    modes = {
        'AGENTS.md': 'full read', 'data/governance/schema.md': 'full read',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'full read and hash',
        'build/zh-critical.txt': '108 paragraphs in declared continuous windows; whole-file hash only outside windows',
        'build/manifests/paragraphs.jsonl': '108 paragraph records and three exact-string locator queries; not whole-book reading',
        'scripts/novel_pipeline.py': 'targeted source_line/critical_records snippets only',
    }
    for name in ['producer.md', 'precise-delta.json', 'reading-scope.md', 'source-evidence.jsonl', 'handoff-locks.json']:
        modes[(P / name).relative_to(ROOT).as_posix()] = 'full read'
    modes[(P / 'input-locks.json').relative_to(ROOT).as_posix()] = 'dependency manifest parsed; all listed file locks checked'
    modes[(P / 'verify.py').relative_to(ROOT).as_posix()] = 'hash and targeted source-check snippets only'
    modes[(BX / 'precise-delta.json').relative_to(ROOT).as_posix()] = 'five full target records read; other values hash/diff-only'
    modes[(BX / 'sources.md').relative_to(ROOT).as_posix()] = 'full read of inherited visit record; zero new web visits'
    modes[(CB / 'sources-review.md').relative_to(ROOT).as_posix()] = 'full read of inherited visit record; zero new web visits'
    modes[(CB / 'findings.json').relative_to(ROOT).as_posix()] = 'F01/F02 full read'
    modes[(CB / 'counter-review.md').relative_to(ROOT).as_posix()] = 'targeted F01/F02/C04 and protected-head excerpts only'
    modes['data/nomenclature/batches/attempts/M3-titles-20261007-explanation-issues/adjudication.md'] = 'full read'
    modes['build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md'] = 'lines 334–343 read; line 338 target'
    for path, entry in files.items():
        entry['reading_mode'] = modes.get(path, 'hash-only inherited dependency; no literary reread claimed')
    write_json('input-locks.json', {
        'reviewer_task_id': C_ID, 'role': 'counter-reviewer', 'stage': 'M3',
        'created_at': stamp(), 'identity_event': first_identity(JOB),
        'identity_source': 'own host stdout.jsonl first thread.started; mutable log not byte-frozen',
        'reviewed_producer_identity_event': first_identity(P),
        'reviewed_handoff': lock(P / 'handoff-locks.json'),
        'reviewed_payload': lock(P / 'precise-delta.json'),
        'current_binding': ph['current_binding'],
        'projection_limit': 'snapshot field and locked P binding checked; not recomputed',
        'inputs': list(files.values()), 'reading_scope': 'reading-scope.md',
        'external_access': 'zero new visits; inherited dates and observed page scopes unchanged',
    })
    print(json.dumps({'prepared': True, 'paragraphs': len(evidence), 'dispositions': len(records), 'input_locks': len(files)}, ensure_ascii=False))


def at(document, pointer):
    node = document
    for part in pointer.strip('/').split('/'):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def replace(document, pointer, value):
    parent, last = pointer.rsplit('/', 1)
    node = at(document, parent)
    node[int(last) if isinstance(node, list) else last] = value


def differences(a, b, prefix=''):
    if type(a) != type(b):
        return [prefix]
    if isinstance(a, dict):
        result = []
        for key in a.keys() | b.keys():
            result += differences(a.get(key), b.get(key), prefix + '/' + key)
        return result
    if isinstance(a, list):
        if len(a) != len(b):
            return [prefix]
        return [p for i, (x, y) in enumerate(zip(a, b)) for p in differences(x, y, prefix + '/' + str(i))]
    return [] if a == b else [prefix]


def verify():
    checks = []
    def check(name, result):
        checks.append({'check': name, 'ok': bool(result)})
    inputs = read_json(JOB / 'input-locks.json')
    ph = read_json(P / 'handoff-locks.json')
    delta = read_json(P / 'precise-delta.json')
    original = read_json(BX / 'precise-delta.json')
    result = copy.deepcopy(original)
    dispositions = read_json(JOB / 'dispositions.json')
    check('real own first event and distinct reviewed P', first_identity(JOB)['thread_id'] == C_ID and first_identity(P)['thread_id'] == P_ID and C_ID != P_ID)
    check('canonical identity syntax', bool(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', C_ID)))
    check('explicit assigned P handoff hash', digest((P / 'handoff-locks.json').read_bytes()) == P_LOCK)
    for item in inputs['inputs']:
        data = (ROOT / item['path']).read_bytes()
        check('unchanged input ' + item['path'], digest(data) == item['sha256'] and len(data) == item['bytes'])
    for item in ph['outputs']:
        check('P output binding ' + item['path'], lock(ROOT / item['path']) == item)
    binding = inputs['current_binding']
    snapshot = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('B571 readbook hash', lock(ROOT / 'build/zh-critical.txt')['sha256'] == binding['zh_critical_sha256'])
    check('D82B snapshot hash', lock(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256'] == binding['m2_snapshot_sha256'])
    check('F0CA existing snapshot field; no new projection', snapshot['chinese_projection_sha256'] == binding['chinese_projection_sha256'])
    check('all local current bindings equal P', binding == ph['current_binding'] == delta['current_binding'] == dispositions['current_binding'])
    check('exactly ordered five authorized pointers', [x['json_pointer'] for x in delta['operations']] == POINTERS)
    for op, review in zip(delta['operations'], dispositions['dispositions']):
        check(op['id'] + ' actual old and file lock', at(original, op['json_pointer']) == op['old'] and lock(ROOT / op['path'])['sha256'] == op['expected_file_sha256'])
        replace(result, op['json_pointer'], op['new'])
        check(op['id'] + ' review binds actual new bytes', review['exact_old'] == op['old'] and review['exact_reviewed_new'] == op['new'] and review['json_pointer'] == op['json_pointer'] and review['delta_id'] == op['id'])
    changed = sorted(differences(original, result))
    check('only five changed leaves in in-memory candidate', changed == sorted(POINTERS))
    check('BX 54 operations preserved as 54', len(original['operations']) == len(result['operations']) == 54)
    check('FORM38 English and ID untouched', original['form_completions'][0]['new'] == result['form_completions'][0]['new'] and result['form_completions'][0]['form_id'] == 'FORM-000038')
    for i in (16, 17, 18):
        old, new = original['exact_use_priorities'][i], result['exact_use_priorities'][i]
        check(f'use{i} all non-reason values unchanged', {k:v for k,v in old.items() if k != 'reason'} == {k:v for k,v in new.items() if k != 'reason'})
    old, new = delta['operations'][4]['old'], delta['operations'][4]['new']
    check('E05 only one explanatory phrase', old.count('不机械升回Grand') == 1 and old.replace('不机械升回Grand', '不机械补成Great Heavenly Venerable') == new)
    check('E05 protected English main/short/Dao forms', all(s in old and s in new for s in ['|Great Heavenly Venerable of Jigu|', '`the Jigu Great Heavenly Venerable`', '`Dao Venerable of Jigu`']))
    origin = delta['downstream_line_provenance']
    line = (ROOT / origin['origin_file']['path']).read_text(encoding='utf-8-sig').splitlines()[337]
    check('AY line338 and selector lineage', line == origin['original_AY_line'] == original['operations'][21]['old'] and digest(line.encode('utf-8')) == origin['selector']['line_sha256'])
    check('E05 changes BX new, not AY origin or selector', original['operations'][21]['selector'] == result['operations'][21]['selector'] and original['operations'][21]['old'] == result['operations'][21]['old'] and origin['after_this_overlay'] == new)
    rows, hits = source_rows()
    expected_evidence = make_evidence(rows, binding)
    evidence = [json.loads(s) for s in (JOB / 'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    by_anchor = {e['anchor']: e for e in evidence}
    check('108 personally read paragraphs in 10 exact continuous windows', evidence == expected_evidence and len(evidence) == len(by_anchor) == 108)
    for e in evidence:
        check('C paragraph hash ' + e['anchor'], digest(e['zh_critical'].encode('utf-8')) == e['paragraph_sha256'] == rows[e['anchor']]['critical_sha256'])
    p_evidence = [json.loads(s) for s in (P / 'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    check('all49 P source records personally read in C windows', len(p_evidence) == 49 and all(e['anchor'] in by_anchor for e in p_evidence))
    for e in p_evidence:
        c = by_anchor[e['anchor']]
        check('P source evidence exact ' + e['anchor'], all(e[k] == c[k] for k in ['zh_critical', 'paragraph_sha256', 'source_file_sha256', *TOKENS]))
    expected_counts = {'仙罡九阳': (3, 3), '极古大天尊': (9, 10), '极古道尊': (1, 1)}
    for token, entries in hits.items():
        check('all exact locator hits inside read scope: ' + token, (len(entries), sum(len(e['spans_0_based']) for e in entries)) == expected_counts[token] and all(e['anchor'] in by_anchor for e in entries))
    for i in (16, 17, 18):
        use = original['exact_use_priorities'][i]
        e = by_anchor[use['anchor']]
        a, b = use['span_0_based']
        check(f'use{i} real span and source hash', e['zh_critical'][a:b] == use['surface'] and e['paragraph_sha256'] == use['source_sha256'])
    check('1652 full-place positions after Nine Suns', by_anchor['SU-001652-P0042']['full_place_name_spans_0_based'] == [[21,25],[38,42]])
    check('1763/1999 no same-paragraph full place', all(by_anchor[a]['full_place_name_spans_0_based'] == [] for a in ['SU-001763-P0049','SU-001999-P0020']))
    check('2075 retained Dao head exact boundary', by_anchor['SU-002075-P0012']['jigu_dao_title_spans_0_based'] == [[21,25]])
    check('five C dispositions, no A status', len(dispositions['dispositions']) == 5 and dispositions['role'] == 'counter-reviewer' and dispositions['status'] == 'completed' and dispositions['blocking_findings'] == [])
    for review in dispositions['dispositions']:
        check('disposition evidence in own reading scope ' + review['delta_id'], all(a in by_anchor for a in review['personally_read_evidence']))
    report = {
        'reviewer_task_id': C_ID, 'created_at': stamp(),
        'scope': 'Finite read-only checks; in-memory candidate only. Not literary acceptance or a novel_pipeline rebuild.',
        'method_correction': 'Initial assumption that manifest source_line equals generated critical line failed in exploratory reading. Source field semantics checked; final evidence locates each complete continuous block uniquely in B571 and records both line types. No source change.',
        'checks': checks, 'check_count': len(checks), 'failed': sum(not c['ok'] for c in checks),
        'changed_json_pointers': changed, 'personally_read_paragraph_count': len(evidence),
        'exact_string_locator_hits': hits, 'tested_output_locks': [lock(JOB / name) for name in PRODUCTS],
        'limits': 'No broad literary package review, full projection recomputation, source repair, formal table installation, acceptance, web revisits, receipts, or future-byte signatures.',
    }
    write_json('qa-report.json', report)
    print(json.dumps({'checks': report['check_count'], 'failed': report['failed'], 'changed_fields': len(changed), 'read_paragraphs': len(evidence)}, ensure_ascii=False))
    if report['failed']:
        raise SystemExit(1)


def freeze():
    report = read_json(JOB / 'qa-report.json')
    assert report['failed'] == 0
    for item in report['tested_output_locks']:
        assert lock(ROOT / item['path']) == item, item['path']
    inputs = read_json(JOB / 'input-locks.json')
    for item in inputs['inputs']:
        current = lock(ROOT / item['path'])
        assert all(current[k] == item[k] for k in current), item['path']
    assert first_identity(JOB)['thread_id'] == C_ID and first_identity(P)['thread_id'] == P_ID
    handoff = {
        'reviewer_task_id': C_ID, 'role': 'counter-reviewer', 'stage': 'M3',
        'context_policy': 'isolated-context', 'status': 'completed', 'frozen': True, 'frozen_at': stamp(),
        'identity_event': first_identity(JOB),
        'identity_source': 'own host stdout.jsonl first thread.started; no owner/environment identity substitution; mutable log not frozen',
        'reviewed_producer_task_id': P_ID, 'reviewed_producer_identity_event': first_identity(P),
        'reviewed_handoff': inputs['reviewed_handoff'], 'reviewed_payload': inputs['reviewed_payload'],
        'current_binding': inputs['current_binding'],
        'root_adjudication': lock(ROOT / 'data/nomenclature/batches/attempts/M3-titles-20261007-explanation-issues/adjudication.md'),
        'parent_target': lock(BX / 'precise-delta.json'),
        'input_manifest': lock(JOB / 'input-locks.json'),
        'counter_review': lock(JOB / 'counter-review.md'), 'dispositions': lock(JOB / 'dispositions.json'),
        'outputs': [lock(JOB / name) for name in PRODUCTS + ['qa-report.json']],
        'scope': 'E01–E05 exactly five explanatory fields; bilingual C recommendation on existing P bytes only',
        'recommendation': 'Support all five actual new values; F01/F02 resolved within this local scope; no new blocking findings',
        'limited_qa': {'checks': report['check_count'], 'failed': 0, 'changed_fields': 5, 'read_paragraphs': 108},
        'external_access': '0 new visits; inherited source records preserve original dates, visitors, scopes and limits',
        'projection_limit': inputs['projection_limit'],
        'not_claimed': 'No A or accepted status, formal subject, installed representation, 54-operation complete adjudication or 343-title/M3 acceptance. No signature for future bytes.',
        'authority_limit': 'Only own job artifacts written. No host files, inputs, old locks, source, tables, receipts, helpers or persistent coordination changed/created.',
        'next': 'Freeze and stop. Main task may submit these exact P/C locks to a qualified real distinct A for explicit disposition; complete54 adjudication remains separate.',
    }
    write_json('handoff-locks.json', handoff)
    for item in handoff['outputs']:
        assert lock(ROOT / item['path']) == item
    print(json.dumps({'frozen_handoff': lock(JOB / 'handoff-locks.json'), 'reviewer_task_id': C_ID, 'checks': report['check_count'], 'failed': 0}, ensure_ascii=False))


if __name__ == '__main__':
    assert JOB == ROOT / 'build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-04'
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no reruns or edits permitted.'
    {'prepare': prepare, 'verify': verify, 'freeze': freeze}[sys.argv[1]]()
