"""将本A已写明的实际裁定表示为标准逐批工件；不生成他人P/C。"""
import csv
import json
import re
from datetime import datetime, timezone
from audit_inputs import JOB, ROOT, PJOB, CJOB, BASE, TASK, sha, readj, tsv, writej

def lock(base,rel):
    f=base/rel
    return {'path':rel,'sha256':sha(f),'bytes':f.stat().st_size}

def main():
    assert not (JOB/'handoff-locks.json').exists()
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event=={'type':'thread.started','thread_id':TASK}
    assert readj(JOB/'build/limited-input-qa.json')['valid']
    text=(JOB/BASE/'adjudication.md').read_text(encoding='utf-8')
    reasons={f'SU-{int(a):06d}-P{int(b):04d}':v.strip() for a,b,v in re.findall(r'^\| (\d+)P(\d+) \| (.+) \|$',text,re.M)}
    assert len(reasons)==30
    lin=readj(PJOB/BASE/'source-patch-lineage.inherited.json')['patches']
    cop={x['paragraph_id']:x for x in readj(CJOB/BASE/'local-dispositions.counter.json')['items']}
    local=[]
    for x in lin:
        pid=x['stable_paragraph_id'];c=cop[pid]
        local.append({'paragraph_id':pid,'scope_id':x['stable_source_unit_id'],'patch_id':x['patch_id'],'source_line':x['baseline_source_line'],'old_sha256':x['old_paragraph_sha256'],'new_sha256':x['new_paragraph_sha256'],'character_delta':c['character_delta'],'direct_adjudication':c['direct_adjudication'],'counter_opinion':c['counter_opinion'],'disposition':'采用本次准确表示并继承直接源修裁定','rationale':reasons[pid],'adjudicator_task_id':TASK})
    writej(BASE+'/local-dispositions.adjudication.json',{'task_id':TASK,'stage':'M1','items':local,'reviewed_lineage':lock(PJOB,BASE+'/source-patch-lineage.inherited.json'),'reviewed_counter':lock(CJOB,BASE+'/local-dispositions.counter.json'),'formal_installation':False})
    writej(BASE+'/identity.adjudication.json',{'task_id':TASK,'identity_source':'本job首条thread.started.thread_id','event':event,'role':'adjudicator','context_policy':'full-context','producer_task_id':'01a129a8-9256-7811-967e-c3102c924add','counter_reviewer_task_id':'01a129bc-51d6-7152-88eb-afe2c47d9e57','environment_or_owner_identity_used':False})
    shared={k:lock(JOB,BASE+'/'+n) for k,n in [('readable_adjudication','adjudication.md'),('reading_scope','reading-scope.adjudication.md'),('local_dispositions','local-dispositions.adjudication.json')]}
    index=readj(CJOB/BASE/'counter-review-index.json')['batches']
    scope_read=readj(JOB/'build/batch-scope-readback.json')['batches']
    prows=tsv(PJOB/BASE/'producer-receipts.candidate.tsv');crows=tsv(CJOB/BASE/'counter-review-receipts.candidate.tsv')
    arows=[];items=[];now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    for i,(ix,br,pr,cr) in enumerate(zip(index,scope_read,prows,crows),1):
        bid=ix['batch_id'];assert bid==br['batch_id']==pr['scope_id']==cr['scope_id']
        assert cr['receipt_id']==f'RCP-20261011-{2000+i}' and pr['receipt_id']==f'RCP-20261011-{1000+i}'
        assert cr['input_sha256']==pr['output_sha256'] and cr['output_sha256']==sha(CJOB/cr['output_path'])
        cdoc=readj(CJOB/cr['output_path']);records=[]
        for sc in cdoc['scope_reviews']:
            sid=sc['scope_id'];lc=[x for x in local if x['scope_id']==sid]
            if sid in br['changed_scope_ids']:
                why='采本scope已裁窄修在准确P中的表示及C意见；只更新源hash、尾加局部issue/notes，旧全文判断保原链。'
            elif sid in br['neighbor_only_scope_ids']:
                why='采本scope自身源文和治理载荷未变的原链继承；仅邻接输入随相邻窄修重绑，不是本scope新全文审读。'
            else:
                why='采完整未变治理载荷及原接受责任的继承；只受全局表锁重绑，原Read、作者、日期与结论不改署。'
            if sc['recommendation']=='unresolvable': why+='原未决终态及问题关系明确保留，不宣告疑点已解。'
            if sid=='SU-001103': why+='两处姓名修订不解ISSUE-TITLE-0001，仍裁unresolvable。'
            if sid=='V03': why+='V03是紧邻125的卷题，不能误算126正文实变。'
            records.append({'scope_id':sid,'scope_subject_sha256':sc['scope_subject_sha256'],'disposition':sc['recommendation'],'rationale':why,'local_paragraph_ids':[x['paragraph_id'] for x in lc],'local_adjudications':[x['rationale'] for x in lc],'inherited_producer_receipt_id':sc['inherited_producer_receipt_id'],'inherited_review_receipt_id':sc['inherited_review_receipt_id'],'inherited_adjudication_receipt_id':sc['inherited_adjudication_receipt_id']})
        rel=f'data/alignment/batches/{bid}.m3-thirty-20261011.adjudication.json'
        doc={'schema_version':1,'dossier_type':'m1-alignment-batch-adjudication','stage':'M1','batch_id':bid,'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['receipt_id'],'review_output_sha256':cr['output_sha256'],'subject_sha256':ix['subject_sha256'],'disposition':'accepted','scope_adjudications':records,'adjudicator_task_id':TASK,'producer_task_id':pr['task_id'],'counter_reviewer_task_id':cr['task_id'],'context_policy':'full-context',**shared,'reviewed_producer':ix['producer_output'],'reviewed_counter':ix['counter_output'],'reviewed_inheritance':cdoc['reviewed_inheritance'],'reviewed_input_manifest':cdoc['reviewed_input_manifest'],'formal_installation':False,'acceptance_boundary':'本A实际裁定已成立；非正式注册或安装，主任务归档后受控安装并跑标准接受QA。','path_resolution':{'producer':PJOB.relative_to(ROOT).as_posix(),'counter':CJOB.relative_to(ROOT).as_posix(),'adjudicator':JOB.relative_to(ROOT).as_posix(),'old_chain':'仓库根'}}
        writej(rel,doc)
        ar={'receipt_id':f'RCP-20261011-{3000+i}','task_id':TASK,'role':'adjudicator','stage':'M1','scope_id':bid,'input_sha256':cr['output_sha256'],'output_path':rel,'output_sha256':sha(JOB/rel),'review_of_receipt_id':cr['receipt_id'],'context_policy':'full-context','status':'accepted','created_at':now,'notes':'实际独立中文A；采用准确三十处表示及未变继承；仅候选收据，未正式安装。'}
        arows.append(ar)
        items.append({**br,'adjudication_receipt_id':ar['receipt_id'],'adjudication_output':lock(JOB,rel),'scope_dispositions':{x['scope_id']:x['disposition'] for x in records},'formal_installation':False})
    assert len(arows)==182
    f=JOB/BASE/'adjudication-receipts.candidate.tsv'
    with f.open('w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(arows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(arows)
    writej(BASE+'/adjudication-index.json',{'task_id':TASK,'ordering':'标准批序；P1001—1182，C2001—2182，本A3001—3182','shared_adjudication_locks':shared,'candidate_receipts':lock(JOB,BASE+'/adjudication-receipts.candidate.tsv'),'batches':items,'formal_installation':False})
    print('本人182份实际A工件及182条候选收据已生成；未写root。')

if __name__=='__main__': main()
