"""Narrow continuation adapter; reuse predecessor read and delivery helpers."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json, hashlib, collections
JOB = Path(__file__).resolve().parent
OLD = JOB.parents[1] / 'm3-delivery-a-remainder-sol-20261013/job-01'
sys.path.insert(0, str(OLD))
import remainder_audit as a
import evidence_views as v
import markdown_views as m
a.JOB = JOB
a.TASK = json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])['thread_id']
a.LOG = a.obj(JOB/'read-observations.json') if (JOB/'read-observations.json').exists() else []
SCOPES = ['0078','0080','WANGLIN','FORMATIONS','MATERIALS','MEASURES','ORGANIZATIONS','PERSONS','PLACES','TITLES']
def current(n):
 if n=='PLACES':
  return a.ROOT/'build/native-construction/m3-p-places-materials-20261013/final-standard-places-v20-20261015/producer.json'
 return a.ROOT/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{n}.final-20261013.producer.json'
def diffs(x,y,p=''):
 if x==y:return []
 if isinstance(x,dict) and isinstance(y,dict):
  return [z for k in sorted(x.keys()|y.keys()) for z in diffs(x.get(k),y.get(k),p+'/'+str(k))]
 if isinstance(x,list) and isinstance(y,list) and len(x)==len(y):
  return [z for i,(u,w) in enumerate(zip(x,y)) for z in diffs(u,w,p+'/'+str(i))]
 return [{'pointer':p,'before':x,'after':y}]
def init():
 outs=[]
 for lock in sorted(OLD.glob('segment*/output-locks.json')):
  x=a.obj(lock)
  ck=[{'path':r['path'],'sha256':r['sha256'],'equal':a.sha(r['path'])==r['sha256']} for r in x['files']]
  outs.append({'lock':lock.relative_to(a.ROOT).as_posix(),'sha256':a.sha(lock),'task_id':x.get('task_id'),'checks':ck})
 read=[{'path':r['path'],'sha256':r['sha256'],'equal':a.sha(r['path'])==r['sha256'],'old_displayed_range':r.get('displayed_range')} for r in a.obj(OLD/'read-observations.json')]
 extra=[]
 for p in sorted(OLD.glob('view-read-observations/*.json')):
  x=a.obj(p); h=x.get('view_sha256'); name=p.stem.rsplit('-',1)[0]+'.json'; view=OLD/'views'/name
  extra.append({'observation':p.relative_to(a.ROOT).as_posix(),'sha256':a.sha(p),'view':view.relative_to(a.ROOT).as_posix(),'view_equal':a.sha(view)==h if h and view.exists() else None,'range':x.get('displayed_group_range')})
 a.save('inheritance-checks.json',{'task_id':a.TASK,'prior_task_id':'01a1347b-4631-7b92-b4c9-fbeddd178ae8','prior_completion':'interrupted; no overall report/lock; inherit only recorded actual scope','frozen_segments':outs,'observed_sources':read,'view_ranges':extra,'boundary':'no inference of literary reading from displayed ranges; frozen reports define completed scopes; interrupted measures views remain navigation'})
 print('locks',len(outs),'locked files',sum(len(x['checks']) for x in outs),'mismatch',sum(not c['equal'] for x in outs for c in x['checks']),'read dependencies',len(read),'mismatch',sum(not x['equal'] for x in read),'view observations',len(extra),'mismatch',sum(x['view_equal'] is False for x in extra))
 for n in ['MEASURES','TITLES']:
  for p in (OLD/'views').glob(n+'*'):
   x=a.obj(p);print('old view',p.name,'groups',len(x.get('groups',[])),'source',x.get('source_path'))
def versions():
 out=[]
 for n in SCOPES:
  p=current(n)
  if not p.exists():print(n,'no dispatched signed standard');continue
  x=a.obj(p); old=a.producer(n)
  oldats={Path(z['candidate_local_path']).name:z for z in old['attachments']}
  ats=[{'name':Path(z['candidate_local_path']).name,'path':z['candidate_local_path'],'sha256':z['sha256'],'matches_file':a.sha(z['candidate_local_path'])==z['sha256'],'old_sha256':oldats.get(Path(z['candidate_local_path']).name,{}).get('sha256'),'unchanged':oldats.get(Path(z['candidate_local_path']).name,{}).get('sha256')==z['sha256']} for z in x['attachments']]
  ds=diffs(old['item_records'],x['item_records'])
  a.save('item-deltas/'+n+'.json',ds)
  out.append({'scope':n,'path':p.relative_to(a.ROOT).as_posix(),'sha256':a.sha(p),'producer_task_id':x.get('producer_task_id'),'subject_equal':old['subject_sha256']==x['subject_sha256'],'manifest_equal':old['input_manifest_sha256']==x['input_manifest_sha256'],'item_count':len(x['item_records']),'item_delta_leaves':len(ds),'item_delta_file':'item-deltas/'+n+'.json','attachments':ats,'new_top_level_keys':sorted(x.keys()-old.keys())})
  print(n,a.sha(p),'items',len(x['item_records']),'delta leaves',len(ds),'attachments stable',sum(z['unchanged'] for z in ats),'/',len(ats),'file mismatch',sum(not z['matches_file'] for z in ats))
  print('delta fields',dict(collections.Counter('/'.join(z['pointer'].split('/')[2:4]) for z in ds)))
 a.save('current-version-comparison.json',{'task_id':a.TASK,'packages':out,'boundary':'exact named signed P versions only; deltas are navigation and mechanical evidence, not literary approval or future installation'})
def nav(n,term):
 p=current(n);x=a.obj(p) if p.exists() else a.producer(n)
 for z in a.obj(x['complete_literary_evidence_archive']['candidate_local_path'])['files']:
  if term.lower() in z['original_path'].lower():print(z['original_path'],z['sha256'],z['bytes'],z['candidate_local_path'])
def oldpage(n,h,start,limit=10000):
 x=a.obj(OLD/f'views/{n}-{h}.json');a.save(f'views/{n}-{h}.json',x);v.page(n,h,start,limit)
def source(n,i):
 base=a.ROOT/'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013'
 if n=='TITLES':return a.path(a.obj(base/'job-02/reading-index.json')['source_order'][i])
 return a.path(a.obj(base/'job-01'/n/'direct-reading-paths.json')['sources'][i]['path'])
def mdview(n,indices,label):
 groups={};sources=[]
 original=a.arc
 for i in indices:
  p=source(n,i);h=a.sha(p);a.arc=lambda _: [{'sha256':h,'candidate_local_path':p.relative_to(a.ROOT).as_posix()}]
  m.build(n,h[:12]);x=a.obj(JOB/f'views/{n}-{h[:12]}.json');sources.append({'index':i,'path':p.relative_to(a.ROOT).as_posix(),'sha256':h})
  for z in x['groups']:groups.setdefault(z['exact_text'],[]).extend({'source_index':i,'line_and_cell':pt} for pt in z['pointers'])
 a.arc=original
 a.save(f'views/{n}-{label}.json',{'sources':sources,'groups':[{'exact_text':s,'pointers':ps} for s,ps in groups.items()],'boundary':'existing exact Markdown cell view; only identical complete strings folded; full line/cell/source relation retained'})
 print('COMBINED',label,len(groups),sum(map(len,groups)))
def jsonview(n,indices,label):
 groups={};sources=[]
 known={z['exact_text'] for z in a.obj(JOB/f'views/{n}-main-chain.json')['groups']} if (JOB/f'views/{n}-main-chain.json').exists() else set()
 for i in indices:
  p=source(n,i);h=a.sha(p);v.build(n,h[:12],explicit_path=p.relative_to(a.ROOT).as_posix());x=a.obj(JOB/f'views/{n}-{h[:12]}.json');sources.append({'index':i,'path':p.relative_to(a.ROOT).as_posix(),'sha256':h})
  for z in x['groups']:groups.setdefault(z['exact_text'],[]).extend({'source_index':i,'pointer':pt} for pt in z['pointers'])
 import re
 inherited=[];metadata=[]
 for s in list(groups):
  if s in known:inherited.append({'exact_text':s,'pointers':groups.pop(s)})
  elif re.fullmatch(r'(?:SU-\d{6}(?:-P\d{4}|#heading)?|(?:NOM|FORM|REND|ENT|NAME)-\d+)',s):metadata.append({'exact_text':s,'pointers':groups.pop(s)})
 a.save(f'views/{n}-{label}.json',{'sources':sources,'groups':[{'exact_text':s,'pointers':ps} for s,ps in groups.items()],'identical_to_main_chain':inherited,'address_metadata':metadata,'boundary':'existing exact evidence view; all nonduplicate source text retained; identical complete strings inherited from actually read main-chain; pointer/source relations preserved'})
 print('COMBINED',label,len(groups),sum(map(len,groups)),'same texts inherited',len(inherited))
if __name__=='__main__':
 c=sys.argv[1]
 if c=='init':init()
 elif c=='versions':versions()
 elif c=='nav':nav(sys.argv[2],sys.argv[3])
 elif c=='read':a.read(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1,int(sys.argv[4]) if len(sys.argv)>4 else None)
 elif c=='oldpage':oldpage(sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 10000)
 elif c=='source':a.read(source(sys.argv[2],int(sys.argv[3])),int(sys.argv[4]) if len(sys.argv)>4 else 1,int(sys.argv[5]) if len(sys.argv)>5 else None)
 elif c=='mdview':mdview(sys.argv[2],[int(i) for i in sys.argv[3].split(',')],sys.argv[4])
 elif c=='jsonview':jsonview(sys.argv[2],[int(i) for i in sys.argv[3].split(',')],sys.argv[4])
 elif c=='build':v.build(sys.argv[2],sys.argv[3],explicit_path=sys.argv[4] if len(sys.argv)>4 else None)
 elif c=='page':v.page(sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 10000)
 a.save('read-observations.json',a.LOG)
