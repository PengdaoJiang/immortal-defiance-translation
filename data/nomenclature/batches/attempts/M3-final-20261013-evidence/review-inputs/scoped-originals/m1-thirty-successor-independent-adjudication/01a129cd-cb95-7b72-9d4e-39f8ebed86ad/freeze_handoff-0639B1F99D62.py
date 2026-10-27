"""只冻结本A已存在工件；宿主文件排除，不改root。"""
from datetime import datetime,timezone
from audit_inputs import JOB,ROOT,PJOB,CJOB,DR,BASE,TASK,PIPE,sha,readj,tsv,writej

def item(f):return {'path':f.relative_to(JOB).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size}

def main():
    assert not (JOB/'handoff-locks.json').exists()
    reports=[readj(JOB/'build'/n) for n in ['limited-input-qa.json','lineage-trace-qa.json','adjudication-qa.json']]
    assert all(x['valid'] for x in reports)
    ins=readj(JOB/'build/input-locks.verified.json')['locks']
    for x in ins:
        f=ROOT/x['path'];assert sha(f)==x['sha256'] and f.stat().st_size==x['bytes'],x['path']
    own=tsv(JOB/BASE/'adjudication-receipts.candidate.tsv')
    cr=tsv(CJOB/BASE/'counter-review-receipts.candidate.tsv')
    assert len(own)==182
    for i,(a,c) in enumerate(zip(own,cr),1):
        assert a['task_id']==TASK and a['status']=='accepted'
        assert a['receipt_id']==f'RCP-20261011-{3000+i}' and a['review_of_receipt_id']==c['receipt_id']
        assert a['input_sha256']==sha(CJOB/c['output_path'])==c['output_sha256']
        assert a['output_sha256']==sha(JOB/a['output_path'])
    formal={'critical':sha(ROOT/'build/zh-critical.txt'),'m2_snapshot':sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'),'patches':sha(ROOT/'data/editorial/patches.json'),'baseline':sha(ROOT/'仙逆.txt'),'pipeline':sha(ROOT/'scripts/novel_pipeline.py')}
    assert formal['critical']=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    assert formal['m2_snapshot']=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
    assert formal['pipeline']==PIPE
    writej('build/final-byte-check.json',{'valid':True,'task_id':TASK,'input_files_checked':len(ins),'candidate_A_receipts_checked':182,'formal_locks_unchanged':formal,'note':'核字节不等于文学全文阅读；本job未执行正式写入。'})
    excluded={'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
    outs=[item(f) for f in sorted(JOB.rglob('*')) if f.is_file() and f.name not in excluded and not (f.name.startswith('request.json.') and f.name.endswith('.tmp'))]
    archive=[x for x in outs if x['path'].startswith('data/')]
    h={'schema_version':1,'task_id':TASK,'identity_source':'本job首条thread.started.thread_id','role':'adjudicator','stage':'M1','context_policy':'full-context','status':'accepted','status_meaning':'本轮实际独立文学裁定；非正式已安装或新M2/M3接受','formal_installation':False,'formal_receipt_registered':False,'main_task_retains_formal_merge':True,'frozen_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'input_path_base':str(ROOT),'output_path_base':str(JOB),'reviewed_producer':{'task_id':'01a129a8-9256-7811-967e-c3102c924add','job_path':PJOB.relative_to(ROOT).as_posix(),'handoff_sha256':sha(PJOB/'handoff-locks.json')},'reviewed_counter':{'task_id':'01a129bc-51d6-7152-88eb-afe2c47d9e57','job_path':CJOB.relative_to(ROOT).as_posix(),'handoff_sha256':sha(CJOB/'handoff-locks.json')},'consumed_DR':{'task_id':'01a12995-0033-79f0-908c-11f7f7f5b094','handoff_sha256':sha(DR/'handoff-locks.json'),'verification_sha256':sha(DR/'verification.md'),'role':'仅机械旁证；手抄delivery缺字已公开处分，旧稿不改'},'readable_adjudication':item(JOB/BASE/'adjudication.md'),'adjudication_index':item(JOB/BASE/'adjudication-index.json'),'candidate_receipts':item(JOB/BASE/'adjudication-receipts.candidate.tsv'),'adjudicator_receipt_ids':{'first':'RCP-20261011-3001','last':'RCP-20261011-3182','count':182,'review_range':'RCP-20261011-2001—2182'},'counts':{'batches':182,'scopes':2093,'changed_paragraphs':30,'changed_source_units':29,'unchanged_governed_scopes':2064,'neighbor_only_scopes':54,'changed_batch_subjects':26,'unchanged_batch_subjects':156,'changed_manifests':182,'approved_scopes':2036,'unresolvable_scopes':57,'old_unresolved_relations':59},'candidate_patches_sha256':'EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586','candidate_critical_sha256':'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','explicit_representation_dispositions':['670八个引号字差准作本轮等义表示，不冒原A逐字批准','苍龙两条DO标准映射可追溯，原完整对象在p_anchor_record','底本126983行与生成126984记录区分','169/289/298旧派生hash差异保史，零新patch'],'limited_QA':{'all_reports_valid':True,'new_actual_accepted_chains_checked':182,'m1_assemble_run':False,'validate_chinese_alignment_run':False,'pipeline_sha256':PIPE},'archive_instructions':'仅主任务将以下data文件按原相对路径及本人署名归档；P/C从各自锁job原署归档，不用本job验证镜像替代来源。','archive_files':archive,'validation_mirror':{'path':'build/adjudication-validation-root','archive':False,'purpose':'原字节P/C/A与四表的隔离核验副本；不是新生产、正式注册或安装'},'input_locks':ins,'output_locks':outs,'handoff_self_lock':'本文件不循环自锁；最终实际SHA由工具返回及交接摘要提供。','stop_boundary':'已冻结即停；不M2/M3新接受，不M4/TP5/试译/翻译；正式B571/D82B不冒后继成立。'}
    writej('handoff-locks.json',h)
    print({'handoff_sha256':sha(JOB/'handoff-locks.json'),'output_files':len(outs),'archive_files':len(archive),'adjudication_sha256':sha(JOB/BASE/'adjudication.md'),'receipt_sha256':sha(JOB/BASE/'adjudication-receipts.candidate.tsv')})

if __name__=='__main__':main()
