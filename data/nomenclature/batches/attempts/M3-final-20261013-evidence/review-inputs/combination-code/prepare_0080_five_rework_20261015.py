"""Literal original-P prose to exact current carriers; no literary choices."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra';AUTHOR='/root/m3_p_names_titles'
P=ROOT/'build/native-construction/m3-p-names-titles-20261013/local-0080-A-five-rework-20261013/producer-rework-partial.md';PH='BEBA20E616ACCCD4179E3DD37F5EF4AC80DCF4761D7ADA64DBD31DC0CCADCFAD'
OLDP=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013.producer.json';OH='8CE1A825687F30A12D67B23DB7477116E8903647340882B9642A72F960DEF0F4'
A=ROOT/'build/cli-construction/m3-final-artifacts-0080-0078-astra-20261013/job-02';AH='AA91C93F9463E6C49342DBA103964B58C09604C4EADBD29EF552B72015F8E498';C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-counter'
N=ROOT/'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/item-decisions.jsonl';NH='53F5ED65DA6BCFA8D7851CF03729618A5D5BA942E4C52A661AD78F7B0660B13A';G=ROOT/'build/cli-construction/m3-han-uses-continue-20261006-g/job-02/use-map.jsonl';GH='104A8F0E1C53E5CA2384F48DD65CD33532757E6F0B930931DE2AAE0B1F9862D3'
PRE=WORK/'all-scopes-v17';OUT=WORK/'all-scopes-v18';AR=WORK/'evidence-archive-v22';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';BATCH='M3-N2N4-20261011-0080';BASE='data/nomenclature/batches/attempts/'+BATCH+'.rework-01-20261015'
ITEMS={'NOM-000951':(81,82,80,'REND-002175'),'NOM-001847':(148,149,144,'REND-004132'),'NOM-002266':(187,188,183,'REND-004171'),'NOM-003061':(259,260,255,'REND-004243'),'NOM-003272':(269,270,265,'REND-004253')}

def match(pattern,text):
 m=re.search(pattern,text,re.S);assert m,pattern;return m.groups()

def main():
 assert not OUT.exists() and not AR.exists()
 prior=verify(PRE/'output-locks.json','65D9BA38D7D0F39433D83ED55D2E800436BB6F1F9312672D47C0AB7541C5E597')
 for p,h in [(P,PH),(OLDP,OH),(N,NH),(G,GH),(A/'adjudication.json',AH),(C/'counter-review.json','B9548A7271F7CFC5094F20C51C26B1119DFDDC74B5FDB01FFCE3387C45B28EBF')]:assert sha(p)==h
 locks=[verify(A/'output-locks.json',sha(A/'output-locks.json')),verify(C/'output-locks.json',sha(C/'output-locks.json'))]
 text=P.read_text(encoding='utf-8-sig');old=js(OLDP);doc=copy.deepcopy(old);actualA=js(A/'adjudication.json');assert len(old['item_records'])==280 and actualA['disposition']=='rework-required';assert sum(r['disposition']=='accepted' for r in actualA['item_adjudications'])==275
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 mat=dest/'materialization';handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs};originalN=jl(N);rawN=N.read_bytes().splitlines();originalG=jl(G);rawG=G.read_bytes().splitlines();cols,rends=load_table(dest/'nomenclature/rendering-candidates.tsv');rby={r['rendering_id']:r for r in rends};fieldops=[];nops=[];interpretations=[]
 # Every literary string is extracted literally from the original-P document.
 for i,(pi,hi,ni,rid) in ITEMS.items():
  section=text.split('### '+i+'／'+rid,1)[1].split('\n### ',1)[0].split('\n## 4.',1)[0];quoted=re.findall(r'^> (.*)$',section,re.M);assert len(quoted)==2;before,after=quoted;assert after.startswith('P current-use revision: ')
  p=doc['item_records'][pi];assert p['item_id']==i and p['selected_rendering_id']==rid;original=originalN[ni-1];assert original['item_id']==i;h=hby[i];embedded=h['effective_sources']['complete_selection_source_record'];embedded=json.loads(embedded) if isinstance(embedded,str) else embedded;assert embedded==original
  current=copy.deepcopy(original);changes=[('/six_tests/ecological_niche',before,after),('/local_relationship_scope',before.split('local role recorded as: ',1)[1],after.removeprefix('P current-use revision: '))]
  if i!='NOM-000951':
   b,a=match(r'N `/disclosure_boundary` before：`([^`]*)`\s*当前 after：`([^`]*)`',section);changes.append(('/disclosure_boundary',b,a))
  else:
   b,a=match(r'N `/current_registered_forms/0/notes`.*?before：`([^`]*)`；after：`([^`]*)`',section);changes.append(('/current_registered_forms/0/notes',b,a))
   b,a=match(r'N `/whole_book_use_binding/producer_disposition` 原为 `([^`]*)`；当前 after 为 `([^`]*)`',section);changes.append(('/whole_book_use_binding/producer_disposition',b,a))
  for ptr,b,a in changes:
   obj,k=pointer(current,ptr);assert obj[k]==b,(i,ptr,obj[k],b);obj[k]=a;nops.append({'item_id':i,'N_source':{'path':rel(N),'sha256':NH,'line_1_based':ni},'pointer':ptr,'before':b,'after':a,'actual_original_P':{'path':rel(P),'sha256':PH,'producer_task_id':AUTHOR},'historical_N_not_modified':True})
  assert rby[rid]['ecological_review']==before and p['exact_current_projection']['rendering_candidates'][0]['rendering_id']==rid and p['exact_current_projection']['rendering_candidates'][0]['ecological_review']==before
  rby[rid]['ecological_review']=after;p['exact_current_projection']['rendering_candidates'][0]['ecological_review']=after;fieldops.append({'item_id':i,'table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':rid},'field':'ecological_review','before':before,'after':after,'original_P_section':'3 '+i})
  inherited_identity={k:current.pop(k) for k in ('producer_task_id','producer_model','artifact_status') if k in current}
  interpretation={'item_id':i,'current_literary_producer_task_id':AUTHOR,'original_P_path':rel(P),'original_P_sha256':PH,'inherited_record_identity_not_current_signature':inherited_identity,'historical_N_source':{'path':rel(N),'sha256':NH,'line_1_based':ni},'full_effective_literary_record':current,'current_field_overrides':[r for r in nops if r['item_id']==i],'consumer_priority':'The explicit current five-item original-P interpretation precedes contrary historical N/H explanations and only the nine named G exclusions; unchanged effective uses and all source limits remain. The frozen N/H payload retains its original identity and bytes.'};interpretations.append(interpretation)
  h['current_original_P_interpretation']=copy.deepcopy(interpretation);h['current_interpretation_precedence']=interpretation['consumer_priority'];h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(fieldops[-1]));p['n3_rendering_design']['current_original_P_interpretation']=copy.deepcopy(interpretation)
 derivsection=text.split('### 2.1 当前派生规则精确后继',1)[1].split('\n## 3.',1)[0];quoted=re.findall(r'^> (.*)$',derivsection,re.M);assert len(quoted)==2;b,a=quoted
 assert rby['REND-002175']['derivatives']==b;assert doc['item_records'][81]['exact_current_projection']['rendering_candidates'][0]['derivatives']==b;rby['REND-002175']['derivatives']=a;doc['item_records'][81]['exact_current_projection']['rendering_candidates'][0]['derivatives']=a;fieldops.append({'item_id':'NOM-000951','table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':'REND-002175'},'field':'derivatives','before':b,'after':a,'original_P_section':'2.1'});hby['NOM-000951']['current_original_P_operations'].append(copy.deepcopy(fieldops[-1]));write_tsv(dest/'nomenclature/rendering-candidates.tsv',cols,rends)
 rationale=match(r'- `rationale`：[^\n]*?当前 after 为 `([^`]*)`',text)[0];guides=[];gcurrent=[]
 for line in text.splitlines():
  if not re.match(r'^\| \d+ \| USE-',line):continue
  parts=[v.strip() for v in line.strip('|').split('|')];ln=int(parts[0]);cid=parts[1];m=re.fullmatch(r'(SU-\d{6}-P\d{4}) \[(\d+),(\d+)\)',parts[2]);assert m;anchor,start,end=m.groups();row=copy.deepcopy(originalG[ln-1]);assert row['candidate_id']==cid and row['anchor']==anchor and row['span_0_based']==[int(start),int(end)] and row['surface']=='许芸' and parts[3]=='Xu Yun'
  assert row['disposition']=='different-person-form' and row['local_referent_item_id'] is None and row['local_english_adaptation'] is None and row['rationale']=='许芸 is a different disciple; the action and location distinguish her from 孙芸.'
  row.update(disposition='alternate-registered-name-form',local_referent_item_id='NOM-000951',local_english_adaptation=parts[3],rationale=rationale)
  guides.append({'item_id':'NOM-000951','candidate_id':cid,'G_source':{'path':rel(G),'sha256':GH,'line_1_based':ln},'anchor':anchor,'span_0_based':[int(start),int(end)],'english_after':parts[3],'exact_original_P_speaker_action_condition':parts[4],'original_P_section':'2','before':originalG[ln-1],'after':row});gcurrent.append((ln,row,parts[4]))
 assert len(guides)==9 and len(fieldops)==6 and len(nops)==16
 # New entries use explicit original source tuple/IDs; none is guessed into
 # the existing aggregate by a matching English string.
 extras=jl(mat/'additional-current-use-projections.jsonl');new=[]
 def extra(route,path,digest,line,payload,i,rawline,role):
  tup=[route,rel(path),digest,line];key=sha_bytes(json.dumps(tup,ensure_ascii=False,separators=(',',':')).encode('utf-8'));assert key not in {e['source_key_sha256'] for e in extras+new};sel=next(r for r in tsv(dest/'nomenclature/english-main-selections.tsv') if r['item_id']==i)
  new.append({'source_key_sha256':key,'source_tuple':tup,'original_source':{'path':rel(path),'sha256':digest,'line_1_based':line},'raw_record_sha256':sha_bytes(rawline),'linked_item_ids':[i],'packages':['0080'],'association_role':role,'current_projection':{'route':route,'source_path':rel(path),'source_sha256':digest,'record_number':line,'item_id':i,'standard_rendering_id':sel['rendering_id'],'selected_english_main':sel['english_main'],'associated_item_ids':[i],'associated_rendering_ids':[sel['rendering_id']],'associated_english_mains':[sel['english_main']],'payload':payload,'current_original_P_authority':{'producer_task_id':AUTHOR,'path':rel(P),'sha256':PH}},'count_limit':'Exact source-bound current interpretation or local name surface, not a new object or a unique-use count; historical original source bytes retained.'})
 for x in interpretations:
  ni=ITEMS[x['item_id']][2];extra('same-original-P-0080-five-current-interpretation',N,NH,ni,x,x['item_id'],rawN[ni-1],'item-current-interpretation-not-direct-naming-occurrence')
 for ln,row,limit in gcurrent:extra('same-original-P-0080-nine-Xu-Yun-current-use',G,GH,ln,{'current_use_record':row,'exact_original_P_speaker_action_condition':limit,'historical_G_record':originalG[ln-1]},'NOM-000951',rawG[ln-1],'direct-name-surface-at-exact-anchor-span')
 assert len(new)==14;savejl(mat/'additional-current-use-projections.jsonl',extras+new);savejl(mat/'0080-rework-current-source-index.jsonl',new);savejl(mat/'0080-rework-current-interpretations.jsonl',interpretations);savejl(mat/'0080-rework-nine-current-uses.jsonl',guides);savejl(mat/'0080-rework-field-operations.jsonl',fieldops);savejl(mat/'0080-rework-N-current-overrides.jsonl',nops);shutil.copyfile(P,mat/'0080-original-P-producer-rework-partial.md')
 for i in ITEMS:hby[i]['current_original_P_source_keys']=[e['source_key_sha256'] for e in new if i in e['linked_item_ids']]
 savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs)
 # Exact current anchor check is mechanical, not another literary source read.
 paragraphs={r['paragraph_id']:r for r in jl(ROOT/'build/manifests/paragraphs.jsonl')};sourcewitness=[]
 for g in guides:
  r=paragraphs[g['anchor']];body=r['zh_critical'];assert isinstance(body,str);a,b=g['span_0_based'];assert body[a:b]=='许芸';sourcewitness.append({'candidate_id':g['candidate_id'],'source_paragraph':r,'span_0_based':g['span_0_based'],'original_P_limit':g['exact_original_P_speaker_action_condition']})
 savejl(mat/'0080-rework-exact-current-paragraph-witnesses.jsonl',sourcewitness)
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changes=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  x=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);y=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if x!=y:changes.append({'item_id':i,'before':x,'after':y})
 assert {r['item_id'] for r in changes}==set(ITEMS)
 reserved=[];previous=[]
 for path in PRE.glob('receipt-id-reservations*.tsv'):previous+=tsv(path)
 for number,role,suffix in [(6107,'producer','.producer.json'),(6108,'counter-reviewer','-counter/counter-review.json'),(6109,'adjudicator','-adjudication/adjudication.json')]:
  rid=f'RCP-20261015-{number}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'));assert not any(r['reserved_receipt_id'].endswith('-'+str(number)) for r in previous);reserved.append({'batch_id':BATCH,'role':role,'reserved_receipt_id':rid,'future_output_path':BASE+suffix,'reservation_only':'true'})
 write_tsv(OUT/'receipt-id-reservations-0080-rework-01.tsv',list(reserved[0]),reserved)
 assets={Path(r['formal_target_path']).name:ROOT/r['candidate_local_path'] for r in old['attachments']};draft=OUT/'prepared-standard-root'/BASE;draft.mkdir(parents=True)
 for name,path in assets.items():
  if name!='P-final-confirmation.md':shutil.copyfile(path,draft/name)
 savejl(draft/'exact-P-scope-handoffs.jsonl',[hby[r['item_id']] for r in old['item_records']]);savejl(draft/'additional-current-use-projections.jsonl',new)
 for name in ('0080-rework-current-source-index.jsonl','0080-rework-current-interpretations.jsonl','0080-rework-nine-current-uses.jsonl','0080-rework-field-operations.jsonl','0080-rework-N-current-overrides.jsonl','0080-original-P-producer-rework-partial.md','0080-rework-exact-current-paragraph-witnesses.jsonl'):shutil.copyfile(mat/name,draft/name)
 inheritance={'prior_P':{'path':rel(OLDP),'sha256':OH},'actual_C':{'path':rel(C/'counter-review.json'),'sha256':sha(C/'counter-review.json')},'actual_A':{'path':rel(A/'adjudication.json'),'sha256':AH,'adjudicator_task_id':'01a13484-7f91-7643-9320-a4a51e09b05f','disposition':actualA['disposition']},'full_item_dispositions':actualA['item_adjudications'],'no_new_acceptance_claimed':True};save(draft/'actual-A-inheritance.json',inheritance)
 for r in doc['item_records']:
  i=r['item_id'];computed=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if i in ITEMS:
   r['item_subject_sha256']=computed;r['actual_uses']['current_use_asset']=BASE+'/actual-use-current.jsonl';r['actual_uses']['exact_scope_handoff_asset']=BASE+'/exact-P-scope-handoffs.jsonl';r['actual_uses']['additional_current_source_asset']=BASE+'/additional-current-use-projections.jsonl';keys=[e['source_key_sha256'] for e in new if i in e['linked_item_ids']];assert not r['actual_uses']['source_key_sha256s'];r['actual_uses']['source_key_sha256s']=keys;r['actual_uses']['additional_source_key_sha256s']=keys;r['actual_uses']['current_interpretation_asset']=BASE+'/0080-rework-current-interpretations.jsonl'
   if i=='NOM-000951':r['actual_uses']['nine_source_form_current_limits_asset']=BASE+'/0080-rework-nine-current-uses.jsonl'
  else:assert r==next(x for x in old['item_records'] if x['item_id']==i) and computed==r['item_subject_sha256']
 for key in ('producer_task_id','producer_confirmation'):doc.pop(key,None)
 doc['candidate_state']='unsigned 0080 five-item rework-01;275 actual-A dispositions inherited, no old signature on new bytes';doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':AUTHOR,'final_producer_confirmed':False};doc['reserved_receipts_only']=reserved;doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(r['item_id'] for r in doc['item_records']),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['actual_prior_adjudication_inheritance']={**{k:v for k,v in inheritance.items() if k!='full_item_dispositions'},'full_item_dispositions_asset':BASE+'/actual-A-inheritance.json','275_unchanged_item_records_literal':True};doc['original_P_prose_materialization']={'path':rel(P),'sha256':PH,'selected_REND_fields':6,'current_N_fields':16,'nine_G_four_field_changes':36,'nine_anchor_specific_limits_literal':True,'current_explanation_records':5,'direct_current_name_records':9,'guard_not_yet_run':True,'mechanical_task_id':TASK};save(OUT/'prepared-standard-root'/(BASE+'.producer.json'),doc)
 for name in ('current-use-payloads.jsonl','source-association-index.jsonl'):assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 for prefix in ('termbase','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 save(OUT/'qa.json',{'changed_M3_items':changes,'all3355_M2_unchanged':True,'selected_main_REND_ID_owner_pinyin_unchanged':True,'table_fields':6,'N_current_fields':16,'new_explicit_source_wrappers':14,'new_direct_naming_uses':9,'nine_G_records_not_present_in_old_aggregate_or_extras':True,'all43723_aggregate_and_raw_byte_unchanged':True,'old370_additional_records_unchanged':True,'new_additional_count':len(extras+new),'275_unaffected_P_item_records_literal':True,'guard_not_yet_run':True,'prepared_subject':doc['subject_sha256'],'receipt_reservations':reserved});save(OUT/'input-locks.json',{'previous':prior,'original_P_prose':{'path':rel(P),'sha256':PH},'closed_chain_locks':locks,'exact_sources':[{'path':rel(p),'sha256':sha(p)} for p in (OLDP,N,G,ROOT/'build/manifests/paragraphs.jsonl')],'script_sha256':sha(Path(__file__))});files_lock(OUT)
 # Append only exact new P / actual closed chain and named G/N. Already archived
 # files reuse their original-path/hash entries; no unrelated archive copying.
 previous=WORK/'evidence-archive-v21/installation-root'/TARGET/'archive-index-v20.json';assert sha(previous)=='0DE8886FE2A0977BABBD786C7D5150F24521CCBD067D91E61DDDF520C3EFF123';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v21'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for p in (P,OLDP,N,G):add(p,sha(p),'Exact original-P specified prose, signed antecedent and complete G/N source; original authors retained')
 for lock in locks:
  add(ROOT/lock['path'],lock['sha256'],'Actual closed0080 C/A lock; does not sign future bytes')
  for r in lock['files']:
   p=ROOT/r['path']
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'],'Actual closed0080 C/A substantive full disposition/reading/binding component; no new acceptance')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['0080_five_rework']={'original_P_prose_sha256':PH,'actual_closed_A_sha256':AH,'bounded_scope':'New exact original-P prose, complete namedG/N sources and full actual C/A output components excluding execution code/logs; prior necessary literary attachments remain reachable.'};ap=AR/'installation-root'/TARGET/'archive-index-v21.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'prepared_subject':doc['subject_sha256'],'table_fields':6,'current_N_fields':16,'new_current_records':14}),flush=True)

if __name__=='__main__':main()
