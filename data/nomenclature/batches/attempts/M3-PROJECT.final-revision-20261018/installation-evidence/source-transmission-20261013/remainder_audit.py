"""Read-only delivery evidence; output restricted to this invocation's job."""
import csv, hashlib, json, sys
from pathlib import Path
ROOT=Path('.'); JOB=Path(__file__).resolve().parent
BASE=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
PREV=ROOT/'build/cli-construction/m3-final-delivery-two-scopes-sol-recovery-20261013/job-01'
TASK=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])['thread_id']
LOG=json.loads((JOB/'read-observations.json').read_text(encoding='utf-8')) if (JOB/'read-observations.json').exists() else []
def path(p):
 p=Path(p); return p if p.is_absolute() else ROOT/p
def sha(p): return hashlib.sha256(path(p).read_bytes()).hexdigest().upper()
def obj(p): return json.loads(path(p).read_text(encoding='utf-8-sig'))
def save(p,x):
 q=(JOB/p).resolve(); assert q.is_relative_to(JOB) and q.name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
 q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def producer(n):
 x=next(x for x in obj(BASE/'handoff-names-places-v8-20261013.json')['stable_packages'] if x['batch_id'].endswith('-'+n));return obj(x.get('latest_producer_path',x['producer_path']))
def arc(n): return obj(producer(n)['complete_literary_evidence_archive']['candidate_local_path'])['files']
def read(p,start=1,end=None):
 q=path(p);t=q.read_text(encoding='utf-8-sig').splitlines();end=end or len(t)
 print('PATH',q.relative_to(ROOT).as_posix(),'SHA',sha(q),'LINES',len(t),'RANGE',start,min(end,len(t)))
 for i in range(start-1,min(end,len(t))): print(str(i+1)+': '+t[i])
 LOG.append({'path':q.relative_to(ROOT).as_posix(),'sha256':sha(q),'lines':len(t),'displayed_range':[start,min(end,len(t))],'kind':'displayed exact text; model must resolve tool truncation separately'})
def nav(n,term):
 for x in arc(n):
  if term.lower() in x['original_path'].lower():print(x['original_path'],x['sha256'],x['bytes'],x['candidate_local_path'])
def init():
 assert sha(PREV/'output-locks.json')=='408367B09EF3AF295F0DC59232E24C89CB7CF758BCDD22835F584138797F83BA'
 checks=[{**x,'actual_sha256':sha(x['path']),'equal':sha(x['path'])==x['sha256']} for x in obj(PREV/'output-locks.json')['files']]
 save('inheritance-checks.json',{'task_id':TASK,'prior_task_id':'01a1344b-4628-74a2-9cfe-baf6555ec829','prior_lock':sha(PREV/'output-locks.json'),'files':checks,'boundary':'only explicit previously read/verified scope is inherited; hashes do not imply literary reading'})
 print('prior locked outputs',len(checks),'differences',sum(not x['equal'] for x in checks))
def structure(n):
 p=producer(n);print(n,'items',len(p['item_records']),'item keys',list(p['item_records'][0]));print('ATTACHMENTS')
 for x in p['attachments']:print(x['candidate_local_path'],x['sha256'],x['bytes'])
def paged(n,h,start,limit=12000):
 x=next(x for x in arc(n) if x['sha256'].startswith(h.upper()));q=path(x['candidate_local_path']);t=q.read_text(encoding='utf-8-sig').splitlines()
 end=start;size=0
 while end<=len(t) and (size+len(t[end-1])<=limit or end==start):size+=len(t[end-1]);end+=1
 read(q,start,end-1);print('NEXT',end if end<=len(t) else 'DONE')
def records(n):
 p=producer(n)
 for at in p['attachments']:
  if Path(at['candidate_local_path']).name not in {'actual-use-current.jsonl','additional-current-use-projections.jsonl'}:continue
  rows=[json.loads(s) for s in path(at['candidate_local_path']).read_text(encoding='utf-8').splitlines() if s.strip()]
  groups={}
  for i,r in enumerate(rows,1):
   cp=r.get('current_projection',r);source=cp.get('source_path',r.get('source_path','?'));groups.setdefault(source,[]).append(i)
  print(Path(at['candidate_local_path']).name,len(rows))
  for s,nums in groups.items():print(s,len(nums),nums[:3],nums[-3:])
  if rows:print('FIRST',json.dumps(rows[0],ensure_ascii=False)[:16000])
def walk(v,p=''):
 yield p,v
 if isinstance(v,dict):
  for k,x in v.items():yield from walk(x,p+'/'+str(k).replace('~','~0').replace('/','~1'))
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from walk(x,p+'/'+str(i))
def resolve(ref):
 q=path(ref['path']);h=sha(q);assert h==ref['sha256'],(str(q),h,ref['sha256'])
 if q.suffix=='.jsonl':v=[json.loads(s) for s in q.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
 elif q.suffix=='.tsv':v=list(csv.DictReader(q.read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
 else:v=obj(q)
 if 'line_1_based' in ref:
  v=v[ref['line_1_based']-(2 if q.suffix=='.tsv' else 1)]
 for s in ref.get('json_pointer','').split('/')[1:]:v=v[int(s)] if isinstance(v,list) else v[s.replace('~1','/').replace('~0','~')]
 return v
def additional(n):
 at=next(x for x in producer(n)['attachments'] if x['candidate_local_path'].endswith('/additional-current-use-projections.jsonl'))
 rs=[json.loads(s) for s in path(at['candidate_local_path']).read_text(encoding='utf-8').splitlines() if s.strip()];out=[]
 for i,r in enumerate(rs,1):
  hand=r['full_locked_handoff_record'];ref=r['original_source'];raw=resolve(ref);c=resolve(r['original_counter_source']) if r.get('original_counter_source') else None
  assert isinstance(raw,dict),(i,ref)
  cp=r['current_projection'];d=[{'field':k,'source':v,'current':cp.get(k)} for k,v in raw.items() if cp.get(k)!=v]
  candidates=[v for _,v in walk(hand)];present=any(v==raw for v in candidates)
  out.append({'line':i,'source_key':r['source_key_sha256'],'source':ref,'source_equal':present,'counter_equal':hand.get('raw_C_source_record')==c if c is not None else None,'source_projection_differences':d,'current_projection':cp})
 save('additional-checks/'+n+'.json',{'task_id':TASK,'attachment':at,'checks':out,'boundary':'exact source and counter objects, projected fields only; no literary reading implied'})
 print(n,len(rs),'P mismatch',sum(not x['source_equal'] for x in out),'C mismatch',sum(x['counter_equal'] is False for x in out),'projected raw differences',sum(bool(x['source_projection_differences']) for x in out))
 for x in out:
  if x['source_projection_differences']:print(x['line'],json.dumps(x['source_projection_differences'],ensure_ascii=False))
def semantic_additional(n):
 x=obj(JOB/('additional-checks/'+n+'.json'));groups={}
 for r in x['checks']:
  v={k:v for k,v in r['current_projection'].items() if k not in {'anchor','span_0_based','surface','source_sha256','bx_exact_inputs','AY_reading_index','reading','item_ids','old','old_status','BX_source_index','source_key_sha256','paragraph_sha256','start','end','producer_task_id','local_key','related_items','component'}}
  key=json.dumps(v,ensure_ascii=False,sort_keys=True);groups.setdefault(key,[]).append(r['line'])
 for k,ls in groups.items():print('ROWS',ls,k)
 LOG.append({'path':x['attachment']['candidate_local_path'],'sha256':x['attachment']['sha256'],'kind':'all non-address current projection fields displayed; exact identical dictionaries grouped','rows':len(x['checks']),'unique_dictionaries':len(groups)})
if __name__=='__main__':
 c=sys.argv[1]
 if c=='init':init()
 elif c=='read':read(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1,int(sys.argv[4]) if len(sys.argv)>4 else None)
 elif c=='nav':nav(sys.argv[2],sys.argv[3])
 elif c=='structure':structure(sys.argv[2])
 elif c=='records':records(sys.argv[2])
 elif c=='additional':additional(sys.argv[2])
 elif c=='semantic-additional':semantic_additional(sys.argv[2])
 elif c=='page':paged(sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 12000)
 elif c=='hashread':
  matches=[x for x in arc(sys.argv[2]) if x['sha256'].startswith(sys.argv[3].upper())]
  assert matches, sys.argv[3]
  x=matches[0];assert sha(x['candidate_local_path'])==x['sha256'];read(x['candidate_local_path'],int(sys.argv[4]) if len(sys.argv)>4 else 1,int(sys.argv[5]) if len(sys.argv)>5 else None)
 save('read-observations.json',LOG)
