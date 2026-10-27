"""Materialize only original-P 17 ENPR and three strategy after values."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
PRE=W/'all-scopes-v24';CL='DAD9E5D2169ACBAA0768637CE949CAC4EAE5A6A0428505742D9B1CE72DA80CBA';OUT=W/'all-scopes-v25';AR=W/'evidence-archive-v29';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
P=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/literary-rework-20261013/allusions-fields.md';PH='693E928292A710336FE7DF3BD0C71E4653F11C475851FA0F2BC4B93C0B1B9FEE';BASE='data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013';OLDP=ROOT/(BASE+'.producer.json');OH='67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599'

def main():
 assert not OUT.exists() and not AR.exists();verify(PRE/'output-locks.json',CL);assert sha(P)==PH and sha(OLDP)==OH;text=P.read_text(encoding='utf-8-sig');old=js(OLDP);old_en={x['precedent_id']:x for r in old['item_records'] for x in r['exact_current_projection']['english_precedents']};ops=[]
 ec,en=load_table(PRE/'candidate-root/nomenclature/english-precedents.tsv');eby={x['precedent_id']:x for x in en};quotes=re.findall(r'^> (.*)$',text,re.M);assert len(quotes)==2
 for line in text.splitlines():
  if not re.match(r'\| \d{6} / \d+ \|',line):continue
  cells=[x.strip() for x in line.strip('|').split('|')];num,i=[x.strip() for x in cells[0].split('/')];ep='ENPR-'+num;row=eby[ep];assert row==old_en[ep] and row['item_id']==f'NOM-{int(i):06d}';before=copy.deepcopy(row);sb,sa=cells[1].split('→');assert row['status']==sb and row['evidence_type']=='attested';row.update(status=sa,evidence_type='analytical-equivalent',locator=cells[2][1:-1],strengths=cells[3][1:-1],cultural_assumptions=quotes[0],notes=quotes[1])
  if ep=='ENPR-000535':
   vals=re.findall(r'`([^`]*)`',text.split('原risks继续有效',1)[1].split('\n## ',1)[0]);assert len(vals)==2 and row['risks']==vals[0];row['risks']=vals[1]
  for field,value in row.items():
   if value!=before[field]:ops.append({'table':'nomenclature/english-precedents.tsv','row_key':{'precedent_id':ep},'item_id':row['item_id'],'field':field,'before':before[field],'after':value})
 assert len({x['row_key']['precedent_id'] for x in ops})==17
 rc,rends=load_table(PRE/'candidate-root/nomenclature/rendering-candidates.tsv');rby={x['rendering_id']:x for x in rends};strategies=[]
 for line in text.splitlines():
  if not re.match(r'\| \d+ / REND-',line):continue
  cells=[x.strip() for x in line.strip('|').split('|')];i,rid=[x.strip() for x in cells[0].split('/')];row=rby[rid];assert row['item_id']==f'NOM-{int(i):06d}' and row['strategy']==cells[1];strategies.append({'table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':rid},'item_id':row['item_id'],'field':'strategy','before':cells[1],'after':cells[2]});row['strategy']=cells[2]
 assert len(strategies)==3;assert not any(x['item_id'] in {o['item_id'] for o in strategies} for x in tsv(PRE/'candidate-root/nomenclature/name-analysis.tsv'));ops+=strategies
 for o in ops:o.update(producer_task_id='/root/m3_p_culture_techniques',original_P_path=rel(P),original_P_sha256=PH)
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 write_tsv(dest/'nomenclature/english-precedents.tsv',ec,en);write_tsv(dest/'nomenclature/rendering-candidates.tsv',rc,rends);savejl(dest/'materialization/allusions-exact-original-P-ENPR-and-strategy-operations.jsonl',ops)
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if b!=a:changed.append({'item_id':i,'before':b,'after':a})
 assert {x['item_id'] for x in changed}=={x['item_id'] for x in ops}
 for p in (dest/'materialization').rglob('*'):
  prior=PRE/'candidate-root'/p.relative_to(dest)
  if p.is_file() and prior.exists():assert sha(p)==sha(prior)
 previous=W/'evidence-archive-v28/installation-root'/TARGET/'archive-index-v27.json';idx=js(previous);known={(x['original_path'],x['sha256']) for x in idx['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v28'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 add(P,PH,'Exact original-P 17 ENPR and three strategy requests');add(OLDP,OH,'Actual signed antecedent only, not signature for successor')
 chain=[]
 for suffix in ('-counter','-adjudication'):
  lock=ROOT/(BASE+suffix+'/output-locks.json');v=verify(lock,sha(lock));chain.append(v);add(lock,sha(lock),'Actual immutable predecessor chain output lock')
  for r in v['files']:
   p=ROOT/r['path']
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'],'Full actual ALLUSIONS literary review/adjudication and direct reading provenance')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['allusions_return_scope']='Exact 17 ENPR, three strategy and real closed P/C/A chain; existing complete inherited CN and followup evidence retained, not a new full literary adjudication.';archive=AR/'installation-root'/TARGET/'archive-index-v28.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 report={'original_P_sha256':PH,'ENPR_count':17,'strategy_count':3,'field_operation_count':len(ops),'changed_M3_items':changed,'all3355_M2_unchanged':True,'all_actual_use_and_conditions_unchanged':True,'eight_sources_v24_inherited_unchanged':True,'main_names_unchanged':True,'NAME_rows_absent_for_three_strategies_confirmed':True,'no_new_guard_or_standard_P_or_acceptance':True,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive)};save(OUT/'qa.json',report);save(OUT/'input-locks.json',{'previous_candidate_lock':CL,'original_P_path':rel(P),'original_P_sha256':PH,'actual_closed_chain':chain,'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock_sha256':sha(AR/'output-locks.json'),'field_operation_count':len(ops),'changed_item_count':len(changed)}),flush=True)

if __name__=='__main__':main()
