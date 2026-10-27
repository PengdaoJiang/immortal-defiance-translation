"""准备本任务已经完成的独立反审表示；不重建源候选、不发行A。"""
import csv
import io
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
from audit_candidate import JOB, ROOT, PJOB, BASE, TASK, sha, readj, tsv, writej, p

def lock(path, base):
    return {'path':path.relative_to(base).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}

def writetsv(path,header,rows):
    assert not (JOB/'handoff-locks.json').exists()
    path.resolve().relative_to(JOB)
    path.parent.mkdir(parents=True,exist_ok=True)
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=header,delimiter='\t',lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    path.write_bytes(stream.getvalue().encode('utf-8'))

def main():
    assert not (JOB/'handoff-locks.json').exists()
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type']=='thread.started' and event['thread_id']==TASK
    verification=readj(JOB/'build/independent-verification.json')
    assert verification['valid'] and verification['task_id']==TASK
    assert not verification['dr_consumed'] and not verification['formal_installation']
    ix=readj(PJOB/BASE/'batch-index.json')['batches']
    lineage=readj(PJOB/BASE/'source-patch-lineage.inherited.json')['patches']
    exact=readj(PJOB/BASE/'exact-diff.json')
    review_path=JOB/BASE/'counter-review.md'
    review_text=review_path.read_text('utf-8')
    local_notes={}
    for line in review_text.splitlines():
        match=re.fullmatch(r'\| (\d+)/(\d+) \| (.+) \|',line)
        if match:
            local_notes[f'SU-{int(match[1]):06d}-P{int(match[2]):04d}']=match[3]
    assert len(local_notes)==30 and set(local_notes)=={x['stable_paragraph_id'] for x in lineage}
    authorities=[]
    for e in lineage:
        if any(x['path']==e['adjudication_path'] for x in authorities):continue
        authorities.append({'path':e['adjudication_path'],'sha256':e['adjudication_sha256'],
            'producer_task_id':e['producer_task_id'],'counter_task_id':e['counter_task_id'],'adjudicator_task_id':e['adjudicator_task_id'],
            'actual_reading':'直接A全文；本轮继承核对，不冒原邻段实读','scope':[x['stable_paragraph_id'] for x in lineage if x['adjudication_path']==e['adjudication_path']]})
    extra_paths=[
        'data/nomenclature/batches/attempts/M3-670-container-20261011-chinese-final/counter-review.md',
        'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md',
        'data/alignment/carryover/m3-local-three-20261006/inheritance.md',
        'data/alignment/carryover/m3-local-three-20261006/counter-review.md',
        'data/alignment/carryover/m3-local-three-20261006/adjudication.md']
    writej(BASE+'/direct-authorities.counter.json',{'path_base':'仓库根','seven_direct_adjudications':authorities,
        'additional_direct_reading':[lock(ROOT/path,ROOT) for path in extra_paths],
        'this_counter_task_id':TASK,'access_date':'2026-10-11','source_reading':'三十段完整旧新行；原链阅读与访问日保原责任','new_external_research':False})
    local=[]
    for e,d in zip(lineage,exact['paragraphs']):
        pid=e['stable_paragraph_id']
        local.append({'paragraph_id':pid,'scope_id':e['stable_source_unit_id'],'patch_id':e['patch_id'],
            'source_line':e['baseline_source_line'],'character_delta':d['character_delta'],
            'candidate_old_sha256':e['old_paragraph_sha256'],'candidate_new_sha256':e['new_paragraph_sha256'],
            'direct_adjudication':{'path':e['adjudication_path'],'sha256':e['adjudication_sha256']},
            'counter_opinion':local_notes[pid],'status':'本C建议支持既定窄修表示；待适格A','counter_task_id':TASK})
    writej(BASE+'/local-dispositions.counter.json',{'task_id':TASK,'reviewed_lineage':lock(PJOB/BASE/'source-patch-lineage.inherited.json',PJOB),'reviewed_exact_diff':lock(PJOB/BASE/'exact-diff.json',PJOB),'items':local})
    observation=readj(PJOB/BASE/'projection-observations.json')['reason_exact_byte_differences'][0]
    writej(BASE+'/representation-dispositions.counter.json',{'task_id':TASK,'quote_style':{
        'upstream_observation':observation,'semantic_effect':'无词句、定位、条件、声源或执行字变化；无指称歧义改变',
        'traceability_effect':'逐字照录关系不成立；原C/A双引号原文、确切EDEE字节及八字差异均可追溯',
        'recommendation':'本C建议保留EDEE等义单引号表示；请A明示处分，不冒原A逐字批准；不改P、不另造源文分支',
        'affected_fields':['PATCH-PROPOSED-SU-000670-P0055.reason','ISSUE-PROPOSED-SU-000670-P0055.evidence_or_next_action','SU-000670.notes','所属批subject','全部批全局表manifest锁']},
        'canglong_original_projection':{'paragraph_ids':['SU-001265-P0037','SU-001406-P0024'],
            'finding':'original_producer_proposal_record为标准字段映射；原完整对象在p_anchor_record及锁定proposal文件',
            'recommendation':'支持准确字段映射；原文、理由及范围未变，不把标准对象冒称原文件原样对象'},
        'physical_lines':{'baseline':126983,'generated_records':126984,'recommendation':'锚使用底本物理行，生成记录数不移入source_line'},
        'old_three_manifest':{'scope_ids':['SU-000169','SU-000289','SU-000298'],'recommendation':'保史并取标准B571前态，新增patch为零'},
        'formal_acceptance':False})
    shared={
        'readable_review':lock(review_path,JOB),
        'local_dispositions':lock(JOB/BASE/'local-dispositions.counter.json',JOB),
        'representation_dispositions':lock(JOB/BASE/'representation-dispositions.counter.json',JOB),
        'direct_authorities':lock(JOB/BASE/'direct-authorities.counter.json',JOB)}
    with (PJOB/BASE/'producer-receipts.candidate.tsv').open(encoding='utf-8',newline='') as f:
        reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames; prows=list(reader)
    assert len(prows)==182
    receipts=[]; cindex=[]
    for n,(idx,pr) in enumerate(zip(ix,prows),1):
        bid=idx['batch_id'];prod=readj(PJOB/idx['producer_path']);mapping=readj(PJOB/idx['inheritance_path'])
        assert pr['receipt_id']==idx['producer_receipt_id']==f'RCP-20261011-{1000+n:04d}'
        assert sha(PJOB/pr['output_path'])==pr['output_sha256']==idx['producer_sha256']
        scope_reviews=[]
        for rec,inherit in zip(prod['scope_records'],mapping['scope_inheritance']):
            sid=rec['scope_id']; assert sid==inherit['scope_id']
            items=[x for x in local if x['scope_id']==sid]
            if items:
                basis='已裁局部源修及未变全文责任继承'
                note='本C逐条核对直接A、完整旧新锚和本次准确表示；仅更新源hash、追加局部issue及说明，原全文札记和其它结论继承。'
            elif sid in idx['neighbor_only_scope_ids']:
                basis='仅邻接manifest变化'
                note='本scope自身源文和治理载荷不变；邻接源hash随已裁窄修更新，支持按标准顺序重绑，未作本scope新全文阅读。'
                if sid=='V03':note+='V03卷题紧邻125，不当126正文改变。'
            else:
                basis='未变治理载荷及原接受链继承'
                note='本scope完整治理载荷与前态相同；现行原链有效，本次仅受全局表锁重绑，旧Read及审裁责任保原真实任务。'
            if rec['review_status']=='unresolvable':
                note+='保原未决及关联，不将正向窄修当该范围疑点已解。'
            if sid=='SU-001103':note+='两处人名修订不解决ISSUE-TITLE-0001，仍建议unresolvable。'
            sr={'scope_id':sid,'scope_subject_sha256':rec['scope_subject_sha256'],'recommendation':rec['review_status'],
                'review_basis':basis,'notes':note,'local_paragraph_ids':[x['paragraph_id'] for x in items],
                'local_counter_opinions':[x['counter_opinion'] for x in items],
                'inherited_producer_receipt_id':inherit['inherited_producer_receipt_id'],
                'inherited_review_receipt_id':inherit['inherited_review_receipt_id'],
                'inherited_adjudication_receipt_id':inherit['inherited_adjudication_receipt_id']}
            assert not p._required_object_keys(sr,p.M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS,label=sid)
            scope_reviews.append(sr)
        rel=f'data/alignment/batches/{bid}.m3-thirty-20261011.counter-review.json'
        doc={'schema_version':1,'dossier_type':'m1-alignment-batch-counter-review','stage':'M1','batch_id':bid,
            'producer_receipt_id':pr['receipt_id'],'producer_output_sha256':pr['output_sha256'],'subject_sha256':idx['subject_sha256'],
            'scope_reviews':scope_reviews,'counter_reviewer_task_id':TASK,'producer_task_id':pr['task_id'],'context_policy':'full-context',
            'reviewed_producer_path':pr['output_path'],'reviewed_input_manifest':{'path':idx['manifest_path'],'sha256':idx['manifest_sha256']},
            'reviewed_inheritance':{'path':idx['inheritance_path'],'sha256':idx['inheritance_sha256']},
            **shared,'path_resolution':{'reviewed_producer_and_manifest_root':PJOB.relative_to(ROOT).as_posix(),'counter_shared_files':'本Cjob，未来按原data路径归档','old_chain_paths':'仓库根'},
            'review_scope':'本批完整有效P的有限后继表示；共同反审承担全范围，局部意见见各scope；不重读整书',
            'candidate_status':'本C完成，建议交适格A；尚未接受或安装'}
        assert not p._required_object_keys(doc,p.M1_ALIGNMENT_REVIEW_REQUIRED_KEYS,label=bid)
        errors=[];p._records_by_declared_scope_set(scope_reviews,mapping['scope_ids'],label=bid,errors=errors); assert not errors
        writej(rel,doc)
        rid=f'RCP-20261011-{2000+n:04d}'
        now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        receipts.append(dict(receipt_id=rid,task_id=TASK,role='counter-reviewer',stage='M1',scope_id=bid,
            input_sha256=pr['output_sha256'],output_path=rel,output_sha256=sha(JOB/rel),review_of_receipt_id=pr['receipt_id'],
            context_policy='full-context',status='completed',created_at=now,notes='真实独立中文C；三十处已裁源修表示与未变M1继承；含670引号明确意见；候选未登记，待适格A。'))
        cindex.append({'ordinal':n,'batch_id':bid,'scope_ids':mapping['scope_ids'],'changed_scope_ids':idx['changed_scope_ids'],
            'neighbor_only_scope_ids':idx['neighbor_only_scope_ids'],'subject_sha256':idx['subject_sha256'],
            'producer_receipt_id':pr['receipt_id'],'producer_output':lock(PJOB/pr['output_path'],PJOB),
            'candidate_manifest':{'path':idx['manifest_path'],'sha256':idx['manifest_sha256']},
            'counter_receipt_id':rid,'counter_output':lock(JOB/rel,JOB)})
    receipt_rel=BASE+'/counter-review-receipts.candidate.tsv'
    writetsv(JOB/receipt_rel,header,receipts)
    writej(BASE+'/counter-review-index.json',{'task_id':TASK,'ordering':'P标准批序1001—1182对应C2001—2182','shared_review_locks':shared,'batches':cindex,'formal_installation':False})
    # 原标准治理验证器需要统一根；仅复制已存在P/C字节以解析未来归档路径。
    vroot=JOB/'build/receipt-validation-root'
    for root,rows in [(PJOB,prows),(JOB,receipts)]:
        for row in rows:
            dest=vroot/row['output_path'];dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/row['output_path'],dest)
            assert sha(dest)==row['output_sha256']
    combined=vroot/'data/governance/pc-receipts.tsv'
    writetsv(combined,header,prows+receipts)
    p.ROOT=vroot
    report=p.validate_task_receipts(combined)
    assert report['valid'],report['errors']
    assert report['receipt_count']==364 and report['accepted_chains']==0
    assert len({r['task_id'] for r in receipts})==1 and receipts[0]['task_id']==TASK
    assert all(r['role']=='counter-reviewer' and r['status']=='completed' for r in receipts)
    assert len({r['review_of_receipt_id'] for r in receipts})==182
    writej('build/counter-receipt-validation.json',{'valid':report['valid'],'errors':report['errors'],'receipt_count':report['receipt_count'],
        'accepted_chains':report['accepted_chains'],'counter_count':182,'task_id':TASK,'counter_status':'completed',
        'standard_M1_required_fields_and_scopes_checked':True,'input_edges_checked':182,'output_locks_checked':364,
        'future_A_created':False,'formal_registration':False,'mirror_root':vroot.relative_to(JOB).as_posix(),
        'mirror_use':'只供统一根的标准收据验证；均为现存原字节，不是新源候选或正式归档'})
    print('本C182批和182条completed收据已准备；标准364条P/C候选验证有效，accepted_chains=0。',flush=True)

if __name__=='__main__':main()
