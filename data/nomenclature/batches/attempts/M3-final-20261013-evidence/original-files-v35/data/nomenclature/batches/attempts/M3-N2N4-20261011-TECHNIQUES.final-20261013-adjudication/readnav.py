import json,pathlib,hashlib,csv,io,sys,re,collections
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
CP='data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013-counter/'
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013.producer.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):return (ROOT/p).read_text('utf-8-sig')
def js(p):return json.loads(read(p))
P=js(PP); C=js(CP+'counter-review.json'); LOCKS=js(CP+'input-locks.json')['files']
def path(i):return LOCKS[i]['readable_path']
def table(p):return list(csv.DictReader(io.StringIO(read(p)),delimiter='\t'))
def emit(v):print(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def log(v):
 with (JOB/'read-navigation-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(v,ensure_ascii=False)+'\n')
def leaves(v,p=''):
 if isinstance(v,dict):
  for k,w in v.items():yield from leaves(w,p+'/'+k)
 elif isinstance(v,list):
  for i,w in enumerate(v):yield from leaves(w,p+'/'+str(i))
 else:yield p,v
def main():
 a=sys.argv[1]
 if a=='read':
  p=path(int(sys.argv[2])) if sys.argv[2].isdigit() else sys.argv[2]; ls=read(p).splitlines(); x=int(sys.argv[3]) if len(sys.argv)>3 else 1; y=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
  print('FILE',p,'TOTAL',len(ls))
  for i in range(x-1,min(y,len(ls))):print(str(i+1)+': '+ls[i])
  log({'file':p,'sha256':sha(ROOT/p),'lines':[x,min(y,len(ls))],'kind':'displayed-raw'})
 elif a=='items':
  us=[json.loads(s) for s in read(path(1)).splitlines()];x,y=map(int,sys.argv[2:4])
  for i,z in enumerate(P['item_records'][x:y],x):
   q=z['exact_current_projection']; it=q['item']; s=q['selection'];print(f'[{i}] {z["item_id"]} {it["zh_form"]} @{it["context_anchor"]} => {s["english_main"]} /{z["selected_rendering_id"]}/{it["canonical_owner_id"]}')
   print('中文',it['notes']);print('候选',[(v['rendering_id'],v['english_form'],v['strategy'],v['status']) for v in q['rendering_candidates']])
   print('OWNER',[(v.get('zh'),v.get('en_preferred'),v.get('en_forbidden'),'=上述中文' if v.get('definition_or_scope')==it['notes'] else v.get('definition_or_scope'),v.get('notes')) for v in q['promotion']['owner_rows']])
   for u in us:
    cp=u['current_projection']; pl=cp['payload']
    if cp.get('item_id')!=z['item_id']:continue
    if 'zh_critical' in pl:print('源',pl['zh_critical'])
    else:
     pu=pl['package_specific_actual_use_payload'];ar=pu.get('effective_A_disposition_row',{});print('用法',ar.get('effective_local_limit'),ar.get('inherited_parts'),ar.get('pending_or_installation_limit'))
     for k,v in pu.items():
      if k not in ('effective_A_disposition_row','effective_P_selection_row'):emit({k:v})
     for k in ('applicable_local_after_payloads','current_P_composition','current_P_naming_composition'):
      if pl.get(k):emit({k:pl[k]})
   cr=C['item_reviews'][i];print('C',cr['recommendation'],cr['independent_reason']);
   if q['name_analysis']:emit({'NAME':q['name_analysis']})
   if z['n2_correspondence']:emit({'N2':z['n2_correspondence']})
   for k in ('matching_alias_rows','matching_variant_rows','entity_relation_rows'):
    if q['promotion'][k]:emit({k:q['promotion'][k]})
  log({'kind':'items-P-C-current-use','range0':[x,y]})
 elif a=='compact':
  x,y=map(int,sys.argv[2:4]); bz={r['item_id']:r for r in table(path(39))};cg={r['item_id']:r for r in table(path(63))};us=[json.loads(s) for s in read(path(1)).splitlines()]
  for i,z in enumerate(P['item_records'][x:y],x):
   q=z['exact_current_projection'];it=q['item'];sid=z['item_id'];pr=bz[sid];cr=C['item_reviews'][i]
   print(i,sid,it['zh_form'],'=>',q['selection']['english_main']);print('P-BZ',pr['english_main'],pr['choice_and_use']);
   seen={pr['choice_and_use']}
   for u in us:
    cp=u['current_projection'];pl=cp['payload']
    if cp.get('item_id')!=sid or 'zh_critical' in pl:continue
    pu=pl['package_specific_actual_use_payload'];ar=pu.get('effective_A_disposition_row',{})
    for k in ['effective_local_limit','inherited_parts','pending_or_installation_limit']:
     v=ar.get(k)
     if v and v not in seen:print(k,v);seen.add(v)
   cv=cg[sid]['inherited_p_limit']
   if cv not in seen:print('CG旧限',cv)
   print('C',cr['recommendation'],cr['independent_reason'])
  log({'kind':'445-P-BZ-selection-current-A-limits-C-full-reason','range0':[x,y],'BL_full_previously_read':True})
 elif a=='residual':
  rows=[json.loads(s) for s in read(CP+'projection-residual-navigation.jsonl').splitlines()];x,y=map(int,sys.argv[2:4]);print('TOTAL',len(rows))
  for r in rows[x:y]:print(r['n'],r['field'],r['literal']);print('refs',r.get('references') if len(r.get('references',[]))<20 else 'complete reference mapping retained in locked C navigation; '+str(len(r['references'])))
  log({'kind':'P-literal-template-residuals','range0':[x,y]})
 elif a=='unique':
  p=path(int(sys.argv[2])) if sys.argv[2].isdigit() else sys.argv[2]; txt=read(p); obj=[json.loads(s) for s in txt.splitlines()] if p.endswith('.jsonl') else (table(p) if p.endswith('.tsv') else json.loads(txt));seen={};rows=[]
  for ptr,v in leaves(obj):
   if v in ('',None) or not isinstance(v,(str,int,float,bool)):continue
   if isinstance(v,str) and (re.fullmatch('[A-Fa-f0-9]{64}',v) or v.startswith(('build/','data/','docs/'))):continue
   key=(type(v).__name__,str(v))
   if key not in seen:seen[key]=len(rows);rows.append({'ptr':ptr,'value':v,'also':[]})
   else:rows[seen[key]]['also'].append(ptr)
  x,y=map(int,sys.argv[3:5]);print('FILE',p,'UNIQUE',len(rows))
  for i,v in enumerate(rows[x:y],x):print(i,v['ptr'],v['value'])
  (JOB/('navigation-'+str(sys.argv[2]).replace('/','_').replace(':','_')+'.json')).write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
  log({'file':p,'sha256':sha(ROOT/p),'kind':'unique-literal-leaves','range0':[x,min(y,len(rows))],'total':len(rows)})
 elif a=='check':
  out=[]
  for f in LOCKS:
   p=ROOT/f['readable_path'];actual=sha(p);out.append({'path':f['path'],'readable_path':f['readable_path'],'sha256':actual,'expected_sha256':f['sha256'],'matches':actual==f['sha256'],'kind':'mechanical-only-unless-read-log'})
  for n in ['counter-review.json','output-locks.json','review.md','item-review.tsv','reading-scope.md','findings.json','source-window-1.json']:
   p=CP+n;out.append({'path':p,'sha256':sha(ROOT/p),'kind':'C-archive'})
  (JOB/'input-locks.json').write_text(json.dumps({'files':out},ensure_ascii=False,indent=2),encoding='utf-8');emit({'count':len(out),'mismatch':[v for v in out if v.get('matches')==False]})
if __name__=='__main__':main()
