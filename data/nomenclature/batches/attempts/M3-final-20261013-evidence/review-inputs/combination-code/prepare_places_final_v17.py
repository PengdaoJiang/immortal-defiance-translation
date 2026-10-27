"""Explicit PLACES P owner/current-interface return; preserve 40 legal variants."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
P=ROOT/'build/native-construction/m3-p-places-materials-20261013/places-owner-and-current-interface-return-20261013';PL='A35A378E8CE21489DE9A855C68D48A7E322827CA252CD5805CC7CC651403A424'
PRE=WORK/'all-scopes-v16';OUT=WORK/'all-scopes-v17';AR=WORK/'evidence-archive-v21';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OLDROOT=WORK/'standard-packages-names-places-v8/installation-root';BASE='data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-20261013'

def main():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','456C0E442EF7E70846AFB5E52A79B7E1AA29626B6F51EA3E9F1F3CA8C77ED883'),verify(P/'output-locks.json',PL),verify(P/'input-locks.json','8FCF3DBE98565298AEF2451E16C426B556AFF6B4CC60D774ED8D4F95EFEC1AD1')]
 oldp=OLDROOT/(BASE+'.producer.json');assert sha(oldp)=='3867451685A1104CBCA193A766DE54362C9F82EC002F067E96FB6A1D9B54401E';old=js(oldp)
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 edits=jl(P/'exact-owner-delta.jsonl');assert len(edits)==77;loaded={};resolved=[]
 for d in edits:
  o,k=pointer(old,d['json_pointer']);assert o[k]==d['before'];record=old['item_records'][int(d['json_pointer'].split('/')[2])];assert record['item_id']==d['item_id'];promotion=record['exact_current_projection']['promotion'];name='termbase/'+promotion['owner_table']+'.tsv';rowkey={('entity_id' if promotion['owner_table']=='entities' else 'term_id'):promotion['owner_id']};assert list(d['row_key'].values())==list(rowkey.values());resolved.append({'item_id':d['item_id'],'original_table_hint':d['table'],'original_row_key':d['row_key'],'actual_table':name,'actual_row_key':rowkey,'authority':'The exact locked original-P JSON pointer resolves this unambiguous existing owner; no literary value changed','exact_P_pointer':d['json_pointer']})
  if name not in loaded:loaded[name]=load_table(dest/name)
  rows=[r for r in loaded[name][1] if all(r[k]==v for k,v in rowkey.items())];assert len(rows)==1;assert rows[0][d['field']]==d['before'];rows[0][d['field']]=d['after']
 for name,(cols,rows) in loaded.items():write_tsv(dest/name,cols,rows)
 mat=dest/'materialization';conditions=jl(mat/'conditional-forms-and-local-limits.jsonl');cby={r['item_id']:r for r in conditions};carriers=jl(mat/'places-package-condition-carriers.jsonl');interfaces=jl(P/'exact-current-interface-delta.jsonl');assert len(interfaces)==8
 for d in interfaces:
  assert sha(ROOT/d['candidate_asset']['path'])==d['candidate_asset']['sha256']
  if 'json_pointer' in d:
   original=jl(ROOT/d['candidate_asset']['path'])[d['line_1_based']-1];o,k=pointer(original,d['json_pointer']);assert o[k]==d['before'];r=cby[d['item_id']];o,k=pointer(r,d['json_pointer']);assert o[k]==d['before'];o[k]=d['after']
  else:
   original=jl(ROOT/d['candidate_asset']['path'])[d['aggregate_line_1_based']-1];matches=[r for r in carriers if r['package']=='places' and r['source']==original['source']];assert len(matches)==1;r=matches[0];text=r.get('current_content_utf8',r['content_utf8_exact']);lines=text.splitlines();n=d['current_content_line_1_based']-1;assert lines[n]==d['before_current_full_line'];lines[n]=d['after_current_full_line'];r['current_content_utf8']='\n'.join(lines)+ ('\n' if text.endswith('\n') else '');r.setdefault('current_exact_original_P_interface_returns',[]).append(copy.deepcopy(d));assert r['content_utf8_exact']==original['content_utf8_exact']
 savejl(mat/'conditional-forms-and-local-limits.jsonl',conditions);savejl(mat/'places-package-condition-carriers.jsonl',carriers)
 np,tables,owners,tb,sources=model(dest);handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs};selections={r['item_id']:r for r in tsv(dest/'nomenclature/english-main-selections.tsv')}
 for d in edits:
  h=hby[d['item_id']];pr=np.m3_item_promotion_projection(d['item_id'],item_owners=owners,termbase_tables=tb);assert pr['owner_rows'][0][d['field']]==d['after'];h['current_promotion_projection']=copy.deepcopy(pr);h['current_owner_row']=copy.deepcopy(pr['owner_rows'][0]);h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(d))
  assert h['standard_owner']['fields'][d['field']]==d['before'];h['standard_owner']['fields'][d['field']]=d['after'];h['owner_main_relation']['owner_english']=d['after'];h['owner_main_relation']['main_english']=selections[d['item_id']]['english_main'];h['owner_main_relation']['same_bytes']=d['after']==selections[d['item_id']]['english_main']
 for d in interfaces:
  h=hby[d['item_id']];h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(d))
  if d['item_id'] in cby:h['current_conditional_carrier']=copy.deepcopy(cby[d['item_id']])
 savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs)
 controls=jl(P/'retained-controls.jsonl');assert len(controls)==40
 for d in controls:assert np.m3_item_promotion_projection(d['item_id'],item_owners=owners,termbase_tables=tb)['owner_rows'][0]['en_preferred']==d['owner_English_retained']
 assert selections['NOM-001313']['english_main']=='Celestial Bull Province';assert selections['NOM-001514']['english_main']=='the Seven Caverns of the Celestial Bull'
 for name in ('exact-owner-delta.jsonl','exact-current-interface-delta.jsonl','owner-decisions.json','retained-controls.jsonl','scope-dispositions.jsonl','producer.md'):shutil.copyfile(P/name,mat/('places-final-'+name))
 _,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changed.append({'item_id':i,'before':a,'after':b})
 assert {r['item_id'] for r in changed}=={r['item_id'] for r in edits}
 for prefix in ('nomenclature','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 for name in ('current-use-payloads.jsonl','source-association-index.jsonl','additional-current-use-projections.jsonl'):assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 savejl(mat/'places-final-owner-locator-resolutions.jsonl',resolved)
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});save(OUT/'qa.json',{'mechanical_task_id':TASK,'owner_fields':77,'actual_owner_locator_resolutions':resolved,'retained_legal_index_differences':40,'Bull_later_new_P_items_preserved':2,'conditional_fields':6,'complete_current_tree_interface_lines':2,'changed_M3_items':changed,'all3355_M2_unchanged':True,'all_raw_aggregate_and_current_use_and_Nie175_and_1518_source_records_byte_preserved':True,'shared_HAU_source_not_changed':True,'not_yet_standard_guarded_or_final_P':True});files_lock(OUT)
 previous=WORK/'evidence-archive-v20/installation-root'/TARGET/'archive-index-v19.json';assert sha(previous)=='109A10F91FAC432915EF841DF9AAA2586C50091879C1E5D660C063F9CC8D3457';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v20'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original PLACES P owner/current-interface packet and directly locked necessary effective literature; no new literary choice by mechanical outlet','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};ap=AR/'installation-root'/TARGET/'archive-index-v20.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'owner_changes':len(changed),'current_interface_fields':8}),flush=True)

if __name__=='__main__':main()
