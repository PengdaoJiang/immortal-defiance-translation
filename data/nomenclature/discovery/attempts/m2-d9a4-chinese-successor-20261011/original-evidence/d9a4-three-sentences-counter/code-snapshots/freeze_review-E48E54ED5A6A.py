"""Validate this C's handoff without inventing an A, then freeze local outputs."""
import sys
sys.dont_write_bytecode=True
import pathlib,json,hashlib,csv,re
from collections import Counter
from datetime import datetime,timezone
from functools import lru_cache
JOB=pathlib.Path(__file__).resolve().parents[1]
ROOT=pathlib.Path(r'.')
STEM='data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest().upper()
@lru_cache(maxsize=None)
def fh(p):return sha(p.read_bytes())
def ch(x):return sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def save(p,x):
    assert p.resolve().is_relative_to(JOB)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
assert not (JOB/'build/handoff-locks.json').exists(),'Frozen already; no rewrite permitted'
doc=load(JOB/(STEM+'.counter-review.json')); p=load(ROOT/(STEM+'.producer.json'))
receipt=load(JOB/'build/receipt-candidate.json')['row']
event=json.loads((JOB/'stdout.jsonl').read_bytes().splitlines()[0])
assert doc['task_id']==receipt['task_id']==event['thread_id']
assert doc['task_id']!=p['task_id']
assert doc['producer_output_sha256']==doc['input_sha256']==receipt['input_sha256']==fh(ROOT/(STEM+'.producer.json'))
assert receipt['output_sha256']==fh(JOB/receipt['output_path'])
assert receipt['review_of_receipt_id']==doc['review_of_receipt_id']=='RCP-20261011-5007'
assert receipt['receipt_id']==doc['counter_review_receipt_id']=='RCP-20261011-5008'
assert receipt['status']==doc['status']=='completed' and doc['overall_disposition']=='pass' and not doc['stage_accepted']
assert doc['schema_version']==2 and doc['stage']=='M2' and doc['scope_id']=='PROJECT'
assert doc['subject_sha256']==p['subject_sha256'] and doc['screening_sha256']==p['screening_sha256']
base=ROOT/doc['candidate_root']; manifest=load(ROOT/doc['locked_candidate_outputs']['path'])
for x in manifest['files']: assert fh(base/x['path'])==x['sha256']
groups={g['group_id']:g for g in load(base/'nomenclature/input-dispositions.json')['dispositions']}
seen=set()
for g in doc['group_reviews']:
    gid=g['group_id'];assert gid not in seen;seen.add(gid)
    assert g['record_sha256']==ch(groups[gid]) and g['disposition']=='pass'
    assert g['subject_sha256']==doc['subject_sha256']
    assert g['checked_input_ids'] and len(g['checked_input_ids'])==len(set(g['checked_input_ids']))
    assert set(g['checked_input_ids'])<=set(groups[gid]['input_ids'])
coverage=load(JOB/'build/v2-required-coverage.json')
assert coverage['required_count']==1549
assert set(coverage['required_group_ids'])<=seen
assert len(coverage['other_checked_group_ids'])==17
reviewed={g['group_id']:g for g in doc['group_reviews']}
for gid in coverage['required_group_ids']:assert set(reviewed[gid]['checked_input_ids'])==set(groups[gid]['input_ids'])
counts=Counter(g['review_basis_key'] for g in doc['group_reviews'])
assert counts=={'inherit-FE-1533-exact-effective-judgment':1533,'inherit-FE-30-bounded-current-support':30,'direct-three-sentence-review':3}
gov=load(JOB/'build/governance-119-current-review.json')
assert gov['task_id']==doc['task_id'] and gov['subject_sha256']==doc['subject_sha256']
tables={t:rows(base/'nomenclature'/t) for t in ['chinese-origins.tsv','name-analysis.tsv']}
for i,g in enumerate(gov['rows']):
    actual=tables[g['table']][g['line_1based']-2]
    assert actual==g['current_exact_row'] and ch(actual)==g['current_row_sha256']
    assert g['changed_fields']==[]
    assert g['conditional_pointer']['actual_responsible_receipt']==('RCP-20261011-5007' if i<13 else 'RCP-20261011-5008')
    assert g['current_actual_responsibility']['counter_reviewer_task_id']==doc['task_id']
    assert g['future_A_identity_or_hash'] is None
assert len(gov['rows'])==119
refs=set()
def checkrefs(x):
    if isinstance(x,dict):
        if {'path','sha256'}<=set(x) and re.fullmatch('[A-F0-9]{64}',str(x['sha256'])):
            b=JOB if x.get('path_base')=='this-counter-review-job' else ROOT
            actual=b/x['path'];assert fh(actual)==x['sha256'],str(actual)
            refs.add((str(actual),x['sha256']))
            if 'pointer' in x:
                value=load(actual)
                for part in x['pointer'].strip('/').split('/'):
                    if part:value=value[int(part)] if isinstance(value,list) else value[part.replace('~1','/').replace('~0','~')]
        for v in x.values():checkrefs(v)
    elif isinstance(x,list):
        for v in x:checkrefs(v)
checkrefs(doc);checkrefs(gov)
inputs=load(JOB/'build/input-locks.json')
for x in inputs['locked_inputs']:assert fh(ROOT/x['path'])==x['sha256']
md=(JOB/(STEM+'.counter-review.md')).read_text(encoding='utf-8')
for link in re.findall(r'\]\(([^)]+)\)',md):
    if not link.startswith(('http://','https://')):assert ((JOB/STEM).parent/link).resolve().exists(),link
source=load(JOB/'build/source-paragraphs-for-review.json')
assert len(source)==len({x['paragraph_id'] for x in source})==42
for x in source:assert sha(x['zh_critical'].encode())==x['critical_sha256']
stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
report={'schema_version':1,'task_id':doc['task_id'],'checked_at':stamp,'valid':True,'errors':[],'meaning':'本C交付结构、hash、准确值、引用与v2覆盖的机械自检，不是独立A审理或正式验收。','producer_hash_bound':doc['producer_output_sha256'],'subject_sha256':doc['subject_sha256'],'group_records':1566,'required_positive_identity_groups':1549,'limited_negative_records_inherited':17,'review_basis_counts':dict(counts),'governance_complete_rows':119,'source_paragraphs_directly_read':42,'unique_hashed_references_in_deliverables':len(refs),'input_lock_records_checked':len(inputs['locked_inputs']),'candidate_files_checked':68,'full_standard_QA_run':False,'full_standard_QA_still_required':True,'formal_acceptance':False}
save(JOB/'build/handoff-consistency.json',report)
paths=[JOB/(STEM+'.counter-review.json'),JOB/(STEM+'.counter-review.md')]
paths.extend(p for p in (JOB/'build').iterdir() if p.is_file() and p.name not in {'output-locks.json','handoff-locks.json'})
out={'schema_version':1,'task_id':doc['task_id'],'counter_review_receipt_id':'RCP-20261011-5008','frozen_at':stamp,'path_base':'this-counter-review-job','meaning':'仅冻结本C交付；不接受M2，不预签A。','files':[{'path':x.relative_to(JOB).as_posix(),'sha256':fh(x),'bytes':x.stat().st_size} for x in sorted(set(paths))]}
save(JOB/'build/output-locks.json',out)
handoff={'schema_version':1,'task_id':doc['task_id'],'receipt_id':'RCP-20261011-5008','frozen_at':stamp,'status':'completed-counter-review-frozen; awaiting-third-A','overall_disposition':'pass','subject_sha256':doc['subject_sha256'],'producer_output_sha256':doc['producer_output_sha256'],'json':{'path':STEM+'.counter-review.json','sha256':fh(JOB/(STEM+'.counter-review.json'))},'readable':{'path':STEM+'.counter-review.md','sha256':fh(JOB/(STEM+'.counter-review.md'))},'input_locks':{'path':'build/input-locks.json','sha256':fh(JOB/'build/input-locks.json')},'output_locks':{'path':'build/output-locks.json','sha256':fh(JOB/'build/output-locks.json')},'receipt_candidate':{'path':'build/receipt-candidate.json','sha256':fh(JOB/'build/receipt-candidate.json')},'path_base':'this-counter-review-job','formal_registry_written':False,'stage_accepted':False,'next':'第三真实A另派；不得更改此冻结稿。根随后按真实链及最终标准QA装配。'}
save(JOB/'build/handoff-locks.json',handoff)
for x in out['files']:assert sha((JOB/x['path']).read_bytes())==x['sha256']
print(json.dumps({'validation':report,'handoff':handoff,'handoff_sha256':sha((JOB/'build/handoff-locks.json').read_bytes())},ensure_ascii=False,indent=2))
