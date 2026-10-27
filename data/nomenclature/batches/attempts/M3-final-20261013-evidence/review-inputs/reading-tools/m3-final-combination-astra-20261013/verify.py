"""Read-only finite QA; --save is permitted only before this job is frozen."""
import json,hashlib,sys,re
from pathlib import Path
from inspect_inputs import ROOT,JOB,path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def at(x,pointer):
 for k in pointer.strip('/').split('/'):
  k=k.replace('~1','/').replace('~0','~')
  x=x[int(k)] if isinstance(x,list) else x[k]
 return x
checks=[]
def test(label,ok,detail=None):checks.append({'check':label,'pass':bool(ok),**({'detail':detail} if detail is not None else {})})
d=read(JOB/'precise-delta.json');manifest=read(JOB/'input-locks.json')
for r in manifest['inputs']:test('input '+r['path'],sha(ROOT/r['path'])==r['sha256'])
expected={
 'tc/handoff-locks.json':'0A772BDF00AA076B5FD4E93ADAA07DD293342FF1FAC4C223C9CC575891C5D818',
 'tp/producer.md':'A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405',
 'tp/sources.md':'CB2E8FE81139CBD221B3B45D5F0516E4BF89C895DB710F4B5E87804F9492DAC3',
 'tp/verification.json':'DE84A05D315EBF62C33CBF064440B42CB61417CD6EB2EA5F525ED79A0863234E',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md':'F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211',
 'data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md':'3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1',
 'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
 'data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}
for s,h in expected.items():test('dispatch expected '+s,sha(path(s))==h)
test('AY missing original handoff preserved',not path('tp/handoff-locks.json').exists())
test('snapshot binds current Chinese projection',d['source_binding']['chinese_projection_sha256'] in path('data/editorial/m2-chinese-nomenclature-snapshot.json').read_text(encoding='utf-8-sig'))
test('identity first thread.started',json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())=={'type':'thread.started','thread_id':d['producer_task_id']})
seen=set()
for i,o in enumerate(d['operations']):
 p=ROOT/o['path'];s=o['selector'];ls=p.read_text(encoding='utf-8-sig').splitlines()
 if 'line_1_based' in s:actual=ls[s['line_1_based']-1]
 else:
  x=json.loads(ls[s['jsonl_line_1_based']-1]) if 'jsonl_line_1_based' in s else read(p)
  actual=at(x,s['json_pointer'])
 test(f'operation {i} exact old',actual==o['old'])
 test(f'operation {i} actual change',o['old']!=o['new'])
 key=(o['path'],json.dumps(s,sort_keys=True));test(f'operation {i} unique selector',key not in seen);seen.add(key)
 test(f'operation {i} bounded producer artifact',not any(z in o['path'] for z in ['adjudication.md','counter-review.md','sources-review.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','task-receipts']))
for i,o in enumerate(d['retained_interfaces']):
 p=ROOT/o['path'];s=o['selector'];ls=p.read_text(encoding='utf-8-sig').splitlines()
 actual=ls[s['line_1_based']-1] if 'line_1_based' in s else (json.loads(ls[s['jsonl_line_1_based']-1]) if 'jsonl_line_1_based' in s else at(read(p),s['json_pointer']))
 test(f'retain {i}',actual==o['old']==o['new'])
paras={r['paragraph_id']:r for r in map(json.loads,path('build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines())}
units={r['source_unit_id']:r for r in map(json.loads,path('build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines())}
def textof(a):return units[a.split('#')[0]]['heading_critical'] if '#heading' in a else paras[a]['zh_critical']
alluses=d['exact_use_priorities']+read(JOB/'heading-heads.json')+read(JOB/'dasi-use-bindings.json')
for i,r in enumerate(alluses):
 s=textof(r['anchor']);a,b=r['span_0_based']
 test(f'local use {i} exact span',s[a:b]==r['surface'])
 test(f'local use {i} current paragraph/heading hash',hashlib.sha256(s.encode()).hexdigest().upper()==r['source_sha256'])
nie=read(JOB/'nie-use-bindings.json');test('175 inherited Nie assignments',len(nie)==175)
for i,r in enumerate(nie):
 s=textof(r['source_anchor']);a,b=r['span'];test(f'Nie {i} anchor/span',s[a:b]==r['surface'])
test('three explicit complete forms',{r['form_id'] for r in d['form_completions']}=={'FORM-000038','FORM-000084','FORM-000275'})
test('all three forms occurrences',len([r for r in d['exact_use_priorities'] if r['group']=='C04'])==10)
test('seven 0080 Huanglong deltas exactly retained',len([r for r in d['exact_use_priorities'] if r.get('inherited_delta_id')])==7)
test('509P61 complete added span',any(r['anchor']=='SU-000509-P0061' and r['new']=='Exalted Immortal Huang Long' and r['span_0_based']==[44,48] for r in d['exact_use_priorities']))
test('Song full row unchanged',any(r['selector'].get('json_pointer')=='/row_appends/0/row' and r['new']['english_form']=='Great Heavenly Venerable Song Tian' for r in d['retained_interfaces']))
test('Song fourteen uses retained',len([r for r in d['retained_interfaces'] if 'delta_id' in r['selector']])==14)
test('no unrelated 0079 routes changed',[(r['selector'].get('jsonl_line_1_based'),r['selector'].get('json_pointer')) for r in d['operations'] if r['path'].endswith('derived-use-routing.jsonl')]==[(1562,'/english_unit')])
test('no changes to 0080 formal row fields',not any('ao/job-02' in r['path'] for r in d['operations']))
for r in read(JOB/'source-read-log.json')['source_records']:test('new-read source '+r['paragraph_id'],r==paras[r['paragraph_id']])

lock_reports=[]
for s in ['tc/handoff-locks.json','pp/handoff-locks.json','pc/handoff-locks.json','80p/handoff-locks.json','80c/handoff-locks.json','79p/handoff-locks.json','79c/handoff-locks.json','wp/handoff-locks.json','wc/handoff-locks.json','wa/handoff-locks.json','wd/handoff-locks.json','build/cli-construction/m3-resume-review-rework-20261007-ax/job-05/handoff-locks.json']:
 p=path(s);matches=[];bad=[]
 def walk(v):
  if isinstance(v,dict):
   if isinstance(v.get('path'),str) and isinstance(v.get('sha256'),str):
    q=ROOT/v['path']
    if not q.is_file():q=p.parent/v['path']
    if q.is_file():
     ok=sha(q)==v['sha256'];matches.append(ok)
     if not ok:bad.append(v['path'])
   for x in v.values():walk(x)
  elif isinstance(v,list):
   for x in v:walk(x)
 walk(read(p));test('direct handoff references '+s,bool(matches) and not bad,{'matched':len(matches),'bad':bad});lock_reports.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p),'checked_file_references':len(matches),'bad':bad})
if (JOB/'handoff-locks.json').exists():
 for r in read(JOB/'handoff-locks.json')['outputs']:test('frozen output '+r['path'],sha(ROOT/r['path'])==r['sha256'])
report={'producer_task_id':d['producer_task_id'],'limited_qa_only':True,'literary_acceptance':False,'counts':{'checks':len(checks),'failed':sum(not x['pass'] for x in checks),'operations':len(d['operations']),'form_completions':len(d['form_completions']),'local_priorities':len(d['exact_use_priorities']),'dasi_spans':len(read(JOB/'dasi-use-bindings.json')),'nie_inherited_assignments':len(nie),'new_read_paragraphs':len(read(JOB/'source-read-log.json')['source_records'])},'direct_lock_reports':lock_reports,'checks':checks,'limits':'Hashes/anchors/selectors/linkage only. No M3 global QA, formal candidate assembly, new Chinese projection or subject computation. Script never writes outside this job.'}
if '--save' in sys.argv:
 assert not (JOB/'handoff-locks.json').exists(),'Frozen'
 (JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report['counts']))
for x in checks:
 if not x['pass']:print(json.dumps(x,ensure_ascii=False))
sys.exit(0 if all(x['pass'] for x in checks) else 1)
