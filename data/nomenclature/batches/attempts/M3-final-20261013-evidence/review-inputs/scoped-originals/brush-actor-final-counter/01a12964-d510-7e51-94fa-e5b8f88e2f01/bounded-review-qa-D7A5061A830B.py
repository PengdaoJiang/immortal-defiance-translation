"""Read-only, standard-library verification of this single-field C artifact bundle."""
from pathlib import Path
import csv
import hashlib
import json

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-brush-actor-final-producer-20261011-dj/job-01'
OLD_P=ROOT/'build/cli-construction/m3-artifacts-five-resume-20261011-de/job-01'
OLD_C=ROOT/'build/cli-construction/m3-artifacts-five-resumed-counter-20261011-df/job-01'

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def one_row(path,key,value):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows=[x for x in csv.DictReader(f,delimiter='\t') if x[key]==value]
    assert len(rows)==1
    return rows[0]

def main():
    inputs=load(JOB/'input-locks.json'); delta=load(JOB/'delta-dispositions.json'); scope=load(JOB/'source-read-scope.json')
    checks=[]
    for e in inputs['input_locks']:
        b=(ROOT/e['path']).read_bytes()
        assert sha(b)==e['sha256'] and len(b)==e['bytes'],e['path']
    exceptions=[e for e in inputs['input_locks'] if e.get('comparison')=='authorized-governance-update']
    assert len(exceptions)==1 and exceptions[0]['path']=='AGENTS.md'
    assert exceptions[0]['declared_sha256']=='6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F'
    checks.append(dict(check='direct-input-locks',passed=True,count=len(inputs['input_locks']),governance_exception=exceptions))
    identities=[]
    for e in inputs['identity_evidence']:
        with (ROOT/e['path']).open('rb') as f: raw=f.readline()
        assert sha(raw)==e['first_line_sha256'] and json.loads(raw.decode('utf-8-sig'))==e['event']
        identities.append(e['event']['thread_id'])
    assert len(set(identities+[inputs['root_task_id']]))==5
    assert identities[0]==inputs['task_id']==delta['task_id']==scope['task_id']
    assert identities[1]==delta['producer_task_id']
    checks.append(dict(check='first-thread-events-and-independent-identities',passed=True,helper_events=4,distinct_including_root=5))
    proposal=load(P/'proposed-local-repair.json'); old=load(OLD_P/'proposed-local-repair.json')
    assert len(proposal['field_overrides'])==1
    item=proposal['field_overrides'][0]
    assert item['item_id']=='NOM-001663' and item['field']=='notes'
    assert item==delta['reviewed_payload']
    prior=next(x for x in old['item_note_changes'] if x['item_id']=='NOM-001663')
    assert prior==delta['prior_locked_payload']
    old_review=next(x for x in load(OLD_C/'delta-dispositions.json')['item_note_dispositions'] if x['item_id']=='NOM-001663')
    assert old_review['reviewed_payload']==prior
    assert item['old_value']==prior['old_value']==one_row(ROOT/'data/nomenclature/items.tsv','item_id','NOM-001663')['notes']
    value=prior['new_value']
    for change in delta['note_deltas']:
        assert value.count(change['before'])==1
        value=value.replace(change['before'],change['after'],1)
    assert len(delta['note_deltas'])==5 and value==item['new_value']
    for key in ['claim_changes','formal_table_writes','new_external_sources','external_source_revisits','english_candidates']:
        assert proposal[key]==[]
    assert proposal['source_patch'] is None and proposal['task_receipts_written'] is False
    assert delta['formal_acceptance']=='not-claimed' and delta['adjudicator_task_id'] is None
    checks.append(dict(check='single-field-full-old-new-and-five-exhaustive-replacements',passed=True,changes=5))
    paragraphs={p['paragraph_id']:p for p in scope['paragraphs']}
    assert len(paragraphs)==len(scope['paragraphs'])==scope['unique_paragraph_count']==48
    group_ids={f"{g['source_unit_id']}-P{p:04d}" for g in scope['direct_read_groups'] for p in range(g['start'],g['end']+1)}
    assert group_ids==set(paragraphs)
    lines=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    seen=set()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            obj=json.loads(line); pid=obj['paragraph_id']
            if pid in paragraphs:
                s=paragraphs[pid]
                assert obj['source_line']+1==s['generated_critical_line']
                assert s['text']==obj['zh_critical']==lines[s['generated_critical_line']-1]
                assert sha(s['text'].encode('utf-8'))==s['critical_sha256']==obj['critical_sha256']
                seen.add(pid)
    assert seen==set(paragraphs)
    ps=load(P/'source-read-scope.json')
    assert len(ps['paragraphs'])==23 and set(item['basis'])=={p['paragraph_id'] for p in ps['paragraphs']}
    for s in ps['paragraphs']:
        match=paragraphs[s['paragraph_id']]
        assert s['critical_sha256']==match['critical_sha256'] and s['generated_critical_line']==match['generated_critical_line']
    for change in delta['note_deltas']: assert set(change['basis'])<=set(paragraphs)
    checks.append(dict(check='direct-source-text-line-and-hashes',passed=True,independent_C_paragraphs=48,P_anchors_included=23))
    for carrier in delta['direct_carrier_dispositions']:
        key='claim_id' if carrier['carrier'].startswith('ZHOR') else 'form_id'
        assert one_row(ROOT/carrier['path'],key,carrier['carrier'])==carrier['reviewed_current_row']
    claim=delta['direct_carrier_dispositions'][0]['reviewed_current_row']
    form=delta['direct_carrier_dispositions'][1]['reviewed_current_row']
    assert claim==old['preserved_related_claim_rows']['ZHOR-005733']
    assert form==old['preserved_related_form_row']
    assert claim['accessed_at']=='2026-08-28' and claim['evidence_receipt_id']=='RCP-20260828-0658'
    assert form['relation_type']=='other'
    checks.append(dict(check='two-direct-carrier-rows-unchanged',passed=True))
    snap=load(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['source_critical_sha256']==scope['source_text']['sha256']
    assert snap['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    checks.append(dict(check='snapshot-binding-only-no-projection-recomputation',passed=True))
    if (JOB/'handoff-locks.json').exists():
        handoff=load(JOB/'handoff-locks.json')
        for e in handoff['outputs']:
            b=(ROOT/e['path']).read_bytes()
            assert sha(b)==e['sha256'] and len(b)==e['bytes'],e['path']
        checks.append(dict(check='frozen-output-locks',passed=True,count=len(handoff['outputs'])))
    return dict(schema_version=1,task_id=delta['task_id'],role='counter-reviewer',passed=True,checks=checks,
                writes_performed=0,project_gate_run=False,literary_acceptance_inferred=False,
                limit='文学判断见review.md；只读机械核验不作A或accepted。')

if __name__=='__main__':
    print(json.dumps(main(),ensure_ascii=False,indent=2))
