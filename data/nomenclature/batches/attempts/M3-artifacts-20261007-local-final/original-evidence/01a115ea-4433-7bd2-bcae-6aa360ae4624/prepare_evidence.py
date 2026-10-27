"""Read-only upstream verification and bounded evidence extraction for R1/R2.

Writes only this job's unfrozen evidence. Does not assemble or install names.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
W = 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/'
P = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/'
C = 'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04/'
TOP = {
    P + 'handoff-locks.json': '27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950',
    C + 'handoff-locks.json': 'E98D895B0F970ABA04F647CDC78AD6AF30BF840E2D18F674A56FBA752D76A626',
}

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def lock(path):
    p = ROOT / path
    b = p.read_bytes()
    return {'path': path, 'sha256': digest(b), 'bytes': len(b)}

def write_json(name, obj):
    (JOB / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output must not be overwritten'
    identity = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity['type'] == 'thread.started'
    assert identity['thread_id'] == '01a115ea-4433-7bd2-bcae-6aa360ae4624'
    known = {}
    top_records = []
    for path, expected in TOP.items():
        got = lock(path)
        assert got['sha256'] == expected, path
        top_records.append(got)
        doc = json.loads((ROOT / path).read_text(encoding='utf-8-sig'))
        for k in ('inputs', 'outputs'):
            for rec in doc[k]:
                if rec['path'] in known:
                    assert known[rec['path']]['sha256'] == rec['sha256']
                known[rec['path']] = rec
    paths = [
        W+'artifact-naming.md', W+'artifact-inputs.json',
        W+'seal-mirror-object-retrieval.json', W+'seal-mirror-supplement-retrieval.json',
        P+'artifact-naming.md', P+'armor-focused-all.json', P+'armor-supplement-all.json',
        C+'review.md', C+'forms-review.md', C+'literary-tradeoffs.md', C+'n2-review.md',
        'build/zh-critical.txt', 'build/manifests/paragraphs.jsonl',
        'data/editorial/m2-chinese-nomenclature-snapshot.json', 'AGENTS.md',
    ]
    checked = []
    for path in paths:
        got = lock(path)
        expected = known[path]
        assert got['sha256'] == expected['sha256'], path
        assert got['bytes'] == expected['bytes'], path
        checked.append(got)
    snap = json.loads((ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json').read_text(encoding='utf-8'))
    assert snap['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    write_json('input-locks.json', {
        'task_id': identity['thread_id'], 'identity_event': identity,
        'top_handoffs': top_records, 'checked_direct_handoff_dependencies': checked,
        'additional_read_inputs': [lock('data/nomenclature/batches/attempts/M3-artifacts-20261007-local-issues/adjudication.md'), lock('data/governance/schema.md')],
        'chinese_projection_sha256': snap['chinese_projection_sha256'],
        'projection_verification': 'Snapshot bytes and both direct handoff assertions matched; no project-wide projection recomputation claimed.',
        'scope': ['NOM-001107', 'NOM-002309'],
    })
    # Continuous windows: the final reading claim is made only after their text is read.
    ranges = {
        1061:(19,30), 1072:(5,11), 1074:(10,18), 1075:(15,22),
        1079:(26,49), 1080:(1,16), 1113:(21,28), 1180:(10,16),
        1193:(35,40), 1195:(29,36), 1198:(1,19), 1335:(1,55), 1343:(1,7),
    }
    selected = []
    hits = []
    forms = ['雷杀镜', '朱雀铠甲', '朱雀之甲', '朱雀铠', '朱雀火铠', '朱雀圣甲']
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        j = json.loads(line)
        su = int(j['source_unit_id'][3:])
        text = j['zh_critical']
        if su in ranges and ranges[su][0] <= j['ordinal'] <= ranges[su][1]:
            assert digest(text.encode('utf-8')) == j['critical_sha256']
            selected.append({'anchor': j['paragraph_id'], 'text': text, 'critical_sha256': j['critical_sha256'], 'issue': 'R1' if su in (1335,1343) else 'R2'})
        found = [form for form in forms if form in text]
        if found:
            hits.append({'anchor': j['paragraph_id'], 'forms': found, 'text': text, 'critical_sha256': j['critical_sha256']})
    with (JOB / 'source-rereads.jsonl').open('w', encoding='utf-8', newline='\n') as f:
        for j in selected:
            f.write(json.dumps(j, ensure_ascii=False) + '\n')
    write_json('surface-navigation.json', {
        'method': 'Exact substring navigation across current generated paragraph manifest; substring hits are not independent forms or personal reading claims.',
        'forms': forms, 'hits': hits,
        'no_hit_surface': [form for form in forms if not any(form in j['forms'] for j in hits)],
    })
    data = json.loads((ROOT / (W+'artifact-inputs.json')).read_text(encoding='utf-8-sig'))
    write_json('local-input-extract.json', {
        'source': lock(W+'artifact-inputs.json'),
        'items': [x for x in data['items'] if x['item_id'] in ['NOM-001107','NOM-002309']],
        'forms': [x for x in data['forms'] if x['item_id'] in ['NOM-001107','NOM-002309']],
        'selected_claims': [x for x in data['selected_claims'] if x.get('item_id') in ['NOM-001107','NOM-002309']],
    })
    print(json.dumps({'identity': identity, 'checked_dependencies': len(checked), 'continuous_paragraphs': len(selected), 'exact_surface_paragraphs': len(hits)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
