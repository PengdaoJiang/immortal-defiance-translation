"""Read-only input inspection; all generated review evidence stays in this job."""
from pathlib import Path
import json, hashlib, sys

HERE = Path(__file__).resolve().parent
ROOT = Path(r'.')
BASE = ROOT / 'build/cli-construction'
LAYERS = {
 'W': BASE / 'm3-three-natural-packages-producer-20261007-w/job-02',
 'AY': BASE / 'm3-resume-natural-producers-20261007-ay/job-02',
 'BS': BASE / 'm3-places-resume-titles-counter-20261007-bs/job-01',
}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p): return p.read_text(encoding='utf-8-sig')
def record(p): return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def main():
 cmd=sys.argv[1]
 if cmd=='verify':
  manifest=LAYERS['BS']/'handoff-locks.json'
  expected='8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD'
  assert sha(manifest)==expected
  m=json.loads(read(manifest)); checked={}
  def walk(x):
   if isinstance(x,dict):
    key='fixed_path' if 'fixed_path' in x else 'path'
    if key in x and 'sha256' in x:
     p=Path(x[key]); actual=record(p); assert actual['sha256']==x['sha256'],str(p)
     checked[str(p)]=actual
    for v in x.values():walk(v)
   elif isinstance(x,list):
    for v in x:walk(v)
  walk(m)
  identity={}
  for name,p in [('C',HERE),*LAYERS.items()]:
   with (p/'stdout.jsonl').open(encoding='utf-8-sig') as f: first=f.readline()
   identity[name]=json.loads(first) if first.strip() else {'unavailable':'host stream empty'}
  report={'direct_handoff':record(manifest),'verified_inputs':list(checked.values()),'identity_events':identity,
   'literary_files':[{'layer':k,**record(p/n),'lines':len(read(p/n).splitlines())} for k,p in LAYERS.items() for n in ['producer.md','use-review.md','sources.md']]}
  (HERE/'input-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  print(json.dumps({'verified':len(checked),'identity':identity,'literary_files':report['literary_files']},ensure_ascii=False,indent=2))
 elif cmd=='read':
  layer,name,start,end=sys.argv[2:6];p=LAYERS[layer]/name
  lines=read(p).splitlines(); start=int(start);end=min(int(end),len(lines))
  print(f'{layer}/{name} lines {start}-{end}/{len(lines)}')
  for n in range(start-1,end):print(f'{n+1}: {lines[n]}')
 elif cmd=='context':
  pars=[json.loads(s) for s in read(LAYERS['W']/'inputs/paragraphs.jsonl').splitlines() if s.strip()]
  lookup={p['paragraph_id']:i for i,p in enumerate(pars)}
  radius=int(sys.argv[2]); targets=sys.argv[3:]; selected={}
  for anchor in targets:
   i=lookup[anchor]
   for p in pars[max(0,i-radius):i+radius+1]:selected[p['paragraph_id']]=p
  dest=HERE/'chinese-context-read.jsonl'
  with dest.open('a',encoding='utf-8') as f:
   for p in selected.values():
    print(p['paragraph_id'],p['zh_critical']); f.write(json.dumps(p,ensure_ascii=False)+'\n')
 elif cmd=='file':
  p=Path(sys.argv[2]);start=int(sys.argv[3]);end=int(sys.argv[4]);lines=read(p).splitlines()
  end=min(end,len(lines))
  with (HERE/'direct-read-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({**record(p),'first_line':start,'last_line':end},ensure_ascii=False)+'\n')
  for n in range(start-1,end):print(f'{n+1}: {lines[n]}')
 elif cmd=='items':
  p=Path(sys.argv[2]);ids=set(sys.argv[3:]);out=[]
  for i,s in enumerate(read(p).splitlines(),1):
   obj=json.loads(s)
   if obj.get('item_id') in ids:
    out.append({'line':i,'record':obj});print(i,json.dumps(obj,ensure_ascii=False))
  with (HERE/'direct-read-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({**record(p),'item_ids':sorted(ids),'selected_lines':[x['line'] for x in out]},ensure_ascii=False)+'\n')
 elif cmd=='pdf':
  import fitz
  p=LAYERS['W']/'inputs'/sys.argv[2];doc=fitz.open(p);pages=[int(x) for x in sys.argv[3:]]
  for i in pages:
   print(f'PDF PAGE INDEX {i} / {p.name}');print(doc[i].get_text())
  with (HERE/'direct-read-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({**record(p),'pdf_zero_based_pages':pages,'access':'text extraction only'},ensure_ascii=False)+'\n')
if __name__=='__main__':main()
