"""Reproduce a bounded mechanical handoff; never install tables or sign P/C/A.

python assemble_handoff.py --draft
python assemble_handoff.py --freeze
python assemble_handoff.py --verify
Only this job is writable. Original inputs and frozen outputs are never mutated.
"""
import argparse, collections, copy, csv, hashlib, io, json
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
PROD=ROOT/'build/native-construction/m3-p-names-titles-20261013'
OLD=ROOT/'build/native-construction/m3-final-single-combination-20261013'
BASE=OLD/'common-base/standard-candidate-root'
FS=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
CE=ROOT/'build/cli-construction/m3-changzun-cross-package-local-20261007-ce/job-01'
CG=ROOT/'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02'
PACKAGES=('0080','persons','organizations','titles')
KEYS={'nomenclature/english-main-selections.tsv':'item_id','nomenclature/rendering-candidates.tsv':'rendering_id','nomenclature/name-analysis.tsv':'name_analysis_id','nomenclature/items.tsv':'item_id','termbase/entities.tsv':'entity_id','termbase/terms.tsv':'term_id','termbase/aliases.tsv':'alias_id'}
EXPECTED={
 PROD/'build/output-locks.json':'606AA7A72933B6BC9D79E1945C19815A51D74636868A08B660210CE3118157EC',
 PROD/'supplement-rendering-fields-20261013/output-locks.json':'DDE7A201BC125C6B48E7C6B4590B98A8F92FF3ABFB394EDB5F5AE2798BE8220E',
 PROD/'strategy-supplement-20261013/output-locks.json':'130D6E5D65FCBF35A26339380AA2903F1FAC040559FC3FC8A6D5D6A2E4314056',
 OLD/'common-base/common-base-lock.json':'F93F4CE6A6B72E59DA27BDB28CE00B68FDA251D55BB0CFF7BBE8713B83194F55',
 OLD/'id-allocation-candidate.tsv':'53EC1D9607360641BE31D72C2995A9C76A7F1234C8C193B9FE47A306BC9E4868',
 OLD/'strategy-gap-ledger.tsv':'F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323',
 FS/'output-locks.json':'A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911',
 FS/'materialization/actual-use-payloads.jsonl':'8983FFBD486381D039395C8778A690D4276BB86494D91D46A7830C0556AB3C27',
 ROOT/'build/native-construction/m3-final-independent-channel-20261013/fs01-transfer-verification-20261013/REPORT.md':'96D8ADDADE24560C862C043CC2E959825761A6D5CF62BB4C72E0F56186F5F531',
}
def dump(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def pretty(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def lines_blob(rows): return (''.join(dump(x)+'\n' for x in rows)).encode('utf-8')
def digest(b): return hashlib.sha256(b).hexdigest().upper()
def absolute(p):
 p=Path(p); return p if p.is_absolute() else ROOT/p
def relative(p): return absolute(p).relative_to(ROOT).as_posix()

def produce():
 inputs={}; hashes={}; byte_cache={}; line_cache={}
 with (JOB/'stdout.jsonl').open('rb') as stream:
  host_line=stream.readline()
 host_event=json.loads(host_line)
 assert host_event['type']=='thread.started' and host_event['thread_id']=='01a133b0-8bc0-7952-a8bd-56d19851f4a2'
 task_id=host_event['thread_id']
 def read(p,expected=None,scope='Mechanical extraction / exact dependency; no claim of whole-file literary rereading.'):
  p=absolute(p); b=byte_cache.get(p)
  if b is None: b=p.read_bytes(); byte_cache[p]=b
  h=hashes.get(p)
  if h is None: h=digest(b); hashes[p]=h
  if expected: assert h==expected,(str(p),h,expected)
  entry=inputs.setdefault(relative(p),{'path':relative(p),'sha256':h,'bytes':len(b),'checked_scopes':[]})
  if scope not in entry['checked_scopes']: entry['checked_scopes'].append(scope)
  return b
 def js(p,expected=None): return json.loads(read(p,expected).decode('utf-8-sig'))
 def jl(p): return [json.loads(x) for x in read(p).decode('utf-8-sig').splitlines() if x.strip()]
 def tab(p): return list(csv.DictReader(io.StringIO(read(p).decode('utf-8-sig')),delimiter='\t'))
 def ref(p,line=None,pointer=None,selector=None,expected=None):
  read(p,expected)
  x={'path':relative(p),'sha256':hashes[absolute(p)]}
  if line is not None: x['line_1_based']=line
  if pointer is not None: x['json_pointer']=pointer
  if selector is not None: x['selector']=selector
  return x
 def source_line(locator,expected=None):
  p,n=locator.rsplit(':',1)
  if n.isdigit():
   p=absolute(p); read(p,expected)
   ls=line_cache.get(p)
   if ls is None: ls=byte_cache[p].decode('utf-8-sig').splitlines(); line_cache[p]=ls
   return ref(p,line=int(n)),ls[int(n)-1]
  # Two precise title interfaces use JSON pointers instead of a physical line.
  return ref(p,selector=n,expected=expected),None
 # Validate declared locks and all P preparation outputs; no original generators run.
 for p,h in EXPECTED.items(): read(p,h,'Explicit dispatch lock checked.')
 for lock in [PROD/'build/output-locks.json',PROD/'supplement-rendering-fields-20261013/output-locks.json',PROD/'strategy-supplement-20261013/output-locks.json']:
  for f in js(lock)['files']: read(f['path'],f['sha256'],'Frozen P output bytes checked; original unchanged.')
 # Check inherited inputs without redoing the literary work they document.
 inherited_checks=set()
 for lp in [PROD/'build/input-locks.json',PROD/'supplement-rendering-fields-20261013/input-locks.json',PROD/'strategy-supplement-20261013/input-locks.json']:
  j=js(lp)
  for f in j.get('files',j.get('inputs',[])):
   read(f['path'],f['sha256'],'Original P dependency lock checked; literary scope remains that P recorded.')
   inherited_checks.add(relative(f['path']))
 baselock=js(OLD/'common-base/common-base-lock.json')
 for p,h in baselock['output_files_sha256'].items(): read(BASE/p,h,'Exact common-base bytes checked.')
 fslock=js(FS/'output-locks.json')
 fschecks=0
 for x in fslock['files']:
  if x['path'] in ['materialization/actual-use-payloads.jsonl','materialization/actual-use-routing-index.jsonl','materialization/unrouted-actual-use-records.jsonl']:
   read(FS/x['path'],x['sha256'],'FS01 bounded transfer bytes checked; prior independent report inherited.')
   fschecks+=1
 assert fschecks==3
 read(ROOT/'AGENTS.md',scope='Full workspace rules read in this task.')
 tables={}; base_line={}
 for table,key in KEYS.items():
  rows=tab(BASE/table); tables[table]={r[key]:r for r in rows}
  assert len(tables[table])==len(rows),table
  base_line[table]={r[key]:n for n,r in enumerate(rows,2)}
 sels=tables['nomenclature/english-main-selections.tsv']
 scope={i:s for i,s in sels.items() if s['package'] in PACKAGES}
 scope_index=tab(PROD/'build/scope-inheritance-index.tsv')
 assert set(scope)=={x['item_id'] for x in scope_index} and len(scope)==1070
 assert collections.Counter(x['package'] for x in scope.values())=={'0080':280,'persons':199,'organizations':248,'titles':343}
 inputref=ref(PROD/'build/scope-inheritance-index.tsv')
 origin={}
 for i,s in scope.items():
  source,raw=source_line(s['selection_locator'],s['selection_source_sha256'])
  read(s['effective_A_path'],s['effective_A_sha256'])
  origin[i]={'selection':source,'complete_selection_source_record':raw,'effective_A':ref(s['effective_A_path'],expected=s['effective_A_sha256'])}
 # Two inherited selection locators are only the generic adopted-operation
 # label. Resolve their actual structured keys; retain the associated already
 # adjudicated interface operations, never install the full-row previews.
 interface_path=ROOT/'data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/P-precise-payload.json'
 interface_A=ROOT/'data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adjudication.md'
 interface=js(interface_path,'3984CD902C360808D532F6B34F3AA9CB505654F3C6B0AB77F378677D3FE2EBF8')
 interface_records=collections.defaultdict(list)
 for n,op in enumerate(interface['operations']):
  if op['item_id'] not in scope: continue
  r=ref(interface_path,pointer='/operations/'+str(n))
  interface_records[op['item_id']].append({'source':r,'raw_locked_operation':op,'effective_A':ref(interface_A),'consumer_rule':'Inherit exact operation with its A disposition: permitted fragments only, no full-row preview replay, Chinese columns and later accepted fields unchanged.'})
 for i in ['NOM-000332','NOM-000705']:
  assert origin[i]['complete_selection_source_record'] is None
  op=interface_records[i][0]
  origin[i]['selection']=op['source']
  origin[i]['complete_selection_source_record']=dump(op['raw_locked_operation'])
  origin[i]['selection_successor_A']=op['effective_A']
 # Frozen source records are carried verbatim in member handoffs.
 dataset={}
 for name in ['build/owner-representation-preparation.jsonl','build/field-deltas.jsonl','build/selection-constructions.jsonl','build/organization-description-repairs.jsonl','supplement-rendering-fields-20261013/rendering-fields.jsonl','strategy-supplement-20261013/strategy-confirmations.jsonl','strategy-supplement-20261013/name-strategy-deltas.jsonl','strategy-supplement-20261013/head-carrier-deltas.jsonl','strategy-supplement-20261013/actual-use-deltas.jsonl']:
  dataset[name]=[(v,ref(PROD/name,line=n)) for n,v in enumerate(jl(PROD/name),1)]
 def byid(name): return {v['item_id']:(v,r) for v,r in dataset[name]}
 owners=byid('build/owner-representation-preparation.jsonl')
 constructions=byid('build/selection-constructions.jsonl')
 strategies=byid('strategy-supplement-20261013/strategy-confirmations.jsonl')
 heads=byid('strategy-supplement-20261013/head-carrier-deltas.jsonl')
 four=byid('supplement-rendering-fields-20261013/rendering-fields.jsonl')
 decisions=js(PROD/'build/producer-decisions.json')['decisions']
 assert (len(owners),len(constructions),len(strategies),len(heads),len(four))==(426,15,672,41,4)
 allocation=tab(OLD/'id-allocation-candidate.tsv')
 reserved={(x['item_id'],x['id_type']):x['standard_id'] for x in allocation}
 assert {reserved[(i,'ENT')] for i in ['NOM-001934','NOM-002134','NOM-002989']}=={'ENT-1558','ENT-1559','ENT-1560'}
 assert [reserved[(i,'REND')] for i in ['NOM-000030','NOM-000322','NOM-001996','NOM-002732']]==['REND-006970','REND-006972','REND-006974','REND-006384']
 # Gather exact source lineage and freeze full inherited P lines, without parsing
 # semicolons or parenthesized text as head delimiters.
 for i,(v,r) in strategies.items():
  pr,line=source_line(v['effective_P_locator'],v['effective_P_file_sha256'])
  origin[i]['strategy_P']={'source':pr,'complete_line':line}
  for src in v['effective_successors']:
   read(src['path'],src.get('sha256'))
  read(v['choice_locator'].split('#')[0],v['choice_sha256'])
 # Store field assertions; only one resolved value per table/key/field.
 desired={}; assertion_conflicts=[]
 def put(table,key,field,after,item,src,nature,priority=0,reason='',create=False):
  assert table in KEYS and field!=KEYS[table]
  assert item in scope or key=='ENT-0348'
  if table=='nomenclature/name-analysis.tsv': assert field=='recommended_strategy'
  assert table!='nomenclature/items.tsv', 'This handoff does not rewrite the M2 item projection.'
  if isinstance(after,str): assert '\t' not in after and '\n' not in after and '\r' not in after,(table,key,field)
  old=tables[table].get(key)
  if old is None: assert create,(table,key)
  before=None if old is None else old[field]
  k=(table,key,field); evidence={'source':src,'nature':nature,'reason':reason,'priority':priority}
  if k not in desired:
   desired[k]={'table':table,'row_key':{KEYS[table]:key},'field':field,'before':before,'after':after,'item_id':item,'associated_item_ids':[item] if item else [],'row_exists_in_base':old is not None,'idempotent':old is not None and before==after,'source':src,'evidence':[evidence],'nature':nature,'priority':priority,'requires_original_P_confirmation':True,'acceptance':'unaccepted mechanical preparation; proposed approved status is not acceptance'}
  else:
   d=desired[k]
   if item and item not in d['associated_item_ids']: d['associated_item_ids'].append(item)
   d['evidence'].append(evidence)
   if after!=d['after']:
    if priority==d['priority']:
     assertion_conflicts.append({'table':table,'row_key':key,'field':field,'existing':d['after'],'incoming':after,'sources':[d['source'],src]})
    if priority>d['priority']:
     d.update(after=after,source=src,nature=nature,priority=priority,idempotent=old is not None and before==after)
 def ownerkey(i):
  if i in owners:
   v,_=owners[i]; return v['existing_owner_reuse'] or v['candidate_binding_hint'] or reserved.get((i,'ENT'),'')
  return scope[i]['standard_owner_id']
 owner_members=collections.defaultdict(list)
 for i,s in sels.items():
  k=ownerkey(i) if i in scope else s['standard_owner_id']
  if k: owner_members[k].append(i)
 shared={k:v for k,v in owner_members.items() if len(v)>1 and any(i in scope for i in v)}
 # Exact existing canonical/alias division; no IDs created and no shared-owner
 # propagation. These row keys were read from the locked common base.
 canonical={'ENT-0002':'NOM-000226','ENT-0009':'NOM-000085','ENT-0032':'NOM-000086','ENT-0474':'NOM-001026','ENT-0622':'NOM-001323','ENT-0694':'NOM-001444','ENT-0700':'NOM-001451','ENT-0014':'NOM-001431'}
 aliaskeys={'NOM-000224':'ALIAS-0002','NOM-000650':'ALIAS-0015','NOM-001466':'ALIAS-0016','NOM-001498':'ALIAS-0017','NOM-001032':'ALIAS-0018','NOM-001407':'ALIAS-0019','NOM-001332':'ALIAS-0020','NOM-001445':'ALIAS-0021','NOM-001452':'ALIAS-0022'}
 assert set(shared)==set(canonical)
 for i,key in aliaskeys.items():
  a=tables['termbase/aliases.tsv'][key]
  assert a['entity_id']==ownerkey(i) and a['zh_alias']==tables['nomenclature/items.tsv'][i]['zh_form'],(i,key)
 for i,(v,r) in owners.items():
  k=ownerkey(i); table='termbase/'+v['table']+'.tsv'
  assert k
  for field,value in v['proposed_fields'].items():
   if field not in [KEYS[table]]: put(table,k,field,value,i,r,v['decision_kind'],20,v['reason'],create=k not in tables[table])
 for v,r in dataset['build/field-deltas.jsonl']:
  k=ownerkey(v['item_id'])
  kind=decisions.get(v['item_id'],{}).get('kind',owners.get(v['item_id'],({},None))[0].get('decision_kind','frozen P representation repair inheriting unchanged English choice'))
  put('termbase/'+v['table']+'.tsv',k,v['field'],v['after'],v['item_id'],r,kind+'; exact frozen P field disposition',25,v['reason'],create=k not in tables['termbase/'+v['table']+'.tsv'])
 finalmain={}; finalrid={}; full_conditions={}; member_payloads={}; relations={}
 for i,s in sorted(scope.items()):
  main=s['english_main']; rid=reserved.get((i,'REND'),s['rendering_id']); sr=origin[i]['selection']; nature='inherit unchanged effective locked literary choice'
  cc=s['conditional_constructions']; limit=s['conditional_limit']; forms=[]; extra=[]
  if i in constructions:
   v,r=constructions[i]; main=v['after']['english_main']; cc=v['after']['conditional_constructions']; limit=v['after']['conditional_limit']; forms=v['conditional_forms']; sr=r; nature=v['decision_kind']; extra.append({'source':r,'raw_frozen_P_record':v})
  if i in strategies:
   v,r=strategies[i]; main=v['english_form']; extra.append({'source':r,'raw_frozen_P_record':v})
   if i not in constructions: sr=r
  if i in heads:
   v,r=heads[i]; assert main==v['after']['english_main'],i
   if i in constructions and v['after']['conditional_forms']:
    # Later explicit forms are additive. In particular retain the complete
    # named Council construction for Grand Diviner as well as both older forms.
    forms=list(forms)
    for form in v['after']['conditional_forms']:
     if form not in forms: forms.append(form)
    cc=dump(forms)
    if i=='NOM-003034':
     limit=limit+' | '+v['after']['complete_effective_P_line_with_all_limits']
   if i not in constructions:
    nature=v['decision_kind']; sr=r
    if v['after']['conditional_forms']:
     forms=v['after']['conditional_forms']; cc=dump(forms)
    full=v['after']['complete_effective_P_line_with_all_limits']
    # Full literature sentences, including ASCII semicolons, remain whole.
    limit=(limit+' | ' if limit else '')+full
   extra.append({'source':r,'raw_frozen_P_record':v})
  if i in owners: extra.append({'source':owners[i][1],'raw_frozen_P_record':owners[i][0]})
  if i in four: extra.append({'source':four[i][1],'raw_frozen_P_record':four[i][0]})
  assert main and rid,(i,main,rid)
  finalmain[i]=main; finalrid[i]=rid
  fields={'english_main':main,'raw_selected_expression':main if i in constructions or i in heads else s['raw_selected_expression'],'rendering_id':rid,'standard_owner_id':ownerkey(i)}
  if i in constructions or i in heads: fields.update(conditional_constructions=cc,conditional_limit=limit)
  for field,value in fields.items(): put('nomenclature/english-main-selections.tsv',i,field,value,i,sr,nature,40)
  rr=tables['nomenclature/rendering-candidates.tsv'].get(rid)
  if rr: assert rr['item_id']==i
  strategy=strategies[i][0]['strategy'] if i in strategies else four[i][0]['strategy'] if i in four else rr['strategy'] if rr else None
  assert strategy in {'pinyin','hybrid','semantic-calque','descriptive-compound','established-term','literary-neologism'},(i,strategy)
  put('nomenclature/rendering-candidates.tsv',rid,'english_form',main,i,sr,nature,40,create=rr is None)
  put('nomenclature/rendering-candidates.tsv',rid,'strategy',strategy,i,strategies[i][1] if i in strategies else sr,'frozen P English strategy' if i in strategies else nature,40,create=rr is None)
  if rr is None:
   assert (i,'REND') in reserved and i in four
   put('nomenclature/rendering-candidates.tsv',rid,'item_id',i,i,ref(OLD/'id-allocation-candidate.tsv',selector=f'item_id={i}; id_type=REND'),'existing sole-outlet reservation',40,create=True)
   put('nomenclature/rendering-candidates.tsv',rid,'status','proposed',i,sr,'candidate carrier status only; no acceptance',40,create=True)
  if i in four:
   v,r=four[i]
   for field in ['register','semantic_review','ecological_review','phonology_review','morphology_review','false_association_review','derivatives','notes']:
    # Empty optional fields are not an authorization to erase existing values.
    if v[field] or rr is None: put('nomenclature/rendering-candidates.tsv',rid,field,v[field],i,r,'inherit exact frozen four-head design fields',40,create=rr is None)
   if rr is None: put('nomenclature/rendering-candidates.tsv',rid,'review_receipt_id','',i,sr,'unaccepted candidate; no future receipt invented',40,create=True)
  elif i in heads or i in constructions:
   oldder=rr['derivatives'] if rr else ''
   content={'conditional_forms':forms,'conditional_limit':limit}
   if i in heads: content['complete_effective_P_line_with_all_limits']=heads[i][0]['after']['complete_effective_P_line_with_all_limits']
   derivatives=(oldder+' | ' if oldder else '')+dump(content)
   put('nomenclature/rendering-candidates.tsv',rid,'derivatives',derivatives,i,sr,'complete exact frozen P conditions carried in existing derivatives field',40,create=rr is None)
  k=ownerkey(i); table='termbase/entities.tsv' if k.startswith('ENT-') else 'termbase/terms.tsv'
  if k in shared and canonical[k]!=i:
   assert i in aliaskeys
   ak=aliaskeys[i]; relation='existing alias/title on shared owner; preserve canonical entity head'
   put('termbase/aliases.tsv',ak,'en_alias',main,i,sr,'exact inherited current alias/title head; not canonical owner renaming',40)
   relation_source=ref(BASE/'termbase/aliases.tsv',line=base_line['termbase/aliases.tsv'][ak])
   carrier={'table':'termbase/aliases.tsv','row_key':{'alias_id':ak},'field':'en_alias'}
  else:
   relation='existing canonical member of shared owner' if k in shared else 'same-item sole owner binding; no alias or second member in complete base mapping'
   relation_source=ref(BASE/'nomenclature/english-main-selections.tsv',line=base_line['nomenclature/english-main-selections.tsv'][i])
   carrier={'table':table,'row_key':{KEYS[table]:k},'field':'en_preferred'}
   # Synchronize only the verified canonical/exclusive owner English head.
   put(table,k,'en_preferred',main,i,sr,nature+'; exact English carrier synchronization',40,relation,create=k not in tables[table])
  relations[i]={'owner_id':k,'relation':relation,'carrier':carrier,'source':relation_source,'other_members':owner_members.get(k,[]),'owner_row_before':tables[table].get(k),'alias_row_before':tables['termbase/aliases.tsv'].get(aliaskeys.get(i,''))}
  full_conditions[i]={'conditional_forms':forms,'conditional_constructions':cc,'conditional_limit':limit,'inherited_base_conditions':{'conditional_constructions':s['conditional_constructions'],'conditional_limit':s['conditional_limit']},'complete_P_after':heads[i][0]['after']['complete_effective_P_line_with_all_limits'] if i in heads else None}
  if i in interface_records:
   full_conditions[i]['adopted_interface_operations']=interface_records[i]
  member_payloads[i]={'item_id':i,'package':s['package'],'proposed_main':main,'rendering_id':rid,'strategy':strategy,'owner_alias_correspondence':relations[i],'conditions':full_conditions[i],'effective_sources':origin[i],'frozen_P_payloads':extra,'nature':nature,'status':'original P confirmation view only; no C/A or acceptance'}
 # Pure English NAME field changes: exactly the 370 current rows P specified.
 for v,r in dataset['strategy-supplement-20261013/name-strategy-deltas.jsonl']:
  key=v['name_analysis_id']; row=tables['nomenclature/name-analysis.tsv'][key]
  assert row['item_id']==v['item_id'] and row['status']!='superseded'
  assert row['recommended_strategy']==v['before']
  put('nomenclature/name-analysis.tsv',key,'recommended_strategy',v['after'],v['item_id'],r,'exact frozen P current-NAME English strategy',40,v['preserve'])
 # Retired record is never reactivated; only two explicitly authorized fields.
 retired=js(PROD/'build/retired-owner-delta.json')
 for field in retired['changed_fields']:
  assert field in ['first_source_unit','notes']
  put('termbase/entities.tsv','ENT-0348',field,retired['after'][field],'',ref(PROD/'build/retired-owner-delta.json',pointer='/after/'+field),'new frozen P retired-carrier representation proposal',40,retired['reason'])
 assert not assertion_conflicts,assertion_conflicts
 # Preserve every aggregate record and every multi-object association. Direct
 # associations are read first; routing supplements rather than replaces them.
 raw_path=FS/'materialization/actual-use-payloads.jsonl'
 raw_lines=read(raw_path).splitlines(keepends=True)
 raw=[json.loads(x) for x in raw_lines]
 routes=jl(FS/'materialization/actual-use-routing-index.jsonl')
 routekey=lambda x:(x['route'],x['source_path'],x['source_sha256'],x.get('source_record_number',x.get('record_number')))
 routing={routekey(x):(n,x) for n,x in enumerate(routes,1)}
 assert len(routing)==len(routes)==6459 and len(raw)==43723
 direct=sum(bool(x['item_id'] or x['associated_item_ids']) for x in raw)
 assert direct==37264
 associated=[]; kept_raw=[]; no_item_retention=[]; uses_by_item=collections.defaultdict(list)
 raw_refs={}; routed_seen=set(); all_direct_scope=0; linked_scope=0
 join_index=collections.defaultdict(list)
 def walk(x,path=''):
  if isinstance(x,dict):
   yield path,x
   for k,v in x.items(): yield from walk(v,path+'/'+k.replace('~','~0').replace('/','~1'))
  elif isinstance(x,list):
   for n,v in enumerate(x): yield from walk(v,path+'/'+str(n))
 for n,x in enumerate(raw,1):
  rk=routekey(x); routing_row=routing.get(rk); rt=routing_row[1] if routing_row else None
  ids=set(x['associated_item_ids'])|({x['item_id']} if x['item_id'] else set())
  direct_ids=sorted(ids&scope.keys())
  if rt:
   routed_seen.add(rk); ids.update(rt['linked_item_ids']); ids.update(rt['cross_package_item_ids'])
  scoped=sorted(ids&scope.keys())
  package_bounded=bool(rt and not scoped and not rt['linked_item_ids'] and (rt['package'] in PACKAGES or rt['package']=='shared'))
  if not scoped and not package_bounded: continue
  raw_output_line=len(kept_raw)+1; kept_raw.append(raw_lines[n-1]); raw_refs[n]=raw_output_line
  rr=ref(raw_path,line=n); rr['raw_line_sha256']=digest(raw_lines[n-1]); rr['origin']={'route':x['route'],'source_path':x['source_path'],'source_sha256':x['source_sha256'],'record_number':x['record_number']}
  entry={'aggregate_line_1_based':n,'raw_copy_line_1_based':raw_output_line,'source':rr,'direct_item_ids':direct_ids,'linked_item_ids':scoped,'all_original_item_associations':sorted(ids),'route_record':{'source':ref(FS/'materialization/actual-use-routing-index.jsonl',line=routing_row[0]),'raw_locked_route':rt} if rt else None,'disposition':'item-associated raw retained; consume exact local payload and P successor priority' if scoped else 'bounded package/shared/exclusion retained with original disposition; not unused','current_item_conditions':[{'item_id':i,'handoff_file':'item-handoffs.jsonl','selector':'item_id='+i} for i in scoped]}
  associated.append(entry)
  if direct_ids: all_direct_scope+=1
  if scoped and not direct_ids: linked_scope+=1
  if not scoped: no_item_retention.append(entry)
  for i in scoped: uses_by_item[i].append(n)
  # This exact Chinese key is used only for explicit P use overlays. No English
  # string participates in ownership or record matching.
  for path,d in walk(x['payload']):
   anchor=d.get('anchor',d.get('paragraph_id'))
   span=d.get('span_0_based',d.get('source_span_zero_based'))
   surface=d.get('surface')
   if anchor and isinstance(span,list) and len(span)==2 and surface:
    join_index[(anchor,tuple(span),surface)].append({'aggregate_line_1_based':n,'json_pointer':'/payload'+path,'linked_item_ids':scoped,'raw_source':rr})
 assert len(routed_seen)==6459
 # Retain all 4447 bounded dispositions by pointer, without rereviewing them.
 bounded=[{'routing_line_1_based':n,'raw_locked_route':x,'source':ref(FS/'materialization/actual-use-routing-index.jsonl',line=n),'handling':'inherit independent FS01 disposition unchanged; no new literary judgment'} for n,x in enumerate(routes,1) if not x['linked_item_ids']]
 assert len(bounded)==4447
 current=[]
 # The old CE/CG/A complete effective chain remains intact; shared complete
 # spans retain all item_ids and emit only once in a final actual-use projection.
 ce_uses=js(CE/'use-bindings.json'); cg_uses=js(CG/'use-review.json')['uses']
 assert len(ce_uses)==len(cg_uses)==212
 for n,(p,c) in enumerate(zip(ce_uses,cg_uses)):
  assert p['anchor']==c['anchor'] and p['old']==c['producer_old'] and p['new']==c['producer_new']
  linked=sorted(set(p['item_ids'])&scope.keys())
  key=(p['anchor'],tuple(p['span_0_based']),p['surface'])
  matches=join_index.get(key,[])
  # Complete structured same-span keys can join even where an aggregate parent
  # has no individual item association. The P source, not English, supplies it.
  current.append({'kind':'exact inherited CE-CG-A current-use successor','source':ref(CE/'use-bindings.json',pointer='/'+str(n)),'counter_source':ref(CG/'use-review.json',pointer='/uses/'+str(n)),'inherited_A':ref(ROOT/'data/nomenclature/batches/attempts/M3-changzun-20261007-local-final/adjudication.md'),'item_ids':p['item_ids'],'scope_item_ids':linked,'raw_P_source_record':p,'raw_C_source_record':c,'source_key':{'anchor':p['anchor'],'span_0_based':p['span_0_based'],'surface':p['surface'],'source_sha256':p['source_sha256']},'before':p['old'],'after':p['new'],'exact_FS01_matches':matches,'projection_rule':'inherit exact locked CE/CG/A field and all bounds; preserve excluded/unlinked records; one complete span emits once; no new English choice'})
 for v,r in dataset['strategy-supplement-20261013/actual-use-deltas.jsonl']:
  key=(v['anchor'],tuple(v['span_0_based']),v['surface']); matches=join_index.get(key,[])
  current.append({'kind':'new scoped frozen P proposal; old A retained','source':r,'item_ids':[v['item_id']],'raw_P_source_record':v,'source_key':{'anchor':v['anchor'],'span_0_based':v['span_0_based'],'surface':v['surface'],'source_sha256':v['source_sha256']},'before':v['english_component_before'],'after':v['english_component_after'],'exact_FS01_matches':matches,'projection_rule':v['consumer_rule'],'status':'not inherited acceptance; final independent C/A required'})
 # Each item keeps its sources, exact field assertions, and actual-use routing.
 deltas=sorted(desired.values(),key=lambda d:(d['table'],next(iter(d['row_key'].values())),d['field']))
 for d in deltas:
  table=d['table']; k=next(iter(d['row_key'].values()))
  d.pop('priority',None)
  d['common_base']=ref(BASE/table,line=base_line[table].get(k),selector=None if k in base_line[table] else 'row absent in common base')
  if not d['row_exists_in_base']: d['new_row_rule']='Use only the existing sole-outlet reservation; key is a reference, not allocated by this task.'
 delta_refs=collections.defaultdict(list)
 for n,d in enumerate(deltas,1):
  for i in d['associated_item_ids']: delta_refs[i].append(n)
 for n,(i,h) in enumerate(sorted(member_payloads.items()),1):
  h['field_delta_lines_1_based']=delta_refs[i]
  h['actual_use_destinations']={'FS01_aggregate_lines_1_based':uses_by_item[i],'raw_record_count':len(uses_by_item[i]),'count_limit':'aggregate source records, not unique uses; duplicate/shared source records remain distinct','current_use_successor_lines_1_based':[n for n,x in enumerate(current,1) if i in x.get('scope_item_ids',x['item_ids'])],'no_aggregate_match_rule':'absence of an aggregate item key does not erase P constructs; use exact retained P source pointers'}
  h['standard_IDs']='Only frozen reservations/mappings referenced; no new IDs allocated here.'
 # Check delta application in memory: exact before values, protected fields,
 # non-superseded NAME, distinct keys, and final expected head/alias division.
 applied={t:copy.deepcopy(v) for t,v in tables.items()}
 for d in deltas:
  t=d['table']; k=next(iter(d['row_key'].values())); f=d['field']
  row=applied[t].get(k)
  if row is None: row={KEYS[t]:k}; applied[t][k]=row
  assert row.get(f)==d['before'],(t,k,f)
  row[f]=d['after']
 for i,h in member_payloads.items():
  row=applied['nomenclature/english-main-selections.tsv'][i]
  assert row['english_main']==h['proposed_main'] and row['standard_owner_id']==ownerkey(i)
  rr=applied['nomenclature/rendering-candidates.tsv'][finalrid[i]]
  assert rr['english_form']==h['proposed_main'] and rr['strategy']==h['strategy']
  carrier=relations[i]['carrier']; k=next(iter(carrier['row_key'].values()))
  assert applied[carrier['table']][k][carrier['field']]==h['proposed_main']
 assert applied['termbase/entities.tsv']['ENT-0014']==tables['termbase/entities.tsv']['ENT-0014']
 assert applied['termbase/entities.tsv']['ENT-0348']['status']=='deprecated'
 assert applied['termbase/terms.tsv']['TERM-0030']['en_forbidden']=='mountain gate; Shanmen'
 assert applied['termbase/terms.tsv']['TERM-0503']['category']=='power-title'
 assert applied['termbase/terms.tsv']['TERM-0503']['pinyin']=='wenshouwang'
 assert any(x['form']=='Grand Diviner Yunluo of the Changzun Council' for x in full_conditions['NOM-003034']['conditional_forms'])
 for i,(v,r) in heads.items():
  for form in v['after']['conditional_forms']:
   assert form in full_conditions[i]['conditional_forms'],('missing additive condition',i,form)
 for k,old in tables['nomenclature/name-analysis.tsv'].items():
  after=applied['nomenclature/name-analysis.tsv'][k]
  assert {f:v for f,v in old.items() if f!='recommended_strategy'}=={f:v for f,v in after.items() if f!='recommended_strategy'}
  if old['status']=='superseded': assert old==after
 assert applied['nomenclature/items.tsv']==tables['nomenclature/items.tsv']
 # Expose two frozen-source wording inconsistencies without literary adjudication.
 exceptions=[
  {'item_ids':['NOM-001340','NOM-002150','NOM-003202'],'kind':'source decision-kind label mismatch','exact_difference':'head-carrier labels these rows exact inherited D01/BX successor, while the complete original producer-decisions and producer-preparation explicitly call them new same-root P interface resolutions.','disposition':'Use the original substantive new-P nature in field-deltas and item handoffs; retain later label unchanged inside raw_frozen_P_record. No inherited acceptance claimed.','sources':[ref(PROD/'build/producer-decisions.json'),ref(PROD/'strategy-supplement-20261013/head-carrier-deltas.jsonl')]},
  {'item_ids':['NOM-002765'],'kind':'retained old comparison wording in complete P line','exact_difference':'complete_effective_P_line_with_all_limits still includes the fragment 主人组件Five-Phases Water Sanmo, alongside the new chief-servant head and explicit new-P addendum.','disposition':'Keep the complete frozen line as supplied and label its retained old wording; current main and the seven actual-use proposals take their exact after from the addendum/head-confirmations. Original P confirms the final carrier; no token replacement or silent rewriting here.','sources':[ref(PROD/'strategy-supplement-20261013/head-carrier-deltas.jsonl',selector='item_id=NOM-002765'),ref(PROD/'strategy-supplement-20261013/five-elements-addendum.md')]},
 ]
 counts={'scope_members':1070,'package_members':dict(collections.Counter(h['package'] for h in member_payloads.values())),'original_P_owner_records':426,'strategy_confirmations':672,'NAME_English_field_deltas':370,'head_carrier_records':41,'construction_records':15,'four_reserved_heads':4,'field_assertions':len(deltas),'changed_field_assertions':sum(not d['idempotent'] for d in deltas),'idempotent_field_assertions':sum(d['idempotent'] for d in deltas),'new_reserved_rows_referenced':len({(d['table'],next(iter(d['row_key'].values()))) for d in deltas if not d['row_exists_in_base']}),'all_FS01_aggregate_records':43723,'all_direct_key_records':37264,'all_routing_records':6459,'scope_direct_aggregate_records':all_direct_scope,'scope_routing_linked_records':linked_scope,'scope_bounded_raw_records':len(no_item_retention),'copied_raw_records':len(kept_raw),'all_inherited_bounded_dispositions':4447,'CE_CG_inherited_use_records':212,'new_P_use_proposals':7,'shared_owner_groups':len(shared),'original_P_dependency_files_checked':len(inherited_checks),'new_IDs_allocated':0,'formal_writes':0,'literary_acceptance':False}
 outputs={
  'thread-identity-witness.json':pretty({'task_id':task_id,'source':'stdout.jsonl first thread.started record maintained by host','exact_record_utf8':host_line.decode('utf-8'),'record_sha256':digest(host_line),'identity_boundary':'This is the assembler real CLI task, not the owner or original native literary P.'}),
  'field-deltas.jsonl':lines_blob(deltas),
  'item-handoffs.jsonl':lines_blob([h for i,h in sorted(member_payloads.items())]),
  'owner-correspondence.jsonl':lines_blob([{'item_id':i,**r} for i,r in sorted(relations.items())]),
  'actual-use-associations.jsonl':lines_blob(associated),
  'actual-use-raw.jsonl':b''.join(kept_raw),
  'inherited-bounded-routing.jsonl':lines_blob(bounded),
  'current-use-deltas.jsonl':lines_blob(current),
  'exact-source-exceptions.jsonl':lines_blob(exceptions),
  'mechanical-verification.json':pretty({'status':'mechanical handoff checks passed; not original-P confirmation or final pipeline QA','counts':counts,'input_hashes_checked':len(inputs),'meaningful_checks':['distinct 1070 membership with exact package counts','frozen P outputs and 81 inherited dependency file hashes','exact common-base before values and reversible in-memory field application','426 full original owner records and 104 explicit original field dispositions','672 explicitly chosen strategies and exactly 370 current English NAME fields','complete P sentences and all 15/41 conditional records preserved','eight shared-owner canonical/alias divisions with existing exact ALIAS keys','43723 raw census; direct and routing linkage both used; shared source records retained','all 4447 previously independently checked bounded dispositions retained by source pointer','CE/CG 212 exact old/new and anchors compared; seven new P use proposals remain new P','ENT-0348 remains deprecated; 929 reused TERM-0503; fixed reservation IDs only','M2 NAME notes and all other NAME fields, superseded NAME rows, and complete items table unchanged'],'unresolved_literary_adjudications':'Final original P byte confirmation and independent C/A remain outside this mechanical task; exact-source-exceptions records source wording differences for that P.'}),
 }
 # Per-package readable confirmation sheets are bounded views, never second
 # candidate tables or a future manifest. Long text stays in JSONL in full.
 for pkg in PACKAGES:
  rows=['# 原P确认视图：'+pkg,'','仅供 /root/m3_p_names_titles 核唯一出口准确组合字节；本Sol整理不承担文学P/C/A，不表示接受。','', '|item_id|拟主选|strategy|实际英文载体|item-handoffs行|','|---|---|---|---|---|']
  for n,(i,h) in enumerate(sorted(member_payloads.items()),1):
   if h['package']!=pkg: continue
   c=h['owner_alias_correspondence']['carrier']; k=next(iter(c['row_key'].values()))
   rows.append('|'+i+'|'+h['proposed_main'].replace('|','\\|')+'|'+h['strategy']+'|'+k+'.'+c['field']+'|'+str(n)+'|')
  outputs['confirmation-'+pkg+'.md']=('\n'.join(rows)+'\n').encode('utf-8')
 # Own task identity is deliberately supplied by the host thread.started event.
 # Do not use owner_task_id, native P labels, or environment UUID as signature.
 handoff=f'''# names／titles 1070对象机械交接

本份GPT-6.1 Sol/xhigh整理完成四包冻结来源的字段差分、对应与原P确认视图。输出未接受；本任务不是原文学生产者、反审人或终裁者。本人真实task_id为 {task_id}，仅取宿主stdout.jsonl首条thread.started记录，原记录及行哈希见thread-identity-witness.json。本稿不拿owner_task_id、继承环境ID或原P身份代签。原P仍为 /root/m3_p_names_titles。

本job交主任务转唯一 /root/m3_final_combination_astra 合成；不另开最终根，不分编号，不写正式表、收据或历史锁稿。后续由原P确认合成的准确最终字节，再由独立C/A与正式管线处理。M1/M2接受状态未改变，未启动M4或翻译。

范围：0080 280、persons 199、organizations 248、titles 343，共1070成员。指定锁、全部原P输出、81份原P依赖与共同基底已核一致。原P三份说明、五行addendum、静态决定与实际条件已读取；本稿不声称重读旧1070全文文学链、全书或4447排除记录。

`field-deltas.jsonl`有{len(deltas)}条唯一字段断言，其中{counts['changed_field_assertions']}条需改、{counts['idempotent_field_assertions']}条已是after并明确幂等。before全部来自指定common-base；新行before为null，且只能引用既保留reservation。只按字段消费，不能整行覆盖。`source`及`evidence`给原路径、SHA、物理行或JSON指针；`nature`区分继承与新P。字段status=approved只是原P拟载体值，绝不是本稿接受。

332／705基底仅有adopted-operation泛定位，本稿为这个具体依赖补读既裁十四接口A，解析到P-precise-payload精确/operations指针；25个相关已裁片段操作及禁止整行preview重装的限制也随14成员的conditions保留。它们不是本Sol的新选择，不把旧秦九言preview写回中文列或后继字段。

`item-handoffs.jsonl`每成员一条，包含完整拟主选、策略、owner／alias关系、原P完整条件和冻结源原记录、有效P/A源对应及实际用法去向。`confirmation-*.md`为四包便读视图，所有完整句、括号与分号条件仍在JSONL中。`owner-correspondence.jsonl`保留共主头和本名／称号的区分；八组共用实体按现存ALIAS承载，不用称号替换本名。实体外包Lumo保原值，titles的Punishment仅用ALIAS-0016。

真实实际用法：FS01原聚合43723条，其中37264条直接键、6459条routing；这些是源记录数量，不是独立用法数。本组取{all_direct_scope}条直接关联、{linked_scope}条routing补充关联，另{len(no_item_retention)}条本包／shared有界记录，共逐字保留{len(kept_raw)}条原raw在`actual-use-raw.jsonl`。`actual-use-associations.jsonl`每条有聚合原行、raw副本行、完整多对象关系、已核routing及当前条件指针；无英文匹配推归属，不按字符串去重。全部4447既核非直接去向留在`inherited-bounded-routing.jsonl`，只继承其原处分，未重新审排除。

`current-use-deltas.jsonl`完整保CE/CG/A的212源记录（含排除与裸名，非212条新改动）和七条五行新P片段。精确锚／span／表层键对FS01能对应则给JSON指针，不能对应则保原P独立源指针，供唯一出口物化；没有把未命中当无用。CE实际多对象完整span只消费一次。1897／2765仍为本轮新P，未冒称旧A批准。每条raw来源保持，最终统一投影由唯一出口写。

边界实值：929复用TERM-0503、power-title及旧wenshouwang；1934／2134／2989引用ENT-1558／1559／1560。30／322／1996引用REND-006970／6972／6974，2732复用6384。30禁用仅删除sect grounds，357排除继续留。831／3166为hybrid，Changzun Council继承完整CE→CG→后继A，3034为Grand Diviner，撤回Assembly不复活。Purple Cloud全称条件与四头条件完整保存。ENT-0348仅两字段新P表示并保持deprecated。

370条NAME只改当前非superseded的recommended_strategy；M2 NAME.notes、所有中文／拼音／结构／status／receipt以及整个items.tsv均不改。原P明确owner字段按锁继承；其他英文载体只在已经锁定的本对象唯一绑定或明确canonical／alias关系上同步当前实值，并保各自源与关系，供原P确认。

`exact-source-exceptions.jsonl`将两类原锁稿内部字面差异交回原P：1340／2150／3202的后稿decision-kind标签与主准备“新P接口”性质不一致，本稿依其完整实质保新P而不冒旧接受；2765完整条件原句仍含旧主人构件Five-Phases Water Sanmo，本稿逐字保史，同时现行主头／七片段严格取新P after，原P需确认最终载体。没有静默改写原锁稿或自行裁文学冲突。

复现：在本job运行 `python assemble_handoff.py --verify`。`--draft`仅可在无output-locks时生成本人未冻结草稿；`--freeze`核准确输出后生成本job锁；冻结后只读verify。标准novel_pipeline的最终QA留给唯一出口准确完整候选，本脚本只验证交接结构、before、哈希、关系与保全，不代替它。
'''
 outputs['handoff.md']=handoff.encode('utf-8')
 outputs['input-locks.json']=pretty({'status':'actual bounded mechanical inputs; no future final-package input manifest','assembler_task_id':task_id,'identity_source':'thread-identity-witness.json copied only from host thread.started','files':[inputs[k] for k in sorted(inputs)]})
 return outputs,counts

def main():
 ap=argparse.ArgumentParser(); mode=ap.add_mutually_exclusive_group(required=True)
 mode.add_argument('--draft',action='store_true'); mode.add_argument('--freeze',action='store_true'); mode.add_argument('--verify',action='store_true')
 args=ap.parse_args(); outputs,counts=produce(); lock=JOB/'output-locks.json'
 if args.draft:
  assert not lock.exists(),'Frozen job cannot be rewritten.'
  for name,data in outputs.items():
   target=JOB/name; assert target.parent==JOB and name not in ['prompt.txt','request.json','stdout.jsonl','stderr.log','result.md']
   target.write_bytes(data)
 elif args.freeze:
  assert not lock.exists(),'Output lock already exists; use --verify.'
  for name,data in outputs.items(): assert (JOB/name).read_bytes()==data,name
  names=sorted(list(outputs)+['assemble_handoff.py'])
  obj={'status':'frozen mechanical handoff only; original P/C/A and formal acceptance not completed','assembler_task_id':'01a133b0-8bc0-7952-a8bd-56d19851f4a2','task_identity_source':'thread-identity-witness.json / host thread.started','files':[{'path':name,'sha256':digest((JOB/name).read_bytes()),'bytes':(JOB/name).stat().st_size} for name in names]}
  lock.write_bytes(pretty(obj))
 else:
  for name,data in outputs.items(): assert (JOB/name).read_bytes()==data,('reproduction difference',name)
  if lock.exists():
   for f in json.loads(lock.read_text(encoding='utf-8'))['files']: assert digest((JOB/f['path']).read_bytes())==f['sha256'],f['path']
 print(dump({'result':'pass','mode':'draft' if args.draft else 'freeze' if args.freeze else 'verify','counts':counts,'output_lock_sha256':digest(lock.read_bytes()) if lock.exists() else None}))
if __name__=='__main__': main()
