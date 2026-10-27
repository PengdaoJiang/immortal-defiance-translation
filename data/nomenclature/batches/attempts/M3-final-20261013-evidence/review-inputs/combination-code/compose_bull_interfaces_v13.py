"""Exact two-P Celestial Bull interfaces, five aliases, and bounded current entries."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
PP=ROOT/'build/native-construction/m3-p-places-materials-20261013'
NP=ROOT/'build/native-construction/m3-p-names-titles-20261013/local-celestial-bull-titles-20261013'
BULL=PP/'local-bull-and-1518-rebinding-20261013';ALIASES=PP/'wanglin-five-alias-return-20261013';CONSUMPTION=PP/'current-consumption-priority-return-20261013'
PACKETS=[(BULL,'CC71A3F11BAA0CA2417DDFF8480BACD02762157C0B5FF796EDDBF5F661292447'),(ALIASES,'A8E17B25B0E2E5A8BDFFA414E0AC15B6680EA010F0BB08B2EB49BD95E3068899'),(CONSUMPTION,'891C85858EBE1ABA780C00CE341C1DFC7E3B0C59FBB57C845541D9346825F6A2'),(NP,'D1BA20D02DEC73B746823B4F2ACFA8754DCC5DEB6F6839339354E79036BD0F1B')]
PRE=WORK/'all-scopes-v12';OUT=WORK/'all-scopes-v13';AR=WORK/'evidence-archive-v16';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'

def main():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','2FE39E1D69DD4E2681544F7728FFCA02CBF76BFCFED29C8C9E23482D5358BCED')]
 for d,h in PACKETS:locks.extend([verify(d/'output-locks.json',h),verify(d/'input-locks.json',sha(d/'input-locks.json'))])
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.glob('*.tsv'):shutil.copyfile(p,OUT/p.name)
 shutil.copyfile(PRE/'successor-id-allocation.jsonl',OUT/'successor-id-allocation.jsonl')
 loaded={};edits=[]
 def table(name):
  if name not in loaded:loaded[name]=load_table(dest/name)
  return loaded[name][1]
 def change(name,key,field,before,after,evidence):
  matches=[r for r in table(name) if all(r[k]==v for k,v in key.items())];assert len(matches)==1
  r=matches[0];assert r[field]==before,(name,key,field,r[field],before);r[field]=copy.deepcopy(after)
  edits.append({'table':name,'row_key':key,'field':field,'before':before,'after':after,'exact_P_operation':copy.deepcopy(evidence),'item_id':evidence['item_id']})
 for d in jl(NP/'exact-current-field-deltas.jsonl'):change(d['table'],d['row_key'],d['field'],d['before'],d['after'],d)
 assert len(edits)==23
 for d in jl(ALIASES/'exact-alias-delta.jsonl'):
  old=js(ROOT/d['carrier']['path']);o,k=pointer(old,d['pointer']);assert o[k]==d['before']
  change('termbase/aliases.tsv',{'alias_id':d['alias_id']},'en_alias',d['before'],d['after'],d)
 bullops=jl(BULL/'exact-current-field-delta.jsonl');assert len(bullops)==18
 for d in bullops:
  if 'record_1_based' in d:continue
  old=js(ROOT/d['carrier']['path']);o,k=pointer(old,d['pointer']);assert o[k]==d['before']
  item=next(r for r in old['item_records'] if r['item_id']==d['item_id']);pr=item['exact_current_projection']
  if '/selection/' in d['pointer']:change('nomenclature/english-main-selections.tsv',{'item_id':d['item_id']},'english_main',d['before'],d['after'],d)
  elif '/rendering_candidates/' in d['pointer']:change('nomenclature/rendering-candidates.tsv',{'rendering_id':pr['selection']['rendering_id']},'english_form',d['before'],d['after'],d)
  else:
   owner=pr['promotion']['owner_rows'][0];is_term='term_id' in owner;key='term_id' if is_term else 'entity_id';name='termbase/terms.tsv' if is_term else 'termbase/entities.tsv';before=d['before']
   if d['item_id']=='NOM-001515':
    inherited=next(r for r in jl(PP/'formation-owner-return-20261013/exact-owner-delta.jsonl') if r['item_id']==d['item_id']);assert inherited['before']==before;before=inherited['after']
   change(name,{key:owner[key]},'en_preferred',before,d['after'],d)
 assert len(edits)==37
 for name,(cols,rows) in loaded.items():write_tsv(dest/name,cols,rows)
 mat=dest/'materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');raw=(mat/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines();bykey={r['source_key_sha256']:n for n,r in enumerate(index)};useaudit=[]
 oldfiles={}
 for d in bullops:
  if 'record_1_based' not in d:continue
  path=d['carrier']['path']
  if path not in oldfiles:oldfiles[path]=jl(ROOT/path)
  old=oldfiles[path][d['record_1_based']-1];o,k=pointer(old,d['pointer']);assert o[k]==d['before'];key=old['association']['source_key_sha256'];n=bykey[key]
  assert sha_bytes(raw[n])==index[n]['raw_record_sha256'];obj,k=pointer(rows[n],d['pointer'].removeprefix('/current_projection'));assert obj[k]==d['before'];obj[k]=d['after'];useaudit.append({'source_key_sha256':key,'aggregate_line_1_based':n+1,'raw_record_sha256':index[n]['raw_record_sha256'],'operation':d})
 assert len(useaudit)==9
 nie=jl(CONSUMPTION/'places-nie-current-bindings.jsonl');assert len(nie)==175
 for d in nie:
  key=d['current_source_key_sha256'];n=bykey[key];assert sha_bytes(raw[n])==index[n]['raw_record_sha256']
  path=d['current_candidate']['path']
  if path not in oldfiles:oldfiles[path]=jl(ROOT/path)
  old=oldfiles[path][d['current_candidate_line_1_based']-1];assert old['association']['source_key_sha256']==key and rows[n]==old['current_projection']
  assert 'current_consumption_binding' not in rows[n]['payload'];rows[n]['payload']['current_consumption_binding']=copy.deepcopy(d)
 savejl(mat/'current-use-payloads.jsonl',rows);savejl(mat/'bull-exact-current-use-operations.jsonl',useaudit)
 np,tables,owners,tb,sources=model(dest);selections={r['item_id']:r for r in table('nomenclature/english-main-selections.tsv')}
 handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs}
 for d in jl(NP/'exact-current-handoff-deltas.jsonl'):
  h=hby[d['item_id']];assert h[d['field']]==d['before'];h[d['field']]=copy.deepcopy(d['after'])
 titlecon=js(NP/'current-constructions.json');bullcon=js(BULL/'current-constructions.json');priorities=js(mat/'current-P-priority-requirements.json')
 for d in edits:
  h=hby[d['item_id']];h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(d));pr=np.m3_item_promotion_projection(d['item_id'],item_owners=owners,termbase_tables=tb)
  h['current_promotion_projection']=pr;h['current_exact_selection']=copy.deepcopy(selections[d['item_id']]);h['current_selected_rendering_row']=copy.deepcopy(next(r for r in tables['rendering-candidates'] if r['rendering_id']==selections[d['item_id']]['rendering_id']))
  if pr['owner_rows']:h['current_owner_row']=copy.deepcopy(pr['owner_rows'][0])
 for i,c in bullcon['constructions'].items():
  h=hby[i];h['proposed_main']['english_main']=c['main'];h['selected_rendering_fields']['english_form']=c['main']
  h['owner_main_relation']['owner_english']=c['main'];h['owner_main_relation']['main_english']=c['main'];h['owner_main_relation']['same_bytes']=True
  h['standard_owner']['fields']['en_preferred']=c['main'];h['current_original_P_constructions']=copy.deepcopy(c)
  priorities[i]={'original_P_source':{'path':rel(BULL/'current-constructions.json'),'sha256':sha(BULL/'current-constructions.json')},'full_current_P':copy.deepcopy(bullcon),'proposal_nature':'New original-P common-root proposal pending exact final P and independent C/A; genuine old A remains history'}
  h['current_effective_priority']=copy.deepcopy(priorities[i])
 for c in titlecon['items']:
  i=c['item_id'];priorities[i]={'original_P_source':{'path':rel(NP/'current-constructions.json'),'sha256':sha(NP/'current-constructions.json')},'full_current_item_constructions':copy.deepcopy(c),'current_priority':titlecon['current_priority'],'proposal_nature':'new original-P common-root choice, not inherited old-A acceptance'};hby[i]['current_effective_priority']=copy.deepcopy(priorities[i])
 for d in jl(NP/'current-P-textual-overlays.jsonl'):
  assert sha(ROOT/d['source']['path'])==d['source']['sha256'];assert (ROOT/d['source']['path']).read_text(encoding='utf-8-sig').splitlines()[d['source']['line_1_based']-1]==d['before']
  hby[d['item_id']]['current_complete_P_textual_overlay']=copy.deepcopy(d)
 savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs);save(mat/'current-P-priority-requirements.json',priorities)
 conds=jl(mat/'conditional-forms-and-local-limits.jsonl');cids={r['item_id'] for r in conds}
 for c in titlecon['items']:
  assert c['item_id'] not in cids
  conds.append({'item_id':c['item_id'],'source_records':[{'path':rel(NP/'current-constructions.json'),'sha256':sha(NP/'current-constructions.json')}],'english_main_lexeme':c['english_main'],'raw_P_expression':c['english_main'],'conditional_constructions':copy.deepcopy(c['conditional_forms']),'conditional_forms':copy.deepcopy(c['conditional_forms']),'local_limit':c['conditional_limit'],'proposal_nature':titlecon['status']})
 for i,c in bullcon['constructions'].items():
  assert i not in cids
  conds.append({'item_id':i,'source_records':[{'path':rel(BULL/'current-constructions.json'),'sha256':sha(BULL/'current-constructions.json')}],'english_main_lexeme':c['main'],'raw_P_expression':c['main'],'current_original_P_construction_map':copy.deepcopy(c),'current_priority':bullcon['priority'],'local_limit':c['limit'],'proposal_nature':bullcon['disposition']})
 savejl(mat/'conditional-forms-and-local-limits.jsonl',conds)
 carriers=jl(mat/'places-package-condition-carriers.jsonl');formationrules=jl(CONSUMPTION/'formation-local-current-rules.jsonl');assert len(formationrules)==15
 for c in carriers:
  if c['package'] in ('formations','places'):
   c['current_common_root_priority']={'source':{'path':rel(BULL/'current-constructions.json'),'sha256':sha(BULL/'current-constructions.json')},'current_constructions':{i:v for i,v in bullcon['constructions'].items() if selections[i]['package']==c['package']},'scope':bullcon['priority']}
  if c['package']=='formations':
   c['current_complete_BC_local_rules']=copy.deepcopy(formationrules)
   if c['source']['path'].endswith('/surface-uses.jsonl'):
    current={int(r['record_number']):r['payload'] for r in rows if r.get('source_sha256')==c['source']['sha256'] and r.get('source_path','').endswith('/formations/surface-uses.jsonl')}
    assert len(current)==3175;c['current_content_utf8']=''.join(json.dumps(current[n],ensure_ascii=False,separators=(',',':'))+'\n' for n in sorted(current))
  if c['package']=='places':c['current_Nie_consumption_priority_asset']={'source':{'path':rel(CONSUMPTION/'places-nie-current-bindings.jsonl'),'sha256':sha(CONSUMPTION/'places-nie-current-bindings.jsonl')},'rule':'The exact175 effective bindings govern one-time consumption; upstream span/surface remain navigation-only and old_head stays historical;98 bare uses do not all gain grounds.'}
 savejl(mat/'places-package-condition-carriers.jsonl',carriers)
 # New current source records are directly attached to the exact P JSONL line;
 # no existing no-ID record is guessed into an item by its English string.
 extras=jl(mat/'additional-current-use-projections.jsonl');new=[]
 for path,route,package in [(NP/'actual-use-components.jsonl','same-original-P-TITLES-common-root-components','titles'),(NP/'current-P-textual-overlays.jsonl','same-original-P-TITLES-current-text-overlay','titles'),(BULL/'source-rebinding.jsonl','same-original-P-PLACES-1518-source-rebinding','places')]:
  rawlines=path.read_bytes().splitlines()
  for n,line in enumerate(rawlines,1):
   payload=json.loads(line);i=payload.get('item_id');linked=[i] if i else [];source_tuple=[route,rel(path),sha(path),n];key=sha_bytes(json.dumps(source_tuple,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
   sel=selections[i] if i else None
   current={'route':route,'source_path':rel(path),'source_sha256':sha(path),'record_number':n,'item_id':i or '', 'standard_rendering_id':sel['rendering_id'] if sel else '', 'selected_english_main':sel['english_main'] if sel else '', 'associated_item_ids':linked,'associated_rendering_ids':[sel['rendering_id']] if sel else [],'associated_english_mains':[sel['english_main']] if sel else [],'payload':payload}
   new.append({'source_key_sha256':key,'source_tuple':source_tuple,'original_source':{'path':rel(path),'sha256':sha(path),'line_1_based':n},'raw_record_sha256':sha_bytes(line),'linked_item_ids':linked,'packages':[package],'current_projection':current,'count_limit':'Exact source-bound current naming component, textual overlay or package-level camp naming; not a unique-occurrence or whole-paragraph translation count.'})
 assert len(new)==10 and len({r['source_key_sha256'] for r in extras+new})==len(extras)+10
 savejl(mat/'additional-current-use-projections.jsonl',extras+new);savejl(mat/'common-root-new-source-index.jsonl',new)
 for name,path in [('bull-current-constructions.json',BULL/'current-constructions.json'),('bull-source-rebinding.jsonl',BULL/'source-rebinding.jsonl'),('bull-exact-P-deltas.jsonl',BULL/'exact-current-field-delta.jsonl'),('wanglin-five-alias-return.jsonl',ALIASES/'exact-alias-delta.jsonl'),('formation-local-current-rules.jsonl',CONSUMPTION/'formation-local-current-rules.jsonl'),('places-nie-current-bindings.jsonl',CONSUMPTION/'places-nie-current-bindings.jsonl'),('titles-bull-current-constructions.json',NP/'current-constructions.json'),('titles-bull-current-text-overlays.jsonl',NP/'current-P-textual-overlays.jsonl'),('titles-bull-exact-field-deltas.jsonl',NP/'exact-current-field-deltas.jsonl'),('titles-bull-exact-handoff-deltas.jsonl',NP/'exact-current-handoff-deltas.jsonl')]:shutil.copyfile(path,mat/name)
 # Pure standard subject algorithms only; final public guard is not claimed.
 _,prior_tables,_,prior_tb,prior_sources=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=prior_tables)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=prior_tables,research_source_metadata=prior_sources,termbase_tables=prior_tb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changed.append({'item_id':i,'before':a,'after':b})
 assert {r['item_id'] for r in changed}=={r['item_id'] for r in edits}
 assert next(r for r in tb['entities'] if r['entity_id']=='ENT-0001')['en_preferred']=='Wang Lin'
 assert sha(mat/'source-association-index.jsonl')==sha(PRE/'candidate-root/materialization/source-association-index.jsonl')
 for p in (mat/'raw-use').rglob('*'):
  if p.is_file():assert sha(p)==sha(PRE/'candidate-root/materialization/raw-use'/p.relative_to(mat/'raw-use'))
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'table_fields':37,'changed_M3_items':changed,'M2_all3355_unchanged':True,'nine_current_field_operations_on_three_existing_FORMATIONS_records':useaudit,'Nie_complete_current_bindings':175,'Nie_upstream_addresses_preserved_not_expanded':True,'complete_BC_current_rules':15,'new_source_wrappers':10,'all_additional_records':len(extras+new),'new_conditional_carriers':5,'historical_1518_false_witness_not_mutated':True,'no_new_guard_or_final_P_claimed':True,'root_pending':'PLACES and WANGLIN remaining original-P reading remains required; TITLES/FORMATIONS exact final package confirmation follows new standard materialization.'})
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});files_lock(OUT)
 previous=WORK/'evidence-archive-v15/installation-root'/TARGET/'archive-index-v14.json';assert sha(previous)=='4F1C23C11B4F3F0B5AB468783637066CE8BEF56FD6A73DC9A33C751D5DF9284F'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v15'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original-P shared-root/construction/rebinding/alias packet or expressly locked effective dependency; old P/C/A authorship retained','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   if not r['path'].startswith(rel(WORK)+'/') and not r['path'].startswith(('scripts/','data/editorial/','build/corpus/')):add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['common_root_current_entries']={'new_files':len(added),'scope':'Four exact original-P packets and bounded explicitly locked dependencies only, preserving historical identity and source conditions. No final signature transferred.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v15.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'index_sha256':sha(ap),'changed_items':changed}),flush=True)

if __name__=='__main__':main()
