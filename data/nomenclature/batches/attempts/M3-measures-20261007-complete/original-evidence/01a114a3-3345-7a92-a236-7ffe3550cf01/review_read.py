import json, pathlib, hashlib, sys, collections
ROOT=pathlib.Path('.')
P=ROOT/'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02'
JOB=pathlib.Path(__file__).resolve().parent
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
D=read(P/'use-map.json')
def maps(label):
 m=next(x for x in D['inherited_maps'] if x['label']==label)
 rows=[json.loads(s) for s in (ROOT/m['path']).read_text(encoding='utf-8-sig').splitlines()]
 out=[]
 for n,r in enumerate(rows,1):
  for t in r.get('targets',[r]):
   out.append(dict(line=n,anchor=r.get(m['anchor_field']),item=t.get(m['item_field']),english=t.get(m['english_field']),data=r if t is r else {**r,'targets':[t]}))
 return out
if sys.argv[1]=='verify':
 lock=read(P/'handoff-locks.json'); checks=[]
 for key,base in [('repository_inputs',ROOT),('local_input_snapshots',P),('literary_outputs',P),('auxiliary_outputs',P)]:
  for x in lock[key]:
   f=base/x['path']; actual=sha(f); checks.append(dict(group=key,path=str(f),expected=x['sha256'],actual=actual,match=actual==x['sha256']))
 identities=[]
 for job in [P,JOB]+list(dict.fromkeys((ROOT/x['path']).parent for x in D['inherited_maps']))+[ROOT/'build/cli-construction/m3-measures-time-naming-20261006-h/job-01']:
  with (job/'stdout.jsonl').open(encoding='utf-8-sig') as f: first=json.loads(f.readline())
  identities.append(dict(path=str(job/'stdout.jsonl'),first_record=first))
 result=dict(p_handoff_sha256=sha(P/'handoff-locks.json'),checks=checks,identities=identities)
 (JOB/'input-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(checks=len(checks),mismatches=[x for x in checks if not x['match']],identities=identities),ensure_ascii=False,indent=2))
elif sys.argv[1]=='map':
 label=sys.argv[2]; start=int(sys.argv[3]); end=int(sys.argv[4]); groups={}
 for r in maps(label):
  key=(r['item'],r['english'])
  groups.setdefault(key,[]).append(r)
 print(label,'groups',len(groups))
 for i,((item,en),rows) in enumerate(groups.items(),1):
  if start<=i<=end:
   print(f'{i}|{item}|lines '+','.join(str(x['line']) for x in rows)+'|'+str(en))
elif sys.argv[1]=='rows':
 label=sys.argv[2]; nums=set(map(int,sys.argv[3].split(',')))
 for r in maps(label):
  if r['line'] in nums: print(json.dumps(r,ensure_ascii=False))
elif sys.argv[1]=='pmap':
 for key in sys.argv[2:]: print(key,json.dumps(D[key],ensure_ascii=False,indent=2))
elif sys.argv[1]=='chinese':
 d=read(P/'inputs/selected-chinese.json')
 for key in sys.argv[2:]: print(key,json.dumps(d[key],ensure_ascii=False,indent=2))
elif sys.argv[1]=='batch':
 kind=sys.argv[2]; start=int(sys.argv[3]); end=int(sys.argv[4])
 if kind in ['local','ke']:
  d=read(P/('inputs/local-context.json' if kind=='local' else 'inputs/ke-followup.json'))
  rows=d['paragraphs']
 else:
  ids=set()
  for item,x in D['inherited_h_small_families']['entries'].items(): ids.update(x.get('adopt',[]))
  for x in D['h_length_predecessors']: ids.update(x['anchors'])
  rows=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines() if json.loads(s)['paragraph_id'] in ids]
 if isinstance(rows,dict): rows=list(rows.values())
 print(kind,'total',len(rows))
 for i,r in enumerate(rows,1):
  if start<=i<=end: print(i,r['paragraph_id'],r['zh_critical'])
elif sys.argv[1]=='context':
 ids=set(sys.argv[2:])
 for line in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines():
  r=json.loads(line)
  if r.get('paragraph_id') in ids: print(json.dumps(r,ensure_ascii=False))
