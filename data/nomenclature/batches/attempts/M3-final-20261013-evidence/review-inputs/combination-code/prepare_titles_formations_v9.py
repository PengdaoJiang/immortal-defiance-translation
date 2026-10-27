"""Only exact frozen TITLES/FORMAТIONS P deltas and explicit use priorities."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv,TABLE_KEYS
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
NP=ROOT/'build/native-construction/m3-p-names-titles-20261013/final-v8-titles-successor-20261013'
PP=ROOT/'build/native-construction/m3-p-places-materials-20261013/formation-owner-return-20261013'
PRE=WORK/'all-scopes-v8';OUT=WORK/'all-scopes-v9';AR=WORK/'evidence-archive-v12'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'

def main():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','66C18B1D3A4735330E10E73438D5AAB6BF753321A7572A60278F891183ADAC74')]
 for d,h in [(NP,'BDBEC1B23776951C80E8138E64C47E8E8FEAD9A19F5925119D5AF3FCA96754EC'),(PP,'CF90CB5CECC3F70B82CD99F7D13C255AA4D0E3A21A821ECD08CD47CB3A8F73DD')]:
  locks+=[verify(d/'output-locks.json',h),verify(d/'input-locks.json',sha(d/'input-locks.json'))]
 assert sha(PP/'count-erratum.md')=='DAD8A5408085D5555C7EDACFBABD3EDBAEC4D776A7E2A918E43415C67A072657'
 edits=jl(NP/'exact-field-deltas.jsonl');assert len(edits)==2
 fedits=jl(PP/'exact-owner-delta.jsonl');assert len(fedits)==23
 for r in fedits:edits.append({'item_id':r['item_id'],'table':'termbase/terms.tsv','row_key':{'term_id':r['owner_id']},'field':'en_preferred','before':r['before'],'after':r['after'],'basis':r,'producer_task_id':r['producer_task_id']})
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for f in ('receipt-id-reservations.tsv','receipt-id-reservations-abilities-rework-01.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/f,OUT/f)
 loaded={}
 for d in edits:
  name=d['table']
  if name not in loaded:loaded[name]=load_table(dest/name)
  rows=loaded[name][1];matching=[r for r in rows if all(r[k]==v for k,v in d['row_key'].items())];assert len(matching)==1
  row=matching[0];assert row[d['field']]==d['before'];row[d['field']]=d['after']
 for name,(cols,rows) in loaded.items():write_tsv(dest/name,cols,rows)
 mat=dest/'materialization';handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs}
 for d in edits:
  h=hby[d['item_id']];h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(d))
  h['current_carrier_authority']='Exact same-original-P frozen field successor; original preparation, before rows and frozen source payloads remain historical. Not final P confirmation or C/A.'
  if d['table']=='termbase/terms.tsv':
   current=next(r for r in loaded[d['table']][1] if r['term_id']==d['row_key']['term_id'])
   h['current_owner_row']=copy.deepcopy(current)
  else:
   current=next(r for r in loaded[d['table']][1] if r['rendering_id']==d['row_key']['rendering_id'])
   h['current_selected_rendering_row']=copy.deepcopy(current)
 savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs)
 priority=js(PP/'five-element-priority.json');assert len(priority['current_fragment_overrides'])==2
 before=priority['current_fragment_overrides'][0]['before'];after=priority['current_fragment_overrides'][0]['after']
 rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');oldrows=copy.deepcopy(rows);useops=[]
 for n,(r,x) in enumerate(zip(rows,index),1):
  if r.get('item_id')!='NOM-001294' or x['packages']!=['formations']:continue
  payload=r.get('payload',{});value=payload.get('application')
  if not isinstance(value,str) or before not in value:continue
  assert value.count(before)==1 and r['source_sha256']=='7F0BF46311518796C10BF7CABDBE568AA9B7C79FBE125346DA68DC44AA4DDD93'
  updated=value.replace(before,after);payload['application']=updated
  useops.append({'item_id':'NOM-001294','source_key_sha256':x['source_key_sha256'],'aggregate_line_1_based':n,'raw_record_sha256':x['raw_record_sha256'],'json_pointer':'/payload/application','before':value,'after':updated,'exact_P_priority_source':rel(PP/'five-element-priority.json'),'exact_P_priority_sha256':sha(PP/'five-element-priority.json'),'producer_task_id':priority['producer_task_id']})
 assert len(useops)==14
 savejl(mat/'current-use-payloads.jsonl',rows);savejl(mat/'formations-current-priority-use-deltas.jsonl',useops)
 raw=(mat/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines()
 for op in useops:assert sha_bytes(raw[op['aggregate_line_1_based']-1])==op['raw_record_sha256']
 carriers=jl(mat/'places-package-condition-carriers.jsonl');changedcarriers=[]
 for carrier in carriers:
  if carrier['package']!='formations':continue
  original=carrier.pop('content_utf8_exact');carrier['historical_content_utf8_exact']=original
  carrier['current_effective_priority']={'original_P_priority':copy.deepcopy(priority),'source':{'path':rel(PP/'five-element-priority.json'),'sha256':sha(PP/'five-element-priority.json')},'consumer_rule':'The original full prose is historical evidence, not a second active naming choice. Current exact nine construction projections and four form projections have priority only for the stated items/constructions; retain all base conditions. The Metal short form remains the Metal Formation; no longer Metal construction is created. Raw P/C/A is unchanged.'}
  fragments=[]
  for k,line in enumerate(original.splitlines(),1):
   for op in priority['current_fragment_overrides']:
    if op['before'] in line:fragments.append({'line_1_based':k,'before_full_line':line,'after_full_line':line.replace(op['before'],op['after']),'exact_original_P_override':copy.deepcopy(op)})
  carrier['current_text_fragment_projections']=fragments
  if carrier['source']['path'].endswith('/surface-uses.jsonl'):
   rawrecords=[json.loads(line) for line in original.splitlines() if line.strip()];sha_source=carrier['source']['sha256']
   current={int(r['record_number']):r['payload'] for r in rows if r.get('source_sha256')==sha_source and r.get('source_path','').endswith('/formations/surface-uses.jsonl')}
   assert len(current)==len(rawrecords)==3175 and set(current)==set(range(1,len(rawrecords)+1))
   carrier['current_content_utf8']=''.join(json.dumps(current[n],ensure_ascii=False,separators=(',',':'))+'\n' for n in sorted(current))
   carrier['current_content_binding']='Exact payload of each existing source-hash/record-number in current aggregate; not a string-guessed association. Raw full source remains historical_content_utf8_exact.'
  changedcarriers.append({'source':carrier['source'],'fragment_count':len(fragments),'full_current_structured_content': 'current_content_utf8' in carrier})
 assert len(changedcarriers)==5
 savejl(mat/'places-package-condition-carriers.jsonl',carriers)
 for name,p in [('titles-exact-current-field-deltas.jsonl',NP/'exact-field-deltas.jsonl'),('formations-owner-field-deltas.jsonl',PP/'exact-owner-delta.jsonl'),('formations-five-element-priority.json',PP/'five-element-priority.json'),('formations-retained-controls.json',PP/'retained-controls.json')]:shutil.copyfile(p,mat/name)
 # Use the standard algorithms only; pure subject projection is not M2 acceptance.
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};prior_tables={n:tsv(PRE/'candidate-root/nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS}
 items={r['item_id']:r for r in tables['items']};tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};prior_tb={n:tsv(PRE/'candidate-root/termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 changed=[]
 for i in items:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=items,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=items,tables=prior_tables)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=items,tables=prior_tables,research_source_metadata=sources,termbase_tables=prior_tb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=items,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changed.append({'item_id':i,'before':a,'after':b})
 assert {r['item_id'] for r in changed}=={r['item_id'] for r in edits}
 for r in js(PP/'retained-controls.json'):
  i=r['item_id'];owner=items[i]['canonical_owner_id'];assert next(t for t in tb['terms'] if t['term_id']==owner)['en_preferred']==r['owner']
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'field_operations':25,'changed_M3_items':changed,'all3355_M2_projections_unchanged':True,'exact_current_use_operations':useops,'complete_formation_carrier_bindings':changedcarriers,'retained_owner_controls':7,'no_global_root_substitution':True,'unresolved_interface':'Tianniu cross-package terminology remains separately parent/P directed; this exact prior-P 1515 owner return is not a cross-package decision or final signed P. Already signed scopes unchanged.','no_new_guard_or_acceptance_claimed':True})
 save(OUT/'input-locks.json',{'locks':locks,'count_erratum':{'path':rel(PP/'count-erratum.md'),'sha256':sha(PP/'count-erratum.md')},'script_sha256':sha(Path(__file__))});files_lock(OUT)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'changed_items':len(changed),'current_use_operations':len(useops)}),flush=True)
 previous=WORK/'evidence-archive-v11/installation-root'/TARGET/'archive-index-v10.json';assert sha(previous)=='8960CD81FAD6EE91C1C488461A793884EB4B7191304F5539C9C76FA99FD51F31'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v11'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original-P TITLES/FORMAТIONS current successor or explicitly named effective literary dependency; not a new signature','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   if not r['path'].startswith(rel(WORK)+'/'):add(ROOT/r['path'],r['sha256'])
 add(PP/'count-erratum.md',sha(PP/'count-erratum.md'))
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['titles_formations_bounded_successor']={'new_files':len(added),'scope':'Exact two new P payloads and named effective dependencies only. Their old mechanical inputs remain locked predecessors, not copied as literary authors. No claim of final P or full-project acceptance.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v11.json';save(ap,idx);save(AR/'qa.json',{'added':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'archive_lock':sha(AR/'output-locks.json'),'index_sha256':sha(ap),'new_files':len(added)}),flush=True)

if __name__=='__main__':main()
