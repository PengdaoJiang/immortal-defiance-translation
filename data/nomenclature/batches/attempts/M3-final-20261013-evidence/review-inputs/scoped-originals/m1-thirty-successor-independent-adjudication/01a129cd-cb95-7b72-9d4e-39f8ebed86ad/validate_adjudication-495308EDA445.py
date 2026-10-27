"""只核已实际存在的P/C/A；隔离复制原字节，不签他人收据。"""
import csv
from collections import Counter
from audit_inputs import JOB,ROOT,PJOB,CJOB,BASE,TASK,PIPE,p,readj,sha,tsv,writej

def main():
    assert not (JOB/'handoff-locks.json').exists()
    assert sha(ROOT/'scripts/novel_pipeline.py')==PIPE
    mirror=JOB/'build/adjudication-validation-root'
    assert not mirror.exists(), '核验镜像已存在，须先判明原因，不覆盖'
    pr=tsv(PJOB/BASE/'producer-receipts.candidate.tsv');cr=tsv(CJOB/BASE/'counter-review-receipts.candidate.tsv');ar=tsv(JOB/BASE/'adjudication-receipts.candidate.tsv')
    allrows=pr+cr+ar
    assert len(allrows)==546 and len(ar)==182
    for source,receipts in [(PJOB,pr),(CJOB,cr),(JOB,ar)]:
        for r in receipts:
            src=source/r['output_path'];dst=mirror/r['output_path'];dst.parent.mkdir(parents=True,exist_ok=True)
            b=src.read_bytes();assert p.sha256_bytes(b)==r['output_sha256'];dst.write_bytes(b)
    for name in ('patches.json','issues.tsv','issue-scopes.tsv','typo-candidates.tsv'):
        rel='data/editorial/'+name;dst=mirror/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((PJOB/rel).read_bytes())
    reg=mirror/'data/governance/task-receipts.tsv';reg.parent.mkdir(parents=True,exist_ok=True)
    with reg.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ar[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(allrows)
    p.ROOT=mirror;rr=p.validate_task_receipts(reg)
    assert rr['valid'],rr['errors'];assert rr['accepted_chains']==182
    print('隔离标准收据QA通过：546条真实P/C/A，182条本轮accepted链。',flush=True)
    p.ROOT=ROOT;config=p.load_config();_,_,lines,_=p.read_and_validate_baseline(config)
    p.ROOT=mirror;records,_=p.apply_patches(lines,config);corpus=p.segment_corpus(records,lines,config)
    batches=p.chinese_alignment_batches(corpus)
    rows={r['scope_id']:r for r in map(__import__('json').loads,(PJOB/BASE/'governed-scope-payloads.jsonl').read_text('utf-8').splitlines())}
    by_scope=Counter();checked=[]
    for b,prod,review,adj in zip(batches,pr,cr,ar):
        assert adj['task_id']==TASK and adj['input_sha256']==review['output_sha256']
        assert adj['review_of_receipt_id']==review['receipt_id']
        doc=readj(JOB/adj['output_path'])
        kw={'producer_receipt_id':prod['receipt_id'],'review_receipt_id':review['receipt_id'],'adjudication_receipt_id':adj['receipt_id'],'dossier_path':prod['output_path'],'subject_sha256':doc['subject_sha256']}
        errs=p.validate_receipt_chain(rr,stage='M1',scope_id=b['batch_id'],**kw)
        errs+=p.validate_m1_alignment_batch_artifacts(corpus,batch=b,rows_by_scope=rows,receipts=rr,**kw)
        assert not errs,(b['batch_id'],errs)
        for s in doc['scope_adjudications']:by_scope[s['disposition']]+=1
        for field in ['readable_adjudication','reading_scope','local_dispositions']:
            q=doc[field];assert sha(JOB/q['path'])==q['sha256']
        checked.append({'batch_id':b['batch_id'],'adjudication_receipt_id':adj['receipt_id'],'output_sha256':adj['output_sha256'],'valid':True})
    assert by_scope=={'approved':2036,'unresolvable':57}
    writej('build/adjudication-qa.json',{'valid':True,'task_id':TASK,'pipeline_sha256':PIPE,'receipt_count':546,'adjudicator_receipt_count':182,'accepted_chains':182,'scope_dispositions':dict(by_scope),'batch_checks':checked,'actual_standard_functions':['validate_task_receipts','validate_receipt_chain','validate_m1_alignment_batch_artifacts'],'mirror_path':mirror.relative_to(JOB).as_posix(),'mirror_purpose':'仅原字节验证镜像，不是新P/C或正式归档','m1_assemble_run':False,'validate_chinese_alignment_run':False,'formal_registry_written':False,'formal_installation':False})
    print('182批标准三角色工件检查通过；未运行正式接受/装配入口。',flush=True)

if __name__=='__main__':main()
