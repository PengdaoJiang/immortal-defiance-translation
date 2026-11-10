"""Read-only, authenticated V07 source/target field audit, never formal prepare."""
import argparse
import pathlib
import re
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument('--repo', required=True)
p.add_argument('--index', required=True)
p.add_argument('--output', required=True)
a = p.parse_args()
repo = pathlib.Path(a.repo).resolve()
sys.path.insert(0, str(repo / 'scripts/optimized_translation'))
import mainline_bridge as b
import scoped_source as s

INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
head = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], env=b.safe_git_env()).decode().strip()
snapshot = b.Snapshot(repo, head, a.index, INDEX_SHA)
roots = [
    'data/editorial/m6/v07/read-660-675-continuation-20261110',
    'data/editorial/m6/v07/read-660-675-continuation-20261110/SU663P42-successor-20261110',
]
deltas = []
locked_evidence = []
for root in roots:
    path = root + '/changes.json'
    lock = snapshot.doc(root + '/output-locks.json')
    rows = lock.get('outputs', lock.get('files'))
    selected = [row for row in rows if row['path'] == path]
    b.need(len(selected) == 1, 'exact P child ownership')
    snapshot.verify(selected[0])
    locked_evidence.extend([snapshot.evidence(root + '/output-locks.json'), snapshot.evidence(path)])
    deltas.append((path, snapshot.doc(path)))
units = sorted({change['path'].rsplit('/', 1)[1][:-5] for _, d in deltas for change in d['changes']})
selected = s.read(snapshot, a.index, INDEX_SHA, units)
unit_rows = {row['source_unit_id']: row for row in selected['units']}
paragraphs = {row['paragraph_id']: row for row in selected['paragraphs']}
base_docs = {}
records = []
for delta_path, delta in deltas:
    b.need(type(delta['base_git_revision']) is str and b.OID.fullmatch(delta['base_git_revision']), 'root base revision')
    for ordinal, change in enumerate(delta['changes']):
        target_path = change['path']
        if target_path not in base_docs:
            base_docs[target_path] = snapshot.doc(target_path)
        doc = base_docs[target_path]
        unit = target_path.rsplit('/', 1)[1][:-5]
        b.need(doc['source_unit_id'] == unit, 'target unit ID')
        b.need(doc['source_critical_sha256'].lower() == unit_rows[unit]['critical_sha256'].lower(), 'target vs authenticated source unit')
        match = b.FIELD.fullmatch(change['pointer'])
        b.need(match and match[2] == 'en', 'one en pointer')
        seg = doc['segments'][int(match[1])]
        b.need(change['target_segment_id'] == seg['target_segment_id'] and change['target_segment_ids'] == [seg['target_segment_id']], 'target IDs')
        b.need(change['source_paragraph_ids'] == seg['source_paragraph_ids'] and len(seg['source_paragraph_ids']) == 1, 'source IDs')
        para = paragraphs[seg['source_paragraph_ids'][0]]
        b.need(para['source_unit_id'] == unit, 'paragraph unit identity')
        anchors = change['source_anchors']
        b.need(type(anchors) is list and len(anchors) == 1 and type(anchors[0]) is dict and set(anchors[0]) == {'source_paragraph_id', 'source_line', 'critical_sha256', 'patch_ids'}, 'complete single source anchor')
        anchor = anchors[0]
        b.need(anchor['source_paragraph_id'] == para['paragraph_id'] and type(anchor['source_line']) is int and anchor['source_line'] == para['source_line'], 'anchor paragraph/line')
        b.need(type(anchor['critical_sha256']) is str and anchor['critical_sha256'].lower() == para['critical_sha256'].lower() and anchor['patch_ids'] == para['patch_ids'], 'anchor paragraph hash/patch IDs')
        b.need(type(change['source_critical_sha256']) is str and change['source_critical_sha256'].lower() == doc['source_critical_sha256'].lower(), 'legacy field is exact target source unit hash')
        if 'source_unit_critical_sha256' in change:
            b.need(change['source_unit_critical_sha256'].lower() == doc['source_critical_sha256'].lower(), 'explicit source unit hash')
        b.need(change['zh_critical'] == para['zh_critical'], 'exact source Chinese')
        base = snapshot.evidence(target_path)
        b.need(type(change['base_file_bytes']) is int and change['base_file_bytes'] == base['bytes'] and change['base_file_sha256'].lower() == base['sha256'].lower() and change['base_git_blob'] == base['git_blob'], 'exact target base bytes/hash/blob')
        b.need(change['base_commit'] == delta['base_git_revision'] and b.OID.fullmatch(change['base_commit']), 'legacy base revision exact correspondence')
        if 'base_git_revision' in change:
            b.need(change['base_git_revision'] == change['base_commit'], 'base alias agreement')
        b.need(change['before'] == seg['en'] and change['before'] != change['after'], 'exact changed before')
        for field in ('before', 'after'):
            b.need(type(change[field]) is str and b.sha(change[field].encode()) == change[field + '_sha256'].lower(), 'explicit UTF-8 hash ' + field)
        records.append({'delta_path': delta_path, 'pointer': '/changes/' + str(ordinal), 'paragraph_id': para['paragraph_id'], 'target_path': target_path, 'source_critical_sha256_semantics': 'source-unit hash', 'source_unit_sha256': unit_rows[unit]['critical_sha256'], 'source_paragraph_sha256': para['critical_sha256'], 'explicit_source_unit_hash_present': 'source_unit_critical_sha256' in change, 'base_revision_spelling': 'base_commit', 'all_audited_identities_match': True})
result = {
    'format': 'v07-source-field-audit/v1',
    'snapshot_commit': head,
    'index_sha256': INDEX_SHA,
    'source_access': 'Snapshot + scoped_source.read; authenticated selected ranges only',
    'source_selected_bytes': selected['read_bytes'],
    'changed_records_checked': len(records),
    'selected_unit_count': len(units),
    'selected_source_paragraph_count': len(paragraphs),
    'locked_originals': locked_evidence,
    'targets': [snapshot.evidence(path) for path in sorted(base_docs)],
    'records': records,
    'formal_prepare_run': False,
    'formal_qa_run': False,
    'formal_installation_run': False,
    'literary_acceptance': False,
    'repository_mutated': False,
}
pathlib.Path(a.output).write_bytes(b.canonical(result) + b'\n')
print(b.canonical({key: result[key] for key in ('snapshot_commit', 'source_selected_bytes', 'changed_records_checked', 'selected_unit_count', 'selected_source_paragraph_count', 'formal_prepare_run', 'formal_qa_run', 'formal_installation_run', 'literary_acceptance')}).decode())
