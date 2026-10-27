from show_items import *
import csv
mode=sys.argv[1]
if mode=='short':
 for x in P['item_records'][:28]:
  s=sources[x['item_id']]
  v=s.get('pronunciation_review',{})
  if s.get('locked_short_form_decisions') or v.get('dictionary_alternatives') or v.get('checked_readings'):print(dump([x['item_id'],s.get('locked_short_form_decisions'),v]))
if mode=='omitted':
 seen=set()
 for k in ['whole_book_use_binding','inherited_from']:
  for n,s in sources.items():
   v=s.get(k)
   if not v:continue
   if k=='whole_book_use_binding' and isinstance(v,dict):v={a:b for a,b in v.items() if a not in ['selector','candidate_mapping_row_count']}
   if k=='inherited_from':v={a:b for a,b in v.items() if a!='item_id'}
   t=dump(v)
   if t not in seen:seen.add(t);print(n,k,t)
if mode=='C':
 a=resolve('build/cli-construction/m3-resume-review-rework-20261007-ax/job-04/item-review.tsv')
 rows=list(csv.DictReader(a.open(encoding='utf-8-sig'),delimiter='\t'));seen=set()
 out=[]
 for i,r in enumerate(rows):
  new={k:v for k,v in r.items() if v not in seen and len(v)>10};seen.update(r.values());out.append([i,r.get('item_id'),new])
 for z in out[int(sys.argv[2]):int(sys.argv[3])]:print(dump(z))
if mode=='titles':
 for x in asset('actual-use-current.jsonl')[2+int(sys.argv[2]):2+int(sys.argv[3])]:
  p=x['current_projection']['payload'];print(dump(p))
if mode=='shared':
 a=asset('shared-package-bounded-records.jsonl')
 for z in a[int(sys.argv[2]):int(sys.argv[3])]:print(dump(z))
