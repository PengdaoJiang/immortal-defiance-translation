"""Read-only upstream verification for this finite M2 adjudication; outputs stay in this job."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
assert not (JOB/'handoff-locks.json').exists(), 'Frozen output cannot be rewritten'
PJOB = ROOT/'build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01'
CJOB = ROOT/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01'
CAND = PJOB/'build/candidate-root'
DISC = ROOT/'data/nomenclature/discovery'
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as np

def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def put(name,x):
    p=JOB/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rows(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def differences(a,b,path=''):
    if type(a)!=type(b):return [{'pointer':path,'before':a,'after':b}]
    if isinstance(a,dict):
        out=[]
        for k in sorted(a.keys()|b.keys()):
            if k not in a or k not in b:out.append({'pointer':path+'/'+k,'before':a.get(k),'after':b.get(k)})
            else:out.extend(differences(a[k],b[k],path+'/'+k))
        return out
    if isinstance(a,list) and len(a)==len(b):
        return [d for i,(av,bv) in enumerate(zip(a,b)) for d in differences(av,bv,path+'/'+str(i))]
    return [] if a==b else [{'pointer':path,'before':a,'after':b}]

locks=[]
def lock(p,expected,kind):
    actual=sha(p)
    locks.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':expected,'actual_sha256':actual,'match':actual==expected,'kind':kind})
    assert actual==expected,(p,actual,expected)

P=read(DISC/'m2-local-version-bind-20261007.producer.json')
C=read(DISC/'m2-local-version-bind-20261007.counter-review.json')
CH=read(CJOB/'handoff-locks.json')
PH=read(PJOB/'build/handoff-locks.json')
task=read_identity=None
with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
    for line in f:
        x=json.loads(line)
        if x.get('type')=='thread.started':task=x['thread_id'];break
assert task and task not in [P['task_id'],C['task_id'],'01a0b8cd-4168-7bb2-a7fd-afa33b150d85']
fixed={
 'm2-local-version-bind-20261007.inputs.json':'3A0331BDB5082DA93D6B8B43A0847583453C840D0744B81ABCDD944DB3D26128',
 'm2-local-version-bind-20261007.producer.json':'0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB',
 'm2-local-version-bind-20261007.producer.md':'C0CAF4858BBA21005925CEBEBA593B34A2940E12104FAF6B18931C1580C5C9C9',
 'm2-local-version-bind-20261007.counter-review.json':'1E39528D240CFE53F053235AD6FDCBF18F8FBC174981B54FCF2494A1AEF38A24',
 'm2-local-version-bind-20261007.counter-review.md':'F53CD2BF14EE49BA0B65A29958DE9A6150B4AA7B572A1182509E5007494258B3'}
for name,h in fixed.items():lock(DISC/name,h,'task-declared')
lock(PJOB/'build/handoff-locks.json','CB3781E8EF8027F160A8330B35B48F69911D03A560CE237359ECA7E95F60328B','P-handoff')
lock(CJOB/'handoff-locks.json','05F0DE36C53E40912A632F7A52031701082D71E219BCF70D797082F77C6B9CCB','C-handoff')
for ref in CH['inputs']:lock(ROOT/ref['path'],ref['sha256'],'C-locked-input')
for ref in CH['outputs']:
    rel=ref.get('path',ref.get('local_path'))
    lock(CJOB/rel,ref['sha256'],'C-locked-output')
for ref in PH['diff_artifacts']:lock(PJOB/ref['path'],ref['sha256'],'P-diff')

actual_tables=read(CJOB/'build/actual-table-differences.json')
for name,d in actual_tables.items():
    if d.get('byte_only'):
        assert sha(ROOT/f'data/nomenclature/{name}.tsv')==sha(CAND/f'nomenclature/{name}.tsv')
        continue
    sub='research' if name=='sources' else 'nomenclature'
    before=rows(ROOT/f'data/{sub}/{name}.tsv');after=rows(CAND/f'{sub}/{name}.tsv')
    key=d['key']; bm={r[key]:r for r in before};am={r[key]:r for r in after}
    assert len(before)==d['before_rows'] and len(after)==d['after_rows']
    assert [r for r in after if r[key] not in bm]==d['added']
    assert [r for r in before if r[key] not in am]==d['removed']
    computed=[{'id':r[key],'changes':differences(bm[r[key]],r)} for r in after if r[key] in bm and bm[r[key]]!=r]
    assert computed==d['changes'],name

old=read(ROOT/'build/cli-construction/root-m2-combined-20261004-p/nomenclature/input-dispositions.json')
cur=read(CAND/'nomenclature/input-dispositions.json')
assert differences(old,cur)==read(CJOB/'build/actual-json-differences.json')['dispositions']
assert differences(read(ROOT/'data/nomenclature/manifest.json'),read(CAND/'nomenclature/manifest.json'))==read(CJOB/'build/actual-json-differences.json')['manifest']
og={g['group_id']:g for g in old['dispositions']};cg={g['group_id']:g for g in cur['dispositions']}
OC=read(DISC/'m2-external-project-20261004.counter-review.json')
OA=read(DISC/'m2-external-project-20261004.adjudication.json')
mapping=[];shared=defaultdict(list)
for i,r in enumerate(C['group_reviews']):
    gid=r['group_id'];g=cg[gid]
    assert r['record_sha256']==np.canonical_payload_sha256(g)
    assert r['reason']==C['shared_review_reasons'][r['review_basis_key']]
    assert r['disposition']=='pass'
    assert set(r['checked_input_ids'])<=set(g['input_ids'])
    entry={'group_id':gid,'counter_review_pointer':f'/group_reviews/{i}','record_sha256':r['record_sha256'],'checked_input_ids':r['checked_input_ids'],'reason_key':r['review_basis_key']}
    if 'inheritance_basis' in r:
        ib=r['inheritance_basis'];oi=int(ib['counter_review_pointer'].rsplit('/',1)[1]);ai=int(ib['adjudication_pointer'].rsplit('/',1)[1])
        oc,oa=OC['group_reviews'][oi],OA['group_adjudications'][ai]
        assert gid==oc['group_id']==oa['group_id']
        assert ib['old_record_sha256']==oc['record_sha256']==oa['record_sha256']==np.canonical_payload_sha256(og[gid])
        assert set(r['checked_input_ids'])==set(oc['checked_input_ids'])==set(oa['checked_input_ids'])
        assert oa['disposition']=='accepted' and oc['disposition']=='pass'
        ds=differences(og[gid],g)
        assert r['actual_change_pointers']==[d['pointer'] for d in ds]
        entry['inheritance_basis']=ib;entry['actual_change_pointers']=r['actual_change_pointers']
    else:
        assert r['review_basis_key'] in {'form-black-title','form-eight-title'}
        entry['actual_scope']=r['actual_scope']
    shared[r['review_basis_key']].append(gid);mapping.append(entry)
assert len({r['group_id'] for r in mapping})==1514
assert sum('inheritance_basis' in r for r in mapping)==1512
report=read(CJOB/'build/standard-candidate-validation.json')
required={gid for gid,g in cg.items() if g['mode'] in {'reuse','new-research'} or g.get('identity_change')}
required.update(report['external_screening']['identity_review_group_ids'])
review_map={r['group_id']:r for r in C['group_reviews']}
assert required<=review_map.keys() and len(required)==1511
for gid in required:assert set(cg[gid]['input_ids'])==set(review_map[gid]['checked_input_ids'])
assert np.m2_nomenclature_snapshot_subject_sha256(report,P['source_critical_sha256'])==P['subject_sha256']
assert report['chinese_projection_sha256']==P['chinese_projection_sha256']
assert report['external_screening']['screening_sha256']==P['screening_sha256']

delta=read(CJOB/'build/name106-review-receipt-delta.json')
lock(CJOB/'build/name106-review-receipt-delta.json','CF78B6218114846F65E0289ADCCB798796622289183D2C8B7B9E1A1FEE8D46D8','C106-delta')
base=rows(CAND/'nomenclature/name-analysis.tsv');formal=rows(ROOT/'data/nomenclature/name-analysis.tsv')
key=actual_tables['name-analysis']['key'];bmap={r[key]:r for r in base};fmap={r[key]:r for r in formal}
assert len(delta['changes'])==106
for d in delta['changes']:
    k=d['name_analysis_id'];assert d['field']=='review_receipt_id' and d['after']=='RCP-20261007-4002'
    assert bmap[k]['item_id']==fmap[k]['item_id']==d['item_id']
    assert bmap[k]['review_receipt_id']==d['locked_p_before'] and fmap[k]['review_receipt_id']==d['official_before']
    bmap[k]['review_receipt_id']=d['after']
after_file=CJOB/'build/governance-projection-candidate/nomenclature/name-analysis.tsv'
# Resolve the exact file through the C output manifest rather than assuming a helper directory name.
matches=[CJOB/r.get('path',r.get('local_path')) for r in CH['outputs'] if r['sha256']==delta['candidate_after_table_sha256']]
assert len(matches)==1
assert base==rows(matches[0])
inh=read(CJOB/'build/inheritance-verification.json')
assert len(inh['name106'])==106 and all(r['chinese_content_equal_to_locked_name106_after'] for r in inh['name106'])
registry={r['receipt_id']:r for r in rows(ROOT/'data/governance/task-receipts.tsv')}
for chain in inh['old_and_m1_chains']:
    assert len({r['task_id'] for r in chain})==3
    assert [r['role'] for r in chain]==['producer','counter-reviewer','adjudicator']
    assert [r['status'] for r in chain]==['completed','completed','accepted']
    assert len({(r['stage'],r['scope_id']) for r in chain})==1
    for i,r in enumerate(chain):
        assert registry[r['receipt_id']]==r
        assert sha(ROOT/r['output_path'])==r['output_sha256']
        if i:assert r['input_sha256']==chain[i-1]['output_sha256'] and r['review_of_receipt_id']==chain[i-1]['receipt_id']
name_original=ROOT/'build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01/name-fields-after.tsv'
lock(name_original,'FC487988813EA4D049B4ADCDF3E230C3861229FDBB4ECB5511C441F2D6D2B494','original-name106-C-after')
original_names=rows(name_original);items={r['item_id']:r for r in rows(CAND/'nomenclature/items.tsv')}
assert {r['name_analysis_id'] for r in original_names}=={r['name_analysis_id'] for r in delta['changes']}
for r in original_names:
    cur_name=bmap[r['name_analysis_id']]
    for k,v in r.items():assert (items[cur_name['item_id']]['zh_form'] if k=='zh_form' else cur_name[k])==v
assert len(inh['refreshes'])==886
refresh_sets={p:{r['group_id'] for r in inh['refreshes'] if r['path']==p} for p in ['build/zh-critical.txt','build/manifests/paragraphs.jsonl']}
assert len(refresh_sets['build/zh-critical.txt'])==443 and len({frozenset(v) for v in refresh_sets.values()})==1
assert len(report['errors'])==107 and len(report['warnings'])==24
assert sum('independent Chinese name review: task receipt is missing or unknown' in e for e in report['errors'])==106
assert report['errors'][-1]=='M2 current PROJECT row linkage: expected exactly one accepted adjudication for M2/PROJECT, found 0'
after_report=read(CJOB/'build/standard-governance-projection-validation.json')
assert np.m2_nomenclature_snapshot_subject_sha256(after_report,P['source_critical_sha256'])==P['subject_sha256']
assert after_report['chinese_projection_sha256']==P['chinese_projection_sha256']
assert after_report['external_screening']['screening_sha256']==P['screening_sha256']
assert len(after_report['errors'])==107 and len(after_report['warnings'])==24
assert report['warnings']==read(ROOT/'build/cli-construction/root-m2-combined-20261004-p/validation.json')['warnings']
assert read(PJOB/'build/pre-review-validation.json')['warning_count']==24
assert len(read(PJOB/'build/pre-review-validation.json')['errors'])==119
old_input=read(DISC/'m2-external-project-20261004.inputs.json')
old_drift=[r['path'] for r in old_input['files'] if sha(ROOT/r['path'])!=r['sha256']]
assert set(old_drift)=={'AGENTS.md','scripts/novel_pipeline.py'} and len(old_input['files'])==18
assert cur['tp_source_migration']['evidence'][:4]==old['tp_source_migration']['evidence']
assert cur['tp_source_migration']['from_critical_sha256']==old['tp_source_migration']['from_critical_sha256']
for ref in cur['tp_source_migration']['evidence']:lock(ROOT/ref['path'],ref['sha256'],'TP-migration-evidence')
paragraphs={x['paragraph_id']:x for x in read(CJOB/'build/local-reading-evidence.json')['read_paragraphs']}
found={}
with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
    for line in f:
        p=json.loads(line)
        if p['paragraph_id'] in paragraphs:
            assert p==paragraphs[p['paragraph_id']]
            found[p['paragraph_id']]=p
assert len(found)==6
put('build/group-consumption-map.json',{'method':'完整读取锁C JSON；相同共享理由只展示一次，各组保留精确定位、载荷锁和原链。不是1514次新研究。','shared_reasons':C['shared_review_reasons'],'groups':mapping})
put('build/upstream-lock-verification.json',locks)
summary={'task_id':task,'all_upstream_locks_match':True,'lock_checks':len(locks),'C_inputs':len(CH['inputs']),'C_outputs':len(CH['outputs']),'required_groups':len(required),'reviewed_records':len(mapping),'inherited_records':1512,'shared_reason_counts':{k:len(v) for k,v in shared.items()},'actual_table_differences_reproduced':True,'disposition_differences_reproduced':894,'governance_delta_rows_checked':106,'original_name106_C_after_exact':True,'old_and_M1_real_chains_checked':4,'historical_input_drift':old_drift,'file_refresh_groups':443,'file_refresh_count':886,'governance_after_name_table_sha256':delta['candidate_after_table_sha256'],'six_paragraphs_equal_generated_manifest':True,'subject_sha256':P['subject_sha256'],'chinese_projection_sha256':P['chinese_projection_sha256'],'screening_sha256':P['screening_sha256'],'standard_QA_reused_from_locked_C':True,'standard_QA_recomputed_subject_only':True,'locked_P_QA_errors':107,'C106_projection_QA_errors':107,'warnings':24,'formal_acceptance_QA_run':False,'A_receipt_created_at_this_point':False}
put('build/audit-summary.json',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2))
