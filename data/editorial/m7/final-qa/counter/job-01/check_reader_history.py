from pathlib import Path
import json,hashlib,sys,datetime
ROOT=Path.cwd();OUT=ROOT/'data/editorial/m7/final-qa/counter/job-01';P=ROOT/'data/editorial/m7/final-qa/producer'
sys.path.insert(0,str(ROOT))
from scripts import read_master_chapter as r

def sha(b):return hashlib.sha256(b).hexdigest().upper()
def load(p):return json.loads(p.read_bytes())
old=load(P/'input-manifest.json');new=load(P/'reader-successor/input-manifest.json')
a={x['path']:x for x in old['inputs']};b={x['path']:x for x in new['inputs']};assert set(a)==set(b)
drift=[dict(path=k,before=a[k]['sha256'],after=b[k]['sha256']) for k in a if a[k]['sha256']!=b[k]['sha256']]
assert [x['path'] for x in drift]==['scripts/read_master_chapter.py']
for k in b:assert sha((ROOT/k).read_bytes())==b[k]['sha256']
c=load(OUT/'machine-evidence.json');p=load(P/'reader-successor/machine-evidence.json')
assert c['actual_reader']['all_html_digest']==p['actual_reader']['html_digests_aggregate']
assert (OUT/'SU-001927-current.html').read_bytes()==(P/'reader-successor/SU-001927.html').read_bytes()
lookups=[]
for tid in ['SU-000436-T0005','SU-001297-T0021','SU-001927-H']:
 with (ROOT/'build/master/immortal-defiance.bilingual.jsonl').open(encoding='utf-8') as f:value=r.lookup_master_note(f,tid)
 lookups.append(dict(target_id=tid,bytes=len(value),sha256=sha(value)))
report=dict(task_id='/root/review_final_qa_astra',checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),old_and_new_P_input_sets_identical=True,actual_only_changed_input=drift,all_current_new_P_inputs_match=True,independent_all_chapter_html_aggregate_equals_P=True,current_1927_html_equals_P=True,full_stream_explicit_lookups=lookups,limitations='Full-stream CLI-equivalent function checks for the three named origins only; complete positive/negative sets are in the independent main report. Frozen P screenshots personally viewed, not independently recaptured.',formal_outputs_written=False)
with (OUT/'supplemental-evidence.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(report,indent=2))