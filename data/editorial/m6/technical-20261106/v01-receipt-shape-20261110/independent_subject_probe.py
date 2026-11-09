"""Independent synthetic receipt/subject integration probe. Never writes R."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest import mock
from collections import Counter

R = Path('[historical staging path omitted]')
sys.path.insert(0, str(R))
from scripts import pipeline_governance as g
from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace

checks = 0
def need(condition, message):
    global checks
    assert condition, message
    checks += 1

def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()

scope = {'scope_id': 'TR-V01', 'kind': 'volume', 'volume_id': 'V01',
         'source_unit_ids': ['SU-000001', 'SU-000002']}
docs = [dict(schema_version=1, source_unit_id=f'SU-{i:06d}',
             source_critical_sha256=str(i)*64, status='draft',
             chapter_title_en=f'Synthetic title {i}', notes='Synthetic unit note',
             segments=[dict(target_segment_id=f'SU-{i:06d}-T{j:04d}',
                            source_paragraph_ids=[f'SU-{i:06d}-P{j:04d}'],
                            en=f'Synthetic English {i}/{j}') for j in (1,2)])
        for i in (1,2)]
subject=lambda s,d: p.translation_work_package_subject_sha256(milestone_id='M6',scope=s,documents=d)
base=subject(scope,docs)
mutations=[]
for label,path,value in [
    ('title',('chapter_title_en',),'Changed'),
    ('unit note',('notes',),None),
    ('English',('segments',0,'en'),'Changed'),
    ('source binding',('segments',0,'source_paragraph_ids'),['SU-000001-P9999']),
    ('add absent segment note',('segments',0,'notes'),''),
]:
    changed=copy.deepcopy(docs); at=changed[0]
    for key in path[:-1]: at=at[key]
    at[path[-1]]=value
    mutations.append((label,scope,changed))
changed=copy.deepcopy(docs); changed[0]['segments'].reverse(); mutations.append(('segment order',scope,changed))
changed=copy.deepcopy(docs); changed.reverse(); mutations.append(('document order',scope,changed))
changed_scope=copy.deepcopy(scope); changed_scope['source_unit_ids'].reverse(); mutations.append(('membership order',changed_scope,docs))
for label,s,d in mutations: need(subject(s,d)!=base,'subject ignored '+label)
lifecycle=copy.deepcopy(docs)
for d in lifecycle: d.update(status='approved',updated_at='2026-11-09T00:00:00Z',producer_receipt_id='synthetic',dossier_path='data/synthetic.json')
need(subject(scope,lifecycle)==base,'lifecycle changed subject')

with tempfile.TemporaryDirectory(prefix='independent-v01-subject-') as temp:
    root=Path(temp)
    ws=ReceiptWorkspace(SimpleNamespace(sha256_bytes=sha,TASK_RECEIPT_HEADER=g.TASK_RECEIPT_HEADER),root)
    chain=ws.add_accepted_chain(stage='M6',scope_id='TR-V01',subject_sha256=base,label='independent_compat_probe')
    rows=ws._rows
    producer_id=rows[0]['task_id']
    dossier=(root/chain.dossier_path).with_suffix('.json')
    rows[0]['output_path']=dossier.relative_to(root).as_posix()
    output_bytes=b'Synthetic member only.\n'
    (root/'data/member.md').write_bytes(output_bytes)
    manifest={'schema_version':1,'stage':'M6','scope_id':'TR-V01',
              'role':'actual whole-volume literary producer',
              'producer_task_id':producer_id,'scope':scope,
              'status':'completed-and-first-frozen-producer-proposal; independent-whole-volume-C/A-and-formal-reception-pending',
              'first_frozen_at_utc':'2026-11-09T00:00:00Z',
              'candidate_subject_sha256':base,
              'outputs':[{'path':'data/member.md','sha256':sha(output_bytes),'bytes':len(output_bytes)}],
              'producer_confirmation':{'confirmed_by':producer_id,'statement':'Synthetic controlled confirmation.',
                  'complete_own_four_files_read_back_before_first_freeze':True}}
    ids=[r['receipt_id'] for r in rows]
    artifact={**chain.artifact_fields(),'dossier_path':rows[0]['output_path']}
    def set_manifest(raw):
        dossier.write_bytes(raw); rows[0]['output_sha256']=rows[1]['input_sha256']=sha(raw); ws._write_registry()
    def selected():
        return g.validate_selected_task_receipts(ids,ws.registry_path,workspace_root=root,include_review_ancestors=False)
    def receipt_report(report,digest=base):
        return g.validate_codex_artifact_receipts(artifact,report,stage='M6',scope_id='TR-V01',
                producer_required=True,review_required=True,acceptance_required=True,
                validate_references=True,subject_sha256=digest)
    good=json.dumps(manifest).encode(); set_manifest(good)
    report=selected(); need(report['valid'],report['errors']); need(receipt_report(report)['receipt_chain_accepted'],'positive chain')
    for label,s,d in mutations:
        need(not receipt_report(report,subject(s,d))['valid'],'artifact accepted recomputed '+label)
    need(receipt_report(report,subject(scope,lifecycle))['valid'],'artifact rejected lifecycle-only changes')
    for field,bad in [('role','adjudicator'),('producer_task_id','/root/other'),('status','completed')]:
        raw=json.dumps(manifest).replace(json.dumps(field)+': '+json.dumps(manifest[field]),
               json.dumps(field)+': '+json.dumps(bad)+', '+json.dumps(field)+': '+json.dumps(manifest[field]),1)
        need(g._parse_dossier_subject_sha256(raw,suffix='.json',expected_producer_task_id=producer_id) is None,'ambiguous root '+field)
        set_manifest(raw.encode()); need(not selected()['valid'],'selected accepted ambiguous '+field)
    downgrade_raw=json.dumps(manifest)[:-1]+', "role":"producer", "frozen":true, "producer_confirmation":"Legacy-looking confirmation."}'
    need(g._parse_dossier_subject_sha256(downgrade_raw,suffix='.json',expected_producer_task_id='/root/wrong_owner') is None,'duplicate-role downgrade to legacy')
    set_manifest(downgrade_raw.encode()); need(not selected()['valid'],'selected accepted duplicate-role downgrade')
    canonical_bypass=copy.deepcopy(manifest)
    canonical_bypass['subject_sha256']=canonical_bypass.pop('candidate_subject_sha256')
    need(g._parse_dossier_subject_sha256(json.dumps(canonical_bypass),suffix='.json',expected_producer_task_id='/root/wrong_owner') is None,'new-role canonical-only external identity bypass')
    nested_raw=json.dumps(manifest).replace('"confirmed_by": '+json.dumps(producer_id),
            '"confirmed_by": "/root/other", "confirmed_by": '+json.dumps(producer_id),1)
    need(g._parse_dossier_subject_sha256(nested_raw,suffix='.json',expected_producer_task_id=producer_id) is None,'ambiguous nested confirmation')
    set_manifest(nested_raw.encode()); need(not selected()['valid'],'selected accepted ambiguous nested identity')
    set_manifest(good)
    old=root/'data/unselected.md'; old.write_bytes(b'Unselected historical synthetic output.\n')
    rows.append({**rows[0],'receipt_id':'RCP-20260809-9999','task_id':'/root/unselected_history',
        'scope_id':'OLD','output_path':'data/unselected.md','output_sha256':sha(old.read_bytes())})
    ws._write_registry()
    counts=Counter(); orig=Path.read_bytes
    def guarded(path):
        need(path!=old,'opened unselected output')
        need(not path.as_posix().startswith((R/'translation').as_posix()),'opened real target')
        counts[path]+=1
        return orig(path)
    with mock.patch.object(Path,'read_bytes',guarded): report=selected()
    need(report['valid'],report['errors']); need(set(report['validated_output_receipt_ids'])==set(ids),'coverage expanded')
    need(counts==Counter({ws.registry_path:1,**{root/r['output_path']:1 for r in rows[:3]}}),'same-byte read counts')
    rows[-1]['task_id']='not canonical'; ws._write_registry()
    with mock.patch.object(Path,'read_bytes',guarded): report=selected()
    need(not report['valid'],'unselected metadata not validated')

print(f'Independent synthetic subject/receipt integration: {checks} assertions passed.')
for rel in ('scripts/pipeline_governance.py','tests/test_pipeline_governance_volume_subject.py'):
    raw=(R/rel).read_bytes(); print(f'{rel}\t{len(raw)}\t{sha(raw)}')
