import csv, json, pathlib, re, collections, hashlib
R=pathlib.Path(r'.')
J=pathlib.Path(r'.\build\cli-construction\m3-first-production-20261006-a\job-04')
ids=['NOM-002171','NOM-002307','NOM-002367','NOM-002606','NOM-002686','NOM-002966','NOM-001646','NOM-001836','NOM-001840','NOM-001893','NOM-000101','NOM-000356','NOM-000508','NOM-000561','NOM-000706','NOM-000970','NOM-000981','NOM-001343']
expected={'NOM-002171':'欧阳天','NOM-002307':'欧阳群','NOM-002367':'南宫寒','NOM-002606':'上官云','NOM-002686':'司马如风','NOM-002966':'慕容卓','NOM-001646':'东临泰','NOM-001836':'上官墨','NOM-001840':'端木极','NOM-001893':'司马云','NOM-000101':'司徒南','NOM-000356':'司马云南','NOM-000508':'慕容云','NOM-000561':'欧阳华','NOM-000706':'申公虎','NOM-000970':'司马墨','NOM-000981':'欧阳隆','NOM-001343':'欧阳慧'}
def table(n):
 with (R/'data'/'nomenclature'/f'{n}.tsv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
items={x['item_id']:x for x in table('items') if x['item_id'] in ids}
forms=[x for x in table('forms') if x['item_id'] in ids]
names=[x for x in table('name-analysis') if x['item_id'] in ids and x['status']!='superseded']
print('SCOPE items',len(items),'current name rows',len(names),'forms',len(forms))
for id in ids:
 fs=[x for x in forms if x['item_id']==id]
 ns=[x for x in names if x['item_id']==id]
 print('ROW',id,expected[id],'kind=',items.get(id,{}).get('kind'),'status=',items.get(id,{}).get('research_status'),'name=',[(x['structure_type'],x['surname_zh'],x['given_name_zh'],x['status']) for x in ns],'forms=',[(x['zh_form'],x['relation_type'],x['context_anchor']) for x in fs])
# disposition entries mentioning target via canonical item id. Show only identity/linkage + selected required claims.
d=json.loads((R/'build'/'cli-construction'/'root-m2-combined-20261004-p'/'nomenclature'/'input-dispositions.json').read_text(encoding='utf-8'))
print('DISPOSITION schema',d.keys(),'dispositions-count',len(d['dispositions']))
for id in ids:
 hits=[]
 for x in d['dispositions']:
  s=json.dumps(x,ensure_ascii=False)
  if id in s or expected[id] in s:
   hits.append(x)
 print('DISP',id,'n=',len(hits))
 for x in hits:
  # Compact only linkage/disposition fields; preserve claim IDs.
  print({k:v for k,v in x.items() if k in ('input_id','item_ids','required_claim_ids','disposition','selected_claim_ids','group_id','evidence_ids','source_ids')})
# Candidate scan of critical paragraphs by exact canonical names, not ownership judgment.
targets=sorted(((s,id) for id,s in expected.items()),key=lambda t:(-len(t[0]),t[0]))
cands=[]; counts=collections.Counter(); ids_by_pid=collections.defaultdict(set)
p=R/'build'/'manifests'/'paragraphs.jsonl'
with p.open(encoding='utf-8') as f:
 for line in f:
  x=json.loads(line); txt=x['zh_critical']; found=[]
  for form,id in targets:
   start=0
   while True:
    i=txt.find(form,start)
    if i<0: break
    found.append({'item_id':id,'surface':form,'start':i,'end':i+len(form)})
    start=i+1
  if found:
   uniq=sorted({z['item_id'] for z in found})
   for z in found: counts[z['item_id']]+=1
   for id in uniq: ids_by_pid[id].add(x['paragraph_id'])
   cands.append({'paragraph_id':x['paragraph_id'],'source_unit_id':x['source_unit_id'],'zh_critical':txt,'hits':found})
with (J/'surface-candidates.jsonl').open('w',encoding='utf-8',newline='\n') as f:
 for x in cands:f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
print('PARAGRAPH_CANDIDATE_RECORDS',len(cands),'DIRECT_MATCHES',sum(counts.values()))
for id in ids: print('HITS',id,expected[id],counts[id],'paragraphs',len(ids_by_pid[id]))
# Metadata surfaces; targeted not broad corpus.
for fname in ['source-units.jsonl','paratext.jsonl','volumes.jsonl']:
 path=R/'build'/'manifests'/fname; found=[]
 with path.open(encoding='utf-8') as f:
  for line in f:
   x=json.loads(line); s=json.dumps(x,ensure_ascii=False)
   if any(form in s for form,_ in targets): found.append(x)
 print('META',fname,'records',len(found))
 for x in found[:30]: print(json.dumps(x,ensure_ascii=False)[:1800])
