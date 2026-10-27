"""Read-only targeted checks for C5011; writes evidence only within this job."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[3]
FJ = ROOT / 'build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01'
FF = ROOT / 'build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01'
FI = ROOT / 'build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01'
FH = ROOT / 'build/cli-construction/m2-d9a4-three-sentences-counter-20261011-fh/job-01'
NEW = 'data/nomenclature/discovery/m2-d9a4-completion-state-20261011'
OLD = 'data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def canonical(v): return sha(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def ref(p): return {'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p.read_bytes()), 'bytes': p.stat().st_size}
def write(p, v):
    assert p.resolve().is_relative_to(JOB)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
def tree(p):
    return [{'path':x.relative_to(p).as_posix(),'sha256':sha(x.read_bytes()),'bytes':x.stat().st_size}
            for x in sorted(p.rglob('*'), key=lambda x:x.relative_to(p).as_posix().casefold()) if x.is_file()]
def tsv(p): return list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig')),delimiter='\t'))

def main():
    p = read(ROOT / (NEW+'.producer.json'))
    a = read(ROOT / (OLD+'.adjudication.json'))
    c = read(ROOT / (OLD+'.counter-review.json'))
    report = {'schema_version':2,'kind':'targeted-mechanical-evidence; not literary acceptance','exceptions':[]}
    for suffix, expected in {
        '.producer.json':'4E9F8FC9FC8E84598B374B2F72E5F983DA36A6A94F0D71C7B2646D6AA59C51C2',
        '.producer.md':'6BBEF927B31B6E12DAE7AFF37472EC2680330855F7E498EE5634670DCB77CBAF',
    }.items(): assert sha((ROOT/(NEW+suffix)).read_bytes()) == expected
    prior_hashes = {
        '.producer.json':'6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6',
        '.producer.md':'9232D16DA5B1A2EB95DC58D98F75EE596DED425405C935738C6893F2FCB582C8',
        '.counter-review.json':'C6F197FAE235483018103286FC0D739B500FF5CA03003BAC2DE41114DF573BF3',
        '.counter-review.md':'C647563E68F71923B2C378BD5A2165AAE37C39F8869D92F929D4847647B347A4',
        '.adjudication.json':'F790EF7FA7852DDCB1A8B33708119A1D2B3D9C76DA5076D0B58E4FA3C957AABE',
        '.adjudication.md':'7DF717B5FE99B268BFAAC982D2C75FB2D121F490C55AAA798EB10CF3FDC00D80'}
    for suffix,h in prior_hashes.items(): assert sha((ROOT/(OLD+suffix)).read_bytes()) == h
    report['primary_locks_match'] = True
    inp=read(FJ/'build/input-locks.json')
    mismatches=[]
    for x in inp['locked_inputs']:
        actual=sha((ROOT/x['path']).read_bytes())
        if actual!=x['sha256']: mismatches.append({'path':x['path'],'locked':x['sha256'],'observed':actual})
    report['producer_input_lock_check']={'count':len(inp['locked_inputs']),'mismatches':mismatches}
    for label, job in [('FJ',FJ),('FF',FF)]:
        locks=read(job/'build/output-locks.json'); files=tree(job/'build/candidate-root')
        assert files == locks['files']
        assert canonical(files) == locks['candidate_tree_sha256']
        report[label+'_candidate']={'file_count':len(files),'tree_sha256':canonical(files),'all_files_match':True}
    oldtree={x['path']:x for x in tree(FF/'build/candidate-root')}
    newtree={x['path']:x for x in tree(FJ/'build/candidate-root')}
    changed=[k for k in oldtree if oldtree[k]!=newtree[k]]
    assert sorted(changed)==['nomenclature/manifest.json','task-receipts.tsv']
    report['candidate_delta']={'changed_paths':changed,'unchanged_files':66}
    before=read(FF/'build/candidate-root/nomenclature/manifest.json')
    after=read(FJ/'build/candidate-root/nomenclature/manifest.json')
    assert before['chinese_research_complete'] is False and after['chinese_research_complete'] is True
    test=dict(after);test['chinese_research_complete']=False
    assert before==test and after['english_naming_complete'] is False
    report['manifest_delta']={'chinese_research_complete':[False,True],'english_naming_complete':False,'other_fields_unchanged':True}
    oldreg=tsv(FF/'build/candidate-root/task-receipts.tsv');newreg=tsv(FJ/'build/candidate-root/task-receipts.tsv')
    assert len(newreg)==3396 and len(newreg)==len(oldreg)+2
    changes=[]
    for i,row in enumerate(oldreg):
        cur=newreg[i]; changed_fields=[k for k in row if row[k]!=cur[k]]
        if changed_fields:
            assert row['receipt_id']=='RCP-20261011-5007' and set(changed_fields)=={'status','notes'}
            changes.append({'receipt_id':row['receipt_id'],'fields':changed_fields})
    for job,row,num in [(FH,newreg[-2],'5008'),(FI,newreg[-1],'5009')]:
        original=read(job/'build/receipt-candidate.json')['row']
        assert original['receipt_id']==f'RCP-20261011-{num}'
        assert all(row[k]==v for k,v in original.items() if k not in {'status','notes'})
        assert row['status']=='superseded' and row['notes']=='FI文学接受继续有效；完成态后继另锁subject。'
    byid={x['receipt_id']:x for x in newreg}
    for num in ['5007','5008','5009']:
        assert byid[f'RCP-20261011-{num}']['status']=='superseded'
    for num in ['5010','5011','5012']: assert f'RCP-20261011-{num}' not in byid
    for num in ['4001','4002','4003']: assert byid[f'RCP-20261007-{num}']['status']=='stale'
    report['registry']={'rows':len(newreg),'existing_changes':changes,'appended_real_receipts':['RCP-20261011-5008','RCP-20261011-5009'],'future_receipts_absent':True,'historical_fields_preserved':True,'closed_attempts_preserved':True}
    rows=read(FI/'build/governance-119-adjudication.json')['rows']
    current={name:tsv(FJ/'build/candidate-root/nomenclature'/name) for name in ['chinese-origins.tsv','name-analysis.tsv']}
    for row in rows:
        actual=current[row['table']][row['line_1based']-2]
        assert actual==row['current_exact_row'], row['id']
        assert canonical(actual)==row['current_row_sha256'], row['id']
    report['governance_119']={'full_rows':len(rows),'counts':dict(Counter(x['table'] for x in rows)),'field_differences':0,'line_positions_match':True,'canonical_row_hashes_match':True}
    screening=read(FJ/'build/candidate-root/nomenclature/input-dispositions.json')
    groups={g['group_id']:g for g in screening['dispositions']}
    assert len(a['group_adjudications'])==len(c['group_reviews'])==1566
    for ar,cr in zip(a['group_adjudications'],c['group_reviews'],strict=True):
        assert all(ar[k]==cr[k] for k in ['group_id','record_sha256','checked_input_ids'])
        assert canonical(groups[ar['group_id']])==ar['record_sha256'],ar['group_id']
        assert set(ar['checked_input_ids'])<=set(groups[ar['group_id']]['input_ids'])
    report['groups']={'control_count':1566,'current_hashes_and_FH_FI_checked_sets_match':True,'basis_counts':dict(Counter(x['adjudication_basis_key'] for x in a['group_adjudications'])),'screening_groups':len(groups)}
    effective=read(FI/'build/inherited-effective-values.json')
    assert sha((FI/'build/inherited-effective-values.json').read_bytes())==a['inherited_effective_values']['sha256']
    assert sha((FI/'build/governance-119-adjudication.json').read_bytes())==a['governance_119_adjudication']['sha256']
    items=tsv(FJ/'build/candidate-root/nomenclature/items.tsv')
    item_map={x['item_id']:x for x in items}
    sections=effective['sections']
    for rec in sections['changed_notes_adjudications']['FE_records']:
        assert item_map[rec['item_id']]['notes']==rec['current_exact_notes']
    for rec in a['repair_adjudications']:
        assert items[rec['line_1based']-2]==rec['current_exact_row']
        assert canonical(rec['current_exact_row'])==rec['current_row_sha256']
        assert groups[rec['group_id']]==rec['current_exact_group']
    for section,table,key in [('origin_successor_adjudications','chinese-origins.tsv','claim_id'),('name_structure_adjudications','name-analysis.tsv','name_analysis_id'),('form_adjudications','forms.tsv','form_id')]:
        actual_map={x[key]:x for x in tsv(FJ/'build/candidate-root/nomenclature'/table)}
        for rec in sections[section]['FE_records']:
            row=rec['current_exact_row'];assert actual_map[row[key]]==row
    report['effective_value_checks']={'FI_attachment_hashes_match':True,'notes_26_match':True,'origins_8_match':True,'NAME_3_match':True,'FORM_5_match':True,'three_accepted_repair_rows_and_groups_match':True,'unmodified_other_candidate_attachments':'covered by 66 byte-identical files; inherited local judgments not repeated'}
    identities=[]
    for job in [JOB,FJ,FF,FH,FI]:
        first=(job/'stdout.jsonl').read_bytes().splitlines()[0]
        event=json.loads(first);assert event['type']=='thread.started'
        identities.append({'path':(job/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':event,'first_event_sha256':sha(first),'hash_scope':'first event bytes excluding line terminator'})
    assert len({x['event']['thread_id'] for x in identities})==5
    report['identity_evidence']=identities
    report['full_standard_QA_run']=False
    report['subject_calculation_basis']='FJ standard-check exact lock; no independent full subject recomputation claimed'
    write(JOB/'build/targeted-consistency.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
