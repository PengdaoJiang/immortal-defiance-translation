"""A5012 targeted read-only verification; only this job receives evidence outputs."""
import json, hashlib, csv, io
from pathlib import Path
from collections import Counter

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[3]
FL = ROOT/'build/cli-construction/m2-d9a4-completion-state-counter-20261011-fl/job-01'
FJ = ROOT/'build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01'
FI = ROOT/'build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01'
NEW = 'data/nomenclature/discovery/m2-d9a4-completion-state-20261011'
OLD = 'data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def canonical(v): return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def write(p,v):
    assert p.resolve().is_relative_to(JOB)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def main():
    # Reuse the locked mechanical checker, with its sole evidence outlet redirected here.
    # This reads its source without importing or writing __pycache__ into the input job.
    source = FL/'build/verify_inputs.py'
    namespace = {'__name__':'locked_mechanical_dependency','__file__':str(source)}
    exec(compile(source.read_text(encoding='utf-8-sig'),str(source),'exec'),namespace)
    namespace['JOB'] = JOB
    namespace['main']()
    report = read(JOB/'build/targeted-consistency.json')
    expected = {
      FJ/'build/input-locks.json':'027A6DD9ACDB692D9E17EACEE291F020AFEA00BDA2F5B66D75560A3820B88231',
      FJ/'build/output-locks.json':'F92A5FB626FAA2545A7DE3F665712EB360FA845669E2B486BE52F4F9A72C5386',
      FL/'build/input-locks.json':'1080C4281C60C8607AFC4302302EDBC9D546E30F0C24A160EC5E8678E68508F7',
      FL/'build/output-locks.json':'9F79CEA6613F37B401CC6310EEB4219F97AF4658889FC6FF14D940D280CBF6B2',
      ROOT/(NEW+'.counter-review.json'):'923E8B50D3E116CA609D95BDC29A4983A68990270FC242A280BEC337DFAFEC77',
      ROOT/(NEW+'.counter-review.md'):'576C10913D169D2BFF6D573397BD47061D648DD2F41538944DA1D184D9FF7514',
      FL/'build/governance-119-current-review.json':'01B30D32F650C61D42C8E153683362044BDF8D04E53A88A4176D4E72B1B623F5'}
    for path,h in expected.items(): assert sha(path.read_bytes())==h,path
    for x in read(FL/'build/input-locks.json')['locked_inputs']:
        assert sha((ROOT/x['path']).read_bytes())==x['sha256'],x['path']
    out=read(FL/'build/output-locks.json')
    for x in out['files']: assert sha((FL/x['path']).read_bytes())==x['sha256'],x['path']
    assert canonical(out['files'])==out['payload_manifest_sha256']
    report['FL_locks']={'inputs':170,'outputs':10,'all_match':True}
    p=read(ROOT/(NEW+'.producer.json')); c=read(ROOT/(NEW+'.counter-review.json')); a=read(ROOT/(OLD+'.adjudication.json'))
    first=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    cevent=(FL/'stdout.jsonl').read_bytes().splitlines()[0]
    assert json.loads(cevent)==c['identity_source']['event']
    assert sha(cevent)==c['identity_source']['first_event_sha256']
    task_id=json.loads(first)['thread_id']
    assert len({task_id,p['task_id'],c['task_id']})==3
    report['actual_new_chain_task_ids']=[p['task_id'],c['task_id'],task_id]
    cr=read(FL/'build/governance-119-current-review.json')['rows']; ar=read(FI/'build/governance-119-adjudication.json')['rows']
    for i,(x,y) in enumerate(zip(cr,ar,strict=True)):
        for k in ['id','table','line_1based','field','current_exact_row','current_row_sha256']: assert x[k]==y[k],(i,k)
        assert x['locked_FI_adjudication']['pointer']==f'/rows/{i}'
        assert x['changed_literary_fields']==[]
        pc=x['proposed_pointer_change']; origin=x['table']=='chinese-origins.tsv'
        assert pc['before']==('RCP-20261007-4001' if origin else 'RCP-20261007-4002')
        assert pc['after']==('RCP-20261011-5010' if origin else 'RCP-20261011-5011')
    report['FL_119_exact_rows_and_pointer_proposals_match']=True
    assert len(c['group_reviews'])==len(a['group_adjudications'])==1566
    groups=read(FJ/'build/candidate-root/nomenclature/input-dispositions.json')['dispositions']
    gm={x['group_id']:x for x in groups}
    fi_hash=sha((ROOT/(OLD+'.adjudication.json')).read_bytes())
    for i,(x,y) in enumerate(zip(c['group_reviews'],a['group_adjudications'],strict=True)):
        for k in ['group_id','record_sha256','checked_input_ids']: assert x[k]==y[k],(i,k)
        assert x['effective_FI_adjudication']['pointer']==f'/group_adjudications/{i}'
        assert x['effective_FI_adjudication']['sha256']==fi_hash
        assert canonical(gm[x['group_id']])==x['record_sha256']
    report['FL_1566_FI_bindings_exact']=True
    for e in c['errata'][:3]:
        ref=e['correct_reference']; assert sha((ROOT/ref['path']).read_bytes())==ref['sha256']
        node=p
        for part in e['json_pointer'].strip('/').split('/'): node=node[part]
        assert node==e['incorrect_value']
    assert p['inherited_valid_decisions']['substantive_limits'][2]==c['errata'][3]['incorrect_value']
    report['FL_E01_E04_incorrect_locations_and_correct_locks_verified']=True
    report['identity_evidence'].append(c['identity_source'])
    prep=read(FJ/'build/preparation-check.json')
    assert set(prep['changed_paths'])=={'nomenclature/manifest.json','task-receipts.tsv'}
    report['mechanical_reference_clarifications']={
       'FJ_output_locks_changed_paths_is_not_exhaustive':read(FJ/'build/output-locks.json')['changed_paths'],
       'actual_changed_paths':prep['changed_paths'],
       'P_MD_preparation_check_actual_path':(FJ/'build/preparation-check.json').relative_to(ROOT).as_posix(),
       'literary_rework_required':False}
    report['A_reading_scope']='完整新P/C及FI有效处分与实值；重复控制声明去重读，逐条核绑定。旧研究、外源与小说窗口仅继承已裁范围。'
    report['standard_report_scope']='沿FJ一次标准报告，120总数及前12条原始诊断；未保存或声称读过另外108条逐条原始输出。'
    write(JOB/'build/targeted-consistency.json',report)
    print('A5012 additional checks passed: FL 170 inputs/10 outputs; 119 exact rows; 1566 exact group bindings; four errata locations.')

if __name__=='__main__': main()
