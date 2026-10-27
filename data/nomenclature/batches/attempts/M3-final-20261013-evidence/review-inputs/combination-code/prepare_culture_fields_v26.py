"""Exact culture-P owner/source/current-construction return; no literary choice or guard."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra';AUTHOR='/root/m3_p_culture_techniques'
PRE=W/'all-scopes-v25';CL='1CDF71FB41EB14B822DE94956FA53FA51EC420A04CD2EECA2FBCEE47C4CE4FAD';OUT=W/'all-scopes-v26';AR=W/'evidence-archive-v30';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
P=ROOT/'build/native-construction/m3-p-culture-techniques-20261013';PART=P/'literary-rework-20261013/culture-partial.md';PH='CB2C8CEE2E575F1652427E72D95DC053F3958D3AD39BEB6666B0C25A52096F93';NEW=P/'literary-rework-20261015/culture-evidence-successor.md';NH='85028A30A07D2CAD1ABB91438FDBB73397FB333B77F9C9C9B7982765AEAF70C8'
BASE='data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013';OLDP=ROOT/(BASE+'.producer.json');OH='123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C';AP=ROOT/(BASE+'-adjudication/adjudication.json');AH='BD21999545B5AA44A73FC67EBCF32D281894E4568C830FE332AB771E42C20799'
SOURCE='SRC-M3-84000-TOH19-KAUSIKA';OLD_SOURCE='SRC-M3-84000-OTHER-SHORE'

def main():
 assert not OUT.exists() and not AR.exists();verify(PRE/'output-locks.json',CL)
 for p,h in [(PART,PH),(NEW,NH),(OLDP,OH),(AP,AH)]:assert sha(p)==h
 original=js(OLDP);oldby={r['item_id']:r for r in original['item_records']};old_en={x['precedent_id']:x for r in original['item_records'] for x in r['exact_current_projection']['english_precedents']};text=PART.read_text(encoding='utf-8-sig');newtext=NEW.read_text(encoding='utf-8-sig');ops=[]
 tc,terms=load_table(PRE/'candidate-root/termbase/terms.tsv');byterm={r['term_id']:r for r in terms}
 def setfield(table,row,key,i,field,b,a,p,h):
  assert row[field]==b,(key,field,row[field],b);ops.append({'table':table,'row_key':key,'item_id':i,'field':field,'before':b,'after':a,'producer_task_id':AUTHOR,'original_P_path':rel(p),'original_P_sha256':h});row[field]=a
 for line in text.splitlines():
  if not line.startswith('| NOM-'):continue
  c=[x.strip() for x in line.strip('|').split('|')];i,idx,owner=[x.strip() for x in c[0].split('/')];b,a=c[1][1:-1],c[2][1:-1];assert oldby[i]['exact_current_projection']['promotion']['owner_rows'][0]['term_id']==owner;setfield('termbase/terms.tsv',byterm[owner],{'term_id':owner},i,'en_forbidden',b,a,PART,PH)
 assert len(ops)==11
 setfield('termbase/terms.tsv',byterm['TERM-0217'],{'term_id':'TERM-0217'},'NOM-000333','pinyin','fu','fo',PART,PH)
 for owner,i in [('TERM-0206','NOM-000309'),('TERM-0280','NOM-000465')]:
  m=re.search(r'- '+owner+r'：`([^`]*)`',text);assert m;setfield('termbase/terms.tsv',byterm[owner],{'term_id':owner},i,'notes','',m.group(1),PART,PH)
 section=text.split('## 已形成的 NOM-000420 继承修复',1)[1].split('\n## ',1)[0];forms=re.findall(r'`([^`]*)` → `([^`]*)`',section);assert len(forms)==3;mainbefore,mainafter=forms[0]
 setfield('termbase/terms.tsv',byterm['TERM-0259'],{'term_id':'TERM-0259'},'NOM-000420','en_preferred',mainbefore,mainafter,PART,PH)
 rc,rends=load_table(PRE/'candidate-root/nomenclature/rendering-candidates.tsv');rend=next(r for r in rends if r['rendering_id']=='REND-004620');assert rend['strategy']=='semantic-calque';setfield('nomenclature/rendering-candidates.tsv',rend,{'rendering_id':rend['rendering_id']},'NOM-000420','english_form',mainbefore,mainafter,PART,PH)
 sc,sel=load_table(PRE/'candidate-root/nomenclature/english-main-selections.tsv');s=next(r for r in sel if r['item_id']=='NOM-000420');setfield('nomenclature/english-main-selections.tsv',s,{'item_id':s['item_id']},s['item_id'],'english_main',mainbefore,mainafter,PART,PH);assert s['raw_selected_expression']==mainbefore
 mc,members=load_table(PRE/'candidate-root/materialization/m3-package-membership-after-reservations.tsv');m=next(r for r in members if r['item_id']=='NOM-000420');setfield('materialization/m3-package-membership-after-reservations.tsv',m,{'item_id':m['item_id']},m['item_id'],'selected_english_main',mainbefore,mainafter,PART,PH)
 ec,en=load_table(PRE/'candidate-root/nomenclature/english-precedents.tsv');eby={r['precedent_id']:r for r in en}
 full=[json.loads(s) for s in re.findall(r'```json\s*(.*?)\s*```',newtext,re.S)];assert {r['precedent_id'] for r in full}=={'ENPR-000287','ENPR-000454','ENPR-000158'}
 for after in full:
  row=eby[after['precedent_id']];assert row==old_en[row['precedent_id']]
  for f,a in after.items():
   if a!=row[f]:setfield('nomenclature/english-precedents.tsv',row,{'precedent_id':row['precedent_id']},row['item_id'],f,row[f],a,NEW,NH)
 part3=newtext.split('## 3. ',1)[1].split('\n## 4.',1)[0];ep=eby['ENPR-001218'];assert ep==old_en['ENPR-001218'];newsource={'source_id':SOURCE}
 for line in part3.splitlines():
  if not line.startswith('| '):continue
  cells=[v.strip() for v in line.strip('|').split('|')]
  if len(cells)==3 and cells[0] in ep:
   f=cells[0];b=cells[1][1:-1];a=SOURCE if f=='source_id' else cells[2][1:-1];setfield('nomenclature/english-precedents.tsv',ep,{'precedent_id':'ENPR-001218'},ep['item_id'],f,b,a,NEW,NH)
  elif len(cells)==2 and cells[0] not in ('field','---'):
   assert cells[1].startswith('`') and cells[1].endswith('`');newsource[cells[0]]=cells[1][1:-1]
 soc,sources=load_table(PRE/'candidate-root/research/sources.tsv');assert set(newsource)==set(soc);assert not any(r['source_id']==SOURCE or r['locator']==newsource['locator'] for r in sources);assert not any(r['source_id']==SOURCE for r in tsv(ROOT/'data/research/sources.tsv'));oldsource=copy.deepcopy(next(r for r in sources if r['source_id']==OLD_SOURCE));sources.append(newsource)
 assert len([o for o in ops if o['row_key'].get('precedent_id')=='ENPR-001218'])==7
 mat0=PRE/'candidate-root/materialization';current=jl(mat0/'current-use-payloads.jsonl');indices=jl(mat0/'source-association-index.jsonl');indexby={r['source_key_sha256']:(n,r) for n,r in enumerate(indices)};raw=(mat0/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines();oldasset=next(a for a in original['attachments'] if a['formal_target_path'].endswith('/actual-use-current.jsonl'));assert oldasset['sha256']=='F20333CA77A1F41EBA6949115DBD11C12A5F10D7C3C1C3874D27824E44A6D688';assert sha(ROOT/oldasset['candidate_local_path'])==oldasset['sha256'];olduses=jl(ROOT/oldasset['candidate_local_path']);currentops=[];keys=['5014037F85D6ACA9895858C7C6D07D344AC8778772AA00EDD46A1B4752E64BAC','F9FE172C763CAFE435B0C3BF0E4056C058A916CB4B5D68C9F930659F4A23D0A0'];ad=js(AP)
 authority={'producer_task_id':AUTHOR,'original_P_path':rel(PART),'original_P_sha256':PH,'actual_A_path':rel(AP),'actual_A_sha256':AH,'actual_A_finding':'C02','actual_A_task_id':ad['adjudicator_task_id'],'link_metadata_correction':'The P prose labels BD219995 as adjudication.md; it is verified against actual adjudication.json bytes. No literary value was changed.'}
 carrier={'item_id':'NOM-000420','source_key_sha256s':keys,'current_main':mainafter,'title':forms[1][1],'local_explanatory_construction':forms[2][1],'full_original_P_section':section.strip(),'authority':authority,'meaning_and_voice_limits_preserved_from_original_P':True,'new_occurrence_or_NEW_ID_created':False}
 for ln,key in zip((54,260),keys):
  n,ix=indexby[key];u=olduses[ln-1];assert u['association']['source_key_sha256']==key and u['current_projection']==current[n];assert sha_bytes(raw[n])==ix['raw_record_sha256'];before=copy.deepcopy(current[n]);ptrs=['/selected_english_main','/associated_english_mains/0']
  if ln==260:ptrs+=['/payload/english_main_after_exact_A_operations','/payload/selected_english_before_local_A_operations']
  for ptr in ptrs:
   obj,k=pointer(current[n],ptr);assert obj[k]==mainbefore;obj[k]=mainafter;currentops.append({'item_id':'NOM-000420','source_key_sha256':key,'raw_record_sha256':ix['raw_record_sha256'],'aggregate_line_1_based':n+1,'old_standard_line_1_based':ln,'pointer':'/current_projection'+ptr,'before':mainbefore,'after':mainafter,'authority':authority})
  current[n]['current_original_P_construction_successor']=copy.deepcopy(carrier)
  probe=copy.deepcopy(current[n]);probe.pop('current_original_P_construction_successor')
  for ptr in ptrs:obj,k=pointer(probe,ptr);obj[k]=mainbefore
  assert probe==before
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 for file,cols,rows in [('termbase/terms.tsv',tc,terms),('nomenclature/rendering-candidates.tsv',rc,rends),('nomenclature/english-main-selections.tsv',sc,sel),('materialization/m3-package-membership-after-reservations.tsv',mc,members),('nomenclature/english-precedents.tsv',ec,en),('research/sources.tsv',soc,sources)]:write_tsv(dest/file,cols,rows)
 mat=dest/'materialization';savejl(mat/'current-use-payloads.jsonl',current);savejl(mat/'culture-exact-original-P-field-operations.jsonl',ops);savejl(mat/'culture-420-current-use-operations.jsonl',currentops);save(mat/'culture-420-current-construction.json',carrier);save(mat/'culture-Toh19-source-allocation.json',{'mechanical_outlet':TASK,'new_source_row':newsource,'old_source_row_unchanged':oldsource,'original_P_path':rel(NEW),'original_P_sha256':NH,'current_bindings':{'NOM-001073/ENPR-001218':SOURCE,'NOM-000112/ENPR-000158':''},'new_access_or_literary_judgment':False});shutil.copyfile(PART,mat/'culture-original-P-owner-and-use-fields.md');shutil.copyfile(NEW,mat/'culture-original-P-evidence-successor.md')
 np,tables,owners,tb,src=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=src,termbase_tables=tb)
  if b!=a:changed.append({'item_id':i,'before':b,'after':a})
 assert {r['item_id'] for r in changed}=={r['item_id'] for r in ops};assert len(changed)==16
 permitted={'current-use-payloads.jsonl','m3-package-membership-after-reservations.tsv'}
 for p in mat.rglob('*'):
  prior=mat0/p.relative_to(mat)
  if p.is_file() and prior.exists() and p.name not in permitted:assert sha(p)==sha(prior)
 previous=W/'evidence-archive-v29/installation-root'/TARGET/'archive-index-v28.json';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v29'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for p,h in [(PART,PH),(NEW,NH),(OLDP,OH)]:add(p,h,'Exact original-P cultural local return or actual signed antecedent, not current signature')
 chain=[]
 for suffix in ('-counter','-adjudication'):
  lock=ROOT/(BASE+suffix+'/output-locks.json');v=verify(lock,sha(lock));chain.append(v);add(lock,sha(lock),'Actual immutable predecessor chain lock')
  for r in v['files']:
   p=ROOT/r['path']
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'],'Actual full bounded CULTURE closed-chain literary payload and direct reading evidence')
 for f,h in [('P-BZ-n2-sources.md','1239E1F9BAE95F61368465C6120F9B900F732B940EA107D4E6532FD2AEC714AD'),('P-CU-n2-sources.md','FC263E8EF869187F4C303246856661B329A8837AE63427DD1CEFBF059777DEFD'),('P-BL-n2-sources.md','B43DC0DD87E6F1AB3CFBA2C9522D7E782490849DCC72AFCF5D8D5C0C581FE51C'),('C-DD-external-review.md','EC8950E3F04A0619F5A2C0DF4232C57224776DFAB2F687C52213BE103BE5A4E9')]:add(ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'/f,h,'Full directly named effective N2 source and counter document; original author/access boundaries retained')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['culture_addition_scope']='Exact original-P owner/420/current evidence return, independent Toh19 and actual full closed chain; unchanged adopted substance inherited, no whole-history completeness claim.';archive=AR/'installation-root'/TARGET/'archive-index-v29.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 report={'field_operations':len(ops),'current_use_field_operations':len(currentops),'current_construction_records':2,'source_id_allocated':SOURCE,'source_row_fields_from_exact_P':10,'changed_M3_items':changed,'all3355_M2_unchanged':True,'all43723_raw_and_source_index_unchanged':True,'other43721_current_records_unchanged':True,'all_prior_scope_handoffs_and_conditions_unchanged':True,'current_title_and_explanation_bound_inside_both_current_records':True,'old_source_and_history_unchanged':True,'no_guard_or_signature_or_acceptance':True,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive)};save(OUT/'qa.json',report);save(OUT/'input-locks.json',{'previous_candidate_lock':CL,'exact_P_files':[{'path':rel(p),'sha256':h} for p,h in [(PART,PH),(NEW,NH),(OLDP,OH),(AP,AH)]],'actual_closed_chain':chain,'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'archive_output_lock_sha256':sha(AR/'output-locks.json'),'field_operations':len(ops),'current_fields':len(currentops),'changed_M3_items':len(changed)}),flush=True)

if __name__=='__main__':main()
