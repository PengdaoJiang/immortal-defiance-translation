"""Local C packaging and read-only QA. Never installs or transforms project data.

audit writes only this job's unfrozen input-locks.json and qa.json.
freeze checks the existing artifacts, writes the final handoff lock, then stops.
verify is read-only. All assertions concern bytes/links, never literary acceptance.
"""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
CF = 'build/cli-construction/m3-ji-upper-small-reworks-20261007-cf/job-02/'
CA = 'build/cli-construction/m3-upper-immortal-local-producer-20261007-ca/job-01/'
CC = 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-04/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/'
BS = 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/'
P_ID = '01a11630-8995-7390-b53d-3277c437afe4'
C_ID = '01a11641-f82f-7b21-9999-cd0f02c59b09'
ROOT_ID = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
EXPECTED = {
    CF + 'handoff-locks.json': '7855E214801EA2073668E52D8432529BE7B2C7E2475FDA1626C9A63E160701B4',
    CF + 'producer.md': '34DF407BC668C619D05A6FC997977CE17E6E7D02B93BC9F698EB8FB0E00CED34',
    CF + 'exact-delta.json': '595F756363B9D8CB30B45F70138699BB4F5E44AA318FDD5C60EB7914C7EFE6FB',
}
SELECTED = {
    'UI-003': 'a mere High Immortal-class qi adept',
    'UI-020': 'Do you wish to go there now, High Immortal?',
}
WINDOWS = [(584, 14, 22), (772, 47, 53), (779, 1, 14), (790, 11, 24)]
OUTPUTS = ['counter-review.md', 'delta-review.md', 'reading-scope.json',
           'input-locks.json', 'qa.json', 'review-subject.json',
           'audit_packet.py', 'handoff.md']


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def raw(path):
    p = (ROOT / path).resolve()
    assert p.is_relative_to(ROOT), path
    return p.read_bytes()


def read(path):
    return raw(path).decode('utf-8-sig')


def obj(path):
    return json.loads(read(path))


def ref(path):
    b = raw(path)
    return {'path': path, 'sha256': digest(b), 'bytes': len(b)}


def rel(path):
    return path.relative_to(ROOT).as_posix()


def refs(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            yield value
        for v in value.values():
            yield from refs(v)
    elif isinstance(value, list):
        for v in value:
            yield from refs(v)


def check_ref(r):
    actual = ref(r['path'])
    assert actual['sha256'] == r['sha256'], r['path']
    if 'bytes' in r:
        assert actual['bytes'] == r['bytes'], r['path']
    if 'expected_sha256' in r:
        assert actual['sha256'] == r['expected_sha256'], r['path']
    return actual


def identity(directory):
    with (directory / 'stdout.jsonl').open('rb') as f:
        line = f.readline().rstrip(b'\r\n')
    event = json.loads(line)
    assert event['type'] == 'thread.started'
    return {'source': rel(directory / 'stdout.jsonl') + ':first-line',
            'event': event, 'record_without_line_ending': line.decode('utf-8'),
            'record_sha256': digest(line),
            'limit': 'First event only; no hash of growing host log.'}


def write_json(name, value):
    assert name in OUTPUTS + ['handoff-locks.json']
    assert not (JOB / 'handoff-locks.json').exists(), 'Job frozen'
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n',
                           encoding='utf-8', newline='\n')


def audit():
    checks = []
    def passed(name, detail):
        checks.append({'check': name, 'passed': True, 'detail': detail})
    own_id = identity(JOB)
    p_identity = identity(ROOT / CF)
    old_p_identity = identity(ROOT / CA)
    old_c_identity = identity(ROOT / CC)
    assert own_id['event']['thread_id'] == C_ID
    assert p_identity['event']['thread_id'] == P_ID
    assert old_p_identity['event']['thread_id'] == '01a11603-5209-7941-b50e-ff09f3685064'
    assert old_c_identity['event']['thread_id'] == '01a11617-30ef-7570-a682-3e270185b816'
    ids = [x['event']['thread_id'] for x in [own_id, p_identity, old_p_identity, old_c_identity]]
    assert len(set(ids + [ROOT_ID])) == 5
    passed('Actual first thread.started identities and distinctness', ids + [ROOT_ID])
    declared = {}
    for path, sha in EXPECTED.items():
        declared[path] = check_ref({'path': path, 'sha256': sha})
    passed('Three dispatch hashes', EXPECTED)
    for prefix in [CF, CA, CC]:
        records = list(refs(obj(prefix + 'handoff-locks.json')))
        for r in records:
            declared[r['path']] = check_ref(r)
        passed('Handoff references ' + prefix, {'reference_count': len(records),
                'unique_files': len({x['path'] for x in records})})
    inputs = obj(CF + 'input-locks.json')
    assert all(inputs['identity'][k] == p_identity[k] for k in
               ['event', 'record_without_line_ending', 'record_sha256', 'source'])
    assert len(inputs['inputs']) == 57
    for r in inputs['inputs']:
        declared[r['path']] = check_ref(r)
    passed('P input-locks internal file hashes, sizes and expected hashes', 57)
    ph = obj(CF + 'handoff-locks.json')
    assert ph['producer_task_id'] == P_ID and ph['accepted'] is False
    assert ph['subject_sha256'] == ref(CF + 'production-subject.json')['sha256']
    for r in refs(obj(CF + 'production-subject.json')):
        check_ref(r)
    assert re.findall(r'^subject_sha256: ([0-9A-F]{64})$', read(CF + 'producer.md'), re.M) == [ph['subject_sha256']]
    passed('P actual subject, payload references and readable binding', ph['subject_sha256'])
    snap = obj('data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert ref('build/zh-critical.txt')['sha256'] == inputs['source_critical_sha256']
    assert ref('data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256'] == inputs['m2_snapshot_sha256']
    assert snap['source_critical_sha256'] == inputs['source_critical_sha256']
    assert snap['chinese_projection_sha256'] == inputs['chinese_projection_sha256']
    passed('B571 / D82B file locks and F0CA snapshot declaration only', {
        k: inputs[k] for k in ['source_critical_sha256', 'm2_snapshot_sha256', 'chinese_projection_sha256']})

    d = obj(CF + 'exact-delta.json')
    changes = d['changes']
    assert len(changes) == 5
    assert [x['delta_id'] for x in changes] == [f'UI-R-{i:03}' for i in range(1, 6)]
    targets = {x['path'] for x in changes}
    assert targets == {CA + n for n in ['uses.jsonl', 'uses.md', 'producer.md']}
    original = {p: read(p).splitlines(keepends=True) for p in targets}
    overlay = {p: lines[:] for p, lines in original.items()}
    for x in changes:
        p, n = x['path'], x['line_1based'] - 1
        assert ref(p)['sha256'] == x['file_sha256']
        line = original[p][n].rstrip('\r\n')
        assert digest(line.encode('utf-8')) == x['line_sha256_utf8_without_newline']
        assert line[x['start_char_in_line']:x['end_char_in_line']] == x['old']
        assert line.count(x['old']) == x['occurrences_in_line'] == 1
        assert x['new'] == SELECTED[x['use_id']]
        assert x['action'] == 'proposed_consumption_overlay_only'
        overlay[p][n] = overlay[p][n].replace(x['old'], x['new'], 1)
        passed('Exact file/line/span/old/new ' + x['delta_id'],
               {'target': p, 'line': n + 1, 'new': x['new']})
    before = [json.loads(s) for s in original[CA + 'uses.jsonl']]
    after = [json.loads(s) for s in overlay[CA + 'uses.jsonl']]
    assert len(before) == len(after) == 33
    changed = []
    for i, (a, b) in enumerate(zip(before, after)):
        if a != b:
            changed.append(a['use_id'])
            assert {k for k in a if a[k] != b[k]} == {'english'}
            assert b['english'] == SELECTED[a['use_id']]
        else:
            assert original[CA + 'uses.jsonl'][i] == overlay[CA + 'uses.jsonl'][i]
    assert changed == ['UI-003', 'UI-020']
    for use_id, expected_count in [('UI-003', 3), ('UI-020', 2)]:
        members = [x for x in changes if x['use_id'] == use_id]
        assert len(members) == expected_count
        for x in members:
            assert SELECTED[use_id] in overlay[x['path']][x['line_1based'] - 1]
    old_n1 = next(x['old'] for x in changes if x['use_id'] == 'UI-020')
    assert old_n1 not in ''.join(original[CA + 'producer.md'])
    assert not any(x['use_id'] == 'UI-020' and x['path'] == CA + 'producer.md' for x in changes)
    passed('In-memory combination only; 31 records exact; two English-only fields; 3+2 synchronizations; no invented producer N1', changed)

    expected_ids = [f'SU-{su:06}-P{n:04}' for su, first, last in WINDOWS for n in range(first, last + 1)]
    paragraphs = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        wanted = set(expected_ids)
        for line in f:
            row = json.loads(line)
            if row['paragraph_id'] in wanted:
                paragraphs[row['paragraph_id']] = row
    evidence = read(CF + 'source-evidence.md').replace('\r\n', '\n')
    blocks = re.findall(r'^### (SU-\d{6}-P\d{4})\n\n段SHA-256：`([0-9A-F]{64})`\n\n([^\n]+)', evidence, re.M)
    assert [x[0] for x in blocks] == expected_ids
    critical = read('build/zh-critical.txt')
    source_records = []
    for anchor, sha, text in blocks:
        row = paragraphs[anchor]
        assert text == row['zh_critical']
        assert sha == row['critical_sha256'] == digest(text.encode('utf-8'))
        assert text in critical
        source_records.append({'anchor': anchor, 'sha256': sha})
    assert len(source_records) == 44
    for binding in d['source_bindings']:
        row = paragraphs[binding['anchor']]
        assert row['critical_sha256'] == binding['source_critical_sha256']
        assert row['zh_critical'][binding['start_char']:binding['end_char']] == binding['source_phrase']
        old = next(x for x in before if x['use_id'] == binding['use_id'])
        assert all(old[k] == v for k, v in binding.items())
    passed('44 complete continuous paragraphs and two original source spans', source_records)
    tsv_records = re.findall(r'```text\n([^\n]+)\n```', evidence)
    for line in tsv_records:
        prefix = line.split('-', 1)[0]
        fname = {'NOM': 'items.tsv', 'NAME': 'name-analysis.tsv', 'ZHOR': 'chinese-origins.tsv'}[prefix]
        assert line in read('data/nomenclature/' + fname).splitlines()
    passed('Quoted current Chinese interface rows', len(tsv_records))

    dup = obj(CA + 'duplicate-coverage.json')
    assert len(dup['changes']) == 13 and len(dup['retained_or_outside']) == 10
    assert ref(CA + 'duplicate-coverage.json')['sha256'] == d['unchanged']['duplicate_coverage']['sha256']
    assert not targets.intersection({x['path'] for x in dup['changes'] + dup['retained_or_outside']})
    for x in dup['changes']:
        assert ref(x['path'])['sha256'] == x['file_sha256']
        line = read(x['path']).splitlines()[x['line_1based'] - 1]
        assert line.count(x['old']) == x['occurrences_in_line']
    for x in dup['retained_or_outside']:
        assert x['path'] in declared
        if 'line' in x:
            assert read(x['path']).splitlines()[x['line'] - 1]
    passed('13 DUP and 10 retained destinations remain locked and disjoint from these five edits',
           {'DUP': 13, 'retained_or_outside': 10, 'literary_re_review': False})
    ay_line = read(AY + 'producer.md').splitlines()[158]
    bs_line = read(BS + 'counter-review.md').splitlines()[128]
    assert 'NOM-003099' in ay_line and '|qi adept|' in ay_line
    assert 'qi adept' in bs_line
    passed('NOM-003099 naming interface present in locked AY159 and bs129', 'Presence check only; literary judgment in counter-review.md')
    scope = json.loads((JOB / 'reading-scope.json').read_text(encoding='utf-8'))
    assert scope['task_id'] == C_ID and scope['source_paragraph_count'] == 44
    declared_manifest = {
        'task_id': C_ID, 'role': 'counter-reviewer', 'stage': 'M3', 'accepted': False,
        'identity': own_id, 'producer_identity': p_identity,
        'old_P_identity': old_p_identity, 'old_C_identity': old_c_identity,
        'direct_P': ref(CF + 'producer.md'), 'direct_P_handoff': ref(CF + 'handoff-locks.json'),
        'inputs': [declared[k] for k in sorted(declared)],
        'contact_policy': 'File hashes do not assert literary reading. Exact independent/full/excerpt and inherited contact is declared in reading-scope.json.',
        'source_critical_sha256': inputs['source_critical_sha256'],
        'm2_snapshot_sha256': inputs['m2_snapshot_sha256'],
        'chinese_projection_sha256': inputs['chinese_projection_sha256'],
        'projection_limit': 'Snapshot declaration only, no PROJECT recomputation.',
        'new_external_access': False,
    }
    qa = {'task_id': C_ID, 'role': 'counter-reviewer', 'stage': 'M3', 'accepted': False,
          'result': 'pass', 'checks': checks, 'input_file_count': len(declared),
          'source_paragraph_count': 44, 'changed_use_ids': changed, 'exact_delta_count': 5,
          'unchanged_use_count': 31, 'new_external_access': False,
          'limits': 'Read-only independent byte/hash/anchor checks and in-memory overlays. No installation, no corpus transformation, no literary acceptance, no PROJECT validation.'}
    return declared_manifest, qa


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'verify'
    assert mode in ['audit', 'freeze', 'verify']
    if mode != 'verify':
        assert not (JOB / 'handoff-locks.json').exists(), 'Job frozen'
    manifest, qa = audit()
    if mode == 'audit':
        write_json('input-locks.json', manifest)
        write_json('qa.json', qa)
    else:
        assert obj(rel(JOB / 'input-locks.json')) == manifest
        assert obj(rel(JOB / 'qa.json')) == qa
        subject = obj(rel(JOB / 'review-subject.json'))
        for r in refs(subject):
            check_ref(r)
        assert subject['task_id'] == C_ID and subject['producer_task_id'] == P_ID
        assert subject['scope'] == ['UI-003', 'UI-020'] and subject['accepted'] is False
        if mode == 'freeze':
            actual_names = {p.name for p in JOB.iterdir() if p.is_file()
                            and p.name not in ['prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md']
                            and not p.name.startswith('request.json.')}
            assert actual_names == set(OUTPUTS), actual_names
            lock = {'task_id': C_ID, 'counter_reviewer_task_id': C_ID,
                    'producer_task_id': P_ID, 'identity_source': 'own stdout.jsonl first thread.started.thread_id',
                    'role': 'counter-reviewer', 'stage': 'M3', 'status': 'completed',
                    'frozen': True, 'accepted': False,
                    'recommendation': 'support_UI003_UI020_exact_five_deltas_only',
                    'scope': ['UI-003', 'UI-020'],
                    'direct_P_handoff': ref(CF + 'handoff-locks.json'),
                    'direct_P_dossier': ref(CF + 'producer.md'),
                    'review_subject': ref(rel(JOB / 'review-subject.json')),
                    'input_manifest': ref(rel(JOB / 'input-locks.json')),
                    'outputs': [ref(rel(JOB / n)) for n in OUTPUTS],
                    'created_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                    'next': 'Eligible distinct real A; original 33-use High Immortal package still requires full root adjudication.',
                    'freeze_rule': 'Final lock written last, no self-hash or future-byte signatures; host files excluded. Stop after freeze.'}
            write_json('handoff-locks.json', lock)
        else:
            for r in refs(obj(rel(JOB / 'handoff-locks.json'))):
                check_ref(r)
    result = {'mode': mode, 'result': 'pass', 'checks': len(qa['checks']),
              'input_files': qa['input_file_count'], 'source_paragraphs': 44,
              'exact_deltas': 5, 'unchanged_uses': 31}
    if (JOB / 'handoff-locks.json').exists():
        result['handoff_sha256'] = ref(rel(JOB / 'handoff-locks.json'))['sha256']
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
