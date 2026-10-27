"""本次C只读复核锁P；只写本job核验报告，不生成或修改P载荷。"""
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
PJOB = ROOT / 'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
BASE = 'data/alignment/carryover/m3-thirty-20261011'
TASK = '01a129bc-51d6-7152-88eb-afe2c47d9e57'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def writej(rel, doc):
    assert not (JOB/'handoff-locks.json').exists(), '本C已冻结'
    path = (JOB/rel).resolve()
    path.relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')

def canonical(doc):
    return json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

def fields(a, b):
    return sorted(k for k in set(a)|set(b) if a.get(k) != b.get(k))

def main():
    assert not (JOB/'handoff-locks.json').exists()
    first = (JOB/'stdout.jsonl').open(encoding='utf-8').readline().rstrip('\r\n')
    event = json.loads(first)
    assert event == {'type':'thread.started','thread_id':TASK}
    assert sha(PJOB/'handoff-locks.json') == '5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786'
    h = readj(PJOB/'handoff-locks.json')
    assert TASK != h['task_id']
    input_locks = []
    for base, entries, group in [(ROOT,h['input_locks'],'P输入'),(PJOB,h['output_locks'],'P输出')]:
        for e in entries:
            f = base/e['path']
            assert sha(f) == e['sha256'], str(f)
            if 'bytes' in e:
                assert f.stat().st_size == e['bytes'], str(f)
            input_locks.append({'path':f.relative_to(ROOT).as_posix(),'sha256':e['sha256'],'bytes':f.stat().st_size,'group':group})
    input_locks.append({'path':(PJOB/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(PJOB/'handoff-locks.json'),'bytes':(PJOB/'handoff-locks.json').stat().st_size,'group':'受审P总锁'})
    assert sha(ROOT/'scripts/novel_pipeline.py') == 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A'
    print('P输入输出锁相符',len(h['input_locks']),len(h['output_locks']),flush=True)
    lineage = readj(PJOB/BASE/'source-patch-lineage.inherited.json')['patches']
    exact = readj(PJOB/BASE/'exact-diff.json')
    ix = readj(PJOB/BASE/'batch-index.json')['batches']
    oldrows = {r['scope_id']:r for r in tsv(ROOT/'data/alignment/zh-review.tsv')}
    inherited = tsv(PJOB/BASE/'accepted-receipts.inherited.tsv')
    registry = {r['receipt_id']:r for r in tsv(ROOT/'data/governance/task-receipts.tsv')}
    assert len(inherited)==546 and all(registry[r['receipt_id']]==r for r in inherited)
    oldreceipts = p.validate_task_receipts()
    assert oldreceipts['valid'],oldreceipts['errors']
    config = p.load_config()
    p.validate_baseline_manifest(config)
    _,_,lines,stats = p.read_and_validate_baseline(config)
    before_records,before_log = p.apply_patches(lines,config)
    before = p.segment_corpus(before_records,lines,config)
    before_bytes = ('\r\n'.join(r.text for r in before_records)+'\r\n').encode('utf-8')
    assert p.sha256_bytes(before_bytes)==exact['critical_before']==sha(ROOT/'build/zh-critical.txt')
    batches = p.chinese_alignment_batches(before)
    before_scopes = {r['scope_id']:r for r in p.chinese_alignment_scopes(before)}
    assert len(batches)==182 and len(oldrows)==2093
    before_manifests = {}
    for batch,idx in zip(batches,ix):
        bid = batch['batch_id']
        assert bid==idx['batch_id']
        mapping = readj(PJOB/idx['inheritance_path'])
        chain = mapping['prior_accepted_chain']
        assert all(registry[r['receipt_id']]==r for r in chain)
        subj=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],oldrows)
        kw=dict(producer_receipt_id=chain[0]['receipt_id'],review_receipt_id=chain[1]['receipt_id'],adjudication_receipt_id=chain[2]['receipt_id'],dossier_path=chain[0]['output_path'],subject_sha256=subj)
        assert not p.validate_receipt_chain(oldreceipts,stage='M1',scope_id=bid,**kw)
        assert not p.validate_m1_alignment_batch_artifacts(before,batch=batch,rows_by_scope=oldrows,receipts=oldreceipts,**kw)
        m=p.chinese_alignment_batch_input_manifest(before,batch)
        assert canonical(m)==(PJOB/mapping['prior_manifest']['path']).read_bytes()
        assert subj==mapping['prior_batch_subject_sha256']
        before_manifests[bid]=m
    print('旧182批546收据链及前态manifest有效',flush=True)
    oldpatch=readj(ROOT/'data/editorial/patches.json')
    newpatch=readj(PJOB/'data/editorial/patches.json')
    assert newpatch['patches'][:len(oldpatch['patches'])]==oldpatch['patches']
    assert len(oldpatch['patches'])==403 and len(newpatch['patches'])==433
    assert newpatch['patches'][403:]==[x['candidate_patch_record'] for x in lineage]
    assert {k:v for k,v in oldpatch.items() if k!='patches'}=={k:v for k,v in newpatch.items() if k!='patches'}
    for rel in ['data/editorial/issues.tsv','data/editorial/issue-scopes.tsv']:
        assert (PJOB/rel).read_bytes().startswith((ROOT/rel).read_bytes())
        assert len(tsv(PJOB/rel))-len(tsv(ROOT/rel))==30
    assert (PJOB/'data/editorial/typo-candidates.tsv').read_bytes()==(ROOT/'data/editorial/typo-candidates.tsv').read_bytes()
    # 仅将模块读取根切到锁P；以下所用原函数无写入行为，报告仍仅写本C job。
    p.ROOT=PJOB
    p.validate_patch_ledger(newpatch,config)
    after_records,after_log=p.apply_patches(lines,config)
    after=p.segment_corpus(after_records,lines,config)
    after_bytes=('\r\n'.join(r.text for r in after_records)+'\r\n').encode('utf-8')
    assert after_bytes==(PJOB/'build/zh-critical.txt').read_bytes()
    assert p.sha256_bytes(after_bytes)==exact['critical_candidate']=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A'
    assert p.chinese_alignment_batches(after)==batches
    assert p.structure_signature(before.volumes,before.units)==p.structure_signature(after.volumes,after.units)
    assert [asdict(v) for v in before.volumes]==[asdict(v) for v in after.volumes]
    assert len(before_records)==len(after_records)==126984 and stats['physical_lines']==126983
    changed_lines=[]
    for a,b in zip(before_records,after_records):
        assert a.source_line==b.source_line and a.raw==b.raw
        if a.text!=b.text: changed_lines.append(a.source_line)
    assert changed_lines==exact['changed_physical_source_lines']
    bp={q.paragraph_id:asdict(q) for q in before.paragraphs+before.paratext_paragraphs}
    ap={q.paragraph_id:asdict(q) for q in after.paragraphs+after.paratext_paragraphs}
    assert list(bp)==list(ap)
    actual_changes={k for k in bp if bp[k]!=ap[k]}
    assert actual_changes=={x['stable_paragraph_id'] for x in lineage}
    newids={x['patch_id'] for x in lineage}
    applied=[x for x in after_log if x['patch_id'] in newids]
    assert len(applied)==30 and {x['patch_id'] for x in applied}==newids
    deltas=[]
    for entry,delta in zip(lineage,exact['paragraphs']):
        pid=entry['stable_paragraph_id']; a=bp[pid]; b=ap[pid]; q=entry['candidate_patch_record']
        assert delta['before']==a and delta['after']==b and delta['patch_id']==q['patch_id']
        assert fields(a,b)==['critical_sha256','patch_ids','zh_critical']
        assert lines[entry['baseline_source_line']-1]==entry['full_baseline_line']==a['zh_diplomatic']
        assert a['zh_critical']==entry['old_critical_line'] and b['zh_critical']==entry['new_critical_line']
        for textkey,hashkey in [('full_baseline_line','full_baseline_line_sha256_utf8_without_eol'),('old_critical_line','old_critical_line_sha256_utf8_without_eol'),('new_critical_line','new_critical_line_sha256_utf8_without_eol')]:
            assert p.sha256_text(entry[textkey])==entry[hashkey]
        d=delta['character_delta']; start=d['start_codepoint_0']; end=d['old_end_exclusive']
        assert a['zh_critical'][start:end]==d['old']
        assert a['zh_critical'][:start]+d['new']+a['zh_critical'][end:]==b['zh_critical']
        assert b['patch_ids']==[q['patch_id']] and not a['patch_ids']
        assert len({entry[k] for k in ['producer_task_id','counter_task_id','adjudicator_task_id']})==3
        for pref in ['proposal','anchor','counter_review','adjudication']:
            assert sha(ROOT/entry[pref+'_path'])==entry[pref+'_sha256']
        # 原提案与原锚全文在相应锁件内存在，不能用后继摘要冒充原件。
        def contains(doc,needle):
            if doc==needle: return True
            return any(contains(v,needle) for v in doc.values()) if isinstance(doc,dict) else any(contains(v,needle) for v in doc) if isinstance(doc,list) else False
        original=entry['original_producer_proposal_record']
        if entry['package']=='canglong-three':
            raw=entry['p_anchor_record']
            mapped={'patch_id':raw['proposal_id'],'issue_id':'ISSUE-JOB02-CANGLONG-'+raw['proposal_id'].rsplit('-',1)[-1],
                    'status':'proposed','kind':raw['kind'],'source_line':raw['baseline_source_line'],
                    'expected':raw['old'],'replacement':raw['new'],'expected_occurrences':raw['expected_occurrences_in_anchor'],
                    'reason':raw['reason'],'depends_on':[]}
            assert contains(readj(ROOT/entry['proposal_path']),raw)
            assert mapped==original
        else:
            assert contains(readj(ROOT/entry['proposal_path']),original)
        assert {k:v for k,v in original.items() if k not in {'status','reason'}}=={k:v for k,v in q.items() if k not in {'status','reason'}}
        assert contains(readj(ROOT/entry['anchor_path']),entry['p_anchor_record'])
        deltas.append({'paragraph_id':pid,'patch_id':q['patch_id'],'source_line':q['source_line'],'delta':d,'package':entry['package']})
    for pid in exact['preserved_specific_paragraph_ids']: assert bp[pid]==ap[pid]
    for file,values in [('paragraphs.jsonl',after.paragraphs),('source-units.jsonl',after.units),('volumes.jsonl',after.volumes),('paratext.jsonl',after.paratext_paragraphs)]:
        assert [json.loads(s) for s in (PJOB/'build/manifests'/file).read_text('utf-8').splitlines()]==[asdict(v) for v in values]
    assert [json.loads(s) for s in (PJOB/'build/manifests/patch-log.jsonl').read_text('utf-8').splitlines()]==after_log
    scopes={r['scope_id']:r for r in p.chinese_alignment_scopes(after)}
    rows={r['scope_id']:r for r in map(json.loads,(PJOB/BASE/'governed-scope-payloads.jsonl').read_text('utf-8').splitlines())}
    changed_scope_ids={x['stable_source_unit_id'] for x in lineage}
    assert len(changed_scope_ids)==29
    for sid,row in rows.items():
        assert all(row[k]==v for k,v in scopes[sid].items())
        old=p.governed_subject_payload(oldrows[sid],exclude_status=False)
        if sid not in changed_scope_ids: assert row==old
        else:
            assert fields(old,row)==['issue_ids','notes','source_critical_sha256']
            assert row['notes'].startswith(old['notes'])
            assert row['issue_ids'].split(';')==[x for x in old['issue_ids'].split(';') if x]+[e['issue_id'] for e in lineage if e['stable_source_unit_id']==sid]
    unresolved=readj(PJOB/BASE/'unresolvable-inheritance.json')
    assert Counter(r['review_status'] for r in rows.values())=={'approved':2036,'unresolvable':57}
    assert rows['SU-001103']['review_status']=='unresolvable' and 'ISSUE-TITLE-0001' in rows['SU-001103']['issue_ids'].split(';')
    assert unresolved['source_conditions']==[r for r in tsv(PJOB/'data/editorial/issue-scopes.tsv') if r['relation']=='unresolved-source-condition']
    assert len(unresolved['source_conditions'])==59
    differences=[]; batch_checks=[]; changed_batches=[]; neighbors=[]
    for batch,idx in zip(batches,ix):
        bid=batch['batch_id']; sids=batch['scope_ids']; prod=readj(PJOB/idx['producer_path']); mapping=readj(PJOB/idx['inheritance_path'])
        assert not p._required_object_keys(prod,p.M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS,label=bid)
        m=p.chinese_alignment_batch_input_manifest(after,batch)
        assert canonical(m)==(PJOB/idx['manifest_path']).read_bytes()
        assert p.canonical_payload_sha256(m)==idx['manifest_sha256']==prod['input_manifest_sha256']
        subject=p.chinese_alignment_batch_subject_sha256(sids,rows)
        assert subject==idx['subject_sha256']==prod['subject_sha256']==sha(PJOB/idx['subject_path'])
        assert sha(PJOB/idx['producer_path'])==idx['producer_sha256']
        err=[]; records=p._records_by_declared_scope_set(prod['scope_records'],sids,label=bid,errors=err)
        assert not err
        for sid,(_,r) in records.items():
            assert not p._required_object_keys(r,p.M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS,label=sid)
            projected={**scopes[sid],'review_status':r['review_status'],'issue_ids':';'.join(r['issue_ids']),'notes':r['notes']}
            assert projected==rows[sid]
            assert p.governed_subject_sha256(projected,exclude_status=False)==r['scope_subject_sha256']
        for a,b in zip(before_manifests[bid]['scope_inputs'],m['scope_inputs']):
            fs=fields(a,b); sid=a['scope_id']; assert sid==b['scope_id']
            if fs:
                differences.append({'batch_id':bid,'scope_id':sid,'changed_fields':fs,'before':{k:a[k] for k in fs},'after':{k:b[k] for k in fs}})
                if sid not in changed_scope_ids:
                    assert set(fs)<={'previous_scope','following_scope'}; neighbors.append(sid)
        if subject!=mapping['prior_batch_subject_sha256']: changed_batches.append(bid)
        assert mapping['scope_inputs_delta']==[x for x in differences if x['batch_id']==bid]
        assert mapping['scope_ids']==sids
        for ms in mapping['scope_inheritance']:
            sid=ms['scope_id']
            assert ms['before_scope_subject_sha256']==p.governed_subject_sha256(oldrows[sid],exclude_status=False)
            assert ms['candidate_scope_subject_sha256']==p.governed_subject_sha256(rows[sid],exclude_status=False)
            assert ms['changed_payload_fields']==fields(p.governed_subject_payload(oldrows[sid],exclude_status=False),rows[sid])
        batch_checks.append({'batch_id':bid,'scope_count':len(sids),'producer_sha256':idx['producer_sha256'],'input_manifest_sha256':idx['manifest_sha256'],'subject_sha256':subject,'subject_changed':bid in changed_batches,'changed_scope_ids':idx['changed_scope_ids'],'neighbor_only_scope_ids':idx['neighbor_only_scope_ids'],'verified':True})
    assert differences==exact['scope_input_deltas']
    assert neighbors==exact['neighbor_only_scope_ids'] and len(neighbors)==54 and 'V03' in neighbors
    assert changed_batches==exact['changed_batch_subjects'] and len(changed_batches)==26
    assert len(differences)==83
    discrepancy=readj(PJOB/BASE/'old-three-manifest-discrepancy.json')
    rootunits={r['source_unit_id']:r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8').splitlines())}
    actual_discrepancies=[]
    for unit in before.units:
        std=asdict(unit); old=rootunits[unit.source_unit_id]
        if fields(old,std):
            assert fields(old,std)==['critical_sha256']; actual_discrepancies.append(unit.source_unit_id)
    assert actual_discrepancies==[d['scope_id'] for d in discrepancy['discrepancies']]
    for d in discrepancy['discrepancies']:
        sid=d['scope_id']
        assert rootunits[sid]['critical_sha256']==d['root_derived_manifest_value']
        assert before_scopes[sid]['source_critical_sha256']==d['standard_B571_value']==oldrows[sid]['source_critical_sha256']
    assert set(discrepancy['prior_three_patches_already_in_base'])<={q['patch_id'] for q in oldpatch['patches']}
    obs=readj(PJOB/BASE/'projection-observations.json')['reason_exact_byte_differences'][0]
    assert obs['adjudication_exact_reason'] in (ROOT/obs['direct_adjudication_path']).read_text('utf-8')
    actual_quote_diff=[{'index_0':i,'adjudication':a,'do':b} for i,(a,b) in enumerate(zip(obs['adjudication_exact_reason'],obs['do_candidate_reason'])) if a!=b]
    assert actual_quote_diff==obs['differing_characters'] and len(actual_quote_diff)==8
    assert obs['adjudication_exact_reason'].translate(str.maketrans({'“':'‘','”':'’'}))==obs['do_candidate_reason']
    assert lineage[28]['candidate_patch_record']['reason']==obs['do_candidate_reason']
    pcheck=p.validate_task_receipts(PJOB/BASE/'producer-receipts.candidate.tsv')
    assert pcheck['valid'] and pcheck['receipt_count']==182 and pcheck['accepted_chains']==0
    for e in input_locks: assert sha(ROOT/e['path'])==e['sha256']
    writej(BASE+'/identity.counter.json',{'task_id':TASK,'source':'本job首thread.started','event':event,'event_text_sha256':p.sha256_text(first),'environment_identity_used':False})
    writej(BASE+'/input-locks.counter.json',{'repository_root':str(ROOT),'producer_output_root':str(PJOB),'input_paths':'本清单所有路径均相对仓库根；P内归档路径另按Pjob映射','locks':input_locks,'literary_reading_not_inferred_from_hashes':True})
    writej('build/batch-verification.json',{'batches':batch_checks})
    writej('build/local-diff-verified.json',{'paragraphs':deltas,'neighbors':neighbors,'changed_batch_ids':changed_batches,'preserved_paragraphs':exact['preserved_specific_paragraph_ids']})
    report={'task_id':TASK,'valid':True,'verification_kind':'有限后继只读核验，不是完整M1接受QA','pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'producer_input_locks':len(h['input_locks']),'producer_output_locks':len(h['output_locks']),'old_accepted_batches':182,'old_receipts':546,'candidate_producers':182,'candidate_accepted_chains':0,'patch_records_before':403,'patch_records_after':433,'applied_before':len(before_log),'applied_after':len(after_log),'new_patch_applications':30,'changed_paragraphs':30,'unchanged_paragraph_records':len(bp)-30,'changed_source_units':29,'scope_count':2093,'unchanged_governed_scopes':2064,'neighbor_only_scopes':54,'scope_input_changes':83,'changed_batch_subjects':26,'unchanged_batch_subjects':156,'changed_manifests':182,'approved_scopes':2036,'unresolvable_scopes':57,'old_unresolved_relations':59,'physical_baseline_lines':stats['physical_lines'],'generated_records':len(after_records),'critical_before':p.sha256_bytes(before_bytes),'critical_candidate':p.sha256_bytes(after_bytes),'quote_style_differences':8,'old_three_discrepancies':actual_discrepancies,'new_patch_count_from_old_discrepancy':0,'dr_consumed':False,'formal_installation':False,'validator_modified':False,'write_scope':str(JOB),'standard_functions':['validate_baseline_manifest','read_and_validate_baseline','validate_patch_ledger','apply_patches','segment_corpus','chinese_alignment_scopes','chinese_alignment_batches','chinese_alignment_batch_input_manifest','chinese_alignment_batch_subject_sha256','governed_subject_payload','governed_subject_sha256','validate_task_receipts','validate_receipt_chain（旧链）','validate_m1_alignment_batch_artifacts（旧链）']}
    writej('build/independent-verification.json',report)
    print(json.dumps(report,ensure_ascii=False),flush=True)

if __name__=='__main__': main()
