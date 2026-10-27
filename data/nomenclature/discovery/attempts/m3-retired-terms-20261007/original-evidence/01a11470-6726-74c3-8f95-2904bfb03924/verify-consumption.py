"""Bounded review reproduction. Run python -B -X utf8 verify-consumption.py.
Only writes inside this job; calls unmodified standard pipeline functions.
Does not run build, install, full nomenclature QA, or change receipts/gates.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-retired-owner-closure-20261007-t/job-02'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

NUMBERS = [147,222,223,227,277,289,560,746,968,1004,1084,1189,1199,1240]
OWNERS = [110,158,159,160,188,195,345,431,516,531,569,621,628,647]
DESTINATIONS = [1758,235,215,233,2868,None,188,1062,952,1005,1051,1289,1289,1062]
OLD = dict(zip([f'NOM-{n:06}' for n in NUMBERS], [f'TERM-{n:04}' for n in OWNERS]))
TARGET = dict(zip(OLD, [f'NOM-{n:06}' if n else None for n in DESTINATIONS]))
locks = {}

def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()

def read(path):
    path = ROOT / path
    raw = path.read_bytes()
    locks[path.relative_to(ROOT).as_posix()] = digest(raw)
    return raw

def table(path):
    return list(csv.DictReader(read(path).decode('utf-8-sig').splitlines(), delimiter='\t'))

def document(path):
    return json.loads(read(path))

def write_json(path, value):
    (JOB / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

plock = document(P / 'handoff-locks.json')
plock_checks = []
for group in ['inputs', 'outputs']:
    for row in plock[group]:
        actual = digest(read(row['path']))
        plock_checks.append(dict(group=group, path=row['path'], expected=row['sha256'].upper(),
                                actual=actual, matches=actual == row['sha256'].upper()))
assert all(x['matches'] for x in plock_checks)
tables = {k: table(f'data/termbase/{k}.tsv') for k in pipeline.TERMBASE_TABLE_SCHEMAS}
ntables = {p.stem: table(p) for p in sorted((ROOT / 'data/nomenclature').glob('*.tsv'))}
items = {r['item_id']: r for r in ntables['items']}
terms = {r['term_id']: r for r in tables['terms']}
candidate = {r['term_id']: r for r in table(P / 'terms-status-candidate.tsv')}
assert set(candidate) == set(OLD.values())
diffs = {key: {k: {'before': terms[key][k], 'after': v} for k,v in row.items()
               if terms[key][k] != v} for key,row in candidate.items()}
assert all(v == {'status': {'before': 'approved', 'after': 'deprecated'}} for v in diffs.values())
term_lines = {r.split(b'\t')[0]: r for r in read('data/termbase/terms.tsv').splitlines()}
candidate_lines = read(P / 'terms-status-candidate.tsv').splitlines()
byte_checks = {line.split(b'\t')[0].decode(): line == term_lines[line.split(b'\t')[0]].replace(
    b'\tapproved\t', b'\tdeprecated\t', 1) for line in candidate_lines[1:] if line.strip()}
assert all(byte_checks.values())
forms = {r['form_id']: r for r in ntables['forms']}
form_candidate = table(P / 'forms-candidate.tsv')
assert len(form_candidate) == 1 and form_candidate[0]['form_id'] == 'FORM-000416'
form_diff = {k: {'before': forms['FORM-000416'][k], 'after': v}
             for k,v in form_candidate[0].items() if v != forms['FORM-000416'][k]}
assert set(form_diff) == {'notes'}

# Overlay only the locked 14-row candidate, keeping every other byte.
isolated = JOB / 'isolated-termbase'
isolated.mkdir(exist_ok=True)
replacements = {line.split(b'\t')[0]: line for line in candidate_lines[1:] if line.strip()}
for name in pipeline.TERMBASE_TABLE_SCHEMAS:
    raw = read(f'data/termbase/{name}.tsv')
    if name == 'terms':
        output = []
        for line in raw.splitlines(keepends=True):
            key = line.split(b'\t')[0]
            ending = b'\r\n' if line.endswith(b'\r\n') else b'\n' if line.endswith(b'\n') else b''
            output.append(replacements[key] + ending if key in replacements else line)
        raw = b''.join(output)
    (isolated / f'{name}.tsv').write_bytes(raw)

for path in ['project.json','仙逆.txt','data/editorial/patches.json','build/zh-critical.txt',
             'scripts/novel_pipeline.py','scripts/pipeline_governance.py',
             'scripts/m3_m2_validation_reuse.py','scripts/m2_recall_projection.py']:
    read(path)
config = pipeline.load_config()
_, diplomatic, lines, _ = pipeline.read_and_validate_baseline(config)
records, _ = pipeline.apply_patches(lines, config)
critical_hash = digest(('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8'))
assert critical_hash == locks['build/zh-critical.txt']
assert critical_hash == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
corpus = pipeline.segment_corpus(records, lines, config)
reports = {
    'before': pipeline.validate_termbase(config, corpus, diplomatic, lines, records),
    'after': pipeline.validate_termbase(config, corpus, diplomatic, lines, records, termbase_dir=isolated),
}
errors = []
after_tables = {n: pipeline._load_termbase_table(isolated, n, errors) for n in tables}
assert not errors
def project(n, t):
    return pipeline.m3_item_promotion_projection(n, item_owners=items, termbase_tables=t)
projections = {n: {'before': project(n,tables), 'after': project(n,after_tables)}
               for n in sorted(set(OLD) | {n for n in TARGET.values() if n})}

# Store full scoped rows for readable review; predicates below are static, not QA.
scoped_attachments = {name: [dict(_line_number=i, **r) for i,r in enumerate(ntables[name],2)
                           if r.get('item_id') in OLD]
                      for name in ['english-precedents','rendering-candidates','name-analysis','dossiers']}
exact_refs = {name: [r for r in rows if any(v in OLD.values() for v in r.values())]
              for name,rows in ntables.items()}
old_fks = {name: [r for r in rows if any(v in OLD.values() for v in r.values())]
           for name,rows in tables.items() if name != 'terms'}
target_ids = {n for n in TARGET.values() if n}
source_ids = {r['source_id'] for r in scoped_attachments['english-precedents'] if r['source_id']}
source_rows = [r for r in table('data/research/sources.tsv') if r['source_id'] in source_ids]
shared_sources = {s: [dict(precedent_id=r['precedent_id'],item_id=r['item_id'],status=r['status'])
                     for r in ntables['english-precedents'] if r['source_id']==s and r['item_id'] not in OLD]
                  for s in source_ids}

snapshot = document('data/editorial/m2-chinese-nomenclature-snapshot.json')
assert locks['data/editorial/m2-chinese-nomenclature-snapshot.json'] == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
manifest = document('data/nomenclature/manifest.json')
screening = document(manifest['screening_evidence']['path'])
project_evidence = {}
for date in ['m2-local-version-bind-20261007','m2-external-project-20261004']:
    for role,key in [('counter-review','group_reviews'),('adjudication','group_adjudications')]:
        path = f'data/nomenclature/discovery/{date}.{role}.json'
        obj = document(path)
        selected = [{'pointer': f'/{key}/{i}', 'record': row} for i,row in enumerate(obj[key])
                    if set(row.get('checked_input_ids', [])) & {f'item:{n}' for n in OLD}]
        assert len(selected) == 14
        project_evidence[path] = selected

anchors = {f'SU-{s:06}-P{p:04}' for s,ps in [(777,range(29,33)),(1267,range(18,25)),
    (1328,[10]),(1647,[33,34]),(1892,[6])] for p in ps}
paragraphs = [dict(paragraph_id=p.paragraph_id, zh_critical=p.zh_critical, critical_sha256=p.critical_sha256)
              for p in corpus.paragraphs if p.paragraph_id in anchors]
assert len(paragraphs) == len(anchors)
write_json('source-check.json', paragraphs)
write_json('project-evidence.json', project_evidence)
write_json('scoped-records.json', dict(items=[items[n] for n in sorted(set(OLD)|target_ids)],
    forms=[r for r in ntables['forms'] if r['item_id'] in set(OLD)|target_ids],
    attachments=scoped_attachments, source_rows=source_rows, shared_source_uses=shared_sources))
result = dict(producer_lock_checks=plock_checks, candidate_diffs=diffs, candidate_byte_checks=byte_checks,
    form416_diff=form_diff, critical_sha256=critical_hash, standard_termbase_reports=reports,
    old_term_foreign_keys=old_fks, nomenclature_exact_old_owner_refs=exact_refs,
    standard_owner_projections=projections,
    static_verified_retired_precedents=[r for r in scoped_attachments['english-precedents'] if r['status']=='verified'],
    m2_snapshot=snapshot, actual_input_sha256=locks)
write_json('verification.json', result)
print(json.dumps(dict(lock_mismatches=[x for x in plock_checks if not x['matches']],
    term_differences=diffs, form416_diff=form_diff, critical_sha256=critical_hash,
    standard_termbase_reports=reports,
    old_fk_counts={k:len(v) for k,v in old_fks.items()},
    exact_owner_ref_counts={k:len(v) for k,v in exact_refs.items()},
    projections_unchanged={k:v['before']==v['after'] for k,v in projections.items()},
    scoped_attachment_statuses={k:{s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})}
        for k,rows in scoped_attachments.items()},
    verified_retired=[r['precedent_id'] for r in result['static_verified_retired_precedents']],
    shared_source_counts={k:len(v) for k,v in shared_sources.items()}), ensure_ascii=False, indent=2))
