"""Read-only comparison of the exact v7 delivery and this P's frozen choices."""
import copy,csv,hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013';STD=M/'standard-packages-representations-v7';C=M/'all-scopes-v5';CR=C/'candidate-root'
OLD=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final/candidate-root'
F=P/'final-candidate-check-20261013';REP=P/'final-standard-check-20261013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def tsv(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def rel(p):return p.relative_to(ROOT).as_posix()
def save(n,x,lines=False):
 b=(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x) if lines else json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
 p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
def walk(x,ptr=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from walk(v,ptr+'/'+k)
 elif isinstance(x,list):
  for k,v in enumerate(x):yield from walk(v,ptr+'/'+str(k))
 else:yield ptr,x
def diffs(a,b,ptr=''):
 if type(a)!=type(b):return [(ptr,a,b)]
 if isinstance(a,dict):
  return [d for k in sorted(set(a)|set(b)) for d in (diffs(a[k],b[k],ptr+'/'+k) if k in a and k in b else [(ptr+'/'+k,a.get(k),b.get(k))])]
 if isinstance(a,list):
  if len(a)!=len(b):return [(ptr,a,b)]
  return [d for k,(x,y) in enumerate(zip(a,b)) for d in diffs(x,y,ptr+'/'+str(k))]
 return [] if a==b else [(ptr,a,b)]
assert sha(STD/'output-locks.json')=='A31B1D26924A3E7AECE916EB62CE904B9C000545D7E1021B41CD4403638100B0'
assert sha(C/'output-locks.json')=='D9AABF1E437243450C4B68C1AB142C715CB8C4D54BD42DF5B504BFDBB4325A95'
scope={r['item_id']:r for r in jl(P/'scope-inheritance.jsonl')};assert len(scope)==954
sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
tables={n:tsv(CR/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};owners={r['item_id']:r for r in tables['items']}
tb={n:tsv(CR/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(CR/'research/sources.tsv')}
formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ['items','forms','chinese-origins','name-analysis']};fo={r['item_id']:r for r in formal['items']}
paths={'selection':('nomenclature/english-main-selections.tsv','item_id'),'rendering':('nomenclature/rendering-candidates.tsv','rendering_id'),'owner':('termbase/terms.tsv','term_id'),'item':('nomenclature/items.tsv','item_id')}
cur={k:{r[key]:r for r in tsv(CR/path)} for k,(path,key) in paths.items()};expected={k:{r[key]:r for r in tsv(OLD/path)} for k,(path,key) in paths.items()}
pk={path:k for k,(path,key) in paths.items()}
for d in jl(F/'exact-required-carrier-repairs.jsonl'):
 kind=pk[d['table']];key=paths[kind][1];row=d['row_key'][key]
 assert expected[kind][row][d['field']]==d['before'];expected[kind][row][d['field']]=d['after']
issues=[];checks=Counter();per=defaultdict(Counter)
def check(kind,item,want,got):
 checks[kind]+=1
 if item in scope:per[scope[item]['group']][kind]+=1
 if want!=got:issues.append({'kind':kind,'item_id':item,'differences':[{'pointer':p,'expected':a,'actual':b} for p,a,b in diffs(want,got)]})
for iid in scope:
 s=cur['selection'][iid];rid=s['rendering_id'];oid=s['standard_owner_id']
 for k,key in [('selection',iid),('rendering',rid),('owner',oid),('item',iid)]:check('full-current-'+k,iid,expected[k][key],cur[k][key])
 check('M2-subject',iid,np.nomenclature_item_subject_sha256(iid,'M2',item_owners=fo,tables=formal),np.nomenclature_item_subject_sha256(iid,'M2',item_owners=owners,tables=tables))
for name in ['name-analysis','english-precedents','forms']:
 a=[r for r in tsv(OLD/'nomenclature'/f'{name}.tsv') if r.get('item_id') in scope];b=[r for r in tables[name] if r.get('item_id') in scope]
 check('unchanged-'+name,'SCOPE',a,b)
rbi=defaultdict(list);nbi=defaultdict(list);pbi=defaultdict(list)
for r in tables['rendering-candidates']:rbi[r['item_id']].append(r)
for r in tables['name-analysis']:nbi[r['item_id']].append(r)
for r in tables['english-precedents']:pbi[r['item_id']].append(r)
reprs={d['item_id']:d['after'] for d in jl(REP/'promotion-representation-deltas.jsonl')}
archivepath=None;docs={};uses={};compact=[];inner=[];bindings=[]
rawpath=OLD/'materialization/actual-use-payloads.jsonl';rawlines=rawpath.read_bytes().splitlines()
index=jl(CR/'materialization/source-association-index.jsonl');current=jl(CR/'materialization/current-use-payloads.jsonl')
assert len(rawlines)==len(index)==len(current)==43723
q={r['batch_id']:r for r in j(STD/'qa.json')['packages']}
for group in ['allusions','culture','other','techniques']:
 batch='M3-N2N4-20261011-'+group.upper();lock=STD/(batch+'.output-locks.json')
 assert sha(lock)==q[batch]['package_lock_sha256']
 for f in j(lock)['files']:assert sha(ROOT/f['path'])==f['sha256'] and (ROOT/f['path']).stat().st_size==f['bytes']
 base=STD/'installation-root/data/nomenclature/batches/attempts'/(batch+'.final-20261013')
 docpath=Path(str(base)+'.producer.json');doc=j(docpath);docs[group]=doc
 assert sha(docpath)==q[batch]['producer_sha256'];check('package-scope',group,sorted(i for i,s in scope.items() if s['group']==group),sorted(r['item_id'] for r in doc['item_records']))
 manifest=j(base/'input-manifest.json');check('input-manifest',group,np.canonical_payload_sha256(manifest),doc['input_manifest_sha256'])
 wantedsubject=np.m3_n2n4_batch_subject_sha256([r['item_id'] for r in doc['item_records']],item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 check('batch-subject',group,wantedsubject,doc['subject_sha256'])
 archivepath=ROOT/doc['complete_literary_evidence_archive']['candidate_local_path'];assert sha(archivepath)==doc['complete_literary_evidence_archive']['sha256']=='F3D9178EE0C8FEA60940312C64E85DC09BD6FB7E237F433538A9F13C66DB45A4'
 for r in doc['item_records']:
  iid=r['item_id'];s=cur['selection'][iid]
  want={'item':owners[iid],'selection':s,'rendering_candidates':rbi[iid],'name_analysis':nbi[iid],'promotion':np.m3_item_promotion_projection(iid,item_owners=owners,termbase_tables=tb),'english_precedents':pbi[iid],'linked_sources':[sources[k] for k in sorted({x['source_id'] for x in pbi[iid] if x.get('source_id')})]}
  check('full-standard-projection',iid,want,r['exact_current_projection'])
  check('individual-subject',iid,np.nomenclature_item_subject_sha256(iid,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb),r['item_subject_sha256'])
  check('standard-M2-subject',iid,np.nomenclature_item_subject_sha256(iid,'M2',item_owners=owners,tables=tables),r['m2_item_subject_sha256'])
  check('N4-explicit-relationship',iid,reprs.get(iid),r['n4_system_review'].get('promotion_representation'))
  compact.append({'item_id':iid,'group':group,'zh':owners[iid]['zh_form'],'selected':s['english_main'],'strategy':cur['rendering'][s['rendering_id']]['strategy'],'owner':s['standard_owner_id'],'owner_english':cur['owner'][s['standard_owner_id']]['en_preferred'],'selection_limits':s['conditional_limit'],'selection_constructions':s['conditional_constructions'],'rendering_notes':cur['rendering'][s['rendering_id']]['notes']})
 pack=jl(base/'actual-use-current.jsonl');uses[group]=pack
 expectedkeys={x['source_key_sha256'] for x in index if group in x['packages'] or any(d.get('target_package')==group for d in x.get('explicit_dependency_edges',[]))}
 check('actual-use-source-key-coverage',group,sorted(expectedkeys),sorted(r['association']['source_key_sha256'] for r in pack))
 for r in pack:
  x=r['association'];line=x['aggregate_line_1_based'];raw=json.loads(rawlines[line-1]);now=r['current_projection'];localids=set(x['linked_item_ids'])&set(scope)
  check('actual-use-raw-hash',group,hashlib.sha256(rawlines[line-1]).hexdigest().upper(),x['raw_record_sha256'])
  check('actual-use-full-current-copy',group,current[line-1],now)
  check('actual-use-association-copy',group,index[line-1],x)
  payloadchanges=diffs(raw.get('payload'),now.get('payload'))
  for ptr,b,a in payloadchanges:inner.append({'package':group,'aggregate_line_1_based':line,'item_ids':sorted(localids),'json_pointer':'/payload'+ptr,'before':b,'after':a,'kind':'actual-inner-difference-vs-locked-raw'})
  if now.get('item_id') in scope:
   iid=now['item_id'];s=cur['selection'][iid]
   check('current-outer-head',iid,s['english_main'],now.get('selected_english_main'))
   for f in ['english_main_after_exact_A_operations','direct_selected_main_after']:
    value=now.get('payload',{}).get(f)
    if value is not None and value!=s['english_main']:
     inner.append({'package':group,'aggregate_line_1_based':line,'source_key_sha256':x['source_key_sha256'],'item_id':iid,'json_pointer':'/payload/'+f,'current_inner_value':value,'current_selected_main':s['english_main'],'payload_source_path':now['source_path'],'payload_source_sha256':now['source_sha256'],'kind':'active-sounding-inner-head-differs-from-current-main'})
  bindings.append({'package':group,'line':line,'source_key_sha256':x['source_key_sha256'],'linked_scope_items':sorted(localids),'payload_byte_equivalent_to_raw':not payloadchanges,'source_path':now['source_path'],'source_sha256':now['source_sha256'],'record_number':now['record_number']})
 for r in doc['item_records']:
  iid=r['item_id'];want=[u['association']['source_key_sha256'] for u in pack if iid in u['association']['linked_item_ids']]
  check('item-use-bindings',iid,want,r['actual_uses']['source_key_sha256s'])
 check('additional-current-records-empty',group,0,len(jl(base/'additional-current-use-projections.jsonl')))
save('exact-field-and-binding-issues.jsonl',issues,True);save('inner-use-observations.jsonl',inner,True);save('actual-use-byte-bindings.jsonl',bindings,True);save('current-selected-readable.jsonl',compact,True)
save('inspection-counts.json',{'scope':954,'checks':dict(checks),'issues':len(issues),'issues_by_kind':dict(Counter(r['kind'] for r in issues)),'actual_use_records_by_package':{k:len(v) for k,v in uses.items()},'inner_observations':len(inner),'inner_observations_by_kind':dict(Counter(r['kind'] for r in inner)),'final_P_confirmed':False,'pipeline_code_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'candidate_lock_sha256':sha(C/'output-locks.json'),'standard_lock_sha256':sha(STD/'output-locks.json'),'archive_index_sha256':sha(archivepath)})
print(json.dumps(j(OUT/'inspection-counts.json'),ensure_ascii=False))
print('INNER HEADS',json.dumps([r for r in inner if r['kind']=='active-sounding-inner-head-differs-from-current-main'],ensure_ascii=False))
