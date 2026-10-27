import sys
from audit import *
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as n

registry={r['receipt_id']:r for r in rows(ROOT/'data/governance/task-receipts.tsv')}
ids=['RCP-20261004-0001','RCP-20261004-0002','RCP-20261004-0003']
chains=[ids]+[[f'RCP-20261006-{x}{suffix}' for x in ['1','2','3']] for suffix in ['016','027','028']]
chain_results=[]
for chain in chains:
    rr=[registry[k] for k in chain]
    assert len({r['task_id'] for r in rr})==3
    assert [r['role'] for r in rr]==['producer','counter-reviewer','adjudicator']
    assert [r['status'] for r in rr]==['completed','completed','accepted']
    assert len({(r['stage'],r['scope_id']) for r in rr})==1
    for i,r in enumerate(rr):
        assert sha(ROOT/r['output_path'])==r['output_sha256']
        if i: assert r['review_of_receipt_id']==rr[i-1]['receipt_id'] and r['input_sha256']==rr[i-1]['output_sha256']
    chain_results.append(rr)

old_input=read(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.inputs.json')
old_locks=[{**f,'actual_sha256':sha(ROOT/f['path']),'match':sha(ROOT/f['path'])==f['sha256']} for f in old_input['files']]
assert {x['path'] for x in old_locks if not x['match']}=={'scripts/novel_pipeline.py','AGENTS.md'}
old_validation=read(OLD/'validation.json')
og={g['group_id']:g for g in old_validation['external_screening']['groups']}
oc=read(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.counter-review.json')
oa=read(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.adjudication.json')
assert len(oc['group_reviews'])==len(oa['group_adjudications'])==1512
am={g['group_id']:g for g in oa['group_adjudications']}
for g in oc['group_reviews']:
    a=am[g['group_id']]
    assert g['record_sha256']==a['record_sha256']==n.canonical_payload_sha256(og[g['group_id']])
    assert g['disposition']=='pass' and a['disposition']=='accepted'
    assert g['checked_input_ids']==a['checked_input_ids']
snap=read(ROOT/'data/editorial/history/m2-chinese-nomenclature-snapshot-104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B.json')
assert n.governed_subject_sha256(snap)==oc['subject_sha256']==oa['subject_sha256']

diffs=read(OUT/'actual-json-differences.json')['dispositions']
before=read(OLD/'nomenclature/input-dispositions.json');after=read(CAND/'nomenclature/input-dispositions.json')
refresh=[];other=[]
for d in diffs:
    p=d['pointer'].split('/')
    if len(p)>4 and p[1]=='dispositions' and p[3]=='evidence':
        i,j=int(p[2]),int(p[4]);a,b=before['dispositions'][i],after['dispositions'][i]
        assert a['group_id']==b['group_id'] and p[-1]=='sha256'
        path=b['evidence'][j]['path']
        assert path in ['build/zh-critical.txt','build/manifests/paragraphs.jsonl']
        assert d['after']==sha(ROOT/path)
        assert d['before']=={'build/zh-critical.txt':'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00','build/manifests/paragraphs.jsonl':'86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB'}[path]
        refresh.append({'group_id':b['group_id'],'input_ids':b['input_ids'],'path':path,'before':d['before'],'after':d['after']})
    else:other.append(d)
assert len(refresh)==886 and len(other)==8
assert len({x['group_id'] for x in refresh})==443
assert before['tp_source_migration']['from_critical_sha256']==after['tp_source_migration']['from_critical_sha256']=='AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'
assert before['tp_source_migration']['evidence']==after['tp_source_migration']['evidence'][:4]
for f in after['tp_source_migration']['evidence']: assert sha(ROOT/f['path'])==f['sha256']

name_diff=read(OUT/'actual-table-differences.json')['name-analysis']
old_names={r['name_analysis_id']:r for r in rows(OLD/'nomenclature/name-analysis.tsv')}
cur_names={r['name_analysis_id']:r for r in rows(CAND/'nomenclature/name-analysis.tsv')}
name_after=rows(ROOT/'build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01/name-fields-after.tsv')
name_map={r['name_analysis_id']:r for r in name_after}
items={r['item_id']:r for r in rows(CAND/'nomenclature/items.tsv')}
assert len(name_map)==106 and set(name_map)=={r['id'] for r in name_diff['changes']}
name_checks=[]
for d in name_diff['changes']:
    key=d['id'];r=cur_names[key]
    assert r==old_names[key]
    for k,v in name_map[key].items():
        assert (items[r['item_id']]['zh_form'] if k=='zh_form' else r[k])==v,(key,k)
    matching=[(i,g) for i,g in enumerate(oc['group_reviews']) if 'item:'+r['item_id'] in g['checked_input_ids']]
    assert len(matching)==1
    i,g=matching[0]
    name_checks.append({'analysis_id':key,'item_id':r['item_id'],'old_project_c_pointer':f'/group_reviews/{i}','old_project_a_pointer':f'/group_adjudications/{list(am).index(g["group_id"])}','group_id':g['group_id'],'chinese_content_equal_to_locked_name106_after':True,'formal_before_receipt':'RCP-20261004-0002','p_candidate_receipt':r['review_receipt_id']})

origins={r['claim_id']:r for r in rows(CAND/'nomenclature/chinese-origins.tsv')}
claim_checks=[]
for num in [*range(19252,19264),19266]:
    key=f'ZHOR-{num:06d}';r=origins[key]
    assert r['claim_status']=='supported' if 'claim_status' in r else r['status']=='supported'
    assert r['evidence_receipt_id']=='RCP-20261007-4001'
    groups=[g['group_id'] for g in after['dispositions'] if key in g.get('required_claim_ids',[])]
    assert groups and all(g in am for g in groups)
    claim_checks.append({'claim_id':key,'item_id':r['item_id'],'selected_by_groups':groups,'old_project_c_a_coverage':True})
save('inheritance-verification.json',{'old_and_m1_chains':chain_results,'old_input_manifest_locks':old_locks,'old_project_1512_record_locks_valid':True,'old_captured_subject':n.governed_subject_sha256(snap),'refreshes':refresh,'other_disposition_changes':other,'tp_four_original_evidence_preserved':True,'tp_all_15_evidence_locks_valid':True,'name106':name_checks,'claim13':claim_checks})
print(json.dumps({'chains':len(chains),'old_project_1512_record_locks_valid':True,'old_input_policy_drift_only':2,'refreshes':len(refresh),'refresh_groups':443,'other_changes':len(other),'name106_exact_content_matches':len(name_checks),'claim13_existing_c_a_coverage':len(claim_checks)},ensure_ascii=False))
