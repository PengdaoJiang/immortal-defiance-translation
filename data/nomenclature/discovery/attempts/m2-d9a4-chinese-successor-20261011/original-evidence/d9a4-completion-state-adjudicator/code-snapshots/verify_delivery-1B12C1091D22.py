"""Delivery self-check and final lock; this is neither independent review nor final stage QA."""
import json, csv, io, hashlib, re, sys
from pathlib import Path
from collections import Counter

JOB=Path(__file__).resolve().parents[1]
ROOT=JOB.parents[3]
FL=ROOT/'build/cli-construction/m2-d9a4-completion-state-counter-20261011-fl/job-01'
FJ=ROOT/'build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01'
FI=ROOT/'build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01'
FH=ROOT/'build/cli-construction/m2-d9a4-three-sentences-counter-20261011-fh/job-01'
NEW='data/nomenclature/discovery/m2-d9a4-completion-state-20261011'
OLD='data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def canonical(v): return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def tsv(p): return list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig')),delimiter='\t'))
def write(p,v):
    assert p.resolve().is_relative_to(JOB)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def check_ref(r):
    base=JOB if r.get('path_base')=='this-adjudicator-job' else ROOT
    assert sha((base/r['path']).read_bytes())==r['sha256'],r['path']
def main():
    frozen=JOB/'build/output-locks.json'
    if frozen.exists():
        d=read(frozen)
        for r in d['files']: assert sha((JOB/r['path']).read_bytes())==r['sha256'],r['path']
        assert canonical(d['files'])==d['payload_manifest_sha256']
        print('Frozen output bytes verified; no writes.')
        return
    a=read(JOB/(NEW+'.adjudication.json')); p=read(ROOT/(NEW+'.producer.json')); c=read(ROOT/(NEW+'.counter-review.json'))
    receipt=read(JOB/'build/receipt-candidate.json')['row']
    first=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    assert a['task_id']==receipt['task_id']==json.loads(first)['thread_id']
    assert a['identity_source']['first_event_sha256']==sha(first)
    assert re.fullmatch('[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',a['task_id'])
    assert len({a['task_id'],p['task_id'],c['task_id']})==3
    assert receipt['input_sha256']==a['review_output_sha256']==sha((ROOT/(NEW+'.counter-review.json')).read_bytes())
    assert c['producer_output_sha256']==a['producer_output_sha256']==sha((ROOT/(NEW+'.producer.json')).read_bytes())
    assert receipt['output_sha256']==sha((JOB/receipt['output_path']).read_bytes())
    assert receipt['review_of_receipt_id']=='RCP-20261011-5011' and receipt['receipt_id']=='RCP-20261011-5012'
    assert receipt['status']==a['status']==a['overall_disposition']=='accepted'
    assert receipt['role']=='adjudicator' and receipt['stage']==a['stage']=='M2' and receipt['scope_id']==a['scope_id']=='PROJECT'
    assert set(receipt)==set('receipt_id task_id role stage scope_id input_sha256 output_path output_sha256 review_of_receipt_id context_policy status created_at notes'.split())
    assert a['schema_version']==2 and a['subject_sha256']==p['subject_sha256']==c['subject_sha256']
    assert a['stage_accepted'] is False and a['formal_acceptance'] is False
    assert a['qa_evidence']['full_standard_QA_run'] is False
    assert a['qa_evidence']['standard_report_scope']['raw_diagnostics_saved']==12
    for r in a['locked_P_C'].values(): check_ref(r)
    for k in ['input_lock_manifest','readable_adjudication','governance_119_adjudication','governance_pointer_changes','inherited_effective_values','locked_candidate_outputs','locked_FI_adjudication','locked_FI_readable']: check_ref(a[k])
    check_ref(a['qa_evidence']['targeted_consistency'])
    lock=read(JOB/'build/input-locks.json')
    for r in lock['locked_inputs']: check_ref(r)
    assert {x['finding_id'] for x in a['finding_adjudications']}=={x['finding_id'] for x in c['findings']}
    assert {x['erratum_id'] for x in a['erratum_adjudications']}=={x['erratum_id'] for x in c['errata']}
    assert len(a['inherited_finding_adjudications'])==7
    sg={g['group_id']:g for g in read(FJ/'build/candidate-root/nomenclature/input-dispositions.json')['dispositions']}
    fi=read(ROOT/(OLD+'.adjudication.json'))
    gids=set()
    for i,(ar,cr,fr) in enumerate(zip(a['group_adjudications'],c['group_reviews'],fi['group_adjudications'],strict=True)):
        assert ar['group_id'] not in gids
        gids.add(ar['group_id'])
        for k in ['group_id','record_sha256','checked_input_ids']: assert ar[k]==cr[k]==fr[k],(i,k)
        assert ar['record_sha256']==canonical(sg[ar['group_id']])
        assert set(ar['checked_input_ids'])<=set(sg[ar['group_id']]['input_ids'])
        assert ar['disposition']=='accepted' and ar['subject_sha256']==a['subject_sha256']
        assert ar['counter_review_pointer']==f'/group_reviews/{i}'
        assert ar['effective_FI_adjudication']['pointer']==f'/group_adjudications/{i}'
    assert len(gids)==1566
    cov=read(FH/'build/v2-required-coverage.json')
    required=set(cov['required_group_ids']); others=set(cov['other_checked_group_ids'])
    assert len(required)==1549 and len(others)==17 and gids==required|others and not required&others
    for x in a['group_adjudications']:
        if x['group_id'] in required: assert set(x['checked_input_ids'])==set(sg[x['group_id']]['input_ids'])
    rows=read(JOB/'build/governance-119-adjudication.json')['rows']
    crs=read(FL/'build/governance-119-current-review.json')['rows']; changes=tsv(JOB/'build/governance-pointer-changes.tsv')
    candidates={name:tsv(FJ/'build/candidate-root/nomenclature'/name) for name in ['chinese-origins.tsv','name-analysis.tsv']}
    for i,(ar,cr,ch) in enumerate(zip(rows,crs,changes,strict=True)):
        for k in ['id','table','line_1based','field','current_exact_row','current_row_sha256']: assert ar[k]==cr[k],(i,k)
        before=candidates[ar['table']][ar['line_1based']-2]
        assert before==ar['current_exact_row'] and canonical(before)==ch['before_row_sha256']
        pc=ar['authorized_pointer_change']; assert pc['applied'] is False
        after=dict(before); after[ar['field']]=pc['after']
        assert before[ar['field']]==pc['before']==ch['before'] and pc['after']==ch['after']
        assert canonical(after)==ar['expected_after_row_sha256']==ch['after_row_sha256']
        assert {k for k in before if before[k]!=after[k]}=={ar['field']}
        assert ch['id']==ar['id'] and int(ch['line_1based'])==ar['line_1based']
        assert ch['table_path']=='data/nomenclature/'+ar['table']
        assert pc['after']==('RCP-20261011-5010' if ar['table']=='chinese-origins.tsv' else 'RCP-20261011-5011')
    assert len(rows)==119 and Counter(x['table'] for x in rows)=={'chinese-origins.tsv':13,'name-analysis.tsv':106}
    md=JOB/(NEW+'.adjudication.md'); prose=md.read_text(encoding='utf-8')
    for path in re.findall(r'\]\((\.{1,2}/[^)]+)\)',prose): assert (md.parent/path).is_file(),path
    # These are delivery checks only; standard acceptance is intentionally left to the root.
    report={'schema_version':2,'task_id':a['task_id'],'created_at':a['created_at'],'self_check_only':True,
      'independent_review_or_final_standard_QA':False,'input_lock_count':len(lock['locked_inputs']),'input_locks_match':True,
      'real_distinct_P_C_A_and_receipt_edges_match':True,'current_subject_and_producer_review_hashes_match':True,
      'five_findings_four_errata_seven_inherited_findings_present':True,'group_adjudications':1566,
      'exact_C_FI_checked_sets_and_current_group_hashes_match':True,'required_1549_and_other_17_scope_inherited_from_locked_FH':True,
      'full_rows_verified':119,'origin_pointer_changes':13,'NAME_pointer_changes':106,
      'pointer_changes_applied':False,'formal_install_or_final_QA':False,'exceptions':[]}
    write(JOB/'build/delivery-check.json',report)
    if '--freeze' not in sys.argv:
        print(json.dumps(report,ensure_ascii=False)); return
    files=[]
    for q in sorted(JOB.rglob('*'),key=lambda q:q.relative_to(JOB).as_posix()):
        rel=q.relative_to(JOB).as_posix()
        if not q.is_file() or not (rel.startswith('build/') or rel.startswith('data/')): continue
        assert '__pycache__' not in rel,'Unexpected generated cache must not be frozen.'
        files.append({'path':rel,'sha256':sha(q.read_bytes()),'bytes':q.stat().st_size})
    freeze={'schema_version':2,'task_id':a['task_id'],'stage':'M2','scope_id':'PROJECT','created_at':a['created_at'],
      'frozen':True,'subject_sha256':a['subject_sha256'],'files':files,'file_count':len(files),
      'payload_manifest_sha256':canonical(files),
      'hash_rule':'SHA256 canonical JSON file list (UTF-8, sorted keys, compact separators); output-locks itself and host-owned files excluded.',
      'literary_disposition':'accepted','formal_acceptance':False}
    write(frozen,freeze)
    print(json.dumps({'frozen':True,'file_count':len(files),'input_count':len(lock['locked_inputs']),
      'adjudication_sha256':receipt['output_sha256'],'output_lock_sha256':sha(frozen.read_bytes()),
      'receipt_id':receipt['receipt_id'],'task_id':a['task_id'],'standard_final_QA':False},ensure_ascii=False))

if __name__=='__main__': main()
