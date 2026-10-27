"""补足原提案对象与标准表示的直接机械追溯；无新文学判断。"""
from audit_inputs import JOB,ROOT,PJOB,BASE,TASK,readj,writej,sha,tsv

def contains(doc,needle):
    if doc==needle:return True
    if isinstance(doc,dict):return any(contains(v,needle) for v in doc.values())
    if isinstance(doc,list):return any(contains(v,needle) for v in doc)
    return False

def main():
    lin=readj(PJOB/BASE/'source-patch-lineage.inherited.json')['patches']
    checks=[]
    issues=tsv(PJOB/'data/editorial/issues.tsv')[-30:]
    for x,iss in zip(lin,issues):
        for pref in ('proposal','anchor','counter_review','adjudication'):
            assert sha(ROOT/x[pref+'_path'])==x[pref+'_sha256']
        raw=x['p_anchor_record'];orig=x['original_producer_proposal_record']
        if x['package']=='canglong-three':
            mapped={'patch_id':raw['proposal_id'],'issue_id':'ISSUE-JOB02-CANGLONG-'+raw['proposal_id'].rsplit('-',1)[-1],'status':'proposed','kind':raw['kind'],'source_line':raw['baseline_source_line'],'expected':raw['old'],'replacement':raw['new'],'expected_occurrences':raw['expected_occurrences_in_anchor'],'reason':raw['reason'],'depends_on':[]}
            assert mapped==orig and contains(readj(ROOT/x['proposal_path']),raw)
        else:assert contains(readj(ROOT/x['proposal_path']),orig)
        assert contains(readj(ROOT/x['anchor_path']),raw)
        assert iss['issue_id']==x['issue_id'] and int(iss['source_location'])==x['baseline_source_line']
        assert iss['observed']==x['old_critical_line'] and iss['proposal']==x['new_critical_line']
        assert iss['evidence_or_next_action']==x['adjudicated_reason_used']+' 完整裁定：'+x['adjudication_path']
        checks.append({'paragraph_id':x['stable_paragraph_id'],'original_proposal_in_locked_file':True,'original_anchor_in_locked_file':True,'mapped_standard_object':x['package']=='canglong-three','issue_exact_representation':True})
    obs=readj(PJOB/BASE/'old-three-manifest-discrepancy.json')
    old={x['source_unit_id']:x for x in map(__import__('json').loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8').splitlines())}
    new={x['source_unit_id']:x for x in map(__import__('json').loads,(PJOB/'build/manifests/source-units.jsonl').read_text('utf-8').splitlines())}
    reg={x['scope_id']:x for x in tsv(ROOT/'data/alignment/zh-review.tsv')}
    basepatch={x['patch_id'] for x in readj(ROOT/'data/editorial/patches.json')['patches']}
    for d in obs['discrepancies']:
        sid=d['scope_id'];assert old[sid]['critical_sha256']==d['root_derived_manifest_value']
        assert new[sid]['critical_sha256']==reg[sid]['source_critical_sha256']==d['standard_B571_value']
    assert set(obs['prior_three_patches_already_in_base'])<=basepatch
    writej('build/lineage-trace-qa.json',{'valid':True,'task_id':TASK,'checks':checks,'old_three_discrepancies':obs['discrepancies'],'new_patches_from_old_three':0})
    print('30条原提案/锚、两条苍龙字段映射及issue准确表示通过；旧三字新增补丁为零。')

if __name__=='__main__':main()
