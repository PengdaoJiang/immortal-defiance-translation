"""Serialize this C's written opinions and run the existing pipeline's C contract helpers.
No source, candidate table, registry, or upstream artifact is written.
"""
import sys
sys.dont_write_bytecode=True
import csv,json,hashlib,importlib.util,re
from pathlib import Path
from datetime import datetime,timezone

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
P_REL='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
P_SHA='E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161'
SUBJECT='09E361067E8B0516613337E9D01FAE9F156E0793DFC49618BDDA2D65B0480987'
MANIFEST='47340B7DBAD046878E307553BE7F60C01440D0C70C5210DC84A7EB6CB93EDC1A'
TASK='01a133db-a321-7180-a981-56de032aa2d8'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(name,x):
    target=JOB/name
    assert target.parent==JOB
    target.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (JOB/'output-locks.json').exists(),'Frozen: do not overwrite'
now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
assert sha(ROOT/P_REL)==P_SHA and (ROOT/P_REL).stat().st_size==1413722
p=read(ROOT/P_REL)
with (JOB/'stdout.jsonl').open('rb') as f: witness_line=f.readline()
event=json.loads(witness_line)
assert event=={'type':'thread.started','thread_id':TASK}
write('identity-witness.json',{'schema_version':1,'task_id':TASK,'role':'counter-reviewer','context_policy':'isolated-context','source':'stdout.jsonl','source_record_1_based':1,'exact_event':event,'record_bytes_including_line_ending_sha256':hashlib.sha256(witness_line).hexdigest().upper(),'observed_at':now,'limits':'Only the first immutable runtime event is witnessed; the host-owned live log is not frozen or edited. Model/effort follow dispatch, not proved by this event.'})

opinions={f'NOM-{int(r["item_number"]):06d}':r['reason'] for r in csv.DictReader((JOB/'item-reasons.tsv').open(encoding='utf-8'),delimiter='\t')}
assert set(opinions)=={r['item_id'] for r in p['item_records']} and len(opinions)==171
items=[];md=['每行是本C对准确P投影的独立意见；accepted仅为建议。共同文学论证及两项返修见review.md，完整旧用法限制继续随链消费。','', '| item／中文 | 受审主名 | C建议 | 实质意见 |','|---|---|---|---|']
for i,r in enumerate(p['item_records']):
    id=r['item_id'];recommendation='rework-required' if id in {'NOM-000036','NOM-000066'} else 'accepted'
    refs=[f'{P_REL}#/item_records/{i}',f'data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md:{i+7}','reading-scope.md','review.md']
    finding='F01' if id=='NOM-000036' else 'F02' if id=='NOM-000066' else None
    item={'item_id':id,'item_subject_sha256':r['item_subject_sha256'],'recommendation':recommendation,'reason':opinions[id],'evidence_refs':refs,'readable_review_ref':f'item-assessment.md:{i+5}'}
    if finding:item['finding_ids']=[finding]
    items.append(item)
    md.append('| '+ ' | '.join([id+' '+r['exact_current_projection']['item']['zh_form'],r['n4_system_review']['canonical_rendering'],recommendation,opinions[id]]).replace('\n',' ')+' |')
(JOB/'item-assessment.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-20261011-ABILITIES','producer_receipt_id':'RCP-20261013-6010','producer_output_sha256':P_SHA,'subject_sha256':SUBJECT,'item_reviews':items,'counter_reviewer_task_id':TASK,'context_policy':'isolated-context','candidate_receipt_id':'RCP-20261013-6011','status':'completed','package_recommendation':'rework-required','created_at':now,'input_manifest_sha256':MANIFEST,'counts':{'items':171,'accepted_recommendations':169,'rework_required_recommendations':2,'unresolved_recommendations':0},'readable_review':'review.md','reading_scope':'reading-scope.md','identity_witness':'identity-witness.json','input_locks':'input-locks.json','qa':'qa.json','limits':['C recommendations only; no adjudicator disposition or registry mutation.','The two findings concern current forbidden-use fields; accepted primary spellings need no reselection.','No pilot translation, M4 work, external visits, or existing English editions.']}
write('counter-review.json',review)

# Collect actual read evidence; lock inputs without claiming a hash is a full reading.
locks={}
def lock(path,scope):
    path=Path(path).resolve()
    if path.is_relative_to(JOB):return
    rel=path.relative_to(ROOT).as_posix()
    e=locks.setdefault(rel,{'path':rel,'sha256':sha(path),'bytes':path.stat().st_size,'scopes':[]})
    assert e['sha256']==sha(path)
    if scope not in e['scopes']:e['scopes'].append(scope)
for line in (JOB/'reading-log.jsonl').read_text('utf-8').splitlines():
    rr=json.loads(line);rp=Path(rr['path'])
    if rp.is_relative_to(JOB):continue
    assert sha(rp)==rr['sha256'],f'Drift: {rp}'
    lock(rp,rr['displayed_scope'])
lock(ROOT/P_REL,{'literary_read':'all 171 item records and top-level explanation; reversible repeated-text reading aid plus short leaves'})
for rel in ['AGENTS.md','data/governance/schema.md','scripts/novel_pipeline.py']:
    lock(ROOT/rel,{'read_scope':'workspace rules / receipt contract / applicable C validation sections'})
confirmation=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/final-standard-abilities-20261013/confirmation.md'
assert sha(confirmation)=='C3DA7CAED8A4CFA24EAE669BD1BA056FB8CAEF8F49F43842ED22978231AB1CFB'
lock(confirmation,{'literary_read':'complete; production identity and exact confirmation, not quality proof'})
for name in ['producer-preparation.md','strategy-supplement-20261013/producer-supplement.md','final-candidate-check-20261013/producer-candidate-check.md']:
    lock(ROOT/'build/native-construction/m3-p-species-artifacts-20261013'/name,{'literary_read':'complete as applicable; package-external items not adjudicated here'})
for name in ['producer-inherited.md','producer-continuation.md','counter-review.md','counter-item-review.md','counter-form-review.md','counter-use-review.md','counter-n2-evidence.md','adjudication.md']:
    lock(ROOT/'data/nomenclature/batches/attempts/M3-abilities-20261007-complete'/name,{'literary_read':'complete; page gaps and truncations supplemented as reading-scope.md states'})
metadata=[p['complete_literary_evidence_archive']]+p['attachments']
for ref in metadata:
    path=ROOT/ref['candidate_local_path'];assert sha(path)==ref['sha256']
    if 'bytes' in ref:assert path.stat().st_size==ref['bytes']
    lock(path,{'scope':'exact attachment / archive selector hash verified; actual literary read ranges separately recorded'})
for rel,expected in [
 ('build/native-construction/m3-p-species-artifacts-20261013/final-standard-abilities-20261013/output-locks.json','F504C5946305B20B5559C6B7FB2FDE6354840D6821112C7913190F208EBC41DF'),
 ('build/native-construction/m3-final-combination-astra-20261013/standard-packages-species-repair-v4/M3-N2N4-20261011-ABILITIES.output-locks.json','CBE3190641B1DE9EAA7CE5E9F610AD76124C1BE78CCC0CD6963AED061E34E0B9'),
 ('build/native-construction/m3-final-combination-astra-20261013/standard-packages-species-repair-v4/output-locks.json','7D02DA055A6894F8D875378AAD497EA56CE75A4EB04C2A1F3B183E6922A5B1A8')]:
    assert sha(ROOT/rel)==expected,rel
    lock(ROOT/rel,{'scope':'dispatch metadata lock only; not whole archived pool rereview'})
index=read(ROOT/p['complete_literary_evidence_archive']['candidate_local_path'])
archive_known={e['original_path']:e for e in index['files']}
archive_matches=0
for e in locks.values():
    if e['path'] in archive_known:
        assert e['sha256']==archive_known[e['path']]['sha256'],e['path']
        archive_matches+=1
# Exact copied P operations read in C must equal the effective P, not a paraphrase.
ef=ROOT/'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01/precise-deltas.json'
ei=read(ROOT/'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01/operation-reviews.json')
assert read(ef)['operations']==[x['producer_operation'] for x in ei['operations']]
assert sha(ef)=='4B013086980C2D3E7368DE30471FE83CC0F1DAA9D620AF81FD30DFF5CB51E51B'
lock(ef,{'scope':'full operations read as exact embedded copies in locked EI C; original equality checked'})

source_path=ROOT/'build/manifests/paragraphs.jsonl'
windows=[(261,45,56),(404,47,55),(923,24,50),(1050,37,44),(1104,1,10),(1121,34,42),(1202,22,30),(1866,29,43),(1867,1,16)]
source_rows=[]
for line in source_path.open(encoding='utf-8-sig'):
    r=json.loads(line);u=int(r['source_unit_id'][3:]);n=r['ordinal']
    if any(u==a and b<=n<=c for a,b,c in windows):source_rows.append(r)
assert len(source_rows)==115
with (JOB/'source-windows.jsonl').open('w',encoding='utf-8') as f:
    for r in source_rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
assert not ({r['paragraph_id'] for r in source_rows}&{r['anchor'] for r in read(JOB/'source-version-delta.json')})
lock(ROOT/'build/zh-critical.txt',{'scope':'current generated source version lock; prose reading through paragraph table windows'})
write('input-locks.json',{'schema_version':1,'task_id':TASK,'producer_sha256':P_SHA,'subject_sha256':SUBJECT,'created_at':now,'inputs':sorted(locks.values(),key=lambda x:x['path']),'reading_declaration':'reading-scope.md; scoped and full reads are distinguished. Metadata-only locks do not claim literary reading.'})

sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('novel_pipeline',ROOT/'scripts/novel_pipeline.py')
pipeline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipeline;spec.loader.exec_module(pipeline)
errors=pipeline._required_object_keys(review,pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS,label='M3 N2-N4 counter-review')
ids=[r['item_id'] for r in p['item_records']]
indexed=pipeline._records_by_declared_item_set(review['item_reviews'],ids,label='M3 review item_reviews',errors=errors)
for r in p['item_records']:
    i,item=indexed[r['item_id']]
    errors.extend(pipeline._required_object_keys(item,pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=f'item_reviews[{i}]'))
    if item['item_subject_sha256']!=r['item_subject_sha256']:errors.append('item subject mismatch '+r['item_id'])
    if item['recommendation'] not in {'accepted','rework-required','unresolved'}:errors.append('bad recommendation')
    assert item['reason'] and item['reason'] in (JOB/'item-assessment.md').read_text('utf-8')
batch_projection=[{'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256']} for r in sorted(p['item_records'],key=lambda r:r['item_id'])]
assert pipeline.canonical_payload_sha256(batch_projection)==SUBJECT==p['subject_sha256']
manifest_ref=next(a for a in p['attachments'] if a['candidate_local_path'].endswith('input-manifest.json'))
assert pipeline.canonical_payload_sha256(read(ROOT/manifest_ref['candidate_local_path']))==MANIFEST==p['input_manifest_sha256']
# Prove the long-text reading representation is lossless for the exact P objects.
templates={};decoded=[]
for line in (JOB/'producer-lossless-view.jsonl').read_text('utf-8').splitlines():
    row=json.loads(line)
    templates.update(dict(row['new_templates']))
    def expand(v):
        if isinstance(v,dict) and set(v)=={'$template'}:
            s=templates[v['$template']]
            for key,value in row['vars'].items():s=s.replace('{{'+key+'}}',value)
            return s
        if isinstance(v,dict):return {k:expand(x) for k,x in v.items()}
        if isinstance(v,list):return [expand(x) for x in v]
        return v
    # Determine the recorded item payload key without rewriting the input viewer.
    keys=[k for k in row if k not in {'item','vars','new_templates'}]
    assert len(keys)==1,keys
    decoded.append(expand(row[keys[0]]))
assert decoded==p['item_records']
assert not errors,errors
write('qa.json',{'schema_version':1,'task_id':TASK,'created_at':now,'result':'pass-scoped-C-contract','producer_bytes':1413722,'producer_sha256':P_SHA,'subject_sha256':SUBJECT,'canonical_input_manifest_sha256':MANIFEST,'item_count':len(indexed),'recommendations':review['counts'],'errors':errors,'unique_external_input_locks':len(locks),'locked_archive_original_matches':archive_matches,'current_aggregates':18,'independent_condition_carriers':5,'shared_bounded_records':47,'new_critical_paragraphs_read':len(source_rows),'current_critical_sha256':sha(ROOT/'build/zh-critical.txt'),'current_paragraphs_sha256':sha(source_path),'source_successor_changed_spans':30,'new_source_windows_overlap_changed_paragraphs':0,'lossless_P_reading_roundtrip':True,'EF_P_operations_equal_full_embedded_EI_review':True,'own_identity_distinct_from_P':TASK!=p['producer_task_id'],'pipeline_validation_scope':'Existing M3_N2N4 review/item required-key helpers, exact declared item set, expected top metadata, item hashes copied from locked P, canonical batch digest and manifest digest. No whole-table revalidation or invented A/receipts.','formal_validate_m3_n2n4_batch_artifacts_run':False,'formal_validation_limit':'Full function requires actual P/C/A registry and installed candidate tables; final formal writer runs it after the real A. These checks do not accept literary content.'})
print(json.dumps({'items':171,'recommendations':review['counts'],'input_locks':len(locks),'qa':'pass','new_source_paragraphs':115},ensure_ascii=False))
