"""Small continuation view adapter; exact strings and their full source relation."""
import resume as r, current_checks as c
import re, json
from pathlib import Path
a=r.a
def extra_view(n,label,paths,read_labels=()):
 known={}
 for lab in read_labels:
  p=a.JOB/f'views/{n}-{lab}.json'
  for z in a.obj(p)['groups']:known[z['exact_text']]=lab
 groups={}; inherited={}; metadata=[];sources=[]
 def collect(x,pt):
  if not x:return
  if isinstance(x,(dict,list)):
   for p,y in a.walk(x):
    if isinstance(y,str):collect(y,pt+p)
   return
  if not isinstance(x,str):return
  # Decode complete embedded JSON/JSONL, preserving exact path and content field.
  if '\n' in x or x[:1] in '[{':
   try:y=json.loads(x)
   except (ValueError,TypeError):
    try:y=[json.loads(s) for s in x.splitlines() if s.strip()]
    except ValueError:y=None
   if isinstance(y,(dict,list)):
    collect(y,pt+'/@decoded');return
  if '\n' in x:
   for ln,s in enumerate(x.splitlines(),1):
    for col,t in enumerate(s.split('|') if '|' in s else [s],1):
     collect(t.strip(),pt+f'/@line{ln}/cell{col}')
   return
  if (re.fullmatch(r'(?:SU-\d+(?:-P\d+|#heading)?|(?:NOM|FORM|REND|ENT|NAME)-\d+|[LSN]\d+(?:-\d+)?|[0-9A-Fa-f]{64}|\d+|[-: ]+)',x)
      or x.startswith(('build/','data/','docs/','scripts/','http://','https://')) or any(k in pt.rsplit('/',1)[-1] for k in ['sha256','task_id','receipt_id'])):
   metadata.append({'text':x,'pointer':pt});return
  target=inherited if x in known else groups
  target.setdefault(x,[]).append(pt)
 for i,p in enumerate(paths):
  p=a.path(p);sources.append({'path':p.relative_to(a.ROOT).as_posix(),'sha256':a.sha(p)})
  if p.suffix.lower() in ('.json','.jsonl','.tsv'):x=c.load(p)
  else:x=p.read_text(encoding='utf-8-sig')
  collect(x,f'/sources/{i}')
 a.save(f'views/{n}-{label}.json',{'sources':sources,'groups':[{'exact_text':s,'pointers':p} for s,p in groups.items()],'inherited_exact_strings':[{'exact_text':s,'read_view':known[s],'pointers':p} for s,p in inherited.items()],'metadata':metadata,'boundary':'exact source strings, decoded JSON and Markdown line/cell relations retained; only identical strings inherited from explicitly named fully read views; locator-only metadata excluded from reading, not removed from inputs'})
 print(n,label,'unique',len(groups),'chars',sum(map(len,groups)),'inherited',len(inherited))
if __name__=='__main__':
 import sys
 cmd=sys.argv[1]
 if cmd=='measures':
  extra_view('MEASURES','remaining-conditions-and-six-maps',[c.att('MEASURES','complete-package-condition-carriers.jsonl')]+[r.source('MEASURES',i) for i in range(43,49)],['current-semantic-groups','49A73733'])
 elif cmd=='form-c':
  extra_view('FORMATIONS','remaining-counter-forms',[r.source('FORMATIONS',i) for i in [23,24,35]],['current-semantic-groups'])
 elif cmd=='confirm':
  for n in ['PERSONS','TITLES']:
   p=next(z['candidate_local_path'] for z in a.obj(r.current(n))['attachments'] if Path(z['candidate_local_path']).name=='producer-confirmation.md')
   a.read(p)
 a.save('read-observations.json',a.LOG)
