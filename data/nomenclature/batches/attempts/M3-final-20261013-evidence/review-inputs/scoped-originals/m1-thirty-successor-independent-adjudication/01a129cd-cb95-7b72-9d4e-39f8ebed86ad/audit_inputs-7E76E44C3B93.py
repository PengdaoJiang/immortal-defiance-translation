"""本A有限只读核验；不调用安装器，输出仅在本job。"""
import csv
import hashlib
import json
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parents[1]
ROOT = Path('.')
PJOB = ROOT/'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
CJOB = ROOT/'build/cli-construction/m1-thirty-successor-counter-20261011-eb/job-01'
DR = ROOT/'build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01'
BASE = 'data/alignment/carryover/m3-thirty-20261011'
TASK = '01a129cd-cb95-7b72-9d4e-39f8ebed86ad'
PIPE = 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest().upper()
def readj(f): return json.loads(f.read_text(encoding='utf-8-sig'))
def tsv(f):
    with f.open(encoding='utf-8-sig', newline='') as h: return list(csv.DictReader(h, delimiter='\t'))
def writej(rel, obj):
    assert not (JOB/'handoff-locks.json').exists(), '已冻结，禁止重写'
    f=(JOB/rel).resolve(); f.relative_to(JOB); f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def canonical(o): return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')

def main():
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event=={'type':'thread.started','thread_id':TASK}
    expected=[(PJOB,'5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786'),(CJOB,'D658AF0C8E900BCFDCC31574B63819F80C764AEBAFFFDC007A180981F7B495F4'),(DR,'07B87DAE34B649CB93DA3C6C5F46D01640B463DAE0844E531358941B7F2A20B8')]
    locks={}; groups={}
    def lock(f,expected_sha=None,expected_size=None):
        s=sha(f)
        assert expected_sha is None or s==expected_sha,str(f)
        assert expected_size is None or f.stat().st_size==expected_size,str(f)
        locks[f.relative_to(ROOT).as_posix()]={'path':f.relative_to(ROOT).as_posix(),'sha256':s,'bytes':f.stat().st_size}
    for job,hsh in expected: lock(job/'handoff-locks.json',hsh)
    for job in (PJOB,CJOB):
        h=readj(job/'handoff-locks.json'); assert TASK!=h['task_id']
        for base,key in ((ROOT,'input_locks'),(job,'output_locks')):
            for e in h[key]: lock(base/e['path'],e['sha256'],e.get('bytes'))
            groups[job.parent.name+'/'+key]=len(h[key])
    lock(DR/'verification.md','63132BB7BEC25F304D8D44DDF00D1E308FFAA896AFCBFAE0ED68BBE588AF59B8')
    dh=readj(DR/'handoff-locks.json')
    for e in dh['outputs']: lock(DR/e['path'],e['sha256'],e.get('bytes'))
    delivery=dh['candidate_delivery'];lock(ROOT/delivery['path'],delivery['sha256'],delivery['bytes'])
    assert sha(ROOT/'scripts/novel_pipeline.py')==PIPE
    print('P/C全部声明锁与DR输出锁相符',groups,flush=True)
    idx=readj(PJOB/BASE/'batch-index.json')['batches']; ci=readj(CJOB/BASE/'counter-review-index.json')['batches']
    lineage=readj(PJOB/BASE/'source-patch-lineage.inherited.json')['patches']
    exact=readj(PJOB/BASE/'exact-diff.json')
    oldrows={r['scope_id']:r for r in tsv(ROOT/'data/alignment/zh-review.tsv')}
    rows={r['scope_id']:r for r in map(json.loads,(PJOB/BASE/'governed-scope-payloads.jsonl').read_text('utf-8').splitlines())}
    reg={r['receipt_id']:r for r in tsv(ROOT/'data/governance/task-receipts.tsv')}
    inherited=tsv(PJOB/BASE/'accepted-receipts.inherited.tsv')
    assert len(inherited)==546 and all(reg[r['receipt_id']]==r for r in inherited)
    p.ROOT=ROOT; receipts=p.validate_task_receipts();assert receipts['valid'],receipts['errors']
    config=p.load_config();p.validate_baseline_manifest(config)
    _,_,lines,stats=p.read_and_validate_baseline(config)
    br,bl=p.apply_patches(lines,config);before=p.segment_corpus(br,lines,config)
    assert p.sha256_bytes(('\r\n'.join(r.text for r in br)+'\r\n').encode())==exact['critical_before']
    batches=p.chinese_alignment_batches(before);assert len(batches)==len(idx)==len(ci)==182
    for batch,i in zip(batches,idx):
        assert batch['batch_id']==i['batch_id']
        mp=readj(PJOB/i['inheritance_path']);ch=mp['prior_accepted_chain']
        kw=dict(producer_receipt_id=ch[0]['receipt_id'],review_receipt_id=ch[1]['receipt_id'],adjudication_receipt_id=ch[2]['receipt_id'],dossier_path=ch[0]['output_path'],subject_sha256=mp['prior_batch_subject_sha256'])
        assert all(reg[r['receipt_id']]==r for r in ch)
        assert not p.validate_receipt_chain(receipts,stage='M1',scope_id=i['batch_id'],**kw)
        assert not p.validate_m1_alignment_batch_artifacts(before,batch=batch,rows_by_scope=oldrows,receipts=receipts,**kw)
        assert canonical(p.chinese_alignment_batch_input_manifest(before,batch))==(PJOB/mp['prior_manifest']['path']).read_bytes()
    oldpatch=readj(ROOT/'data/editorial/patches.json');newpatch=readj(PJOB/'data/editorial/patches.json')
    assert len(oldpatch['patches'])==403 and len(newpatch['patches'])==433
    assert newpatch['patches'][:403]==oldpatch['patches']
    assert newpatch['patches'][403:]==[x['candidate_patch_record'] for x in lineage]
    for n in ('issues.tsv','issue-scopes.tsv'):
        assert (PJOB/'data/editorial'/n).read_bytes().startswith((ROOT/'data/editorial'/n).read_bytes())
        assert len(tsv(PJOB/'data/editorial'/n))-len(tsv(ROOT/'data/editorial'/n))==30
    assert (PJOB/'data/editorial/typo-candidates.tsv').read_bytes()==(ROOT/'data/editorial/typo-candidates.tsv').read_bytes()
    p.ROOT=PJOB;p.validate_patch_ledger(newpatch,config)
    ar,al=p.apply_patches(lines,config);after=p.segment_corpus(ar,lines,config)
    assert ('\r\n'.join(r.text for r in ar)+'\r\n').encode()==(PJOB/'build/zh-critical.txt').read_bytes()
    assert len(bl)==391 and len(al)==421 and len(ar)==126984 and stats['physical_lines']==126983
    bp={q.paragraph_id:asdict(q) for q in before.paragraphs+before.paratext_paragraphs}
    ap={q.paragraph_id:asdict(q) for q in after.paragraphs+after.paratext_paragraphs}
    assert list(bp)==list(ap)
    assert {k for k in bp if bp[k]!=ap[k]}=={x['stable_paragraph_id'] for x in lineage}
    for x,d in zip(lineage,exact['paragraphs']):
        sid=x['stable_paragraph_id'];assert bp[sid]==d['before'] and ap[sid]==d['after']
        assert lines[x['baseline_source_line']-1]==x['full_baseline_line']==bp[sid]['zh_diplomatic']
        assert x['old_critical_line']==bp[sid]['zh_critical'] and x['new_critical_line']==ap[sid]['zh_critical']
        assert {k for k in bp[sid] if bp[sid][k]!=ap[sid][k]}=={'critical_sha256','zh_critical','patch_ids'}
        assert len({x['producer_task_id'],x['counter_task_id'],x['adjudicator_task_id'],TASK})==4
    changed=set(exact['changed_source_units']);assert len(changed)==29
    for sid,row in rows.items():
        old=p.governed_subject_payload(oldrows[sid],exclude_status=False)
        if sid not in changed: assert row==old
        else:
            assert {k for k in old if old[k]!=row[k]}=={'issue_ids','notes','source_critical_sha256'}
            assert row['notes'].startswith(old['notes'])
    counts=Counter(r['review_status'] for r in rows.values());assert counts=={'approved':2036,'unresolvable':57}
    assert rows['SU-001103']['review_status']=='unresolvable' and 'ISSUE-TITLE-0001' in rows['SU-001103']['issue_ids']
    batch_reading=[]
    for batch,i,cix in zip(batches,idx,ci):
        pr=readj(PJOB/i['producer_path']);cr=readj(CJOB/cix['counter_output']['path']);mp=readj(PJOB/i['inheritance_path'])
        assert i['batch_id']==cix['batch_id']==cr['batch_id']
        assert cr['producer_output_sha256']==sha(PJOB/i['producer_path'])==i['producer_sha256']
        assert cr['producer_receipt_id']==i['producer_receipt_id']
        assert cr['subject_sha256']==pr['subject_sha256']==p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],rows)
        assert canonical(p.chinese_alignment_batch_input_manifest(after,batch))==(PJOB/i['manifest_path']).read_bytes()
        assert [r['scope_id'] for r in pr['scope_records']]==[r['scope_id'] for r in cr['scope_reviews']]==mp['scope_ids']==batch['scope_ids']
        for a,b in zip(pr['scope_records'],cr['scope_reviews']):
            sid=a['scope_id'];assert a['scope_subject_sha256']==b['scope_subject_sha256']==p.governed_subject_sha256(rows[sid],exclude_status=False)
            assert a['review_status']==b['recommendation']==rows[sid]['review_status']
            assert a['notes']==rows[sid]['notes'] and ';'.join(a['issue_ids'])==rows[sid]['issue_ids']
        batch_reading.append({'ordinal':i['ordinal'],'batch_id':i['batch_id'],'scope_ids':batch['scope_ids'],'changed_scope_ids':i['changed_scope_ids'],'neighbor_only_scope_ids':i['neighbor_only_scope_ids'],'unresolvable_scope_ids':[r['scope_id'] for r in cr['scope_reviews'] if r['recommendation']=='unresolvable'],'prior_chain':mp['prior_accepted_chain'],'producer_output':cix['producer_output'],'counter_output':cix['counter_output'],'subject_sha256':i['subject_sha256'],'inheritance_path':i['inheritance_path'],'inheritance_sha256':sha(PJOB/i['inheritance_path'])})
    obs=readj(PJOB/BASE/'projection-observations.json')['reason_exact_byte_differences'][0]
    assert obs['adjudication_exact_reason'].translate(str.maketrans({'“':'‘','”':'’'}))==obs['do_candidate_reason']
    assert len([1 for a,b in zip(obs['adjudication_exact_reason'],obs['do_candidate_reason']) if a!=b])==8
    assert obs['adjudication_exact_reason'] in (ROOT/obs['direct_adjudication_path']).read_text('utf-8')
    assert lineage[28]['candidate_patch_record']['reason']==obs['do_candidate_reason']
    for x in lineage[26:28]:
        raw=x['p_anchor_record'];orig=x['original_producer_proposal_record']
        assert raw['proposal_id']==orig['patch_id'] and raw['baseline_source_line']==orig['source_line']
        assert raw['old']==orig['expected'] and raw['new']==orig['replacement'] and raw['reason']==orig['reason']
        assert raw['expected_occurrences_in_anchor']==orig['expected_occurrences']==1
    unresolved=readj(PJOB/BASE/'unresolvable-inheritance.json')
    assert unresolved['source_conditions']==[r for r in tsv(PJOB/'data/editorial/issue-scopes.tsv') if r['relation']=='unresolved-source-condition']
    assert len(unresolved['source_conditions'])==59
    writej('build/input-locks.verified.json',{'task_id':TASK,'groups':groups,'locks':list(locks.values()),'note':'核锁不是逐篇文学阅读；直接阅读范围另记。'})
    writej('build/batch-scope-readback.json',{'batches':batch_reading})
    writej('build/limited-input-qa.json',{'valid':True,'task_id':TASK,'pipeline_sha256':PIPE,'groups':groups,'distinct_input_files':len(locks),'old_accepted_batch_chains':182,'old_receipts':546,'patch_records':[403,433],'patch_applications':[391,421],'changed_paragraphs':30,'unchanged_paragraph_records':len(bp)-30,'changed_scopes':29,'unchanged_governed_scopes':2064,'scope_dispositions':dict(counts),'unresolved_relations':59,'baseline_physical_lines':126983,'generated_records':126984,'readback_batches':182,'quote_differences':8,'dr_consumed':True,'dr_delivery_correct_hash':delivery['sha256'],'formal_installation':False,'full_successor_acceptance_run':False})
    print('有限输入核验通过；182批继承范围已逐批对应；未运行安装。',flush=True)

if __name__=='__main__': main()
