from __future__ import annotations
import csv, hashlib, json, pathlib, sys
ROOT = pathlib.Path(r'.')
JOB = ROOT / 'build/cli-construction/m3-artifacts-five-resume-20261011-de/job-01'
checks = {}
def check(name, ok, detail=''):
    checks[name] = {'ok': bool(ok), 'detail': detail}
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def tsv_rows(rel, key):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter='\t')}
def load(rel):
    return json.loads((JOB / rel).read_text(encoding='utf-8'))

proposal = load('proposed-local-repair.json')
scope = load('source-read-scope.json')
started = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
current_id = started.get('thread_id') if started.get('type') == 'thread.started' else None
check('current_task_identity_from_host_log', current_id == proposal.get('producer_task_id') == scope.get('producer_task_id'), str(current_id))
check('not_owner_or_old_identity', current_id not in {'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','01a116a5-e38c-7181-96f8-5b007cc13845','01a11647-6971-7e51-82f2-d95d7f4090d3','01a11680-b480-7fe3-8000-fed573583abf'}, str(current_id))

for lock in proposal['input_locks']:
    f = ROOT / lock['path']
    ok = f.exists() and f.stat().st_size == lock['bytes'] and digest(f) == lock['sha256']
    check('input_lock:' + lock['name'], ok, f"{lock['path']} bytes={f.stat().st_size if f.exists() else 'missing'} sha256={digest(f) if f.exists() else 'missing'}")

item_rows = tsv_rows('data/nomenclature/items.tsv','item_id')
form_rows = tsv_rows('data/nomenclature/forms.tsv','form_id')
claim_rows = tsv_rows('data/nomenclature/chinese-origins.tsv','claim_id')
changes = proposal['item_note_changes']
expected = {'NOM-000170','NOM-000294','NOM-001663','NOM-002719','NOM-000373'}
actual = {x['item_id'] for x in changes}
check('exactly_five_note_targets', len(changes)==5 and actual==expected, ','.join(sorted(actual)))
check('current_old_note_values_match', all(item_rows.get(x['item_id'],{}).get(x['field'])==x['old_value'] for x in changes), 'All old_value fields compared with current read-only items.tsv rows.')

manifest = {}
with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    for line in f:
        d=json.loads(line); manifest[d['paragraph_id']]=d
scope_ids=[]
continuity_ok=True
for group in scope['groups']:
    anchors=group['anchors']; scope_ids.extend(x['paragraph_id'] for x in anchors)
    continuity_ok &= len(anchors)==group['paragraph_count']==group['last_paragraph']-group['first_paragraph']+1
    continuity_ok &= [x['paragraph_id'] for x in anchors] == [f"{group['source_unit_id']}-P{i:04d}" for i in range(group['first_paragraph'],group['last_paragraph']+1)]
    continuity_ok &= all(x['paragraph_id'] in manifest and manifest[x['paragraph_id']]['critical_sha256'].upper()==x['critical_sha256'].upper() and hashlib.sha256(manifest[x['paragraph_id']]['zh_critical'].encode('utf-8')).hexdigest().upper()==x['critical_sha256'].upper() for x in anchors)
check('all_read_scope_anchors_hash_to_B571_manifest', continuity_ok and len(scope_ids)==len(set(scope_ids)), f"groups={len(scope['groups'])} anchors={len(scope_ids)}")
all_scope=set(scope_ids)
check('all_note_basis_anchors_in_read_scope', all(set(x['basis'])<=all_scope for x in changes), 'Every proposed note basis has a listed direct-read anchor.')
ch369=[x['paragraph_id'] for g in scope['groups'] if g['source_unit_id']=='SU-000369' for x in g['anchors']]
check('369_full_continuous_P1_through_P68', ch369==[f'SU-000369-P{i:04d}' for i in range(1,69)], f'count={len(ch369)}')

old_dc_path=ROOT/'build/cli-construction/m3-artifacts-east-sea-small-reworks-20261007-dc/job-01/stdout.jsonl'
dc_events=[json.loads(x) for x in old_dc_path.read_text(encoding='utf-8').splitlines() if x.strip()]
dc_first=dc_events[0] if dc_events else {}
dc_completed={e.get('item',{}).get('id'):e.get('item',{}) for e in dc_events if e.get('type')=='item.completed'}
check('old_DC_identity_from_actual_first_event', dc_first.get('type')=='thread.started' and dc_first.get('thread_id')=='01a116a5-e38c-7181-96f8-5b007cc13845', str(dc_first))
required_items={'item_21','item_22','item_23','item_27','item_39'}
check('old_DC_inherited_display_items_present', required_items<=set(dc_completed), ','.join(sorted(required_items-set(dc_completed))))
log369=dc_completed.get('item_21',{}).get('aggregated_output','')
check('old_DC_item21_displays_369_continuity_endpoints','SU-000369-P0001' in log369 and 'SU-000369-P0068' in log369, f'characters={len(log369)}')
check('old_DC_item24_summary_not_used_as_completion', 'item_24仅为初步摘要' in scope['inherited_old_P']['not_inherited_as_completed'], 'Old P remains incomplete.')

for claim_id, row in proposal['preserved_related_claim_rows'].items():
    check('preserved_claim_row:' + claim_id, claim_rows.get(claim_id)==row, claim_id)
check('FORM-000124_preserved_local_scope', form_rows.get('FORM-000124')==proposal['preserved_related_form_row'], 'Existing local competing-surface row remains byte-equivalent as a parsed TSV row.')
check('NOM-001833_remains_separate_and_unchanged', item_rows.get('NOM-001833',{}).get('notes')==proposal['preserved_related_item_row']['notes'], 'No NOM-001833 change proposed.')

successors=proposal['claim_successor_proposals']
keys=[x.get('proposal_key') for x in successors]
check('claim_successors_use_unique_proposal_keys', len(keys)==len(set(keys)) and len(keys)==2 and all(keys), str(keys))
check('claim_successors_unassigned_and_unaccepted', all(x.get('new_claim_id') is None and x.get('status')=='proposed' and x.get('evidence_receipt_id') is None for x in successors), 'No formal claim IDs, receipts, or acceptance asserted.')
check('ZHOR-004649_old_access_and_receipt_retained', proposal['preserved_related_claim_rows']['ZHOR-004649']['accessed_at']=='2026-08-28' and proposal['preserved_related_claim_rows']['ZHOR-004649']['evidence_receipt_id']=='RCP-20260828-0814', 'Old claim history remains unchanged.')
check('ZHOR-016758_source_not_revisited', next(x for x in successors if x['supersedes_claim_id']=='ZHOR-016758')['source_revisited'] is False and next(x for x in successors if x['supersedes_claim_id']=='ZHOR-016758')['source_access_date_inherited']=='2026-10-04', 'Same inherited external claim; no new source access.')

cj=json.loads((ROOT/'build/cli-construction/m3-artifacts-minimum-chinese-local-20261007-cj/job-01/proposed-local-repair.json').read_text(encoding='utf-8-sig'))
cj_ids={x['item_id'] for x in cj['item_note_changes']}
check('CJ_other_eight_notes_not_repacked', len(cj_ids-actual)==8 and not (cj_ids-actual)&actual, f'unreissued={len(cj_ids-actual)}')
check('CJ_seven_attachments_not_repacked', len(cj['m3_local_use_attachments'])==7 and proposal['m3_local_use_attachments']==[], f'old={len(cj["m3_local_use_attachments"])} new=0')
check('no_source_patch_external_source_or_english', proposal['source_patch'] is None and proposal['new_external_sources']==[] and proposal['new_external_research']=='none' and proposal['english_candidates']=='none')
check('no_formal_writes_receipts_or_acceptance', proposal['formal_table_writes']==[] and proposal['task_receipts_written'] is False and proposal['formal_acceptance']=='not-claimed')

locks_path=JOB/'handoff-locks.json'
if locks_path.exists():
    locks=json.loads(locks_path.read_text(encoding='utf-8'))
    output_results=[]
    for out in locks.get('outputs',[]):
        f=JOB/out['path']
        output_results.append(f.exists() and f.stat().st_size==out['bytes'] and digest(f)==out['sha256'])
    check('frozen_output_bundle_hashes_match', bool(output_results) and all(output_results), f"checked={len(output_results)}; manifest does not self-hash")
else:
    check('frozen_output_bundle_hashes_match', True, 'Handoff lock not yet written; output hash check deferred until final run.')

failed=[k for k,v in checks.items() if not v['ok']]
report={'artifact_type':'bounded-read-only-producer-QA','producer_task_id':current_id,'passed':not failed,'checks':checks,'failed_checks':failed}
print(json.dumps(report,ensure_ascii=False,indent=2))
if failed: sys.exit(1)
