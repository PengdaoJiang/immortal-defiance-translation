"""Read-only upstream audit; optional reports are confined to this C job."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m3-artifacts-five-resume-20261011-de/job-01'
EXPECTED_HANDOFF = '25F796A87C1AA4B7878C3186F7E34871C4E46615A2B795CC9751BBC1E22A0331'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rows(rel, key):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter='\t')}

def identity(job):
    with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        e = json.loads(f.readline())
    assert e['type'] == 'thread.started'
    return e

p = read(PJOB / 'proposed-local-repair.json')
ps = read(PJOB / 'source-read-scope.json')
ph = read(PJOB / 'handoff-locks.json')
paragraphs = {}
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
    for line in f:
        row = json.loads(line)
        paragraphs[row['paragraph_id']] = row

if len(sys.argv) > 1 and sys.argv[1] == '--show':
    selected = set(sys.argv[2:])
    for g in ps['groups']:
        if g['item_id'] in selected or g['source_unit_id'] in selected:
            print('\n' + g['item_id'] + ' / ' + g['purpose'])
            for a in g['anchors']:
                q = paragraphs[a['paragraph_id']]
                print(q['paragraph_id'] + ' ' + q['zh_critical'])
    raise SystemExit(0)

if len(sys.argv) > 1 and sys.argv[1] == '--window':
    for spec in sys.argv[2:]:
        su, start, end = map(int, spec.split(':'))
        for n in range(start, end + 1):
            q = paragraphs[f'SU-{su:06d}-P{n:04d}']
            print(q['paragraph_id'] + ' ' + q['zh_critical'])
    raise SystemExit(0)

checks = []
def check(name, ok, detail=None):
    checks.append({'name': name, 'ok': bool(ok), 'detail': detail})

check('assigned_P_handoff_sha256', digest(PJOB / 'handoff-locks.json') == EXPECTED_HANDOFF)
cid = identity(JOB)['thread_id']
pid = identity(PJOB)['thread_id']
check('real_distinct_P_C_identity', pid == p['producer_task_id'] == ph['task_id'] == ps['producer_task_id'] == '01a1292c-3160-71b0-aa54-6d487ba1ae29' and cid not in {pid, '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', '01a11647-6971-7e51-82f2-d95d7f4090d3', '01a11680-b480-7fe3-8000-fed573583abf'}, {'P': pid, 'C': cid})
check('P_input_lists_equal', p['input_locks'] == ph['input_locks'])
snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
check('snapshot_projection_binding_only', snapshot['source_critical_sha256'] == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0' and snapshot['chinese_projection_sha256'] == p['fixed_chinese_projection_sha256'] == ph['fixed_chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')
for lock in ph['input_locks']:
    path = ROOT / lock['path']
    check('input:' + lock['name'], digest(path) == lock['sha256'] and path.stat().st_size == lock['bytes'], lock)
for lock in ph['outputs']:
    path = PJOB / lock['path']
    check('P_output:' + lock['path'], digest(path) == lock['sha256'] and path.stat().st_size == lock['bytes'], lock)
items = rows('data/nomenclature/items.tsv', 'item_id')
forms = rows('data/nomenclature/forms.tsv', 'form_id')
claims = rows('data/nomenclature/chinese-origins.tsv', 'claim_id')
expected_ids = {'NOM-000170', 'NOM-000294', 'NOM-001663', 'NOM-002719', 'NOM-000373'}
check('exact_five_notes', len(p['item_note_changes']) == 5 and {x['item_id'] for x in p['item_note_changes']} == expected_ids)
for x in p['item_note_changes']:
    check('old_notes:' + x['item_id'], x['field'] == 'notes' and items[x['item_id']]['notes'] == x['old_value'])
check('no_other_attachments', p['m3_local_use_attachments'] == [])
critical_lines = set((ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines())
scope_ids = []
for g in ps['groups']:
    ids = [a['paragraph_id'] for a in g['anchors']]
    correct = ids == [f"{g['source_unit_id']}-P{n:04d}" for n in range(g['first_paragraph'], g['last_paragraph'] + 1)]
    correct &= len(ids) == g['paragraph_count']
    for a in g['anchors']:
        q = paragraphs[a['paragraph_id']]
        correct &= a['critical_sha256'].upper() == q['critical_sha256'].upper() == hashlib.sha256(q['zh_critical'].encode()).hexdigest().upper()
        correct &= q['zh_critical'] in critical_lines
    scope_ids.extend(ids)
    check('P_scope:' + ids[0] + '..' + ids[-1], correct)
check('237_unique_P_anchors', len(scope_ids) == len(set(scope_ids)) == 237)
check('every_note_basis_in_scope', all(set(x['basis']) <= set(scope_ids) for x in p['item_note_changes']))
check('369_continuous_1_68', [x for x in scope_ids if x.startswith('SU-000369-')] == [f'SU-000369-P{n:04d}' for n in range(1, 69)])
for key, value in p['preserved_related_claim_rows'].items():
    check('preserved_claim:' + key, claims[key] == value)
check('FORM124_unchanged', forms['FORM-000124'] == p['preserved_related_form_row'])
check('NOM1833_unchanged', items['NOM-001833']['notes'] == p['preserved_related_item_row']['notes'])
successors = p['claim_successor_proposals']
check('two_unassigned_successors', len(successors) == 2 and len({x['proposal_key'] for x in successors}) == 2 and all(x['new_claim_id'] is None and x['evidence_receipt_id'] is None and x['status'] == 'proposed' for x in successors))
check('successor_predecessors_exact', {x['supersedes_claim_id'] for x in successors} == {'ZHOR-004649', 'ZHOR-016758'})
sc = next(x for x in successors if x['supersedes_claim_id'] == 'ZHOR-016758')
check('16758_external_fields_identical', all(sc[k] == claims['ZHOR-016758'][k] for k in ['item_id','claim_type','lineage','claim_text','source_id','locator','evidence_excerpt_or_fact']) and sc['source_access_date_inherited'] == claims['ZHOR-016758']['accessed_at'] and sc['source_revisited'] is False)
check('P_no_formal_or_translation_work', p['formal_table_writes'] == [] and p['source_patch'] is None and p['new_external_sources'] == [] and p['external_source_revisits'] == [] and p['english_candidates'] == 'none' and p['task_receipts_written'] is False and p['formal_acceptance'] == 'not-claimed')

c_scope = JOB / 'source-read-scope.json'
if c_scope.exists():
    cs = read(c_scope)
    check('C_scope_identity', cs['counter_reviewer_task_id'] == cid)
    check('C_source_hashes', all(paragraphs[a['paragraph_id']]['critical_sha256'] == a['critical_sha256'] and paragraphs[a['paragraph_id']]['zh_critical'] == a['zh_critical'] and a['zh_critical'] in critical_lines for g in cs['groups'] for a in g['anchors']))
    check('C_scope_count', len({a['paragraph_id'] for g in cs['groups'] for a in g['anchors']}) == cs['unique_paragraph_count'])
    check('C_source_includes_all_P_scope', set(scope_ids) <= {a['paragraph_id'] for g in cs['groups'] for a in g['anchors']})
    check('C_source_continuity', all([a['paragraph_id'] for a in g['anchors']] == [f"{g['source_unit_id']}-P{n:04d}" for n in range(g['first_paragraph'], g['last_paragraph'] + 1)] for g in cs['groups']))
dispositions = JOB / 'delta-dispositions.json'
if dispositions.exists():
    ds = read(dispositions)
    check('C_dispositions_bind_exact_P_notes', [x['reviewed_payload'] for x in ds['item_note_dispositions']] == p['item_note_changes'])
    check('C_dispositions_bind_exact_P_successors', [x['reviewed_payload'] for x in ds['claim_successor_dispositions']] == successors)
    check('C_no_A_or_acceptance', ds['counter_reviewer_task_id'] == cid and ds['formal_acceptance'] == 'not-claimed' and ds['adjudicator_task_id'] is None)
    check('C_literary_basis_located', all(a in paragraphs for x in ds['item_note_dispositions'] + ds['claim_successor_dispositions'] for a in x['independent_basis']))
ch_path = JOB / 'handoff-locks.json'
if ch_path.exists():
    ch = read(ch_path)
    for lock in ch['outputs']:
        path = JOB / lock['path']
        check('C_frozen_output:' + lock['path'], digest(path) == lock['sha256'] and path.stat().st_size == lock['bytes'])
    for lock in ch['input_locks']:
        path = ROOT / lock['path']
        check('C_frozen_input:' + lock['path'], digest(path) == lock['sha256'] and path.stat().st_size == lock['bytes'])

report = {'artifact_type': 'bounded-read-only-counter-review-qa', 'counter_reviewer_task_id': cid, 'producer_task_id': pid, 'passed': all(x['ok'] for x in checks), 'checks': checks, 'limitations': 'Only identity, exact bytes, anchors and linkage are mechanically checked; literary judgments are in review.md. No upstream writes, external source visits, formal receipt or milestone acceptance.'}
if '--write-report' in sys.argv:
    if ch_path.exists():
        raise SystemExit('Frozen handoff exists; refusing to rewrite QA report.')
    (JOB / 'qa-bounded.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'passed': report['passed'], 'checks': len(checks), 'failed': [x for x in checks if not x['ok']], 'P': pid, 'C': cid}, ensure_ascii=False, indent=2))
raise SystemExit(0 if report['passed'] else 1)
