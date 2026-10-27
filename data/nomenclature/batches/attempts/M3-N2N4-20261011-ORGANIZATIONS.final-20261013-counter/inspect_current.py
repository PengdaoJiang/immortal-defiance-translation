import review_tools as t
import json,collections,sys
a=t.P['attachments']
assets={x['formal_target_path'].split('/')[-1]:x for x in a}
def rows(name):
 return [json.loads(s) for s in t.resolve(assets[name]['candidate_local_path']).read_text(encoding='utf8').splitlines()]

def walk(v,p=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from walk(x,p+'/'+k)
 elif isinstance(v,list):
  for k,x in enumerate(v):yield from walk(x,p+'/'+str(k))
 else:yield p,v

def corpus():
 # Exact leaf deduplication only: no paraphrase, no title/condition removal.
 records=[('P/item_records',t.P['item_records'])]
 records += [(n,rows(n)) for n in assets if n.endswith('.jsonl')]
 seen={};units=[];references=[]
 for name,rr in records:
  for path,v in walk(rr):
   if not isinstance(v,str) or not v:continue
   if len(v)<45 and not any('\u4e00'<=c<='\u9fff' for c in v):continue
   if t.re.fullmatch('[A-Fa-f0-9]{64}',v):continue
   if len(v.split())==1 and ('/' in v or '\\' in v):continue
   if v not in seen:
    seen[v]=len(units);units.append({'id':len(units),'first':name+path,'text':v})
   references.append({'path':name+path,'unit':seen[v]})
 (t.JOB/'exact-text-units.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in units),encoding='utf8')
 (t.JOB/'exact-text-references.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in references),encoding='utf8')
 print('units',len(units),'characters',sum(len(x['text']) for x in units))

def show_units(start,end):
 rr=[json.loads(s) for s in (t.JOB/'exact-text-units.jsonl').read_text(encoding='utf8').splitlines()]
 for x in rr[start:end]:print(x['id'],x['first'],x['text'])

def normalized_items():
 seen={};out=[]
 for i,x in enumerate(t.P['item_records']):
  p=x['exact_current_projection'];sel=p['selection']; item=p['item']
  substitutions=[]
  for s,tag in [(sel['english_main'],'MAIN'),(item['zh_form'],'ZH')]:
   if s:substitutions.append((s,'{'+tag+'}'))
  # Only explicit pinyin control and semantic root quoted in stock REND prose.
  for c in p['rendering_candidates']:
   for pattern,tag in [(r"atonal pinyin '([^']+)'",'CONTROL'),(r"root '([^']+)'",'ROOT'),(r"boundary '([^']+)' \+ '([^']+)'",None)]:
    m=t.re.search(pattern,c.get('phonology_review','')+' '+c.get('semantic_review','')+' '+c.get('morphology_review',''))
    if m:
     if tag:substitutions.append((m[1],'{'+tag+'}'))
     else:substitutions.extend([(m[1],'{ROOT}'),(m[2],'{HEAD}')])
  substitutions=sorted(set(substitutions),key=lambda z:-len(z[0]))
  novel=[];refs=[]
  for path,v in walk(x):
   if not isinstance(v,str) or not v:continue
   if t.re.fullmatch('[A-Fa-f0-9]{64}',v):continue
   if len(v.split())==1 and ('/' in v or '\\' in v):continue
   if len(v)<40 and not any('\u4e00'<=c<='\u9fff' for c in v):continue
   z=v
   for old,new in substitutions:z=z.replace(old,new)
   if z not in seen:seen[z]='N'+str(len(seen));novel.append([path,seen[z],z])
   refs.append([path,seen[z]])
  out.append({'index':i,'item':x['item_id'],'zh':item['zh_form'],'main':sel['english_main'],'selected':sel['rendering_id'],'owner':p['promotion']['owner_id'],'substitutions':substitutions,'candidates':[[c['rendering_id'],c['english_form'],c['strategy'],c['status']] for c in p['rendering_candidates']],'novel':novel,'references':refs})
 (t.JOB/'normalized-items.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
 print('new texts',len(seen),'characters',sum(len(x) for x in seen))

def normshow(start,end):
 rr=[json.loads(s) for s in (t.JOB/'normalized-items.jsonl').read_text(encoding='utf8').splitlines()]
 for x in rr[start:end]:
  print('\nITEM',x['index'],x['item'],x['zh'],x['main'],x['selected'],x['owner']);print('substitutions',x['substitutions']);print('candidates',x['candidates'])
  for path,n,z in x['novel']:print(n,path,z)
 t.log(t.PP,'lossless-normalized-item-new-text-and-shared-reference',{'start_index':start,'end_index_exclusive':end,'normalization_file':'normalized-items.jsonl','repeat_policy':'identical after recorded explicit substitutions; references retained; short IDs and empty values mechanically checked separately'})

if __name__=='__main__':
 if sys.argv[1]=='structure':
  for name in ['actual-use-current.jsonl','additional-current-use-projections.jsonl','shared-root-use-components.jsonl','exact-P-scope-handoffs.jsonl']:
   rr=rows(name);print(name,len(rr));print(json.dumps(rr[0],ensure_ascii=False,indent=2));print('rootkeys',collections.Counter(tuple(x.keys()) for x in rr))
 elif sys.argv[1]=='corpus':corpus()
 elif sys.argv[1]=='units':show_units(int(sys.argv[2]),int(sys.argv[3]))
 elif sys.argv[1]=='normalize':normalized_items()
 elif sys.argv[1]=='norm':normshow(int(sys.argv[2]),int(sys.argv[3]))
