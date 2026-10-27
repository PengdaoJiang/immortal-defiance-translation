"""Unique-outlet field merge and current-use materialization; no formal installation."""
import copy,json,shutil,sys
from collections import defaultdict,Counter
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import TABLE_KEYS,load_table,write_tsv

ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
PRE=WORK/'culture-species-v3';OUT=WORK/'all-scopes-v4';FS=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
SOL=ROOT/'build/cli-construction/m3-scope-assembly-sol-20261013'
TASK='/root/m3_final_combination_astra'

def main():
 assert not OUT.exists()
 locks=[verify(PRE/'output-locks.json','04E011FF4694F89BB637D23CCE02E6E068CF4A9D550F1E2E487BE60BDDAAB8ED')]
 for job,h in [('job-01','23F3D623D9C53E0B432028A9994613E2B06325E64F3339FDD8BB25E30C67AF1F'),('job-02','B1A9F6B71B08F3CECE7E559A447126F406330599DA048AD8333A1F82418')]:
  if job=='job-02':h='B1A9F6B71B08F3CECE7E559A447126F4065C286330599DA048AD8333A1F82418'
  locks.append(verify(SOL/job/'output-locks.json',h))
 data={k:load_table(PRE/'candidate-root'/k) for k in TABLE_KEYS};idx={k:{r[TABLE_KEYS[k]]:r for r in v[1]} for k,v in data.items()}
 previous=copy.deepcopy(data);changes=[];conflicts=[];newrows=[]
 def setfield(table,key,field,before,after,basis):
  k=TABLE_KEYS[table];row=idx[table][key];old=row[field];before='' if before is None else str(before);after='' if after is None else str(after)
  if old not in (before,after):conflicts.append({'table':table,'row_key':{k:key},'field':field,'current':old,'expected_before':before,'proposed_after':after,'basis':basis});return
  if old!=after:changes.append({'table':table,'row_key':{k:key},'field':field,'before':old,'after':after,'basis':basis});row[field]=after
 all_handoffs=[]
 for job in ('job-01','job-02'):
  all_handoffs+=jl(SOL/job/'item-handoffs.jsonl')
  delta_sha=sha(SOL/job/'field-deltas.jsonl')
  for n,d in enumerate(jl(SOL/job/'field-deltas.jsonl'),1):
   table=d['table'];key=d['row_key'][TABLE_KEYS[table]]
   if key not in idx[table]:
    assert d['before'] in ('',None),(job,n,'new row nonempty before')
    reserved={r['standard_id'] for r in tsv(PRE/'inherited-id-allocation-candidate.tsv')};assert key in reserved,(job,n,key)
    r={x:'' for x in data[table][0]};r[TABLE_KEYS[table]]=key;idx[table][key]=r;data[table][1].append(r);newrows.append({'table':table,'row_id':key})
   setfield(table,key,d['field'],d['before'],d['after'],{'source_path':rel(SOL/job/'field-deltas.jsonl'),'source_sha256':delta_sha,'record_number':n,'item_id':d['item_id'],'nature':d.get('nature'),'mechanical_assembler':job})
 if conflicts:
  save(OUT/'shared-field-conflicts.json',conflicts);raise SystemExit(json.dumps({'conflicts':len(conflicts),'path':rel(OUT/'shared-field-conflicts.json')},ensure_ascii=False))
 ids={r['item_id'] for r in all_handoffs};assert len(ids)==1714
 selections=idx['nomenclature/english-main-selections.tsv'];items=idx['nomenclature/items.tsv'];rend=idx['nomenclature/rendering-candidates.tsv']
 overlay=jl(FS/'materialization/m3-name-proposal-overlay.jsonl');overlay_applied=[]
 for r in overlay:
  if r['item_id'] not in ids:continue
  name=idx['nomenclature/name-analysis.tsv'][r['name_analysis_id']];assert name['item_id']==r['item_id']
  if name['status']=='superseded':continue
  # Explicit post-M2 pinyin overlay only; later P strategy comes from the exact selected REND.
  setfield('nomenclature/name-analysis.tsv',r['name_analysis_id'],'pinyin_form',name['pinyin_form'],r['pinyin_form'],{'source_path':rel(FS/'materialization/m3-name-proposal-overlay.jsonl'),'item_id':r['item_id'],'role':'exact inherited English-only NAME overlay'})
  overlay_applied.append(r['name_analysis_id'])
 for item in sorted(ids):
  selection=selections[item];owner=selection['standard_owner_id'];assert owner
  setfield('nomenclature/items.tsv',item,'canonical_owner_id',items[item]['canonical_owner_id'],owner,{'role':'P-confirmed exact selected standard owner; no string association','item_id':item})
  setfield('nomenclature/items.tsv',item,'research_status',items[item]['research_status'],'approved',{'role':'proposed final subject status only; no acceptance','item_id':item})
  rid=selection['rendering_id'];assert rend[rid]['item_id']==item and rend[rid]['english_form']==selection['english_main'],item
  setfield('nomenclature/rendering-candidates.tsv',rid,'status',rend[rid]['status'],'approved',{'role':'proposed final selected subject status only; no acceptance','item_id':item})
  ot='termbase/terms.tsv' if owner.startswith('TERM-') else 'termbase/entities.tsv';o=idx[ot][owner]
  assert o['status']!='deprecated',(item,owner,'P deliberately retained deprecated owner requires exact treatment')
  setfield(ot,owner,'status',o['status'],'approved',{'role':'proposed final owner subject status only; no acceptance','item_id':item})
  for name in data['nomenclature/name-analysis.tsv'][1]:
   if name['item_id']==item and name['status']!='superseded':
    setfield('nomenclature/name-analysis.tsv',name['name_analysis_id'],'status',name['status'],'approved',{'role':'proposed final English NAME subject status only; no acceptance','item_id':item})
 for r in data['nomenclature/name-analysis.tsv'][1]:
  b=next(x for x in previous['nomenclature/name-analysis.tsv'][1] if x['name_analysis_id']==r['name_analysis_id'])
  assert all(r[k]==b[k] for k in r if k not in ('pinyin_form','recommended_strategy','status')),r['name_analysis_id']
 outroot=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',outroot)
 shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for filename in ('receipt-id-reservations.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/filename,OUT/filename)
 for table,(cols,rows) in data.items():write_tsv(outroot/table,cols,rows)
 rows=jl(outroot/'materialization/current-use-payloads.jsonl');index=jl(outroot/'materialization/source-association-index.jsonl');assert len(rows)==len(index)==43723
 projections=jl(outroot/'materialization/current-use-projection-deltas.jsonl')
 def apply_use(n,ptr,before,after,basis):
  obj,k=pointer(rows[n-1],ptr);assert obj[k] in (before,after),(n,ptr,obj[k],before,after)
  if obj[k]!=after:projections.append({'aggregate_line_1_based':n,'source_key_sha256':index[n-1]['source_key_sha256'],'json_pointer':ptr,'before':obj[k],'after':after,'basis':basis});obj[k]=after
 # Current top-level head/REND projection follows its already explicit structural item IDs.
 oldsel={r['item_id']:r for r in previous['nomenclature/english-main-selections.tsv'][1]}
 for n,r in enumerate(rows,1):
  item=r.get('item_id')
  if item in ids:
   for field,key in [('selected_english_main','english_main'),('standard_rendering_id','rendering_id')]:
    if field in r:apply_use(n,'/'+field,oldsel[item][key],selections[item][key],{'role':'direct structural item current projection','item_id':item})
  linked=r.get('associated_item_ids',[])
  for field,key in [('associated_english_mains','english_main'),('associated_rendering_ids','rendering_id')]:
   if field not in r:continue
   assert len(r[field])==len(linked),(n,field)
   for pos,item in enumerate(linked):
    if item in ids:apply_use(n,f'/{field}/{pos}',oldsel[item][key],selections[item][key],{'role':'explicit associated item current projection','item_id':item})
 # Exact current nested fields from the original species P's final 0079 examination.
 repair=WORK/'standard-packages-species-repair-v4';verify(repair/'output-locks.json','7D02DA055A6894F8D875378AAD497EA56CE75A4EB04C2A1F3B183E6922A5B1A8')
 for d in jl(repair/'applied-current-use-deltas.jsonl'):
  n=d['aggregate_line_1_based'];assert index[n-1]['source_key_sha256']==d['source_key_sha256'];apply_use(n,d['json_pointer'],d['before'],d['after'],d)
 extras=[];conditions=[]
 memberships={r['item_id']:r['package'] for r in tsv(outroot/'materialization/m3-package-membership-after-reservations.tsv')}
 for n,d in enumerate(jl(SOL/'job-01/current-use-deltas.jsonl'),1):
  source=d['source'];sourcekey=sha_bytes(json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
  current=copy.deepcopy(d.get('raw_P_source_record',{}))
  current['current_english_fragment']=d['after'];current['consumer_rule']=d['projection_rule']
  links=d.get('item_ids',[]);packages=sorted({memberships[i] for i in links})
  extra={'source_key_sha256':sourcekey,'original_source':source,'original_counter_source':d.get('counter_source'),'inherited_A':d.get('inherited_A'),'linked_item_ids':links,'packages':packages,'current_projection':current,'full_locked_handoff_record':d,'aggregate_correspondences':d['exact_FS01_matches'],'scope':'explicit original P source record; current after is authoritative only for its exact anchor/span/conditions; duplicate aggregate reference is not another use'}
  # All matching CE records already have the same before/after. Preserve exact full span once.
  for match in d['exact_FS01_matches']:assert d['before']==d['after'],('non-idempotent CE match requires precise field',source)
  extras.append(extra)
 for n,d in enumerate(jl(SOL/'job-02/current-use-deltas.jsonl'),1):
  if 'json_pointer' in d:
   loc=d['aggregate_source'];agg=loc['line_1_based'];assert index[agg-1]['raw_record_sha256']==loc['line_sha256']
   apply_use(agg,d['json_pointer'],d['before'],d['after'],{'source':d['source'],'item_id':d['item_id'],'nature':d['nature']});continue
  if 'binding' in d:
   current=copy.deepcopy(d['binding']);after=current.get('after_naming_fragment',current.get('after_head_fragment',current.get('after_fragment')))
   # A binding may be an explicit ordinary-white-hair exclusion, retaining null naming output.
   current['current_naming_fragment']=after
  else:
   current=copy.deepcopy(d['P_record']);current['current_naming_fragment']=d['after']
   if d.get('form_id'):conditions.append({'item_id':d['item_id'],'form_id':d['form_id'],'current_construction':d['after'],'full_locked_P_record':d})
  extras.append({'source_key_sha256':sha_bytes(json.dumps(d['source'],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()),'original_source':d['source'],'linked_item_ids':[d['item_id']],'packages':[memberships[d['item_id']]],'current_projection':current,'full_locked_handoff_record':d,'scope':'exact original P bound source/current construction; not an English-string inferred use'})
 # Explicit nested dependencies are interfaces, never owners or direct naming usages.
 from make_standard_packages import extract_dependencies
 edges=[]
 for n,r in enumerate(rows,1):
  ee=[]
  for e in extract_dependencies(r):
   e.update(aggregate_line_1_based=n,source_key_sha256=index[n-1]['source_key_sha256'],target_package=memberships[e['item_id']]);ee.append(e);edges.append(e)
  index[n-1]['explicit_dependency_edges']=ee
 assert len(edges)==1 and edges[0]['item_id']=='NOM-002005'
 savejl(outroot/'materialization/current-use-payloads.jsonl',rows);savejl(outroot/'materialization/current-use-projection-deltas.jsonl',projections)
 savejl(outroot/'materialization/source-association-index.jsonl',index)
 savejl(outroot/'materialization/additional-current-use-projections.jsonl',extras)
 savejl(outroot/'materialization/additional-current-form-constructions.jsonl',conditions)
 savejl(outroot/'materialization/exact-scope-P-handoffs.jsonl',all_handoffs)
 shutil.copyfile(SOL/'job-02/package-condition-carriers.jsonl',outroot/'materialization/places-package-condition-carriers.jsonl')
 shutil.copyfile(SOL/'job-02/inherited-title-operations.jsonl',outroot/'materialization/inherited-title-operations.jsonl')
 shutil.copyfile(SOL/'job-01/exact-source-exceptions.jsonl',outroot/'materialization/names-exact-source-exceptions.jsonl')
 # Compare the already circulated 1641 naming subjects, and verify every M2 fingerprint.
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 tables={k:tsv(outroot/'nomenclature'/f'{k}.tsv') for k in np.NOMENCLATURE_TABLE_SCHEMAS};tb={k:tsv(outroot/'termbase'/f'{k}.tsv') for k in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(outroot/'research/sources.tsv')}
 oldtables={k:tsv(PRE/'candidate-root/nomenclature'/f'{k}.tsv') for k in np.NOMENCLATURE_TABLE_SCHEMAS};oldtb={k:tsv(PRE/'candidate-root/termbase'/f'{k}.tsv') for k in np.TERMBASE_TABLE_SCHEMAS};oldowners={r['item_id']:r for r in oldtables['items']}
 formal={k:tsv(ROOT/'data/nomenclature'/f'{k}.tsv') for k in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};subject_changes=[]
 for item in memberships:
  assert np.nomenclature_item_subject_sha256(item,'M2',item_owners=items,tables=tables)==np.nomenclature_item_subject_sha256(item,'M2',item_owners=fo,tables=formal),item
  if item not in ids:
   before=np.nomenclature_item_subject_sha256(item,'M3',item_owners=oldowners,tables=oldtables,research_source_metadata=sources,termbase_tables=oldtb);after=np.nomenclature_item_subject_sha256(item,'M3',item_owners=items,tables=tables,research_source_metadata=sources,termbase_tables=tb)
   if before!=after:subject_changes.append({'item_id':item,'package':memberships[item],'before':before,'after':after})
 for item in memberships:
  rr=[r for r in tables['rendering-candidates'] if r['item_id']==item and r['status']=='approved'];assert len(rr)==1 and rr[0]['rendering_id']==selections[item]['rendering_id'],(item,rr)
 savejl(OUT/'field-change-ledger.jsonl',changes);savejl(OUT/'previously-circulated-subject-changes.jsonl',subject_changes)
 save(OUT/'qa.json',{'scope_objects':len(memberships),'newly_combined_names_places':len(ids),'new_reserved_rows':newrows,'field_changes':len(changes),'all_M2_fingerprints_match_formal':len(memberships),'NAME_Chinese_notes_unchanged':True,'NAME_pinyin_overlay_rows':len(overlay_applied),'current_aggregate_records':len(rows),'additional_exact_source_projections':len(extras),'additional_form_constructions':len(conditions),'explicit_dependency_edges':edges,'previous_1641_subject_changes':subject_changes,'shared_field_conflicts':conflicts,'receipts_created':0,'status':'candidate only, awaiting actual original P exact final confirmation and independent C/A'})
 save(OUT/'input-locks.json',{'inputs':locks,'script_sha256':sha(Path(__file__)),'mechanical_task_id':TASK})
 save(OUT/'output-locks.json',{'mechanical_task_id':TASK,'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print(json.dumps({'output':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'previous_subject_changes':subject_changes},ensure_ascii=False))
if __name__=='__main__':main()
