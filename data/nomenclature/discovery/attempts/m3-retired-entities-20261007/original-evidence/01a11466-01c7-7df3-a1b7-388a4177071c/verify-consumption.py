"""Bounded C reproduction; calls the unmodified standard termbase validator.

Writes only beside this script. No build, install, gate, or receipt command.
Run: python -B -X utf8 verify-consumption.py
"""
from pathlib import Path
import csv
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-retired-owner-closure-20261007-t/job-01'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

OLD = {
    'NOM-000620': 'ENT-0237', 'NOM-000683': 'ENT-0272',
    'NOM-000813': 'ENT-0348', 'NOM-001052': 'ENT-0491',
    'NOM-001082': 'ENT-0501',
}
TARGET = dict(zip([*OLD, 'NOM-001729'],
                  ['NOM-000530', 'NOM-000682', 'NOM-000514',
                   'NOM-000431', 'NOM-000969', 'NOM-000878']))
read_locks = {}


def read(path):
    raw = path.read_bytes()
    read_locks[path.relative_to(ROOT).as_posix()] = hashlib.sha256(raw).hexdigest().upper()
    return raw


def table(path):
    return list(csv.DictReader(read(path).decode('utf-8-sig').splitlines(), delimiter='\t'))


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


plock = json.loads(read(P / 'handoff-locks.json'))
plock_checks = []
for key, base in [('inputs', ROOT), ('outputs', P)]:
    for entry in plock[key]:
        actual = digest(read(base / entry['path']))
        plock_checks.append({'group': key, 'path': entry['path'],
                             'expected': entry['sha256'], 'actual': actual,
                             'matches': actual == entry['sha256']})
items = {r['item_id']: r for r in table(ROOT / 'data/nomenclature/items.tsv')}
tables = {name: table(ROOT / f'data/termbase/{name}.tsv')
          for name in pipeline.TERMBASE_TABLE_SCHEMAS}
entities = {r['entity_id']: r for r in tables['entities']}
after = {r['entity_id']: r for r in table(P / 'candidate-entities.tsv')}
assert set(after) == set(OLD.values())
diffs = {eid: {k: {'before': entities[eid][k], 'after': value}
               for k, value in row.items() if entities[eid][k] != value}
         for eid, row in after.items()}
assert all(set(d) == {'status', 'description'} for d in diffs.values())
assert all(d['status'] == {'before': 'approved', 'after': 'deprecated'} for d in diffs.values())

old_forms_path = ROOT / 'build/cli-construction/root-m2-install-20261007-q/prestate/data/nomenclature/forms.tsv'
forms_path = ROOT / 'data/nomenclature/forms.tsv'
old_forms_bytes, forms_bytes = read(old_forms_path), read(forms_path)
old_lines = {x.split(b'\t')[0]: x for x in old_forms_bytes.splitlines(keepends=True)}
new_lines = {x.split(b'\t')[0]: x for x in forms_bytes.splitlines(keepends=True)}
forms = table(forms_path)
scoped_forms = [r for r in forms if r['item_id'] in set(TARGET) | set(TARGET.values())]
form_checks = [{'form_id': r['form_id'], 'item_id': r['item_id'],
                'byte_identical': old_lines.get(r['form_id'].encode()) == new_lines[r['form_id'].encode()],
                'row_sha256': digest(new_lines[r['form_id'].encode()])} for r in scoped_forms]
assert all(r['byte_identical'] for r in form_checks)

old_eids = set(OLD.values())
target_eids = {items[n]['canonical_owner_id'] for n in TARGET.values()}
old_fk_hits = {name: [r for r in rows if any(value in old_eids for value in r.values())]
               for name, rows in tables.items() if name != 'entities'}
target_relation_hits = [r for r in tables['relations']
                        if any(value in target_eids for value in r.values())]
current_item_owner_hits = [r['item_id'] for r in items.values()
                           if r['canonical_owner_id'] in old_eids]
outside_exact_refs = {}
scoped_attachments = {}
for path in sorted((ROOT / 'data/nomenclature').glob('*.tsv')):
    rows = table(path)
    matches = [r for r in rows if any(v in old_eids for v in r.values())]
    if matches:
        outside_exact_refs[path.relative_to(ROOT).as_posix()] = matches
    if path.stem in {'english-precedents', 'rendering-candidates', 'name-analysis', 'dossiers'}:
        scoped_attachments[path.stem] = [r for r in rows if r.get('item_id') in TARGET]

# Preserve every untouched byte; overlay only P's five exact after records.
isolated = JOB / 'isolated-termbase'
isolated.mkdir(exist_ok=True)
for name in pipeline.TERMBASE_TABLE_SCHEMAS:
    raw = read(ROOT / f'data/termbase/{name}.tsv')
    if name == 'entities':
        replacements = {line.split(b'\t')[0]: line.rstrip(b'\r\n')
                        for line in read(P / 'candidate-entities.tsv').splitlines(keepends=True)[1:]
                        if line.strip()}
        output = []
        for line in raw.splitlines(keepends=True):
            key = line.split(b'\t')[0]
            ending = b'\r\n' if line.endswith(b'\r\n') else b'\n' if line.endswith(b'\n') else b''
            output.append(replacements[key] + ending if key in replacements else line)
        raw = b''.join(output)
    (isolated / f'{name}.tsv').write_bytes(raw)

for path in ['project.json', 'data/editorial/patches.json', '仙逆.txt',
             'scripts/pipeline_governance.py', 'scripts/m3_m2_validation_reuse.py',
             'scripts/m2_recall_projection.py', 'build/zh-critical.txt']:
    read(ROOT / path)
config = pipeline.load_config()
_, diplomatic, lines, _ = pipeline.read_and_validate_baseline(config)
records, _ = pipeline.apply_patches(lines, config)
critical = ('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8')
assert digest(critical) == read_locks['build/zh-critical.txt']
assert digest(critical).startswith('B571')
corpus = pipeline.segment_corpus(records, lines, config)
source_check = [{'paragraph_id': p.paragraph_id, 'zh_critical': p.zh_critical,
                 'critical_sha256': p.critical_sha256}
                for p in corpus.paragraphs
                if p.paragraph_id in {'SU-000899-P0039', 'SU-000899-P0040',
                                      'SU-000899-P0041', 'SU-000899-P0043'}]
reports = {
    'before': pipeline.validate_termbase(config, corpus, diplomatic, lines, records),
    'after': pipeline.validate_termbase(config, corpus, diplomatic, lines, records,
                                        termbase_dir=isolated),
}
errors = []
candidate_tables = {n: pipeline._load_termbase_table(isolated, n, errors)
                    for n in pipeline.TERMBASE_TABLE_SCHEMAS}
assert not errors
projections = {n: pipeline.m3_item_promotion_projection(
    n, item_owners=items, termbase_tables=candidate_tables) for n in TARGET}
target_projections_identical = {
    n: pipeline.m3_item_promotion_projection(n, item_owners=items, termbase_tables=tables)
    == pipeline.m3_item_promotion_projection(n, item_owners=items, termbase_tables=candidate_tables)
    for n in TARGET.values()
}

# Read-only source-index inspection: do not invoke search's automatic run_build.
db = ROOT / 'build/corpus.sqlite3'
db_bytes = read(db)
con = sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)
db_metadata = dict(con.execute('SELECT key, value FROM metadata'))
db_tables = [x[0] for x in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
search_counts = {}
for eid in OLD.values():
    row = entities[eid]
    search_counts[eid] = dict(zip(['first_unit', 'surface', 'critical_documents'],
        [row['first_source_unit'], row['zh_canonical'], con.execute(
            'SELECT COUNT(*) FROM search_documents WHERE source_unit_id=? AND text_critical LIKE ?',
            (row['first_source_unit'], '%' + row['zh_canonical'] + '%')).fetchone()[0]]))
con.close()

observations = {
    'created_at': datetime.now(timezone.utc).isoformat(),
    'producer_lock_checks': plock_checks,
    'candidate_field_diffs': diffs,
    'forms': {'old_sha256': digest(old_forms_bytes), 'actual_sha256': digest(forms_bytes),
              'all_changed_row_ids': sorted(k.decode() for k in old_lines.keys() | new_lines.keys()
                                            if old_lines.get(k) != new_lines.get(k)),
              'scoped_rows': scoped_forms, 'scoped_byte_checks': form_checks},
    'scoped_items': [items[n] for n in sorted(set(TARGET) | set(TARGET.values()))],
    'old_foreign_key_hits': old_fk_hits,
    'target_relation_rows_unchanged': target_relation_hits,
    'current_item_owner_hits': current_item_owner_hits,
    'outside_exact_owner_refs': outside_exact_refs,
    'scoped_attachment_rows': scoped_attachments,
    'no_sixth_entity_matches': [r for r in tables['entities'] if r['zh_canonical'] == '炼魂部落'
                               or 'NOM-001729' in r['description']],
    'critical_sha256': digest(critical), 'source_check': source_check,
    'standard_validator': reports,
    'retired_item_standard_projections': projections,
    'target_standard_projections_identical': target_projections_identical,
    'source_index': {'metadata': db_metadata, 'tables': db_tables, 'focused_hits': search_counts},
    'actual_input_sha256': read_locks,
}
(JOB / 'verification.json').write_text(json.dumps(observations, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({
    'producer_lock_mismatches': [r for r in plock_checks if not r['matches']],
    'critical_sha256': digest(critical),
    'form_changed_ids': observations['forms']['all_changed_row_ids'],
    'forms_unchanged': form_checks,
    'old_fk_counts': {k: len(v) for k, v in old_fk_hits.items()},
    'current_item_owner_hits': current_item_owner_hits,
    'outside_exact_owner_refs': {k: len(v) for k, v in outside_exact_refs.items()},
    'no_sixth_entity_matches': observations['no_sixth_entity_matches'],
    'validator': reports,
    'retired_projections': projections,
    'target_projections_identical': target_projections_identical,
    'search_index_critical_sha256': db_metadata.get('critical_sha256'),
    'focused_search': search_counts,
}, ensure_ascii=False, indent=2))
