"""Serialize the explicit A dispositions in adjudication.md; no literary inference."""
from pathlib import Path
import csv, hashlib, json
ROOT=Path(r'.')
OUT=Path(__file__).resolve().parent
ME='01a12964-d510-7a60-a127-19d25342cba5'
BS='build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02'
BX='build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
CB='build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02'
AH='build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md'
AY='build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md'
INTERFACES={
 'NOM-000332':'IF01','NOM-001716':'IF02','NOM-001718':'IF03','NOM-001719':'IF03',
 'NOM-002583':'IF04','NOM-003305':'IF04','NOM-002471':'IF05','NOM-003165':'IF05','NOM-003069':'IF05',
 'NOM-003178':'IF06','NOM-000705':'IF07','NOM-002369':'IF07','NOM-002383':'IF07','NOM-000649':'IF07 (FORM-000006 only)'}
def text(p):return (ROOT/p).read_text(encoding='utf-8-sig')
def obj(p):return json.loads(text(p))
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest().upper()
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def table(n,rows):
 with (OUT/n).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
delta=obj(BX+'/precise-delta.json');review=obj(CB+'/review-index.json')
items=list(csv.DictReader(text(BS+'/item-review.tsv').splitlines(),delimiter='\t'))
for row in items:
 row['A_task_id']=ME
 row['A_group_ref']='adjudication.md#'+row['shared_review']
 row['A_disposition']='adopt_effective_P_C_with_stated_limits' if row['item_id'] not in INTERFACES else 'adopt_title_semantics_limit_old_institution_expression'
 row['A_interface_ref']=INTERFACES.get(row['item_id'],'')
 row['A_covered_P_line_path']=AH if row['producer']=='AH' else AY
 matches=[i for i,o in enumerate(delta['operations']) if o['path']==row['A_covered_P_line_path'] and o['selector'].get('line_1_based')==int(row['producer_line'])]
 row['A_effective_BX_operations']=','.join('/operations/'+str(i) for i in matches)
 row['A_value_note']='C English column is a reviewed locator, not an unconditional final output; read P whole row and A + effective overlays.'
 if row['item_id']=='NOM-001474':row['A_value_note']+=' E05 explanatory phrase inherited from explanation-final.'
 if row['item_id'] in ['NOM-001370','NOM-001386']:row['A_interface_ref']='IF10: retained limited organization interface; no new organizational acceptance'
table('item-adjudication.tsv',items)

forms=list(csv.DictReader(text(BS+'/form-review.tsv').splitlines(),delimiter='\t'))
formrefs={'FORM-000038':'/form_completions/0; exact_use_priorities/16..18; inherit E01..E04',
          'FORM-000084':'/form_completions/1; exact_use_priorities/19..24',
          'FORM-000275':'/form_completions/2; exact_use_priorities/25',
          'FORM-000040':'/explicit_existing_form_changes/0'}
for row in forms:
 row['A_task_id']=ME;row['A_disposition']='adopt_effective_P_C_with_stated_limits'
 row['A_effective_overlay']=formrefs.get(row['form_id'],'inherit full P/C rule and relevant already-adjudicated local A')
 row['A_interface_ref']=''
 if row['form_id']=='FORM-000006':row['A_disposition']='adopt_envoy_relation_limit_old_institution_full_expression';row['A_interface_ref']='IF07'
 row['A_rule_ref']='adjudication.md; item-adjudication.tsv:'+row['item_id']
table('form-adjudication.tsv',forms)

records=[]
for key in ['operations','form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes','title_inventory','heading_heads','dasi_uses','nie_uses']:
 for i,r in enumerate(review[key]):
  if key=='operations':rule='D01' if i<=47 else 'D03' if i<=51 else 'D02'
  elif key=='form_completions':rule='D04'
  elif key=='exact_use_priorities':rule='D02' if i<=15 else 'D04'
  elif key=='retained_interfaces':rule='21 retained interfaces; inheritance only'
  elif key=='dasi_uses':rule='D03; Changzun already-adjudicated consumption priority'
  elif key=='explicit_existing_form_changes':rule='D04'
  else:rule='D01'
  d={'category':key,'index':i,'producer_path':BX+'/'+r['producer_file'],
     'producer_pointer':r['producer_json_pointer'],'producer_record_sha256_canonical_json':r['record_sha256_canonical_json'],
     'counter_path':CB+'/review-index.json','counter_pointer':'/'+key+'/'+str(i),
     'counter_disposition':r['C_disposition'],'A_task_id':ME,'A_rule_ref':'adjudication.md / '+rule,
     'A_disposition':'inherit_unchanged_original_chain' if key=='retained_interfaces' else 'adopt_in_exact_scope_with_inherited_precedence',
     'inherited_A_overlay':None}
  if key=='operations':
   o=delta['operations'][i];d['original_target']={'path':o['path'],'selector':o['selector']}
  if key=='form_completions' and i==0:d['inherited_A_overlay']='explanation-final / E01 (reason only)'
  if key=='exact_use_priorities' and i in [16,17,18]:d['inherited_A_overlay']='explanation-final / E'+str(i-14).zfill(2)+' (reason only)'
  if key=='operations' and i==21:d['inherited_A_overlay']='explanation-final / E05 (one phrase in new; not a second A on this reason)'
  if key=='exact_use_priorities' and i in [0,2,3,4,5,6,7]:d['A_disposition']='adopt_coordination_preserve_original_0080_local_A_on_unchanged_use'
  records.append(d)
save('delta-adjudication.json',{
 'adjudicator_task_id':ME,'status':'local literary adjudication; not formal receipt or installed candidate',
 'main_P_chain':{'AH_task_id':'01a1148f-9ada-7e61-858b-cb220212e74a','AY_task_id':'01a1154b-065c-7313-91c7-d8c2073b81ee','C_task_id':'01a115c3-0f74-7f70-af99-79e0ecbfbb49'},
 'delta_P_task_id':'01a115ea-4430-7811-9d81-0e1e74a8775f','delta_C_task_id':'01a11607-50b7-7f92-8895-d5b36e00b858',
 'payload_file_sha256':digest(BX+'/precise-delta.json'),'counter_index_file_sha256':digest(CB+'/review-index.json'),
 'records':records,'execution':[{'index':i,'A_disposition':'adopt_reviewed_priority_and_scope','C_pointer':'/execution/'+str(i)} for i in range(7)],
 'protected_unrelated_heads':[{'English':x['English'],'A_disposition':'preserve; no Heavenly replacement'} for x in review['protected_unrelated_heads']],
 'no_new_production':'No substituted candidate representation is emitted. This index points at actually produced and reviewed bytes. The five explanation fields and other local As retain their original task chains.',
 'interface_limits':'interface-dispositions.md governs institutions, original spirit and Nie; literary adoption of title changes is not permission to overwrite unrelated fields.'})
save('disposition-counts.json',{'adjudicator_task_id':ME,'items_total':len(items),'items_adopted_with_effective_chain_limits':len(items)-len(INTERFACES),'items_with_explicit_institution_interface_limit':len(INTERFACES),'item_interface_ids':INTERFACES,'forms_total':len(forms),'forms_with_old_institution_full_expression_limit':['FORM-000006'],'operations':len(delta['operations']),'counter_bound_dispositions':len(records),'formal_acceptance_claimed':False})
assert len(items)==343 and len(forms)==49 and len(records)==425
assert set(INTERFACES)<=set(x['item_id'] for x in items)
print(json.dumps({'items':len(items),'forms':len(forms),'counter_bound_records':len(records),'institution_limited_items':len(INTERFACES)},ensure_ascii=False))
