"""Attach the A's manually authored decisions to exact P identities; no literary inference."""
import csv,json,hashlib,sys
from pathlib import Path
sys.dont_write_bytecode=True
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists. Use verify_frozen.py; do not overwrite it.')
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def write(n,v):(JOB/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
CP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-counter/counter-review.json'
p=read(ROOT/PP);c=read(ROOT/CP);identity=read(JOB/'identity-witness.json')
decisions=list(csv.DictReader((JOB/'item-decisions.tsv').open(encoding='utf-8'),delimiter='\t'))
assert [d['item_id'] for d in decisions]==[i['item_id'] for i in p['item_records']]
assert len(decisions)==len({d['item_id'] for d in decisions})==171
rows=[];md=['# 171项实际终裁','', '本表逐项理由由本A独立写入item-decisions.tsv；ID、受审subject、所选REND和显示名从准确P机械附着。采用包含adjudication.md所述完整有效用途与条件；本尝试顶层为rework-required。','', '|对象|当前名／所选REND|处分|本A理由及对C回应|','|---|---|---|---|']
for n,(d,i,cr) in enumerate(zip(decisions,p['item_records'],c['item_reviews'])):
 assert set(d)=={'item_id','disposition','reason'} and d['reason']
 assert d['disposition'] in {'accepted','rework-required','unresolved'}
 assert cr['item_id']==i['item_id'] and cr['item_subject_sha256']==i['item_subject_sha256']
 item=i['exact_current_projection']['item'];selection=i['exact_current_projection']['selection']
 assert i['selected_rendering_id']==selection['rendering_id']
 chosen=[r for r in i['exact_current_projection']['rendering_candidates'] if r['rendering_id']==i['selected_rendering_id']]
 assert len(chosen)==1 and chosen[0]['english_form']==selection['english_main']
 r={'item_id':i['item_id'],'item_subject_sha256':i['item_subject_sha256'],'disposition':d['disposition'],'selected_rendering_id':i['selected_rendering_id'],'reason':d['reason'],'zh_form':item['zh_form'],'selected_english_main':selection['english_main'],'selected_strategy':chosen[0]['strategy'],'counter_recommendation':cr['recommendation'],'counter_opinion_disposition':'adopt with the explicit A limits in this item and adjudication.md' if i['item_id'] in {'NOM-001680','NOM-002135'} else 'adopt recommendation for this exact item; A rationale stated here','evidence_refs':[PP+'#/item_records/'+str(n),CP+'#/item_reviews/'+str(n),'adjudication.md','reading-scope.md'],'scope':'Exact current item and its complete effective inherited/new actual-use conditions; not future bytes or unrelated homographs.'}
 if i['item_id']=='NOM-002695':
  r['counter_opinion_disposition']='reject accepted recommendation for the exact current item; retain primary-name judgment and require current ability-scope carrier repair (A03)'
  r['evidence_refs']+=['source-2695-current.jsonl','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-inherited.md:620','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-continuation.md:13','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md:131']
 if d['disposition']=='rework-required':
  r['retained_primary_name_judgment']='The primary name remains supported; the current owner use/ability-scope carrier requires a new producer revision, not conditional acceptance.'
  r['rework_ref']='adjudication.md#三项返修与本尝试闭合'
 rows.append(r)
 md.append('|'+i['item_id']+' '+item['zh_form']+'|'+selection['english_main'].replace('|','\\|')+' / '+i['selected_rendering_id']+'|'+d['disposition']+'|'+d['reason'].replace('|','\\|')+'|')
assert [r['item_id'] for r in rows if r['disposition']=='rework-required']==['NOM-000036','NOM-000066','NOM-002695']
doc={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':'RCP-20261013-6010','review_receipt_id':'RCP-20261013-6011','review_output_sha256':sha(ROOT/CP),'subject_sha256':p['subject_sha256'],'disposition':'rework-required','item_adjudications':rows,'adjudicator_task_id':identity['task_id'],'producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],'context_policy':'isolated-context','producer_output_sha256':sha(ROOT/PP),'input_manifest_sha256':p['input_manifest_sha256'],'candidate_receipt_id':'RCP-20261013-6012','created_at':identity['observed_at'],'counts':{'items':171,'accepted':168,'rework-required':3,'unresolved':0},'readable_adjudication':'adjudication.md','item_adjudication_table':'item-adjudications.md','reading_scope':'reading-scope.md','identity_witness':'identity-witness.json','input_locks':'input-locks.json','qa':'qa.json','attempt_status':'closed-with-required-rework; no conditional package acceptance','inheritance_rule':'Unchanged accepted item subjects and their complete conditions may carry this actual A disposition into a genuine successor. This document does not sign future bytes or confer package/M3 acceptance.','rework_targets':[{'item_id':'NOM-000036','owner_id':'TERM-0034','producer_json_pointer':'/item_records/3/exact_current_projection/promotion/owner_rows/0/en_forbidden','current_value':'magic arts; Fa Shu','required_result':'Remove or scope the unconditional magic arts prohibition while preserving the accepted class/collective use and spell(s) primary name.'},{'item_id':'NOM-000066','owner_id':'TERM-0053','producer_json_pointer':'/item_records/5/exact_current_projection/promotion/owner_rows/0/en_forbidden','current_value':'Ling Li; Spirit Force; Spiritual Power','required_result':'Remove the bare Spiritual Power prohibition or limit it to unwarranted proper-name capitalization; retain spiritual power and legitimate sentence-initial capitalization.'}],'limits':['Only the exact 171-item E397/F2D2 chain is adjudicated.','No formal table, registry, source, pipeline, input, other author draft, or frozen history has been modified.','New P choices and inherited conditions are explicitly disposed of in adjudication.md and every item entry.','Not a completed whole-delivery mechanical verification, an M2 guard, a formal promotion, or an M3 acceptance.','No M4, pilot/full translation, English editions, publication, new standard IDs, helpers, or messages to others.']}
doc['rework_targets'].append({'item_id':'NOM-002695','owner_id':'TERM-1769','producer_json_pointers':['/item_records/124/exact_current_projection/promotion/owner_rows/0/definition_or_scope','/item_records/124/exact_current_projection/promotion/owner_rows/0/notes'],'current_conflicting_text':['仿法实际只有三转','真金仙九转与仿术三转依有效后出稿分别保留'],'required_result':'Accurately carry the already-adjudicated distinction: the imitation may reach nine revolutions but equals only three of the genuine art in power; Wang Lin completes three in the first local practice, and chapter 484 actually reaches nine. Do not infer a change to the genuine art merely from that count. Keep locked M2 history unchanged; make its superseded summary incapable of acting as the current N3 limit.','discovery':'A03; independent A finding, not a new primary rendering or a reopened old literary choice.'})
assert pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS<=set(doc)
assert all(pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS<=set(r) for r in rows)
assert doc['review_output_sha256']=='F2D2F199FDFB5D783ECEDC61B732E633526AD6C22EED56966F6DDE5DFBC41A13'
assert doc['producer_output_sha256']=='E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161'
assert len({doc['adjudicator_task_id'],doc['producer_task_id'],doc['counter_reviewer_task_id']})==3
write('adjudication.json',doc)
(JOB/'item-adjudications.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
write('qa.json',{'schema_version':1,'task_id':identity['task_id'],'exact_P_C_hashes':True,'standard_required_keys':'present at top level and all 171 item entries','ids_subjects_selected_REND_and_English_equal_to_exact_P':171,'explicit_manually_authored_item_dispositions':171,'counts':doc['counts'],'top_disposition':'rework-required','no_unresolved_items':True,'receipt_chain':'6010 -> 6011 -> reserved 6012; actual distinct identities','input_qa_ref':'input-qa.json','literary_quality_decided_by':'Actual A reasoning in adjudication.md and item-decisions.tsv, not these checks','formal_acceptance_validator':'NOT invoked: validate_m3_n2n4_batch_artifacts is an accepted-path check; this truthful rework disposition intentionally cannot satisfy its accepted-only requirements.','acceptance_gate_eligible':False,'full_delivery_pass_claimed':False,'official_mutation':False})
# Output now exists and has an exact digest; this is a staging instruction, not a registry row.
write('receipt-candidate.json',{'schema_version':1,'not_a_registry_row':True,'reserved_receipt_id':'RCP-20261013-6012','task_id':identity['task_id'],'role':'adjudicator','stage':'M3','scope_id':p['batch_id'],'input_sha256':doc['review_output_sha256'],'local_output_path':(JOB/'adjudication.json').relative_to(ROOT).as_posix(),'output_sha256':sha(JOB/'adjudication.json'),'review_of_receipt_id':'RCP-20261013-6011','context_policy':'isolated-context','status':'rework-required','created_at':identity['observed_at'],'formal_output_path':None,'formal_registry_row_created':False,'main_task_action':'Archive the complete frozen bundle unchanged to a legitimate data/docs path, then record the real rework-required receipt. Do not mark this package accepted.'})
print(json.dumps({'items':len(rows),'counts':doc['counts'],'adjudication_sha256':sha(JOB/'adjudication.json')},ensure_ascii=False))
