"""Read-only inspection of locked inputs; no imports from producer scripts."""
import json,sys,re,hashlib
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def out(v): print(json.dumps(v,ensure_ascii=False))
def paras(): return [json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
if __name__=='__main__':
 mode,*args=sys.argv[1:]
 if mode=='structure':
  for name in args:
   v=read(P/name);out({'file':name,'structure':{k:(len(x) if isinstance(x,(list,dict)) else x) for k,x in v.items()} if isinstance(v,dict) else {'length':len(v),'first':v[0]}})
 elif mode=='delta':
  d=read(P/'precise-delta.json');a,b=map(int,args)
  for i in range(a,b):out({'index':i,**d['operations'][i]})
 elif mode=='retained':
  for i,r in enumerate(read(P/'precise-delta.json')['retained_interfaces']):out({'index':i,**{k:v for k,v in r.items() if k!='new'},'identical':r['old']==r['new']})
 elif mode=='uses':
  name,a,b=args;a,b=int(a),int(b);vv=read(P/name);pp={r['paragraph_id']:r['zh_critical'] for r in paras()};units={r['source_unit_id']:r['heading_critical'] for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines())};seen=set()
  common={k:vv[0][k] for k in vv[0] if all(k in r and r[k]==vv[0][k] for r in vv)};out({'common_fields':common})
  for i in range(a,min(b,len(vv))):
   r=vv[i];out({'index':i,**{k:v for k,v in r.items() if k not in common}});anchor=r.get('anchor',r.get('source_anchor'))
   if anchor not in seen:print('SOURCE',anchor,units[anchor.split('#')[0]] if '#heading' in anchor else pp[anchor]);seen.add(anchor)
 elif mode=='field':
  name,key,*bounds=args;v=read(P/name);v=v[key] if key!='-' else v
  if bounds:
   a,b=map(int,bounds)
   for i in range(a,min(b,len(v))):out({'index':i,'record':v[i]})
  else:out(v)
 elif mode=='sources':
  a,b=map(int,args);v=read(P/'source-read-log.json')['source_records']
  for i in range(a,min(b,len(v))):print(i,v[i]['paragraph_id'],v[i]['zh_critical'])
 elif mode=='contains':
  pattern=args[0];hits=[r for r in paras() if re.search(pattern,r['zh_critical'])];a,b=map(int,args[1:]) if len(args)>1 else (0,len(hits))
  print('total',len(hits))
  for i,r in list(enumerate(hits))[a:b]:print(i,r['paragraph_id'],r['zh_critical'])
 elif mode=='source':
  pp=paras()
  for spec in args:
   unit,a,b=map(int,spec.split(':'))
   for r in pp:
    if r['source_unit_id']==f'SU-{unit:06d}' and a<=r['ordinal']<=b:print(r['paragraph_id'],r['zh_critical'])
 elif mode=='lines':
  name,*terms=args;p=ROOT/name;lines=p.read_text(encoding='utf-8-sig').splitlines()
  if len(terms)==2 and all(x.isdigit() for x in terms):a,b=map(int,terms);indices=range(a-1,min(b,len(lines)))
  else:indices=[i for i,l in enumerate(lines) if re.search(terms[0],l)]
  for i in indices:print(f'{i+1}: {lines[i]}')
