"""Bounded independent M1 C verification; original pipeline, job-local outputs only."""
import csv
import hashlib
import io
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path('.')
JOB = Path(__file__).resolve().parents[1]
PROD = REPO / 'build/cli-construction/m3-local-three-m1-producer-20261006-ad/job-01'
BASE = 'data/alignment/carryover/m3-local-three-20261006'
SANDBOX = JOB / 'build/validation-root'
sys.path.insert(0, str(REPO))
from scripts import novel_pipeline as p

def readj(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def out(rel):
    path = (JOB / rel).resolve()
    path.relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

def writej(rel, value):
    out(rel).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def changes(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'frozen'
    assert not (JOB / 'build/independent-verification.json').exists(), 'completed audit must not be rerun'
    event = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert event == {'type': 'thread.started', 'thread_id': '01a110b5-7d60-78e0-b98b-b51109b6b92c'}
    writej('build/identity.json', event)
    assert sha(PROD / 'handoff-locks.json') == 'C6C24DC8BB5CD0D87990FBB14CCDC2639D200B096F82F31CB8EC6E1C52F22330'
    handoff = readj(PROD / 'handoff-locks.json')
    locks = []
    for key, root in [('input_locks', REPO), ('output_locks', PROD)]:
        for record in handoff[key]:
            path = root / record['path']
            assert sha(path) == record['sha256'], str(path)
            assert path.stat().st_size == record['bytes'], str(path)
            locks.append({'path': path.relative_to(REPO).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size, 'kind': key})
    for rel in ['handoff-locks.json']:
        path = PROD / rel
        locks.append({'path': path.relative_to(REPO).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size, 'kind': 'direct'})
    assert len(handoff['input_locks']) == 776 and len(handoff['output_locks']) == 756
    writej('build/review-input-locks.json', {'input_path_base': str(REPO), 'files': locks, 'reading_limit': 'hash verification is not literary reading'})
    print('All 776 P inputs and 756 outputs match final handoff.', flush=True)
    assert sha(REPO / 'scripts/novel_pipeline.py') == 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A'
    index = readj(PROD / BASE / 'batch-index.json')['batches']
    exact = readj(PROD / BASE / 'exact-diff.json')
    original = rows(REPO / 'data/alignment/zh-review.tsv')
    before_rows = {r['scope_id']: r for r in original}
    after_rows = {r['scope_id']: r for r in [json.loads(s) for s in (PROD / BASE / 'governed-scope-payloads.jsonl').read_text(encoding='utf-8').splitlines()]}
    registry = {r['receipt_id']: r for r in rows(REPO / 'data/governance/task-receipts.tsv')}
    inherited = rows(PROD / BASE / 'accepted-receipts.tsv')
    assert len(inherited) == 546 and all(registry[r['receipt_id']] == r for r in inherited)
    old_report = p.validate_task_receipts(PROD / BASE / 'accepted-receipts.tsv')
    assert old_report['valid'] and old_report['accepted_chains'] == 182, old_report['errors']
    assert all(f'RCP-20261006-{i:04d}' not in registry for i in list(range(1001,1183))+list(range(2001,2183))+list(range(3001,3183)))
    before_patch = readj(REPO / 'data/editorial/patches.json')
    after_patch = readj(PROD / 'data/editorial/patches.json')
    assert {k:v for k,v in before_patch.items() if k!='patches'} == {k:v for k,v in after_patch.items() if k!='patches'}
    assert len(before_patch['patches']) == 400 and len(after_patch['patches']) == 403
    assert after_patch['patches'][:400] == before_patch['patches']
    added = after_patch['patches'][400:]
    assert [(r['source_line'],r['expected'],r['replacement']) for r in added] == [(9017,'化身后期','化神后期'),(17889,'化身中期','化神中期'),(18517,'婴便期','婴变期')]
    for rel in ['data/editorial/issues.tsv','data/editorial/issue-scopes.tsv']:
        a,b = (REPO/rel).read_bytes(),(PROD/rel).read_bytes()
        assert b.startswith(a) and len(rows(PROD/rel))-len(rows(REPO/rel)) == 3
    assert (REPO/'data/editorial/typo-candidates.tsv').read_bytes() == (PROD/'data/editorial/typo-candidates.tsv').read_bytes()
    old_links = rows(REPO/'data/editorial/issue-scopes.tsv')
    new_links = rows(PROD/'data/editorial/issue-scopes.tsv')
    unresolved_links = [r for r in old_links if r['relation']=='unresolved-source-condition']
    assert unresolved_links == [r for r in new_links if r['relation']=='unresolved-source-condition']
    config = p.load_config()
    p.validate_baseline_manifest(config)
    _,_,lines,_ = p.read_and_validate_baseline(config)
    baseline_hash = sha(REPO / '仙逆.txt')
    assert after_patch['baseline_sha256'] == baseline_hash
    records0,log0 = p.apply_patches(lines,config)
    corpus0 = p.segment_corpus(records0,lines,config)
    critical0 = ('\r\n'.join(q.text for q in records0)+'\r\n').encode('utf-8')
    assert critical0 == (REPO/'build/zh-critical.txt').read_bytes()
    assert p.sha256_bytes(critical0) == exact['critical_before']
    scope0 = {s['scope_id']:s for s in p.chinese_alignment_scopes(corpus0)}
    batches = p.chinese_alignment_batches(corpus0)
    assert len(batches)==len(index)==182 and len(before_rows)==len(after_rows)==2093
    assert list(before_rows)==list(after_rows)
    for sid,s in scope0.items():
        assert all(before_rows[sid][k]==v for k,v in s.items())
    batch_checks=[]
    for batch,entry in zip(batches,index):
        bid=batch['batch_id']
        assert entry['batch_id']==bid and entry['ordinal']==len(batch_checks)+1
        mapping=readj(PROD/entry['inheritance_path'])
        chain=mapping['prior_accepted_chain']
        assert all(registry[r['receipt_id']]==r for r in chain)
        assert len({r['task_id'] for r in chain})==3
        assert mapping['scope_ids']==batch['scope_ids']
        for sid in batch['scope_ids']:
            assert [before_rows[sid][k] for k in ['producer_receipt_id','review_receipt_id','adjudication_receipt_id']] == [r['receipt_id'] for r in chain]
            assert before_rows[sid]['dossier_path']==chain[0]['output_path']
        subject=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],before_rows)
        assert subject==mapping['prior_batch_subject_sha256']
        kwargs=dict(producer_receipt_id=chain[0]['receipt_id'],review_receipt_id=chain[1]['receipt_id'],adjudication_receipt_id=chain[2]['receipt_id'],dossier_path=chain[0]['output_path'],subject_sha256=subject)
        assert not p.validate_receipt_chain(old_report,stage='M1',scope_id=bid,**kwargs)
        errors=p.validate_m1_alignment_batch_artifacts(corpus0,batch=batch,rows_by_scope=before_rows,receipts=old_report,**kwargs)
        assert not errors,(bid,errors)
        # Full standard validator above recomputes current input; this saved body
        # must have exactly the same canonical hash and therefore contents.
        before_manifest=readj(PROD/mapping['prior_manifest']['path'])
        assert p.canonical_payload_sha256(before_manifest)==sha(PROD/mapping['prior_manifest']['path'])==chain[0]['input_sha256']==mapping['prior_manifest']['sha256']
        batch_checks.append({'batch_id':bid,'old_chain_receipt_ids':[r['receipt_id'] for r in chain],'old_chain_task_ids':[r['task_id'] for r in chain],'old_subject_sha256':subject,'old_current_manifest_sha256':chain[0]['input_sha256'],'old_chain_standard_errors':errors})
        if len(batch_checks)%40==0: print('Validated prior accepted batches:',len(batch_checks),flush=True)
    copied=[]
    for rel in list(p.M1_ALIGNMENT_INPUT_PATHS)+[e['producer_path'] for e in index]:
        dst=out('build/validation-root/'+rel)
        dst.write_bytes((PROD/rel).read_bytes())
        copied.append({'path':dst.relative_to(JOB).as_posix(),'source_path':(PROD/rel).relative_to(REPO).as_posix(),'sha256':sha(dst)})
    writej('build/copied-input-locks.json',{'copies':copied,'purpose':'byte-identical P inputs for original standard receipt validation; not C-authored production'})
    p.ROOT=SANDBOX
    records1,log1=p.apply_patches(lines,config)
    corpus1=p.segment_corpus(records1,lines,config)
    critical1=('\r\n'.join(q.text for q in records1)+'\r\n').encode('utf-8')
    assert critical1==(PROD/'build/zh-critical.candidate.txt').read_bytes()
    assert p.sha256_bytes(critical1)==exact['critical_candidate']=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    assert p.chinese_alignment_batches(corpus1)==batches
    assert p.structure_signature(corpus0.volumes,corpus0.units)==p.structure_signature(corpus1.volumes,corpus1.units)
    para0={q.paragraph_id:asdict(q) for q in corpus0.paragraphs+corpus0.paratext_paragraphs}
    para1={q.paragraph_id:asdict(q) for q in corpus1.paragraphs+corpus1.paratext_paragraphs}
    assert list(para0)==list(para1)
    differences=[]
    for pid,a in para0.items():
        b=para1[pid]
        if a==b: continue
        assert changes(a,b)==['critical_sha256','patch_ids','zh_critical']
        assert len(a['zh_critical'])==len(b['zh_critical'])
        delta=[{'unicode_index_zero_based':i,'before':x,'after':y} for i,(x,y) in enumerate(zip(a['zh_critical'],b['zh_critical'])) if x!=y]
        assert len(delta)==1
        differences.append({'paragraph_id':pid,'before':a,'after':b,'character_delta':delta})
    assert differences==exact['paragraphs'] and len(differences)==3
    context=readj(PROD/BASE/'local-context.json')['paragraphs']
    assert len(context)==35 and all(q==para0[q['paragraph_id']] for q in context)
    # Independently compare the generated paragraph witness to the supplied
    # current local manifest, without labelling the full manifest a new read.
    context_ids={q['paragraph_id'] for q in context}
    witnessed=[]
    with (REPO/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            q=json.loads(line)
            if q['paragraph_id'] in context_ids:
                assert q==para0[q['paragraph_id']]
                witnessed.append(q['paragraph_id'])
    assert set(witnessed)==context_ids
    scope1={s['scope_id']:s for s in p.chinese_alignment_scopes(corpus1)}
    changed_scopes=[]
    for sid,r in after_rows.items():
        assert all(r[k]==v for k,v in scope1[sid].items())
        a=p.governed_subject_payload(before_rows[sid],exclude_status=False)
        if a!=r:
            changed_scopes.append(sid)
            assert changes(a,r)==['issue_ids','notes','source_critical_sha256']
            assert r['notes'].startswith(a['notes'])
            assert r['issue_ids'].startswith(a['issue_ids'])
    assert changed_scopes==['SU-000169','SU-000289','SU-000298']
    unresolvable=[sid for sid,r in before_rows.items() if r['review_status']=='unresolvable']
    assert len(unresolvable)==57
    assert all(p.governed_subject_payload(before_rows[s],exclude_status=False)==after_rows[s] for s in unresolvable)
    p_receipts=rows(PROD/BASE/'producer-receipts.candidate.tsv')
    pr_report=p.validate_task_receipts(PROD/BASE/'producer-receipts.candidate.tsv')
    assert pr_report['valid'] and pr_report['receipt_count']==182 and pr_report['accepted_chains']==0,pr_report['errors']
    all_scope_deltas=[]
    scope_inheritance=[json.loads(x) for x in (PROD/BASE/'scope-inheritance.jsonl').read_text(encoding='utf-8').splitlines()]
    inherited_by_id={r['scope_id']:r for r in scope_inheritance}
    assert len(inherited_by_id)==2093
    subject_changed=[]
    for batch,entry,check,receipt in zip(batches,index,batch_checks,p_receipts):
        bid=batch['batch_id']
        doc=readj(PROD/entry['producer_path'])
        mapping=readj(PROD/entry['inheritance_path'])
        manifest=p.chinese_alignment_batch_input_manifest(corpus1,batch)
        assert manifest==readj(PROD/entry['manifest_path'])
        assert p.canonical_payload_sha256(manifest)==sha(PROD/entry['manifest_path'])==entry['manifest_sha256']==doc['input_manifest_sha256']==receipt['input_sha256']
        subject=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],after_rows)
        assert subject==entry['subject_sha256']==doc['subject_sha256']==mapping['candidate_batch_subject_sha256']
        if subject!=check['old_subject_sha256']: subject_changed.append(bid)
        assert sha(PROD/entry['producer_path'])==entry['producer_sha256']==receipt['output_sha256']
        assert receipt['receipt_id']==entry['producer_receipt_id']==f"RCP-20261006-{1000+entry['ordinal']:04d}"
        assert receipt['output_path']==entry['producer_path'] and receipt['task_id']==handoff['producer_task_id']
        assert doc['producer_task_id']==handoff['producer_task_id']
        assert doc['inheritance']['mapping_path']==entry['inheritance_path'] and doc['inheritance']['mapping_sha256']==sha(PROD/entry['inheritance_path'])==entry['inheritance_sha256']
        assert mapping['common_reasoning']==doc['inheritance']['common_reasoning']
        assert sha(PROD/mapping['common_reasoning']['path'])==mapping['common_reasoning']['sha256']
        assert not p._required_object_keys(doc,p.M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS,label=bid)
        errors=[]
        records=p._records_by_declared_scope_set(doc['scope_records'],batch['scope_ids'],label=bid,errors=errors)
        assert not errors
        for sid,(_,r) in records.items():
            assert not p._required_object_keys(r,p.M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS,label=sid)
            row=after_rows[sid]
            assert r['scope_subject_sha256']==p.governed_subject_sha256(row,exclude_status=False)
            assert all(r[k]==row[k] for k in ['source_critical_sha256','review_status','notes'])
            assert r['issue_ids']==[x for x in row['issue_ids'].split(';') if x]
            inh=inherited_by_id[sid]
            assert inh['before_scope_subject_sha256']==p.governed_subject_sha256(before_rows[sid],exclude_status=False)
            assert inh['after_scope_subject_sha256']==r['scope_subject_sha256']
            assert inh['changed_payload_fields']==changes(p.governed_subject_payload(before_rows[sid],exclude_status=False),row)
            for fld in ['producer_receipt_id','review_receipt_id','adjudication_receipt_id','dossier_path']:
                assert inh['inherited_'+fld]==before_rows[sid][fld]
        assert mapping['scope_inheritance']==[inherited_by_id[sid] for sid in batch['scope_ids']]
        old_manifest=readj(PROD/mapping['prior_manifest']['path'])
        local_delta=[]
        assert len(old_manifest['scope_inputs'])==len(manifest['scope_inputs'])
        for a,b in zip(old_manifest['scope_inputs'],manifest['scope_inputs']):
            fields=changes(a,b)
            if fields:
                delta={'scope_id':a['scope_id'],'changed_fields':fields,'before':{k:a[k] for k in fields},'after':{k:b[k] for k in fields}}
                local_delta.append(delta)
                all_scope_deltas.append({'batch_id':bid,**delta})
        assert local_delta==mapping['scope_inputs_delta']
        assert old_manifest['locked_inputs']==exact['global_inputs_before']==mapping['global_inputs_before']
        assert manifest['locked_inputs']==exact['global_inputs_after']==mapping['global_inputs_after']
        assert changes(old_manifest,manifest)==(['locked_inputs','scope_inputs'] if local_delta else ['locked_inputs'])
        check.update(candidate_manifest_sha256=entry['manifest_sha256'],candidate_subject_sha256=subject,producer_output_sha256=entry['producer_sha256'],producer_receipt_id=entry['producer_receipt_id'],scope_count=len(records),changed_scope_ids=entry['changed_scope_ids'],scope_inputs_delta_count=len(local_delta))
        assert entry['scope_count']==len(records) and entry['changed_scope_ids']==[s for s in batch['scope_ids'] if s in changed_scopes]
        if entry['ordinal']%40==0: print('Validated candidate batches:',entry['ordinal'],flush=True)
    assert all_scope_deltas==exact['scope_input_deltas'] and len(all_scope_deltas)==9
    assert subject_changed==exact['changed_batch_subjects']
    new_log=[q for q in log1 if q['patch_id'] in {r['patch_id'] for r in added}]
    assert len(new_log)==3 and all(q['applied_occurrences']==1 for q in new_log)
    assert len(log0)==388 and len(log1)==391
    for lock in locks: assert sha(REPO/lock['path'])==lock['sha256'],lock['path']
    writej('build/batch-verification.json',{'batches':batch_checks})
    writej('build/local-diff-verified.json',{'paragraphs':differences,'context_paragraph_ids':witnessed,'new_patch_results':new_log})
    writej('build/independent-verification.json',{
        'counter_task_id':event['thread_id'],'producer_task_id':handoff['producer_task_id'],
        'pipeline_sha256':sha(REPO/'scripts/novel_pipeline.py'),'valid_bounded_checks':True,'errors':[],
        'input_locks_verified':776,'output_locks_verified':756,'baseline_sha256':baseline_hash,
        'critical_before':p.sha256_bytes(critical0),'critical_candidate':p.sha256_bytes(critical1),
        'old_accepted_chain_count':182,'old_receipt_count':546,'candidate_batch_count':182,
        'scope_count':2093,'unchanged_governed_scopes':2090,'changed_scope_ids':changed_scopes,
        'unchanged_paragraph_records':len(para0)-3,'changed_paragraph_count':3,'context_witness_count':len(witnessed),
        'unchanged_structure_and_batching':True,'unresolvable_preserved':57,'unresolved_source_relations_preserved':len(unresolved_links),
        'scope_manifest_differences':[{'batch_id':q['batch_id'],'scope_id':q['scope_id'],'changed_fields':q['changed_fields']} for q in all_scope_deltas],
        'producer_receipts_valid':pr_report['valid'],'candidate_accepted_chains':0,
        'original_functions_used':['validate_baseline_manifest','read_and_validate_baseline','apply_patches/validate_patch_ledger','segment_corpus','chinese_alignment_scopes','chinese_alignment_batches','structure_signature','validate_task_receipts','validate_receipt_chain (existing chains)','validate_m1_alignment_batch_artifacts (existing chains)','chinese_alignment_batch_input_manifest','chinese_alignment_batch_subject_sha256','governed_subject_payload/sha256','_required_object_keys','_records_by_declared_scope_set'],
        'not_executed':['new complete P/C/A validation (A absent)','validate_chinese_alignment final acceptance','m1-assemble','whole-project entry','M2/M3 checks','formal transaction'],
        'root_and_producer_locked_inputs_unchanged':True,
    })
    print('Independent bounded checks complete; no formal acceptance or transaction.',flush=True)

if __name__=='__main__':
    main()
