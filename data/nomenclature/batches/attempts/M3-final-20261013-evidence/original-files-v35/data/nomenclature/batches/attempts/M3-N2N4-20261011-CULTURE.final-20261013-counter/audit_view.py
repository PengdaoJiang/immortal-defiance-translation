import json,pathlib,re,hashlib,sys,collections
from read_review import ROOT,JOB,P,sha,record
d=json.loads((ROOT/P).read_text(encoding='utf-8-sig'))
att={pathlib.PurePosixPath(a['formal_target_path']).name:a for a in d['attachments']}
def asset(name):
 p=ROOT/att[name]['candidate_local_path']; return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def leaves(v,p=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from leaves(x,p+'/'+k)
 elif isinstance(v,list):
  for k,x in enumerate(v):yield from leaves(x,p+'/'+str(k))
 else:yield p,v
def init():
 # Exact text already displayed in full old literary records; no summarization.
 old=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'
 docs={str(x.relative_to(ROOT)).replace('\\','/'):x.read_text(encoding='utf-8-sig') for x in old.glob('*.md') if x.name in ['adjudication.md','P-BL-producer.md','P-BZ-producer.md','P-CU-producer.md','P-BL-use-decisions.md','P-BZ-use-decisions.md','P-CU-use-decisions.md','P-CU-forms.md','C-DD-review.md','C-DD-item-review.md','C-DD-use-review.md','C-DD-forms-review.md','P-BL-n2-sources.md','P-BZ-n2-sources.md','P-CU-n2-sources.md','C-DD-external-review.md','C-DD-reading-scope.md']}
 seen={}; reuse=[]; out=[]
 def show(v,p):
  for key,x in leaves(v,p):
   if x in ('',None):continue
   if isinstance(x,str) and len(x)>60:
    if re.fullmatch('[a-fA-F0-9]{64}',x):continue
    if x in seen:
     reuse.append({'pointer':key,'exact_ref':seen[x]});continue
    known=next((k for k,t in docs.items() if x in t),None)
    if known:reuse.append({'pointer':key,'exact_substring_of':known});seen[x]=key;continue
    seen[x]=key
   # Navigation and hashes are machine checked separately; all substantive fields retained.
   if re.search(r'(?:sha256|_path|_asset|/path|source_tuple|source_key|_receipt|selection_locator|effective_A_|/candidate_ids/|/actual_uses/|/linked_item_ids/|/packages/|/source_path|/formal_target_path)',key):continue
   if isinstance(x,str) and (x.startswith(('data/','build/','C:/')) or re.fullmatch('[A-Fa-f0-9]{64}',x)):continue
   out.append(key+' = '+json.dumps(x,ensure_ascii=False))
 for n,i in enumerate(d['item_records']):
  out.append('ITEM '+str(n)+' '+i['item_id'])
  show(i,'/'+str(n))
 (JOB/'current-fields-view.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
 # All actual and bounded shared records, losslessly interned, including old/before labels.
 seen={};u=[];original=out;out=u
 for name in ['actual-use-current.jsonl','shared-package-bounded-records.jsonl','shared-additional-source-records.jsonl','exact-P-promotion-representations.jsonl','current-P-use-carrier-operations.jsonl']:
  for n,v in enumerate(asset(name)):
   out.append('RECORD '+name+' '+str(n+1));show(v,'/'+name+'/'+str(n+1))
 (JOB/'all-uses-view.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
 (JOB/'exact-text-reuse.json').write_text(json.dumps(reuse,ensure_ascii=False,indent=2),encoding='utf-8')
 print('fields',len(original),sum(map(len,original)),'uses',len(u),sum(map(len,u)),'reuse',len(reuse))
def page(file,start,end):
 p=JOB/file;lines=p.read_text(encoding='utf-8-sig').splitlines()
 for n in range(start-1,min(end,len(lines))):print(f'{n+1}: {lines[n]}')
 record(p,'lines',start,min(end,len(lines)))
def table():
 out=[]
 for n,i in enumerate(d['item_records']):
  x=i['exact_current_projection'];s=x['selection'];p=x['promotion']
  z={'index':n,'item':i['item_id'],'zh':x['item']['zh_form'],'main':s['english_main'],
   'candidates':[{k:v for k,v in r.items() if k in ['rendering_id','english_form','strategy','status']} for r in x['rendering_candidates']],
   'owners':[{k:v for k,v in o.items() if k in ['term_id','entity_id','en_preferred','en_name','en_forbidden','status','english','variant']} for o in p['owner_rows']],
   'aliases':p['matching_alias_rows'],'variants':p['matching_variant_rows'],'relations':p['entity_relation_rows'],
   'ENPR':[{k:v for k,v in e.items() if k in ['precedent_id','english_form','source_id','evidence_type','status']} for e in x['english_precedents']]}
  out.append(json.dumps(z,ensure_ascii=False))
 (JOB/'item-values.jsonl').write_text('\n'.join(out)+'\n',encoding='utf-8')
 print(len(out),sum(map(len,out)))
def useview():
 old=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'
 docs={str(x.relative_to(ROOT)).replace('\\','/'):x.read_text(encoding='utf-8-sig') for x in old.glob('*.md')}
 known=set(json.loads((JOB/'projection-text-dictionary.json').read_text(encoding='utf-8')))
 reuse=[];out=[]
 metadata=re.compile(r'(sha256|(?:^|_)(?:path|locator)$|^selection_source$|^source_tuple$|^line_text$|^literal_navigation$|^n2_locator$|^chinese_input$|_id$|_ids$|^package$|^route$|^record_number$|^bytes$)')
 for name in ['actual-use-current.jsonl','shared-package-bounded-records.jsonl','shared-additional-source-records.jsonl','exact-P-promotion-representations.jsonl','current-P-use-carrier-operations.jsonl']:
  for n,v in enumerate(asset(name),1):
   cur=v.get('current_projection',v)
   out.append(f'RECORD {name}:{n} '+json.dumps({k:cur[k] for k in ['item_id','selected_english_main','associated_item_ids','associated_english_mains'] if k in cur},ensure_ascii=False))
   for p,x in leaves(cur):
    key=p.rsplit('/',1)[-1]
    if x in ('',None) or not isinstance(x,str):continue
    if metadata.search(key) or x.startswith(('build/','data/','http','C:/')) or re.fullmatch('[A-Fa-f0-9]{64}',x):continue
    if x in known:
     reuse.append([name,n,p,'exact-text-already-displayed']);continue
    match=next((k for k,t in docs.items() if len(x)>35 and x in t),None)
    if match:
     reuse.append([name,n,p,match]);known.add(x);continue
    known.add(x);out.append(p+' = '+json.dumps(x,ensure_ascii=False))
 (JOB/'uses-content.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
 (JOB/'uses-exact-reuse.json').write_text(json.dumps(reuse,ensure_ascii=False,indent=2),encoding='utf-8')
 print(len(out),sum(map(len,out)),len(reuse))
if __name__=='__main__':
 if sys.argv[1]=='init':init()
 elif sys.argv[1]=='table':table()
 elif sys.argv[1]=='useview':useview()
 elif sys.argv[1]=='page':page(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
