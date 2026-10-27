from pathlib import Path
import json,hashlib,re,csv,sys
ROOT=Path('.'); JOB=Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013-counter'
def read(p):return Path(p).read_text(encoding='utf-8-sig')
def obj(p):return json.loads(read(p))
def jl(p):return [json.loads(s) for s in read(p).splitlines() if s]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def put(n,x): (JOB/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def walk(v,p=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from walk(x,p+'/'+k)
 elif isinstance(v,list):
  for k,x in enumerate(v):yield from walk(x,p+'/'+str(k))
 else:yield p,v
def ptr(v,p):
 for k in p.strip('/').split('/'):
  v=v[int(k)] if isinstance(v,list) else v[k]
 return v
def log(mode,detail):
 with (JOB/'reading-events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'mode':mode,**detail},ensure_ascii=False)+'\n')
P=obj(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json')
if sys.argv[1]=='prepare':
 records=[('P/item_records',P['item_records'])]+[(Path(a['formal_target_path']).name,jl(ROOT/a['candidate_local_path'])) for a in P['attachments'] if a['formal_target_path'].endswith('.jsonl')]
 seen={};units=[];refs=[]
 for name,rr in records:
  for p,v in walk(rr):
   if not isinstance(v,str) or not v:continue
   if len(v)<45 and not any('\u4e00'<=c<='\u9fff' for c in v):continue
   if re.fullmatch('[A-Fa-f0-9]{64}',v) or (len(v.split())==1 and ('/' in v or '\\' in v)):continue
   if v not in seen:seen[v]=len(units);units.append({'id':len(units),'first':name+p,'text':v})
   refs.append({'path':name+p,'unit':seen[v]})
 assert units==jl(C/'exact-text-units.jsonl');assert refs==jl(C/'exact-text-references.jsonl')
 docs=obj(C/'reading-boundary.json')['full_text_documents']; texts={d['path']:read(ROOT/d['path']) for d in docs}
 for d in docs:assert sha(ROOT/d['path'])==d['sha256']
 reuse=[];new=[]
 for u in units[1575:]:
  match=next((p for p,s in texts.items() if u['text'] in s),None)
  if match:reuse.append({**u,'read_document':match})
  else:new.append({'source':'unit:'+str(u['id']),'path':u['first'],'text':u['text']})
 remaining=obj(C/'remaining-chain-texts.json'); raw={}
 for r in remaining['references']:
  p=r['path']
  if p not in raw:
   raw[p]=list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig',newline=''),delimiter='\t')) if p.endswith('.tsv') else obj(ROOT/p)
  v=ptr(raw[p],r['pointer'])
  if 'new_text_id' in r:assert v==remaining['unseen'][r['new_text_id']]['text']
  elif r['read_reference'].startswith('exact-text-unit:'):assert v==units[int(r['read_reference'].split(':')[1])]['text']
  else:assert v in read(ROOT/r['read_reference'])
 for u in remaining['unseen']:new.append({'source':'remaining:'+str(u['id']),'path':u['path']+u['pointer'],'text':u['text']})
 # Do not infer reading from this mapping. Only actually displayed chunks are new reading.
 (JOB/'effective-texts-to-read.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in new),encoding='utf8')
 put('exact-reuse-verification.json',{'unit_count':len(units),'references':len(refs),'source_dictionary_matches':True,'remaining_references_verified':len(remaining['references']),'full_document_reuse':reuse,'new_text_count':len(new),'scope_limit':'Exact navigation validation, not literary acceptance or a transferred reading claim.'})
 chunks=[];a=0;n=0
 for i,x in enumerate(new):
  z=len(x['text'])+len(x['path'])+60
  if n+z>11000 and i>a:chunks.append([a,i]);a=i;n=0
  n+=z
 chunks.append([a,len(new)]);put('reading-chunks.json',chunks)
 print('VERIFIED units',len(units),'refs',len(refs),'exact document reuse',len(reuse),'new texts',len(new),'chars',sum(len(x['text']) for x in new),'chunks',len(chunks))
elif sys.argv[1]=='chunk':
 k=int(sys.argv[2]);a,b=obj(JOB/'reading-chunks.json')[k];rr=jl(JOB/'effective-texts-to-read.jsonl')
 print('CHUNK',k,'RANGE',a,b)
 for i in range(a,b):
  x=rr[i];print(x['source'],x['path'],x['text'])
 log('effective-exact-text-chunk',{'chunk':k,'start':a,'end_exclusive':b,'file':'effective-texts-to-read.jsonl'})
elif sys.argv[1]=='short':
 n=sys.argv[2];a,b=map(int,sys.argv[3:5]);rr=obj(C/n)
 for i,x in enumerate(rr[a:b],a):print(i,x[0],x[1][0] if n=='short-literary-strings.json' else x[1:], 'refs='+str(len(x[1])) if n=='short-literary-strings.json' else '')
 log('short-exact-fields',{'file':n,'start':a,'end_exclusive':b})
